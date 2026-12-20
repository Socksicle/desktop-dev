"""OTA update check, GitHub Release asset verification, and Windows delta staging."""

from __future__ import annotations

import hashlib
import json
import logging
import os
import tempfile
import time
import re
import shutil
import socket
import ssl
import subprocess
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import zlib
from contextlib import contextmanager
from dataclasses import dataclass
from http.client import HTTPException, IncompleteRead, RemoteDisconnected
from pathlib import Path
from typing import Callable, Iterator

from utils.ota_apply import APPLY_SCRIPT
from utils.ota_manifest import (
    SHA256, exact_version, module_files, parse_manifest, runtime_id, safe_child,
    sha256_file, validate_delta_relpath,
)
from utils.ota_transfer import download_archive
from utils.platform_utils import (
    get_app_dir,
    get_config_dir,
    get_socksicle_user_agent,
    is_admin,
    is_frozen,
    is_windows,
)

log = logging.getLogger(__name__)

GITHUB_RELEASES_API = "https://api.github.com/repos/Socksicle/desktop/releases/latest"
GITHUB_RELEASES_URL = "https://github.com/Socksicle/desktop/releases/"

_CHANNEL_REPOS: dict[str, str] = {
    "stable": "Socksicle/desktop",
    "dev": "Socksicle/desktop-dev",
}

_ALLOWED_GITHUB_HOSTS = frozenset({
    "api.github.com",
    "github.com",
    "objects.githubusercontent.com",
    "release-assets.githubusercontent.com",
})

_MAX_API_BYTES = 512 * 1024
_MAX_API_GZIP_BYTES = 128 * 1024
_HEAD_TIMEOUT = 4.0
_MAX_MANIFEST_BYTES = 2 * 1024 * 1024
_MAX_SHA256SUMS_BYTES = 64 * 1024
_MAX_DELTA_ZIP_BYTES = 100 * 1024 * 1024
_CHUNK_SIZE = 64 * 1024



@dataclass(frozen=True)
class ReleaseAsset:
    name: str
    url: str
    size: int | None
    sha256: str | None


@dataclass(frozen=True)
class ReleaseInfo:
    """Metadata and asset URLs for a GitHub Release."""

    tag_name: str
    html_url: str
    body: str = ""
    delta_zip_url: str | None = None
    delta_zip_name: str | None = None
    manifest_url: str | None = None
    sha256sums_url: str | None = None
    delta_zip_sha256: str | None = None
    installer_url: str | None = None
    channel: str = "stable"
    linux_assets: tuple[ReleaseAsset, ...] = ()


def normalize_update_channel(channel: str | None) -> str:
    return "dev" if (channel or "").strip().lower() == "dev" else "stable"


def get_releases_api_url(channel: str = "stable") -> str:
    repo = _CHANNEL_REPOS[normalize_update_channel(channel)]
    suffix = "/latest" if normalize_update_channel(channel) == "stable" else "?per_page=8"
    return f"https://api.github.com/repos/{repo}/releases{suffix}"


def get_releases_base_url(channel: str = "stable") -> str:
    repo = _CHANNEL_REPOS[normalize_update_channel(channel)]
    return f"https://github.com/{repo}/releases/"


def format_v(ver: str) -> str:
    clean = (ver or "").strip().lstrip("vV")
    return f"v{clean}" if clean else "v0.0.0"


def parse_semver_tag(tag: str) -> tuple[tuple[int, ...], int, tuple[tuple[int, str], ...]]:
    """Parse tags like 'v0.1.3' or 'v0.1.2-rc.1' for ordering comparisons."""
    s = (tag or "").strip().lstrip("vV")
    core, _, pre = s.partition("-")
    core_nums = tuple(int(x) for x in re.findall(r"\d+", core)) or (0,)
    is_stable = 1 if not pre else 0
    pre_parts: list[tuple[int, str]] = []
    if pre:
        for part in re.split(r"[.\-]", pre):
            if part.isdigit():
                pre_parts.append((0, f"{int(part):09d}"))
            elif part:
                pre_parts.append((1, part.lower()))
    return core_nums, is_stable, tuple(pre_parts)


def is_newer_version(current_ver: str, candidate_tag: str) -> bool:
    if not candidate_tag:
        return False
    return parse_semver_tag(candidate_tag) > parse_semver_tag(current_ver)


def validate_github_url(url: str) -> str:
    """Ensure URL uses HTTPS and points to an allowlisted GitHub host."""
    parsed = urllib.parse.urlsplit((url or "").strip())
    if parsed.scheme != "https":
        raise ValueError(f"Unsupported URL scheme: {parsed.scheme!r}")
    if parsed.username or parsed.password:
        raise ValueError("URL must not contain credentials")
    host = (parsed.hostname or "").lower()
    if host not in _ALLOWED_GITHUB_HOSTS or parsed.port not in (None, 443):
        raise ValueError(f"Untrusted host for OTA update: {host!r}")
    return url.strip()


class _SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Validate every redirect target against the GitHub host allowlist."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        abs_url = urllib.parse.urljoin(req.full_url, newurl)
        validate_github_url(abs_url)
        next_request = super().redirect_request(req, fp, code, msg, headers, abs_url)
        if next_request is not None and req.get_method() == "HEAD":
            next_request.method = "HEAD"
        return next_request


class _NoFollowRedirect(urllib.request.HTTPRedirectHandler):
    """Return the raw redirect headers without contacting its destination."""

    def http_error_302(self, req, fp, code, msg, headers):
        return fp

    http_error_301 = http_error_303 = http_error_307 = http_error_308 = http_error_302


def _open_github_url(
    url: str, accept: str, timeout: float = 12.0, headers=None, *,
    method: str = "GET", follow_redirects: bool = True,
):
    safe_url = validate_github_url(url)
    opener = urllib.request.build_opener(_SafeRedirectHandler() if follow_redirects else _NoFollowRedirect())
    req = urllib.request.Request(
        safe_url, method=method,
        headers={
            "Accept": accept,
            "User-Agent": get_socksicle_user_agent(),
            **(headers or {}),
        },
    )
    return opener.open(req, timeout=timeout)


def update_log_version(value: object) -> str:
    """Log version labels, not arbitrary strings from package metadata."""
    if isinstance(value, str) and len(value) <= 64:
        try:
            exact_version(value)
        except ValueError:
            pass
        else:
            return value
    return "-"


class _InvalidReleaseRedirect(ValueError):
    pass


class _InvalidReleaseGzip(ValueError):
    pass


class _IncompleteReleaseGzip(IncompleteRead):
    pass


def update_log_error(error: Exception) -> str:
    """Fixed diagnostic codes; exception text can carry URLs and credentials."""
    if isinstance(error, urllib.error.HTTPError):
        return "http_error"
    reason = error.reason if isinstance(error, urllib.error.URLError) else error
    if isinstance(reason, _InvalidReleaseRedirect):
        return "invalid_release_redirect"
    if isinstance(reason, _InvalidReleaseGzip):
        return "invalid_gzip"
    if isinstance(reason, _IncompleteReleaseGzip):
        return "incomplete_gzip"
    if isinstance(reason, IncompleteRead):
        return "incomplete_read"
    if isinstance(reason, RemoteDisconnected):
        return "remote_disconnected"
    if isinstance(reason, socket.gaierror):
        return "dns_error"
    if isinstance(reason, TimeoutError):
        return "timeout"
    if isinstance(reason, ssl.SSLCertVerificationError):
        return "tls_certificate"
    if isinstance(reason, ssl.SSLError):
        return "tls_error"
    if isinstance(reason, ConnectionResetError):
        return "connection_reset"
    if isinstance(reason, ConnectionRefusedError):
        return "connection_refused"
    if isinstance(error, (urllib.error.URLError, OSError)):
        return "network_error"
    if isinstance(error, json.JSONDecodeError):
        return "invalid_json"
    if isinstance(error, (TypeError, ValueError)):
        return "invalid_metadata"
    return "unexpected_error"


@dataclass
class _MetadataTrace:
    http: int | None = None
    received: int | None = None
    expected: int | None = None
    encoding: str | None = None
    decoded: int | None = None

    def incomplete(self, error: IncompleteRead) -> None:
        received = (self.received or 0) + len(error.partial)
        self.received = received
        if self.expected is None and error.expected is not None:
            self.expected = received + error.expected


@contextmanager
def _metadata_attempt(
    channel: str, endpoint: str, attempt: int, *, phase: str, method: str = "GET",
) -> Iterator[_MetadataTrace]:
    # Endpoint/method are internal labels. Never log the request or response itself.
    log.info("OTA check: request channel=%s endpoint=%s method=%s attempt=%d phase=%s",
             channel, endpoint, method, attempt, phase)
    stats = _MetadataTrace()
    started = time.monotonic()
    failure = None
    try:
        yield stats
    except Exception as error:
        failure = update_log_error(error)
        if isinstance(error, urllib.error.HTTPError):
            stats.http = error.code
        if isinstance(error, IncompleteRead) and stats.received is None:
            stats.incomplete(error)
        raise
    finally:
        emit = log.warning if failure else log.info
        emit("OTA check: response channel=%s endpoint=%s method=%s attempt=%d phase=%s result=%s "
             "reason=%s http_status=%s received_bytes=%s expected_bytes=%s encoding=%s decoded_bytes=%s elapsed_ms=%d",
             channel, endpoint, method, attempt, phase, "failed" if failure else "ok", failure or "-",
             stats.http if type(stats.http) is int else "-",
             stats.received if stats.received is not None else "-",
             stats.expected if stats.expected is not None else "-", stats.encoding or "-",
             stats.decoded if stats.decoded is not None else "-",
             round((time.monotonic() - started) * 1000))


def _read_response_bytes(
    read: Callable[[int], bytes], max_bytes: int, expected: int | None,
    trace: _MetadataTrace | None, *, deadline: float | None = None,
) -> bytes:
    chunks: list[bytes] = []
    total = 0
    while True:
        if deadline is not None and time.monotonic() >= deadline:
            raise TimeoutError("Release metadata read timed out")
        size = min(_CHUNK_SIZE, max_bytes - total + 1) if deadline is not None else _CHUNK_SIZE
        try:
            chunk = read(size)
        except FileNotFoundError as exc:
            # Windows TLS can surface a truncated HTTP stream as ENOENT on read.
            raise IncompleteRead(b"") from exc
        except IncompleteRead as exc:
            if trace is not None:
                trace.incomplete(exc)
            raise
        if not chunk:
            break
        total += len(chunk)
        if trace is not None:
            trace.received = total
        if total > max_bytes:
            raise ValueError(f"Response exceeded {max_bytes} bytes limit")
        chunks.append(chunk)
    if expected is not None and total < expected:
        raise IncompleteRead(b"", expected - total)
    return b"".join(chunks)


def _read_bounded_bytes(
    url: str, max_bytes: int, accept: str = "application/octet-stream", timeout: float = 12.0,
    *, trace: _MetadataTrace | None = None,
) -> bytes:
    with _open_github_url(url, accept=accept, timeout=timeout) as resp:
        length = resp.headers.get("Content-Length", "")
        expected = int(length) if length.isdecimal() and not resp.headers.get("Transfer-Encoding") else None
        if trace is not None:
            trace.http = getattr(resp, "status", None)
            trace.expected = expected
            trace.received = 0
        return _read_response_bytes(resp.read, max_bytes, expected, trace)


def _decode_release_gzip(wire: bytes) -> bytes:
    decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
    try:
        # max_length limits allocation before any oversized output is produced.
        data = decoder.decompress(wire, _MAX_API_BYTES + 1)
    except zlib.error as exc:
        raise _InvalidReleaseGzip("Invalid gzip release metadata") from exc
    if len(data) > _MAX_API_BYTES or decoder.unconsumed_tail:
        raise _InvalidReleaseGzip("Decoded release metadata exceeds its size limit")
    if not decoder.eof:
        raise _IncompleteReleaseGzip(b"")
    if decoder.unused_data:
        raise _InvalidReleaseGzip("Unexpected data after the gzip release metadata")
    return data


def _read_release_metadata(url: str, timeout: float, trace: _MetadataTrace) -> bytes:
    deadline = time.monotonic() + timeout
    with _open_github_url(url, accept="application/vnd.github+json", timeout=timeout,
                          headers={"Accept-Encoding": "gzip"}) as resp:
        trace.http = getattr(resp, "status", None)
        trace.received = 0
        encoding = resp.headers.get("Content-Encoding", "identity").strip().lower()
        if encoding not in ("gzip", "identity"):
            raise ValueError("Unsupported release metadata encoding")
        trace.encoding = encoding
        max_wire = _MAX_API_GZIP_BYTES if encoding == "gzip" else _MAX_API_BYTES
        length = resp.headers.get("Content-Length")
        expected = None
        if length is not None:
            if not re.fullmatch(r"[0-9]{1,10}", length) or resp.headers.get("Transfer-Encoding"):
                raise ValueError("Invalid release metadata length")
            expected = int(length)
            trace.expected = expected
            if expected > max_wire:
                raise ValueError("Encoded release metadata exceeds its size limit")
        # This is the encoded response. Content-Length never describes decoded JSON.
        # read1 lets the elapsed-time guard run between buffered socket reads.
        wire = _read_response_bytes(resp.read1, max_wire, expected, trace, deadline=deadline)
        if expected is not None and len(wire) != expected:
            raise ValueError("Release metadata length does not match the response")
    data = _decode_release_gzip(wire) if encoding == "gzip" else wire
    trace.decoded = len(data)
    return data


def _retryable_release_read(error: Exception) -> bool:
    if isinstance(error, urllib.error.HTTPError):
        return False
    reason = error.reason if isinstance(error, urllib.error.URLError) else error
    return (isinstance(reason, (IncompleteRead, TimeoutError, ConnectionError, ssl.SSLEOFError))
            or isinstance(reason, socket.gaierror) and reason.errno == socket.EAI_AGAIN)


def fetch_latest_release(
    channel: str = "stable",
    api_url: str | None = None,
    timeout: float = 8.0,
    *,
    current_version: str | None = None,
) -> ReleaseInfo:
    """Check the official release. Stable may use only headers when no update is needed."""
    norm_channel = normalize_update_channel(channel)
    resolved_api = api_url or get_releases_api_url(norm_channel)
    base_url = get_releases_base_url(norm_channel)
    endpoint = "api-override" if api_url else f"github-api-{norm_channel}-{'latest' if norm_channel == 'stable' else 'list'}"
    probe = None
    attempt_base = 1
    phase = "initial"
    if norm_channel == "stable" and api_url is None and update_log_version(current_version) != "-":
        assert current_version is not None
        attempt_base = 2
        try:
            with _metadata_attempt(norm_channel, "github-web-stable-latest", 1, method="HEAD", phase="probe") as trace:
                probe = _stable_release_from_redirect(min(timeout, _HEAD_TIMEOUT), trace=trace)
        except (OSError, HTTPException, ValueError):
            phase = "fallback"
        else:
            if not is_newer_version(current_version, probe.tag_name):
                log.info("OTA check: path=header_only remote=%s metadata_requested=no asset_download_started=no",
                         update_log_version(probe.tag_name))
                return probe
            phase = "metadata"
    for retry in range(2):
        try:
            with _metadata_attempt(norm_channel, endpoint, attempt_base + retry,
                                   phase="retry" if retry else phase) as trace:
                raw = _read_release_metadata(resolved_api, timeout, trace)
            break
        except (OSError, HTTPException) as error:
            if retry or not _retryable_release_read(error):
                raise
    data = json.loads(raw.decode("utf-8", errors="replace"))
    if isinstance(data, list):
        candidates = data
    elif isinstance(data, dict) and "tag_name" in data:
        candidates = [data]
    else:
        raise ValueError("Unexpected GitHub release metadata")
    rel = {}
    for candidate in candidates:
        if not isinstance(candidate, dict) or candidate.get("draft"):
            continue
        try:
            candidate_version = exact_version(candidate.get("tag_name"))
        except ValueError:
            continue
        if norm_channel == "stable" and (candidate.get("prerelease") or "-" in candidate_version):
            continue
        rel = candidate
        break
    tag = rel.get("tag_name", "")
    if probe is not None and (not tag or is_newer_version(tag, probe.tag_name)):
        # Different snapshots must not turn a verified newer tag into "up to date".
        raise ValueError("Release metadata is older than the official stable tag")
    html_url = rel.get("html_url")
    if not isinstance(html_url, str) or html_url != f"{base_url}tag/{tag}":
        html_url = f"{base_url}latest"

    assets: dict[str, tuple[str | None, str | None, str | None]] = {}
    linux_assets: dict[str, ReleaseAsset] = {}
    for asset in rel.get("assets") or []:
        if not isinstance(asset, dict):
            continue
        name = asset.get("name")
        url = asset.get("browser_download_url")
        if not isinstance(name, str) or not isinstance(url, str):
            continue
        if not _is_official_asset(norm_channel, tag, name, url):
            continue
        key = name.casefold()
        if key in assets:
            assets[key] = (None, None, None)
            linux_assets.pop(key, None)
            continue
        digest = asset.get("digest")
        sha = digest[7:] if isinstance(digest, str) and digest.startswith("sha256:") else None
        safe_sha = sha if sha and SHA256.fullmatch(sha) else None
        assets[key] = (name, url, safe_sha)
        if name.endswith((".AppImage", ".AppImage.zsync")):
            size = asset.get("size")
            linux_assets[key] = ReleaseAsset(name, url, size if type(size) is int and size > 0 else None, safe_sha)
    label = tag.lstrip("vV")
    zip_name, delta_url, delta_sha = assets.get(f"socksicle-{label}-windows-delta-x64.zip".lower(),
                                               (None, None, None))
    manifest_url = assets.get("delta-manifest.json", (None, None, None))[1]
    sums_url = assets.get("sha256sums", (None, None, None))[1]
    installer_url = assets.get(f"socksicle-setup-{label}-x64.exe".lower(), (None, None, None))[1]

    return ReleaseInfo(tag_name=tag, html_url=html_url, body=str(rel.get("body") or ""),
                       delta_zip_url=delta_url, delta_zip_name=zip_name,
                       manifest_url=manifest_url, sha256sums_url=sums_url,
                       delta_zip_sha256=delta_sha, installer_url=installer_url,
                       channel=norm_channel, linux_assets=tuple(linux_assets.values()))


def _stable_release_from_redirect(timeout: float, *, trace: _MetadataTrace | None = None) -> ReleaseInfo:
    base = get_releases_base_url("stable")
    with _open_github_url(f"{base}latest", "text/html", timeout=timeout, method="HEAD",
                          follow_redirects=False) as response:
        status = response.status
        if trace is not None:
            trace.http = status
            trace.received = 0
        locations = response.headers.get_all("Location", [])
    if status not in (301, 302, 303, 307, 308) or len(locations) != 1:
        raise _InvalidReleaseRedirect("Expected one official release redirect")

    prefix = f"{base}tag/"
    location = locations[0]
    # Accept only the fixed GitHub origin and the exact stable repository path.
    # An origin-relative Location is valid only for that same fixed path.
    if location.startswith(f"/{_CHANNEL_REPOS['stable']}/releases/tag/"):
        location = f"https://github.com{location}"
    if not location.startswith(prefix):
        raise _InvalidReleaseRedirect("The stable release redirect did not select an official tag")
    tag = location.removeprefix(prefix)
    if not tag.isascii() or update_log_version(tag) == "-" or "-" in tag:
        raise _InvalidReleaseRedirect("Invalid stable release tag in redirect")
    return ReleaseInfo(tag_name=tag, html_url=location)


def _is_official_asset(channel, tag, name, url):
    if not isinstance(name, str) or not re.fullmatch(r"[a-zA-Z0-9._-]+", name) or not isinstance(url, str):
        return False
    return url == f"{get_releases_base_url(channel)}download/{tag}/{name}"


def official_installer_url(release):
    try:
        version = exact_version(release.tag_name)
    except ValueError:
        return f"{get_releases_base_url(release.channel)}latest"
    target = release.installer_url
    if version and _is_official_asset(release.channel, release.tag_name,
                                      f"Socksicle-Setup-{version}-x64.exe", target):
        return target
    return f"{get_releases_base_url(release.channel)}" + (
        f"tag/{release.tag_name}"
    )


def can_apply_windows_delta(release: ReleaseInfo, app_dir: Path | None = None) -> bool:
    """Return whether the local host and official release can attempt a modular OTA."""
    if not (is_windows() and is_frozen()) or is_admin():
        return False
    if not (release.delta_zip_url and (release.delta_zip_sha256 or release.sha256sums_url)):
        return False
    try:
        target = app_dir or get_app_dir()
        module_files(target)
        return safe_child(target, Path("Socksicle.exe")).is_file()
    except (OSError, ValueError):
        return False


def _parse_sha256sums(raw_text: str) -> dict[str, str]:
    sums = {}
    for line in raw_text.splitlines():
        if not line.strip():
            continue
        parts = line.split(None, 1)
        if len(parts) != 2 or not SHA256.fullmatch(parts[0].lower()):
            raise ValueError("Malformed SHA-256 metadata")
        name = parts[1].lstrip("* ").strip()
        if not re.fullmatch("[a-zA-Z0-9._-]+", name) or name in sums:
            raise ValueError("Duplicate or invalid release checksum entry")
        sums[name] = parts[0].lower()
    return sums


def _trusted_archive_digest(release):
    name = release.delta_zip_name
    if not _is_official_asset(release.channel, release.tag_name, name, release.delta_zip_url):
        raise ValueError("Delta archive is not attached to the selected official release")
    expected = release.delta_zip_sha256
    if expected is not None:
        if not SHA256.fullmatch(expected):
            raise ValueError("Invalid GitHub archive SHA-256")
        return expected
    return release_checksum(release, name)


def release_checksum(release: ReleaseInfo, name: str) -> str:
    sums_url = release.sha256sums_url
    if not any(_is_official_asset(release.channel, release.tag_name, filename, sums_url)
               for filename in ("SHA256SUMS", "sha256sums")):
        raise ValueError("No expected archive SHA-256 from the official release")
    assert sums_url is not None
    raw = _read_bounded_bytes(sums_url, _MAX_SHA256SUMS_BYTES, accept="text/plain")
    expected = _parse_sha256sums(raw.decode("utf-8-sig")).get(name)
    if not expected:
        raise ValueError("Official checksums do not cover the archive")
    return expected


def release_page(release: ReleaseInfo) -> str:
    base = get_releases_base_url(release.channel)
    try:
        exact_version(release.tag_name)
    except ValueError:
        return f"{base}latest"
    return f"{base}tag/{release.tag_name}"


def _archive_members(zf):
    files = {}
    seen = set()
    for entry in zf.infolist():
        if entry.is_dir():
            continue
        # The updater only extracts regular data files, never archive links.
        if ((entry.external_attr >> 16) & 0xF000) not in (0, 0x8000):
            raise ValueError("Non-file entry in OTA archive")
        path = (Path("delta-manifest.json") if entry.filename == "delta-manifest.json"
                else validate_delta_relpath(entry.filename))
        key = path.as_posix().casefold()
        if key in seen:
            raise ValueError("Duplicate path in OTA archive")
        seen.add(key)
        files[path] = entry
    return files


def download_and_stage_delta(
    release: ReleaseInfo,
    app_dir: Path | None = None,
    stage_root: Path | None = None,
    progress_cb: Callable[[int, int], None] | None = None,
) -> Path:
    """Verify the complete archive, manifest, installed runtime, and every payload."""
    target = (app_dir or get_app_dir()).resolve()
    expected = _trusted_archive_digest(release)
    local_modules = module_files(target)
    fingerprint = runtime_id(target)
    ota_root = (stage_root or get_config_dir() / "ota").resolve()
    ota_root.mkdir(parents=True, exist_ok=True)
    job = Path(tempfile.mkdtemp(prefix="ota-", dir=ota_root))
    zip_path = job / "download.zip"
    payload = job / "stage"
    payload.mkdir()
    try:
        download_archive(_open_github_url, release.delta_zip_url, zip_path, expected,
                         _MAX_DELTA_ZIP_BYTES, progress_cb)
        with zipfile.ZipFile(zip_path) as zf:
            members = _archive_members(zf)
            manifest_info = members.pop(Path("delta-manifest.json"), None)
            if manifest_info is None or manifest_info.file_size > _MAX_MANIFEST_BYTES:
                raise ValueError("Missing or oversized embedded update manifest")
            with zf.open(manifest_info) as manifest:
                raw = manifest.read(_MAX_MANIFEST_BYTES + 1)
            if len(raw) != manifest_info.file_size:
                raise ValueError("Unexpected OTA manifest length")
            version, runtime, modules, entries = parse_manifest(raw, release.tag_name)
            if runtime != fingerprint or modules != local_modules:
                raise ValueError("Update needs a different Windows runtime or module ABI")
            if members.keys() != entries.keys():
                raise ValueError("OTA archive files do not match the manifest")
            files = []
            for rel, (size, sha) in entries.items():
                member = members[rel]
                if member.file_size != size:
                    raise ValueError(f"Unexpected OTA file size: {rel}")
                dest = payload / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(member) as inp, dest.open("xb") as out:
                    remaining = size
                    for block in iter(lambda: inp.read(_CHUNK_SIZE), b""):
                        remaining -= len(block)
                        if remaining < 0:
                            raise ValueError(f"OTA file exceeded expected size: {rel}")
                        out.write(block)
                    if remaining:
                        raise ValueError(f"Incomplete OTA file: {rel}")
                if sha256_file(dest) != sha:
                    raise ValueError(f"OTA file SHA-256 mismatch: {rel}")
                local = safe_child(target, rel)
                if local.exists() and not local.is_file():
                    raise ValueError(f"OTA file target is not a regular file: {rel}")
                files.append({"path": rel.as_posix(), "sha256": sha})
            package_version = re.search(
                r"(?m)^version\s*=\s*[\x22\x27]([^\x22\x27]+)",
                (payload / "pyproject.toml").read_text(encoding="utf-8"),
            )
            if package_version is None or exact_version(package_version[1]) != version:
                raise ValueError("Packaged version does not match the update")
        (job / "plan.json").write_text(json.dumps({
            "version": version, "runtime_id": runtime, "files": files,
        }), encoding="utf-8")
        zip_path.unlink()
        return payload
    except Exception:
        shutil.rmtree(job, ignore_errors=True)
        raise


def launch_windows_delta_apply_and_restart(
    stage_dir: Path,
    app_dir: Path,
    exe_path: Path,
    pid: int | None = None,
    *,
    ready_timeout: float = 4.0,
) -> None:
    """Start the independent transaction and confirm readiness before UI quits."""
    if not is_windows() or is_admin():
        raise ValueError("This host must use the official full installer")
    stage = stage_dir.resolve()
    target = app_dir.resolve()
    exe = exe_path.resolve()
    if exe != target / "Socksicle.exe" or not exe.is_file():
        raise ValueError("Unexpected OTA application executable")
    job = stage.parent
    if (stage.name != "stage" or job.parent != (get_config_dir() / "ota").resolve()
            or not re.fullmatch(r"ota-[a-zA-Z0-9_]+", job.name)):
        raise ValueError("Invalid OTA staging directory")
    plan = json.loads((job / "plan.json").read_text(encoding="utf-8"))
    if plan.get("runtime_id") != runtime_id(target):
        raise ValueError("Installed runtime changed during staging")
    if not is_newer_version(_read_installed_version(target), plan.get("version")):
        raise ValueError("OTA can only install a newer version")
    ps = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    if not ps.is_file():
        raise ValueError("Windows PowerShell is unavailable; use the full installer")
    script = job / "apply.ps1"
    with script.open("x", encoding="utf-8-sig") as file:
        file.write(APPLY_SCRIPT)
    process = subprocess.Popen(
        [str(ps), "-NoProfile", "-NonInteractive", "-WindowStyle", "Hidden", "-File", str(script),
         "-Job", str(job), "-App", str(target), "-ParentId", str(pid if pid is not None else os.getpid())],
        cwd=str(job),
        close_fds=True,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    deadline = time.monotonic() + ready_timeout
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError("The OTA helper could not start; use the full installer")
        if (job / "ready").is_file():
            return
        time.sleep(0.05)
    process.terminate()
    process.wait(timeout=3)
    raise TimeoutError("The OTA helper did not become ready; use the full installer")


def _read_installed_version(directory):
    match = re.search(
        r"(?m)^version\s*=\s*[\x22\x27]([^\x22\x27]+)",
        safe_child(directory, Path("pyproject.toml")).read_text(encoding="utf-8"),
    )
    if match is None:
        raise ValueError("Current installed version is unavailable")
    return exact_version(match[1])


def take_windows_update_result():
    """Consume only a bounded status marker, never use it to start commands."""
    if not (is_windows() and is_frozen()):
        return None
    status_path = get_config_dir() / "ota" / "last-result.json"
    try:
        if not status_path.is_file() or status_path.stat().st_size > 2048:
            return None
        info = json.loads(status_path.read_text(encoding="utf-8-sig"))
        status = info["status"]
        if status not in {"success", "rolled_back", "rolled_back_timeout", "shutdown_timeout", "shutdown_failed", "recovery_needed"}:
            return None
        version = exact_version(info.get("version"))
        job_name = info.get("job")
        status_path.unlink()
        if status != "recovery_needed" and isinstance(job_name, str) and re.fullmatch(r"ota-[a-zA-Z0-9_]+", job_name):
            job = safe_child(status_path.parent, Path(job_name))
            shutil.rmtree(job, ignore_errors=True)
        return status, version
    except (OSError, ValueError, KeyError, TypeError):
        log.warning("Could not read the previous OTA result", exc_info=True)
        return None


def can_apply_git_update(app_dir: Path | None = None) -> bool:
    """Return True when running from source inside a git checkout with git available."""
    if is_frozen():
        return False
    target_dir = app_dir or get_app_dir()
    return (target_dir / ".git").exists() and shutil.which("git") is not None


def apply_git_update(channel: str = "stable", app_dir: Path | None = None) -> None:
    """Fast-forward local git checkout from the selected channel repository."""
    target_dir = (app_dir or get_app_dir()).resolve()
    repo = _CHANNEL_REPOS[normalize_update_channel(channel)]
    repo_url = f"https://github.com/{repo}.git"
    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if is_windows() else 0

    proc = subprocess.run(
        ["git", "pull", "--ff-only", repo_url, "main"],
        cwd=str(target_dir),
        capture_output=True,
        text=True,
        timeout=60,
        creationflags=creationflags,
    )
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or f"git exited with {proc.returncode}").strip()
        raise RuntimeError(detail)


def restart_source_app(app_dir: Path | None = None) -> None:
    """Relaunch main.py in the current Python interpreter after a source update."""
    import sys

    target_dir = (app_dir or get_app_dir()).resolve()
    main_py = target_dir / "main.py"
    creationflags = getattr(subprocess, "DETACHED_PROCESS", 0) if is_windows() else 0
    subprocess.Popen(
        [sys.executable, str(main_py), *sys.argv[1:]],
        cwd=str(target_dir),
        close_fds=True,
        creationflags=creationflags,
    )
