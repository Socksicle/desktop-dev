"""Persistent, explicitly released protection for the physical proxy hop."""
import ctypes
import os
from pathlib import Path
import sys
import threading
from typing import BinaryIO

from . import platform_utils
from .i18n import tr
from .killswitch_dns import endpoint_literal, resolve_endpoint

Endpoint = tuple[str, int, str]


def _runtime_directory() -> Path:
    if sys.platform == "win32":
        # CSIDL_COMMON_APPDATA is shared by the elevated and unelevated app.
        buf = ctypes.create_unicode_buffer(32768)
        if ctypes.windll.shell32.SHGetFolderPathW(None, 0x23, None, 0, buf) or not buf.value:
            raise OSError("Cannot locate the system-wide Kill Switch state")
        return Path(buf.value)
    return Path("/run")


class KillSwitchManager:
    _instance: "KillSwitchManager | None" = None
    _instance_lock = threading.Lock()

    @classmethod
    def get_instance(cls) -> "KillSwitchManager":
        with cls._instance_lock:
            if cls._instance is None:
                cls._instance = cls()
            return cls._instance

    def __init__(self, *, runtime_dir: Path | None = None):
        self._runtime_dir = runtime_dir
        self._lock = threading.RLock()
        self._lease: BinaryIO | None = None
        self._active = False
        self._verified = False
        self._read_only = False
        self._endpoint: Endpoint | None = None
        self._engine_path: str | None = None
        self.legacy_warning = ""

    @property
    def is_active(self) -> bool:
        """Includes retained/uncertain state: never treat it as permission to dial unprotected."""
        return self._active

    @property
    def blocks_external_tunnel(self) -> bool:
        """Check retained protection without acquiring a lease or changing the firewall."""
        if self._active or self.legacy_warning:
            return True
        try:
            self._file("active").stat()
        except FileNotFoundError:
            return False
        except OSError:
            return True
        return True

    def _file(self, suffix: str) -> Path:
        return (self._runtime_dir or _runtime_directory()) / ("socksicle-killswitch-v2." + suffix)

    def discover(self, *, read_only: bool = False) -> None:
        """Only read recovery hints; a second GUI or --debug must not release a live guard."""
        self._read_only = read_only
        try:
            self._active = self._file("active").exists()
        except OSError:
            self._active = True
        if platform_utils.is_windows() and (platform_utils.get_config_dir() / "killswitch_state.json").exists():
            self.legacy_warning = tr("killswitch.reason_legacy")

    def recover(self) -> None:
        """Drop stale endpoint/TUN allowances without ever removing an existing guard."""
        with self._lock:
            if not self._active or self._read_only or self._lease is not None or not platform_utils.is_admin():
                return
            # Recheck under the same lock as explicit release: a queued recovery
            # must not re-arm after the user has asked to disconnect.
            if self._file("active").exists():
                self.arm()

    def _acquire(self) -> None:
        if self._read_only:
            raise RuntimeError("Kill Switch changes require a normal, single-instance launch")
        if not platform_utils.is_admin():
            raise PermissionError(tr("killswitch.reason_admin"))
        if self._lease is not None:
            return
        if not (platform_utils.is_linux() or platform_utils.is_windows()):
            raise OSError(tr("killswitch.reason_platform"))
        path = self._file("lock")
        fd = os.open(path, os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0), 0o600)
        lease = os.fdopen(fd, "r+b", buffering=0)
        try:
            if sys.platform == "win32":
                import msvcrt
                msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            lease.close()
            raise OSError("Another Socksicle instance owns the Kill Switch") from exc
        self._lease = lease

    def _apply(self, endpoint: Endpoint | None, *, bootstrap: bool = False, tunnel: bool = False) -> None:
        if platform_utils.is_windows():
            from . import killswitch_windows
            killswitch_windows.apply(endpoint, engine_path=self._engine_path, bootstrap=bootstrap, tunnel=tunnel)
        elif platform_utils.is_linux():
            from . import killswitch_linux
            killswitch_linux.apply(endpoint, bootstrap=bootstrap, tunnel=tunnel)
        else:
            raise OSError(tr("killswitch.reason_platform"))

    def _read_legacy_state(self) -> None:
        if platform_utils.is_linux():
            from . import killswitch_linux
            legacy = killswitch_linux.legacy_present()
        else:
            legacy = (platform_utils.get_config_dir() / "killswitch_state.json").exists()
        self.legacy_warning = tr("killswitch.reason_legacy") if legacy else ""

    def arm(self) -> None:
        with self._lock:
            self._acquire()
            self._read_legacy_state()
            if self.legacy_warning:
                raise RuntimeError(self.legacy_warning)
            # Write intent BEFORE the OS transaction; a crash between these two
            # is recovered conservatively rather than reported as an unguarded session.
            try:
                self._file("active").open("xb").close()
            except FileExistsError:
                pass
            self._active = True
            self._endpoint = None
            self._engine_path = None
            self._verified = False
            self._apply(None)
            self._verified = True

    def prepare(self, server, engine_path: str | os.PathLike | None) -> Endpoint:
        from .engines.killswitch_config import endpoint_transport

        with self._lock:
            if not self._active or not self._verified or self._lease is None:
                raise RuntimeError("Kill Switch is not armed")
            port, transport = server.port, endpoint_transport(server)
            if type(port) is not int or not 1 <= port <= 65535:
                raise ValueError("Invalid physical endpoint port")
            if not isinstance(server.host, str) or not server.host or len(server.host) > 253:
                raise ValueError("Invalid physical endpoint host")
            self._engine_path = str(engine_path) if engine_path else None
            self._endpoint = None
            addr = endpoint_literal(server.host)
            try:
                if addr is None:
                    self._apply(None, bootstrap=True)
                    addr = resolve_endpoint(server.host)
                ep = addr, port, transport
                self._apply(ep)
            except (OSError, ValueError, RuntimeError):
                # Verification can fail after commit; retire the temporary
                # resolver exception, never clear the firewall.
                self._apply(None)
                raise
            self._endpoint = ep
            return ep

    def set_tunnel(self, available: bool) -> None:
        with self._lock:
            if not self._active or self._lease is None:
                raise RuntimeError("Kill Switch is not armed")
            if available and (not self._verified or self._endpoint is None):
                raise RuntimeError("Missing protected proxy endpoint")
            if not available:
                self._endpoint = None
            self._apply(self._endpoint, tunnel=available)

    def disable(self) -> None:
        """User-requested recovery also works with no journal or after a process crash."""
        with self._lock:
            self._acquire()
            if platform_utils.is_windows():
                from . import killswitch_windows
                killswitch_windows.remove()
            else:
                from . import killswitch_linux
                killswitch_linux.remove()
            self._file("active").unlink(missing_ok=True)
            self._endpoint = None
            self._engine_path = None
            self._active = False
            self._verified = False
            if self._lease is not None:
                self._lease.close()
                self._lease = None
            self._read_legacy_state()
            if self.legacy_warning:
                raise RuntimeError(self.legacy_warning)
