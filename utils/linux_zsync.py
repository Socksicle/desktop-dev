"""Use zsync2's reconstruction with a bounded, release-only Range transport."""

from __future__ import annotations

import hashlib
import http.client
import os
import re
import shutil
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Callable

from utils.linux_ota import NoDelta
from utils.updater import ReleaseAsset, _open_github_url, _read_bounded_bytes

_MAX_CONTROL = 4 * 1024 * 1024
_HEADER = {b"zsync", b"filename", b"mtime", b"blocksize", b"length", b"hash-lengths", b"sha-1", b"url"}


def _local_control(raw: bytes, image: ReleaseAsset, url: str) -> bytes:
    header, sep, body = raw.partition(b"\n\n")
    if not sep or len(header) > 4096 or not body:
        raise ValueError("Invalid AppImage zsync sidecar")
    entries: dict[bytes, bytes] = {}
    for line in header.split(b"\n"):
        field, colon, value = line.partition(b": ")
        key = field.lower()
        if not colon or key not in _HEADER or key in entries or not value.isascii():
            raise ValueError("Unexpected AppImage zsync metadata")
        entries[key] = value
    expected_url = image.url.encode("ascii")
    if (entries.get(b"filename") != image.name.encode("ascii")
            or entries.get(b"length") != str(image.size).encode("ascii")
            or entries.get(b"url") not in (expected_url, image.name.encode("ascii"))):
        raise ValueError("AppImage zsync sidecar does not match the selected release asset")
    # Ensure zsync2 can only fetch through our Range-only data budget. The body
    # (upstream block table) is unchanged and never used as publisher proof.
    lines = [b"URL: " + url.encode("ascii") if line.lower().startswith(b"url: ") else line
             for line in header.split(b"\n")]
    return b"\n".join(lines) + b"\n\n" + body


def _ranges(value: str, size: int) -> list[tuple[int, int]]:
    if len(value) > 1024 or not value.startswith("bytes="):
        return []
    out: list[tuple[int, int]] = []
    for item in value[6:].split(","):
        match = re.fullmatch(r"([0-9]{1,10})-([0-9]{1,10})", item.strip())
        if not match:
            return []
        start, end = int(match[1]), int(match[2])
        if not 0 <= start <= end < size or (out and start <= out[-1][1]):
            return []
        out.append((start, end))
    return out


def zsync_helper() -> tuple[str, list[str]] | None:
    modern = shutil.which("zsync2")
    if modern:
        return modern, ["--force-update"]
    classic = shutil.which("zsync")
    return (classic, []) if classic else None


def reconstruct_appimage(
    seed: Path, candidate: Path, image: ReleaseAsset, sidecar: ReleaseAsset, sidecar_sha: str,
    progress: Callable[[int, int], None] | None = None,
) -> None:
    helper = zsync_helper()
    if helper is None or image.size is None:
        raise NoDelta("There is no compatible zsync helper")
    executable, options = helper
    try:
        raw = _read_bounded_bytes(sidecar.url, _MAX_CONTROL, timeout=10)
    except (OSError, http.client.HTTPException) as error:
        raise NoDelta("The AppImage delta metadata could not be downloaded") from error
    if (sidecar.size is not None and len(raw) != sidecar.size) or hashlib.sha256(raw).hexdigest() != sidecar_sha:
        raise ValueError("AppImage zsync sidecar verification failed")
    size = image.size
    # Do not let a nominal delta turn into a nearly full download. Includes the
    # sidecar; no Range reply body is opened after this budget is exhausted.
    budget = size * 3 // 4 - len(raw)
    if budget <= 0:
        raise NoDelta("This release has no worthwhile small update")
    transferred = 0
    reserved = 0
    nonce = os.urandom(16).hex()
    path = f"/{nonce}/image"
    content_type = "application/octet-stream"

    class RangeOnly(BaseHTTPRequestHandler):
        timeout = 8

        def log_message(self, fmt, *args):
            pass

        def do_GET(self):
            nonlocal transferred, reserved
            if self.path != path:
                self.send_error(404)
                return
            spans = _ranges(self.headers.get("Range", ""), size)
            requested = sum(end - start + 1 for start, end in spans)
            if not spans or requested + reserved > budget:
                self.send_error(416)
                return
            reserved += requested
            multipart = len(spans) > 1

            def content_range(start, end):
                return f"bytes {start}-{end}/{size}"

            def prefix(start, end):
                return (f"--{nonce}\r\nContent-Type: {content_type}\r\n"
                        f"Content-Range: {content_range(start, end)}\r\n\r\n").encode("ascii")

            end_boundary = f"--{nonce}--\r\n".encode("ascii")
            length = requested
            if multipart:
                # zsync's MIME reader also expects a CRLF before the first
                # delimiter. Later delimiters follow each part's trailing CRLF.
                length += 2 + sum(len(prefix(start, end)) + 2 for start, end in spans) + len(end_boundary)
            wrote_headers = False
            try:
                for start, end in spans:
                    left = end - start + 1
                    with _open_github_url(image.url, content_type, timeout=8, headers={
                        "Range": f"bytes={start}-{end}", "Accept-Encoding": "identity",
                    }) as response:
                        if (response.getcode() != 206 or response.headers.get("Content-Length") != str(left)
                                or response.headers.get("Content-Range") != content_range(start, end)
                                or response.headers.get("Content-Encoding", "identity") != "identity"):
                            raise NoDelta("The asset server did not honor byte ranges")
                        if not wrote_headers:
                            self.send_response(206)
                            self.send_header("Content-Length", str(length))
                            if multipart:
                                self.send_header("Content-Type", f"multipart/byteranges; boundary={nonce}")
                            else:
                                self.send_header("Content-Type", content_type)
                                self.send_header("Content-Range", content_range(start, end))
                            self.end_headers()
                            wrote_headers = True
                            if multipart:
                                self.wfile.write(b"\r\n")
                        if multipart:
                            self.wfile.write(prefix(start, end))
                        while left:
                            chunk = response.read(min(left, 65536))
                            if not chunk:
                                raise NoDelta("The download ended before this range was complete")
                            left -= len(chunk)
                            transferred += len(chunk)
                            self.wfile.write(chunk)
                            if progress:
                                progress(transferred + len(raw), 0)
                    if multipart:
                        self.wfile.write(b"\r\n")
                if multipart:
                    self.wfile.write(end_boundary)
            except (OSError, http.client.HTTPException, NoDelta):
                if not wrote_headers:
                    self.send_error(502)
                self.close_connection = True

    # One helper and single-threaded relay: a retry cannot exceed the remaining
    # budget. Only our private, random URL proxies anything; redirects stay
    # subject to the same GitHub HTTPS allowlist as full downloads.
    with HTTPServer(("127.0.0.1", 0), RangeOnly) as server:
        url = f"http://127.0.0.1:{server.server_port}{path}"
        control = candidate.with_name("update.zsync")
        control.write_bytes(_local_control(raw, image, url))
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            env = {k: v for k, v in os.environ.items() if not k.lower().endswith("_proxy")}
            proc = subprocess.run(
                [executable, *options, "-i", str(seed), "-o", str(candidate), str(control)],
                cwd=candidate.parent, env=env, stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120, check=False,
            )
        except (OSError, subprocess.SubprocessError) as error:
            raise NoDelta("The AppImage delta could not be reconstructed") from error
        finally:
            server.shutdown()
            worker.join()
    if proc.returncode or not candidate.is_file():
        raise NoDelta("The AppImage delta was unavailable or exceeded its transfer budget")
