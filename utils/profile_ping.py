"""Isolated TCP+TLS health check for one selected proxy profile."""

import asyncio
import ctypes
import json
import math
import secrets
import socket
import ssl
import struct
import subprocess
import sys
import threading
import time
from urllib.parse import urlsplit

from .engines import common
from .engines.singbox_config import _build_node_outbound
from .engines.xray_bridge import _owns_loopback_listener
from .engines.xray_engine import _XRAY_OUTBOUND_BUILDERS
from .killswitch import KillSwitchManager
from .ping import EndpointPing, PING_ERROR_SENTINEL, PING_UNSUPPORTED_SENTINEL
from .ping import _build_socks5_connect_request, _read_socks5_reply
from .server_model import ProxyProtocol, Server

MAX_PROFILE_PROBES = 4
_SLOTS = threading.BoundedSemaphore(MAX_PROFILE_PROBES)


def target_from_setting(url: str) -> tuple[str, int]:
    """Accept an explicitly configured TLS authority; never request its URL path."""
    parts = urlsplit(url.strip())
    if (parts.scheme.lower() != "https" or not parts.hostname
            or parts.username is not None or parts.password is not None or parts.port == 0):
        raise ValueError("An explicit HTTPS test target is required")
    return parts.hostname, parts.port or 443


def _build_probe_core(server: Server, port: int, credential: str, *, prefer_xray: bool = False):
    use_xray = common.needs_xray_bridge(server) or (
        prefer_xray and server.protocol in _XRAY_OUTBOUND_BUILDERS
    )
    if use_xray:
        builder = _XRAY_OUTBOUND_BUILDERS.get(server.protocol)
        if builder is None:
            raise ValueError("Unsupported profile for Xray")
        binary = common._find_binary("xray")
        return binary, ("run", "-c", "stdin:"), {
            "log": {"loglevel": "none"},
            "inbounds": [{
                "tag": "probe", "protocol": "socks", "listen": "127.0.0.1", "port": port,
                "settings": {"auth": "password", "accounts": [{"user": credential, "pass": credential}], "udp": False},
            }],
            "outbounds": [builder(server)],
            "routing": {"rules": [{"type": "field", "inboundTag": ["probe"], "outboundTag": "proxy"}]},
        }
    binary = common._find_binary("sing-box")
    outbound = _build_node_outbound(server, hy2_insecure=False)
    outbound["tag"] = "proxy"
    return binary, ("run", "-c", "stdin"), {
        "log": {"disabled": True},
        "dns": {"servers": [{"type": "local", "tag": "system-dns"}]},
        "inbounds": [{
            "tag": "probe", "type": "socks", "listen": "127.0.0.1", "listen_port": port,
            "users": [{"username": credential, "password": credential}],
        }],
        "outbounds": [outbound],
        "route": {"final": "proxy", "default_domain_resolver": "system-dns"},
    }


def _windows_owns_listener(pid: int, port: int) -> bool:
    # GetExtendedTcpTable / TCP_TABLE_OWNER_PID_LISTENER, IPv4. No privileges or route writes.
    api = getattr(ctypes, "windll").iphlpapi.GetExtendedTcpTable
    size = ctypes.c_uint32()
    if api(None, ctypes.byref(size), False, socket.AF_INET, 3, 0) != 122:
        return False
    if not 4 <= size.value <= 16_777_216:
        return False
    table = ctypes.create_string_buffer(size.value)
    if api(table, ctypes.byref(size), False, socket.AF_INET, 3, 0) != 0:
        return False
    count, = struct.unpack_from("=I", table)
    if count > (size.value - 4) // 24:
        return False
    for i in range(count):
        state, addr, raw_port, _, _, owner = struct.unpack_from("=6I", table, 4 + 24 * i)
        if (state == 2 and owner == pid and socket.ntohs(raw_port & 0xFFFF) == port
                and struct.pack("=I", addr) == b"\x7f\x00\x00\x01"):
            return True
    return False


def _listener_owned(pid: int, port: int) -> bool:
    if sys.platform.startswith("linux"):
        return _owns_loopback_listener(pid, port)
    if sys.platform == "win32":
        return _windows_owns_listener(pid, port)
    return False


def _eligible(settings) -> bool:
    if KillSwitchManager.get_instance().blocks_external_tunnel:
        return False
    # The probe has no policy router. Do not ignore a configured routing or DNS policy.
    return not any(settings.get(key) for key in ("kill_switch_enabled", "routing_rules", "custom_dns")
                   if not (key == "custom_dns" and str(settings.get(key)).strip().lower() == "default"))


async def _tls_through_socks(port: int, credential: str, target: tuple[str, int]) -> float:
    reader, writer = await asyncio.open_connection("127.0.0.1", port)
    try:
        # Offer only the authenticated method. Do not accept an unrelated local SOCKS service.
        writer.write(b"\x05\x01\x02")
        await writer.drain()
        if await reader.readexactly(2) != b"\x05\x02":
            raise OSError("Unrecognized probe listener")
        key = credential.encode("ascii")
        writer.write(b"\x01" + bytes([len(key)]) + key + bytes([len(key)]) + key)
        await writer.drain()
        if await reader.readexactly(2) != b"\x01\x00":
            raise OSError("Probe authentication failed")
        context = ssl.create_default_context()
        start = time.perf_counter()
        writer.write(_build_socks5_connect_request(*target))
        await writer.drain()
        if not await _read_socks5_reply(reader):
            raise OSError("The selected outbound did not open the target")
        if hasattr(writer, "start_tls"):
            await writer.start_tls(context, server_hostname=target[0])
        else:  # Python 3.10 has only the loop method.
            transport = await asyncio.get_running_loop().start_tls(
                writer.transport, getattr(writer, "_protocol"), context, server_hostname=target[0],
            )
            if transport is None:
                raise OSError("TLS transport unavailable")
            setattr(writer, "_transport", transport)
        return (time.perf_counter() - start) * 1000
    finally:
        writer.close()
        try:
            await asyncio.wait_for(writer.wait_closed(), 0.1)
        except (OSError, RuntimeError, asyncio.TimeoutError):
            writer.transport.abort()


async def _run_probe(server, target, settings) -> float | None:
    credential = secrets.token_hex(16)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as reservation:
        reservation.bind(("127.0.0.1", 0))
        port = reservation.getsockname()[1]
        binary, args, config = _build_probe_core(server, port, credential, prefer_xray=settings.get("engine") == "xray")
        if binary is None:
            return None
    if not _eligible(settings):
        return None
    flags = getattr(subprocess, "CREATE_NO_WINDOW") if sys.platform == "win32" else 0
    launch = asyncio.create_task(asyncio.create_subprocess_exec(
        str(binary), *args, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.DEVNULL,
        stderr=asyncio.subprocess.DEVNULL, creationflags=flags,
    ))
    proc = None
    try:
        try:
            proc = await asyncio.shield(launch)
        except asyncio.CancelledError:
            proc = await launch
            raise
        if proc.stdin is None:
            raise OSError("Probe process has no configuration stream")
        proc.stdin.write(json.dumps(config).encode("utf-8"))
        await proc.stdin.drain()
        proc.stdin.close()
        while proc.returncode is None and not _listener_owned(proc.pid, port):
            await asyncio.sleep(0.02)
        if proc.returncode is not None or not _eligible(settings):
            return None
        result = await _tls_through_socks(port, credential, target)
        return result if proc.returncode is None and _listener_owned(proc.pid, port) and _eligible(settings) else None
    finally:
        if proc is not None:
            if proc.stdin is not None:
                proc.stdin.close()
            if proc.returncode is None:
                try:
                    proc.terminate()
                except ProcessLookupError:
                    pass
            try:
                await asyncio.wait_for(proc.wait(), 0.3)
            except asyncio.TimeoutError:
                try:
                    proc.kill()
                except ProcessLookupError:
                    pass
                await proc.wait()


async def probe_profile(server: Server, url: str, timeout: float, settings) -> EndpointPing:
    """Only show a number for a successful, authorized, attributable check."""
    def value(ms, reason=""):
        return EndpointPing(ms, method="profile_tls", reason=reason)

    if server.is_expired:
        return value(PING_UNSUPPORTED_SENTINEL, "ping.profile_unavailable")
    if server.protocol == ProxyProtocol.AMNEZIAWG:
        # The installed native engines manage system routes; do not start a second tunnel.
        return value(PING_UNSUPPORTED_SENTINEL, "ping.profile_awg_unavailable")
    if not (sys.platform.startswith("linux") or sys.platform == "win32"):
        return value(PING_UNSUPPORTED_SENTINEL, "ping.profile_engine_unavailable")
    if not _eligible(settings):
        return value(PING_UNSUPPORTED_SENTINEL, "ping.profile_policy")
    try:
        target = target_from_setting(url)
    except (ValueError, TypeError):
        return value(PING_UNSUPPORTED_SENTINEL, "ping.profile_target")
    if not math.isfinite(timeout) or timeout <= 0:
        timeout = 3.0
    timeout = min(30.0, timeout)
    while not _SLOTS.acquire(blocking=False):
        await asyncio.sleep(0.03)
    try:
        result = await asyncio.wait_for(_run_probe(server, target, settings), timeout=timeout)
        if result is None:
            return value(PING_UNSUPPORTED_SENTINEL, "ping.profile_policy" if not _eligible(settings)
                         else "ping.profile_engine_unavailable")
        return value(result)
    except (OSError, EOFError, ValueError, UnicodeError, RuntimeError, asyncio.TimeoutError):
        return value(PING_ERROR_SENTINEL, "ping.profile_failed")
    finally:
        _SLOTS.release()
