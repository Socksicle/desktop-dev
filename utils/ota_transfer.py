"""Bounded Windows OTA archive transfer with an optional parallel range path."""
import hashlib
import re
import threading
import time
import urllib.error
from concurrent.futures import ThreadPoolExecutor

CHUNK = 64 * 1024
STREAMS = 8
READ_TIMEOUT = 15
TOTAL_TIMEOUT = 180


def _copy_body(response, out, length, deadline, advance, stop):
    received = 0
    while True:
        if stop.is_set() or time.monotonic() > deadline:
            raise TimeoutError("Update download timed out or was interrupted")
        block = response.read(CHUNK)
        if not block:
            break
        received += len(block)
        if received > length:
            raise ValueError("Update response exceeds expected byte count")
        out.write(block)
        advance(len(block))
    if received != length:
        raise ValueError("Incomplete update response")


def download_archive(open_response, url, target, expected_sha, max_bytes, progress=None):
    """Use eight ranges only after an exact probe with a strong shared validator."""
    if not re.fullmatch(r"[a-fA-F0-9]{64}", expected_sha or ""):
        raise ValueError("Missing or invalid archive digest")
    deadline = time.monotonic() + TOTAL_TIMEOUT
    stop = threading.Event()
    lock = threading.Lock()
    received = 0
    total = 0

    def advance(count):
        nonlocal received
        with lock:
            received += count
            if progress is not None:
                progress(received, total)

    def opened(headers):
        return open_response(url, accept="application/octet-stream", timeout=READ_TIMEOUT,
                             headers={"Accept-Encoding": "identity", **headers})

    def content_length(resp, *, required=True):
        if resp.headers.get("Content-Encoding", "identity").lower() != "identity":
            raise ValueError("Unexpected update response encoding")
        value = resp.headers.get("Content-Length")
        if value is None and not required:
            return None
        if not value or not value.isascii() or not value.isdecimal() or len(value) > 10:
            raise ValueError("Missing or invalid update response length")
        return int(value)

    def sequential(response):
        nonlocal total
        declared = content_length(response, required=False)
        if declared is not None and not 0 < declared <= max_bytes:
            raise ValueError("Update archive exceeds its size limit")
        total = declared or 0
        with target.open("xb") as out:
            if declared is not None:
                _copy_body(response, out, declared, deadline, advance, stop)
            else:
                size = 0
                while True:
                    if time.monotonic() > deadline:
                        raise TimeoutError("Update download timed out")
                    block = response.read(CHUNK)
                    if not block:
                        break
                    size += len(block)
                    if size > max_bytes:
                        raise ValueError("Update archive exceeds its size limit")
                    out.write(block)
                    advance(len(block))
                if not size:
                    raise ValueError("Empty update archive")

    pieces = []
    try:
        try:
            probe = opened({"Range": "bytes=0-0"})
        except urllib.error.HTTPError as error:
            if error.code not in (400, 405, 416, 501):
                raise
            error.close()
            probe = None

        status = 0
        if probe is not None:
            with probe:
                status = probe.getcode()
                if status == 200:
                    sequential(probe)
                elif status == 206:
                    match = re.fullmatch(r"bytes 0-0/([1-9][0-9]{0,9})",
                                         probe.headers.get("Content-Range", ""))
                    etag = probe.headers.get("ETag", "")
                    if not match or content_length(probe) != 1 or len(probe.read(2)) != 1:
                        raise ValueError("Invalid byte-range probe for update archive")
                    total = int(match.group(1))
                    if not 0 < total <= max_bytes:
                        raise ValueError("Update archive exceeds its size limit")
                    if not re.fullmatch(r'"[^"\r\n]+"', etag):
                        # No immutable snapshot to share across workers. Use one whole response.
                        status = 0
                else:
                    raise ValueError(f"Unexpected update response: HTTP {status}")

        if status == 0:
            with opened({}) as response:
                if response.getcode() != 200:
                    raise ValueError("Server did not return a whole update archive")
                sequential(response)

        if status == 206:
            workers = min(total, STREAMS)
            ranges = [(i * total // workers, (i + 1) * total // workers - 1)
                      for i in range(workers)]
            pieces = [target.with_name(f"{target.name}.{i}.part") for i in range(workers)]

            def fetch(part, start, end):
                try:
                    with opened({"Range": f"bytes={start}-{end}", "If-Range": etag}) as response:
                        if (response.getcode() != 206
                                or response.headers.get("ETag") != etag
                                or response.headers.get("Content-Range") != f"bytes {start}-{end}/{total}"
                                or content_length(response) != end - start + 1):
                            raise ValueError("Update archive changed or returned an invalid range")
                        with part.open("xb") as out:
                            _copy_body(response, out, end - start + 1, deadline, advance, stop)
                except (OSError, ValueError):
                    stop.set()
                    raise

            with ThreadPoolExecutor(max_workers=workers) as pool:
                tasks = [pool.submit(fetch, part, start, end)
                         for part, (start, end) in zip(pieces, ranges)]
                for future in tasks:
                    future.result()
            with target.open("xb") as out:
                for part in pieces:
                    with part.open("rb") as source:
                        for block in iter(lambda: source.read(CHUNK), b""):
                            out.write(block)

        with target.open("rb") as source:
            digest = hashlib.sha256()
            for block in iter(lambda: source.read(CHUNK), b""):
                digest.update(block)
        if digest.hexdigest() != expected_sha.lower():
            raise ValueError("Update archive SHA-256 verification failed")
    except (OSError, ValueError):
        target.unlink(missing_ok=True)
        raise
    finally:
        for part in pieces:
            part.unlink(missing_ok=True)
