"""AmneziaWG userspace TUN runtime for Linux."""
from __future__ import annotations

from contextlib import ExitStack
import hashlib
import ipaddress
import json
import logging
import mmap
import os
from pathlib import Path
import secrets
import socket
import stat
import struct
import subprocess
import threading
import time
from typing import TYPE_CHECKING, Callable

if TYPE_CHECKING:
    from utils.awg_profile import AwgProfile

log = logging.getLogger(__name__)

AWG_GO_VERSION = "v3.1.20260814"
LINUX_AWG_HELPER_ABI, LINUX_AWG_CLEANUP_FAILED = 2, 3
_AWG_MODULE = (f"\nmod\tgithub.com/amnezia-vpn/amneziawg-go/v3\t{AWG_GO_VERSION}\t"
               "h1:l2AhBD+sFycU8Im81n/bZORMxW7fWtlZJEuJ4Hh0+z0=\n").encode()
_AWG_RELEASE = (3403960, "904f6b360ea18be05a91ffa7a7e361595537199c174757f5e301e1a90fb78d4f")
_KILL_SWITCH_MARKER = Path("/run/socksicle-killswitch-v2.active")
_AWG_BINARY = Path("/usr/lib/socksicle/amneziawg-go")
_ENV = {"LANG": "C", "PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LOG_LEVEL": "silent"}
_TABLE_MIN = 100000
_TABLE_MAX = 2000000000
_RULE_FIRST = 10000
_RULE_LAST = 11000
_PROBE = {4: "192.0.2.1", 6: "2001:db8::1"}
_UAPI_LIMIT = 65536
_WATCHDOG = """
import os, select, signal, sys
pidfd = int(sys.argv[1])
poller = select.poll()
poller.register(0, select.POLLIN | select.POLLHUP)
poller.register(pidfd, select.POLLIN)
ready = dict(poller.poll())
if 0 in ready and pidfd not in ready and not os.read(0, 1):
    try:
        signal.pidfd_send_signal(pidfd, signal.SIGTERM)
        if not select.select([pidfd], [], [], 2)[0]:
            signal.pidfd_send_signal(pidfd, signal.SIGKILL)
    except ProcessLookupError:
        pass
"""


class LinuxAwgError(RuntimeError):
    """The host cannot start or maintain this AWG tunnel."""


def _trusted(path: Path, *, executable: bool = True) -> Path:
    resolved = path.resolve(strict=True)
    for entry in {*path.parents, *resolved.parents, resolved}:
        info = entry.stat()
        if info.st_uid != 0 or info.st_mode & 0o022:
            raise OSError("Untrusted system path")
    info = resolved.stat()
    if executable and (not stat.S_ISREG(info.st_mode) or not info.st_mode & stat.S_IXUSR):
        raise OSError("System executable is missing")
    return resolved


def _system_tool(name: str) -> Path:
    for folder in ("/usr/bin", "/usr/sbin", "/bin", "/sbin"):
        try:
            return _trusted(Path(folder) / name)
        except OSError:
            continue
    raise LinuxAwgError(f"Trusted system {name} is unavailable.")


def find_linux_awg_binary() -> Path | None:
    try:
        binary = _trusted(_AWG_BINARY)
        with binary.open("rb") as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as content:
            pinned = content.find(_AWG_MODULE) != -1 or (
                len(content) == _AWG_RELEASE[0] and hashlib.sha256(content).hexdigest() == _AWG_RELEASE[1])
            return binary if content[:4] == b"\x7fELF" and pinned else None
    except (OSError, ValueError):
        return None


def require_inactive_kill_switch() -> None:
    try:
        _KILL_SWITCH_MARKER.lstat()
    except FileNotFoundError:
        return
    except OSError:
        raise LinuxAwgError("Linux AWG cannot verify Socksicle Kill Switch state.") from None
    raise LinuxAwgError("Linux AWG cannot start while Socksicle Kill Switch protection is active.")


def _check_privileged() -> Path:
    if os.geteuid() != 0:
        raise LinuxAwgError("Linux AWG needs a trusted privileged runtime.")
    binary = find_linux_awg_binary()
    if binary is None:
        raise LinuxAwgError(f"Trusted AmneziaWG Go {AWG_GO_VERSION} system package is missing.")
    _system_tool("ip")
    _system_tool("python3")
    return binary


def _start_watchdog(pid: int) -> subprocess.Popen:
    try:
        pidfd = os.pidfd_open(pid)
        try:
            return subprocess.Popen(
                [str(_system_tool("python3")), "-I", "-S", "-c", _WATCHDOG, str(pidfd)],
                pass_fds=(pidfd,), stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL, env=_ENV, cwd="/",
            )
        finally:
            os.close(pidfd)
    except (AttributeError, OSError):
        raise LinuxAwgError("Linux AWG process watchdog is unavailable.") from None


def _command(binary: Path | None, *args: str) -> str:
    if binary is None:
        raise LinuxAwgError("Linux AWG runtime is not initialized.")
    try:
        completed = subprocess.run(
            [str(binary), *args], env=_ENV, capture_output=True,
            text=True, timeout=4, check=True,
        )
        return completed.stdout
    except (OSError, subprocess.SubprocessError):
        # Arguments and stderr may contain credentials or private network data.
        raise LinuxAwgError(f"Linux AWG {binary.name} operation failed.") from None


def _records(output: str) -> list[dict]:
    try:
        items = json.loads(output)
        if isinstance(items, list) and all(isinstance(item, dict) for item in items):
            return items
    except ValueError:
        pass
    raise LinuxAwgError("Linux AWG received invalid routing data.")


def _endpoint(host: str, port: int) -> tuple[str, str, int]:
    try:
        try:
            candidates = [ipaddress.ip_address(host)]
        except ValueError:
            result = _command(_system_tool("getent"), "ahosts", host)
            candidates = [
                ipaddress.ip_address(line.split()[0]) for line in result.splitlines() if line.strip()
            ]
        for ip in candidates:
            if ip.is_unspecified or ip.is_multicast or ip.is_loopback or ip.is_link_local:
                continue
            if isinstance(ip, ipaddress.IPv6Address) and (ip.ipv4_mapped or ip.scope_id):
                continue
            endpoint = f"[{ip}]:{port}" if ip.version == 6 else f"{ip}:{port}"
            return endpoint, str(ip), ip.version
    except (LinuxAwgError, ValueError):
        pass
    raise LinuxAwgError("Linux AWG endpoint could not be resolved before connecting.")


def _uapi(path: Path, pid: int, request: bytes, *, claim: Callable[[int], None] | None = None) -> dict[str, str]:
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as conn, ExitStack() as cleanup:
        fd = os.open(path, os.O_PATH | os.O_NOFOLLOW) if claim is not None else None
        if fd is not None:
            cleanup.callback(os.close, fd)
            if not stat.S_ISSOCK(os.fstat(fd).st_mode):
                raise LinuxAwgError("Linux AWG control path is not a socket.")
            # Authenticate the pinned inode, not a second lookup of the pathname.
            path = Path("/proc/self/fd") / str(fd)
        conn.settimeout(1)
        conn.connect(str(path))
        peer = conn.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("3i"))
        if struct.unpack("3i", peer)[:2] != (pid, 0):
            raise LinuxAwgError("Linux AWG control socket belongs to another process.")
        if fd is not None and claim is not None:
            claim(os.dup(fd))
        conn.sendall(request)
        response = bytearray()
        while not response.endswith(b"\n\n"):
            chunk = conn.recv(4096)
            if not chunk or len(response) + len(chunk) > _UAPI_LIMIT:
                raise LinuxAwgError("Invalid Linux AWG control response.")
            response.extend(chunk)
    try:
        fields = dict(line.split("=", 1) for line in response.decode("utf-8").splitlines() if line)
    except ValueError:
        raise LinuxAwgError("Invalid Linux AWG control response.") from None
    if fields.get("errno") != "0":
        raise LinuxAwgError("Linux AWG rejected the configuration or control request.")
    return fields


def _stats(fields: dict[str, str]) -> tuple[int, int, int]:
    try:
        values = (
            int(fields["last_handshake_time_sec"]), int(fields["rx_bytes"]), int(fields["tx_bytes"]),
        )
        if all(value >= 0 for value in values):
            return values
    except (KeyError, ValueError):
        pass
    raise LinuxAwgError("Invalid Linux AWG peer statistics.")


class PrivilegedLinuxAwgTunnel:
    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._proc: subprocess.Popen | None = None
        self._guard: subprocess.Popen | None = None
        self._socket: Path | None = None
        self._socket_fd: int | None = None
        self._ip: Path | None = None
        self._dns: Path | None = None
        self._interface: str | None = None
        self._rules: list[tuple[str, ...]] = []

    def _plan(self) -> tuple[str, str]:
        rules = sum(
            (_records(_command(self._ip, "-j", f"-{family}", "rule", "show"))
             for family in (4, 6)),
            [],
        )
        for entry in rules:
            priority = entry.get("priority")
            if not isinstance(priority, int):
                # iproute2 omits priority for the kernel's priority-zero local rule.
                if entry.get("table") == "local":
                    continue
                raise LinuxAwgError("Linux AWG cannot identify a host policy route.")
            if priority < _RULE_LAST and not (priority == 0 and entry.get("table") == "local"):
                raise LinuxAwgError("Linux AWG does not support earlier policy routing rules.")
        used_tables = {str(entry.get("table")) for entry in rules}
        for family in (4, 6):
            used_tables.update(
                str(entry.get("table", "main"))
                for entry in _records(_command(self._ip, "-j", f"-{family}", "route", "show", "table", "all"))
            )
        for _ in range(32):
            table = str(_TABLE_MIN + secrets.randbelow(_TABLE_MAX - _TABLE_MIN))
            priority = _RULE_FIRST + secrets.randbelow(_RULE_LAST - _RULE_FIRST)
            if table not in used_tables and all(entry.get("priority") != priority for entry in rules):
                return table, str(priority)
        raise LinuxAwgError("Linux AWG could not reserve an unused routing table and priority.")

    def _route(self, family: int, target: str, *options: str, fibmatch: bool = False) -> str:
        flags = ("fibmatch",) if fibmatch else ()
        items = _records(_command(self._ip, "-j", f"-{family}", "route", "get", *flags, target, *options))
        device = items[0].get("dev") if items else None
        if not isinstance(device, str) or not device:
            raise LinuxAwgError("Linux AWG route could not be verified.")
        return device

    def _claim_socket(self, fd: int) -> None:
        self._socket_fd = fd

    def _control(self, request: bytes, *, claim: bool = False) -> dict[str, str]:
        if not self._proc or not self._socket or self._proc.poll() is not None:
            raise LinuxAwgError("Linux AWG process is not running.")
        try:
            return _uapi(self._socket, self._proc.pid, request, claim=self._claim_socket if claim else None)
        except OSError:
            raise LinuxAwgError("Linux AWG control connection failed.") from None

    def start(self, profile: AwgProfile) -> None:
        with self._lock:
            self.stop()
            require_inactive_kill_switch()
            binary = _check_privileged()
            self._ip = _system_tool("ip")
            self._dns = _system_tool("resolvectl") if profile.dns else None
            if self._dns is not None:
                _command(self._dns, "status")
            endpoint, host, family = _endpoint(profile.host, profile.port)
            original_dev = self._route(family, host)
            if family == 4:
                self._check_reverse_path_filter(original_dev)
            self._check_addresses(profile.addresses)
            table, priority = self._plan()
            require_inactive_kill_switch()
            try:
                self._start(profile, binary, endpoint, host, family, original_dev, table, priority)
            except LinuxAwgError:
                self.stop()
                raise
            except (OSError, subprocess.SubprocessError):
                self.stop()
                raise LinuxAwgError("Linux AWG could not start the tunnel.") from None

    def _check_addresses(self, addresses: tuple[str, ...]) -> None:
        requested = {str(ipaddress.ip_interface(item).ip) for item in addresses}
        for interface in _records(_command(self._ip, "-j", "address", "show")):
            if any(info.get("local") in requested for info in interface.get("addr_info", ())):
                raise LinuxAwgError("Linux AWG tunnel address is already assigned.")

    @staticmethod
    def _check_reverse_path_filter(device: str) -> None:
        if Path(device).name != device:
            raise LinuxAwgError("Linux AWG received an invalid endpoint interface.")
        base = Path("/proc/sys/net/ipv4/conf")
        try:
            mode = max(int((base / name / "rp_filter").read_text()) for name in ("all", device))
        except (OSError, ValueError):
            raise LinuxAwgError("Linux AWG could not verify reverse-path filtering.") from None
        if mode == 1:
            raise LinuxAwgError("Linux AWG does not support strict reverse-path filtering.")

    def _start(
        self, profile: AwgProfile, binary: Path, endpoint: str, host: str, family: int,
        original_dev: str, table: str, priority: str,
    ) -> None:
        name = f"scawg{secrets.token_hex(4)}"
        try:
            directory = _trusted(Path("/var/run"), executable=False)
            socket_directory = directory / "amneziawg"
            socket_directory.mkdir(mode=0o755, exist_ok=True)
            socket_directory = _trusted(socket_directory, executable=False)
        except OSError:
            raise LinuxAwgError("Linux AWG requires a trusted runtime socket directory.") from None
        control = socket_directory / f"{name}.sock"
        if control.exists() or control.is_symlink() or Path("/sys/class/net", name).exists():
            raise LinuxAwgError("Linux AWG interface or socket name is already in use.")
        self._socket = control
        self._interface = name
        self._proc = subprocess.Popen(
            [str(binary), "--foreground", name], env=_ENV,
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            cwd="/",
        )
        self._guard = _start_watchdog(self._proc.pid)
        deadline = time.monotonic() + 3
        while not control.is_socket():
            if self._proc.poll() is not None or time.monotonic() >= deadline:
                raise LinuxAwgError("Linux AWG did not create its control socket.")
            time.sleep(0.025)
        self._control(profile.to_uapi(endpoint, fwmark=int(table)), claim=True)
        for address in profile.addresses:
            value = ipaddress.ip_interface(address)
            _command(self._ip, f"-{value.version}", "address", "add", address, "dev", name, "noprefixroute")
        mtu = profile.mtu if profile.mtu is not None else 1420
        _command(self._ip, "link", "set", "dev", name, "mtu", str(mtu), "up")
        for version in (4, 6):
            # For IPv4-only peers send IPv6 to the same TUN; the engine drops
            # unmatched destinations rather than sending them to a physical link.
            ip_version = f"-{version}"
            _command(self._ip, ip_version, "route", "add", "default", "dev", name, "table", table)
            selector = ("priority", priority, "not", "fwmark", table, "table", table)
            _command(self._ip, ip_version, "rule", "add", *selector)
            self._rules.append((ip_version, "rule", "del", *selector))
            # A v4-only profile has no IPv6 source address to resolve.
            if self._route(version, _PROBE[version], fibmatch=True) != name:
                raise LinuxAwgError("Linux AWG cannot override the current policy routes safely.")
        if self._route(family, host, "mark", table) != original_dev:
            raise LinuxAwgError("Linux AWG endpoint lost its physical route.")
        if self._dns is not None:
            _command(self._dns, "dns", name, *profile.dns)
            _command(self._dns, "domain", name, "~.")
            _command(self._dns, "default-route", name, "yes")

    def status(self) -> tuple[int, int, int]:
        with self._lock:
            return _stats(self._control(b"get=1\n\n"))

    def is_running(self) -> bool:
        with self._lock:
            return self._proc is not None and self._proc.poll() is None

    def _remove_owned_socket(self) -> None:
        fd, self._socket_fd = self._socket_fd, None
        if fd is None:
            return
        try:
            # The pinned inode can't be recycled; the directory is root-writable only.
            if self._socket is not None and os.path.samestat(os.fstat(fd), self._socket.lstat()):
                self._socket.unlink(missing_ok=True)
        except FileNotFoundError:
            pass
        except OSError:
            log.warning("Linux AWG could not remove its stopped control socket", exc_info=True)
        finally:
            os.close(fd)

    def stop(self) -> None:
        with self._lock:
            if self._dns is not None and self._interface is not None and self.is_running():
                try:
                    _command(self._dns, "revert", self._interface)
                except LinuxAwgError:
                    log.warning("Linux AWG resolver cleanup failed; link removal clears link settings")
            remaining_rules = []
            for rule in reversed(self._rules):
                try:
                    _command(self._ip, *rule)
                except LinuxAwgError:
                    remaining_rules.append(rule)
            self._rules = remaining_rules
            if self._proc is not None and self._proc.poll() is None:
                self._proc.terminate()
                try:
                    self._proc.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    self._proc.kill()
                    self._proc.wait(timeout=2)
            self._remove_owned_socket()
            if self._guard is not None:
                if self._guard.stdin is not None:
                    self._guard.stdin.close()
                try:
                    self._guard.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    self._guard.kill()
                    self._guard.wait(timeout=2)
            self._proc = self._guard = None
            self._socket = self._interface = None
            if remaining_rules:
                raise LinuxAwgError("Linux AWG could not clean up its routing rules.")
