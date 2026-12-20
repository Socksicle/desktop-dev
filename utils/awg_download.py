"""Download a pinned AmneziaWG package without installing or launching it."""

import hashlib
import platform
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

from utils.updater import _open_github_url


@dataclass(frozen=True)
class AwgPackage:
    filename: str
    url: str
    sha256: str
    size: int


_WINDOWS_X64 = AwgPackage(
    "amneziawg-amd64-3.1.0.msi",
    "https://github.com/amnezia-vpn/amneziawg-windows-client/releases/download/3.1.0/amneziawg-amd64-3.1.0.msi",
    "a1b48ea8699cd347832a3691d832004574ef8ad65bcf887611ac8acb99b7de8b",
    3641344,
)

_LINUX_X64 = AwgPackage(
    "amneziawg-go-v3.1.20260814-linux-amd64_socksicle.tar.xz",
    "https://github.com/Socksicle/desktop-dev/releases/download/awg-engine-3.1.20260814-socksicle/"
    "amneziawg-go-v3.1.20260814-linux-amd64_socksicle.tar.xz",
    "124dce1b5a61bc1a0d89572542759a4d4a2133832262831b5ef245df71fbd8ba",
    1182972,
)

_PACKAGES = {"win32": _WINDOWS_X64, "linux": _LINUX_X64}


def current_awg_package() -> AwgPackage | None:
    if platform.machine().lower() not in {"amd64", "x86_64"}:
        return None
    return _PACKAGES.get(sys.platform)


def save_awg_package(package: AwgPackage, target: Path) -> None:
    """Publish the user-selected file only after checking its pinned size and SHA-256."""
    # Pin the complete initial asset URL; the shared GitHub opener validates each redirect.
    if package not in _PACKAGES.values():
        raise ValueError("AmneziaWG package is not pinned")
    deadline = time.monotonic() + 120
    partial = None
    try:
        with _open_github_url(package.url, accept="application/octet-stream", timeout=12,
                              headers={"Accept-Encoding": "identity"}) as response:
            length = response.headers.get("Content-Length")
            if (response.getcode() != 200 or response.headers.get("Content-Encoding", "identity").lower() != "identity"
                    or (length is not None and length != str(package.size))):
                raise ValueError("Unexpected AmneziaWG package response")
            digest = hashlib.sha256()
            remaining = package.size
            with tempfile.NamedTemporaryFile(dir=target.parent, suffix=".part", delete=False) as out:
                partial = Path(out.name)
                while True:
                    if time.monotonic() >= deadline:
                        raise TimeoutError("AmneziaWG download timed out")
                    chunk = response.read1(min(65536, remaining + 1))
                    if not chunk:
                        break
                    remaining -= len(chunk)
                    if remaining < 0:
                        raise ValueError("AmneziaWG package exceeds its pinned size")
                    digest.update(chunk)
                    out.write(chunk)
            if remaining or digest.hexdigest() != package.sha256:
                raise ValueError("AmneziaWG package verification failed")
        partial.replace(target)
        partial = None
    finally:
        if partial is not None:
            partial.unlink(missing_ok=True)
