"""Linux checks used when replacing a live Xray bridge child."""

import ipaddress
import os
import subprocess
import time
from enum import Enum, auto
from pathlib import Path

from ..ping import socks5_proxy_ready
from ..server_model import ProxyProtocol, Server
from .common import needs_xray_bridge


class BridgeSwitchResult(Enum):
    SWITCHED = auto()
    RETAINED = auto()
    UNAVAILABLE = auto()
    UNSUPPORTED = auto()


def same_bridge_ipv4(current: Server, target: Server) -> bool:
    if any(s.protocol == ProxyProtocol.AMNEZIAWG or not needs_xray_bridge(s)
           or not isinstance(s.host, str) for s in (current, target)):
        return False
    try:
        return ipaddress.IPv4Address(current.host) == ipaddress.IPv4Address(target.host)
    except (ValueError, TypeError):
        return False


def validate_bridge_config(binary: Path, path: Path) -> bool:
    # Xray's test mode parses the config without taking over the listening port.
    return subprocess.run(
        [str(binary), "run", "-test", "-c", str(path)],
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        timeout=3.0,
    ).returncode == 0


def _owns_loopback_listener(pid: int, port: int) -> bool:
    proc = Path("/proc") / str(pid)
    local = f"0100007F:{port:04X}"
    try:
        with (proc / "net" / "tcp").open(encoding="ascii") as sockets:
            next(sockets, None)
            listeners = {
                f"socket:[{fields[9]}]" for line in sockets
                if len(fields := line.split()) > 9 and fields[1] == local and fields[3] == "0A"
            }
        if not listeners:
            return False
        for fd in (proc / "fd").iterdir():
            try:
                if os.readlink(fd) in listeners:
                    return True
            except FileNotFoundError:
                continue  # Xray may close an unrelated descriptor during the scan.
    except OSError:
        return False
    return False


def wait_for_owned_bridge(proc: subprocess.Popen, port: int, *, timeout: float = 1.5) -> bool:
    deadline = time.monotonic() + timeout
    while proc.poll() is None:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return False
        if (_owns_loopback_listener(proc.pid, port)
                and socks5_proxy_ready(port, timeout=min(remaining, 0.1))
                and proc.poll() is None
                and _owns_loopback_listener(proc.pid, port)):
            return True
        time.sleep(min(remaining, 0.025))
    return False
