"""Socksicle's private Windows Filtering Platform provider."""

import ctypes
import functools
import ipaddress
import os
import sys
from pathlib import Path

from .platform_utils import get_app_dir

_HELPER = "socksicle-wfp.dll"
_TUN_ALIAS = "socksicle-tun"
_PROTOCOLS = {"tcp": 6, "udp": 17}


@functools.lru_cache(maxsize=1)
def _load() -> ctypes.CDLL:
    if sys.platform != "win32":
        raise OSError("Windows Filtering Platform is unavailable")
    path = get_app_dir() / _HELPER
    # Search dependencies only in System32, not the current directory or PATH.
    api = ctypes.WinDLL(str(path), winmode=0x800)
    api.socksicle_wfp_present.argtypes = [ctypes.POINTER(ctypes.c_int)]
    api.socksicle_wfp_remove.argtypes = []
    api.socksicle_wfp_apply.argtypes = [
        ctypes.c_wchar_p, ctypes.c_uint16, ctypes.c_uint8, ctypes.c_wchar_p,
        ctypes.c_int, ctypes.c_wchar_p,
    ]
    for name in ("present", "remove", "apply"):
        getattr(api, f"socksicle_wfp_{name}").restype = ctypes.c_uint32
    return api


def _check(status: int, operation: str) -> None:
    if status:
        raise OSError(f"WFP {operation} failed (0x{status:08x})")


def present() -> bool:
    """Return whether owned rules remain, without clearing them on restart."""
    active = ctypes.c_int()
    _check(_load().socksicle_wfp_present(ctypes.byref(active)), "query")
    return bool(active.value)


def apply(endpoint: tuple[str, int, str] | None, *, engine_path: str | None,
          bootstrap: bool = False, tunnel: bool = False) -> None:
    """Atomically arm or replace the policy; a failed replacement leaves it unchanged."""
    address, port, protocol, executable = None, 0, 0, None
    if endpoint is not None:
        host, port, transport = endpoint
        ip = ipaddress.ip_address(host)
        if "%" in host or (isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None):
            raise ValueError("Endpoint must be an unscoped native IP address")
        if type(port) is not int or not 1 <= port <= 65535 or transport not in _PROTOCOLS:
            raise ValueError("Invalid endpoint transport or port")
        if not engine_path or not os.path.isabs(engine_path):
            raise ValueError("Kill Switch requires the absolute proxy executable path")
        executable = str(Path(engine_path).resolve(strict=True))
        address, protocol = str(ip), _PROTOCOLS[transport]

    # Using python.exe as a bootstrap identity would also exempt unrelated programs.
    if bootstrap and Path(sys.executable).name.lower() != "socksicle.exe":
        raise OSError("Windows DNS bootstrap requires the packaged Socksicle executable; use a literal endpoint in developer builds")

    status = _load().socksicle_wfp_apply(
        address, port, protocol, executable, bootstrap, _TUN_ALIAS if tunnel else None,
    )
    _check(status, "policy update")


def remove() -> None:
    """Remove only Socksicle's owned filters; safe to call again."""
    _check(_load().socksicle_wfp_remove(), "policy removal")
