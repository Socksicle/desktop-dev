"""A native TUN session: readiness and rates come from its authenticated peer."""
from pathlib import Path
import sys
import threading
import time

from PySide6.QtCore import Signal

from ..awg_profile import parse_awg_profile
from ..i18n import tr
from ..server_model import ProxyProtocol
from .base import CheckResult, EngineType, ProxyEngine


def _native_tunnel():
    if sys.platform.startswith("linux"):
        from .awg_linux import LinuxAwgTunnel
        return LinuxAwgTunnel()
    if sys.platform == "win32":
        from .awg_windows import WindowsAwgTunnel
        return WindowsAwgTunnel()
    raise OSError("AmneziaWG Beta requires Windows or Linux.")


class AmneziaWGEngine(ProxyEngine):
    engine_type = EngineType.AMNEZIAWG
    trafficRates = Signal(int, int, int)

    def __init__(self):
        super().__init__()
        self._native = None
        self._watch_stop = threading.Event()
        self._alive = False
        self._ready = False
        self.cleanup_pending = False
        self.session = 0

    def process_name(self):
        return "AmneziaWG (Beta)"

    def find_binary(self) -> Path | None:
        if sys.platform.startswith("linux"):
            from .awg_linux import find_linux_awg_binary
            return find_linux_awg_binary()
        if sys.platform == "win32":
            from .awg_windows import find_binary
            return find_binary()
        return None

    def check_usable(self, path) -> CheckResult:
        try:
            if sys.platform.startswith("linux"):
                from .awg_linux import check_linux_awg_usable
                if check_linux_awg_usable() != path:
                    raise OSError("Unrecognized AmneziaWG installation.")
            elif sys.platform == "win32":
                from .awg_windows import check_host_installation, check_usable
                check_host_installation()
                check_usable(path)
            else:
                raise OSError("AmneziaWG Beta requires Windows or Linux.")
        except (OSError, RuntimeError, ValueError) as error:
            return CheckResult(False, str(error))
        return CheckResult(True, "")

    def start(self, server):
        from ..killswitch import KillSwitchManager
        if KillSwitchManager.get_instance().blocks_external_tunnel:
            self.statusChanged.emit(tr("awg.guard_conflict"), True)
            return False
        if getattr(server, "protocol", None) != ProxyProtocol.AMNEZIAWG:
            self.statusChanged.emit(tr("awg.start_failed"), True)
            return False
        if self._native is not None and not self.teardown():
            return False
        try:
            profile = parse_awg_profile(server.awg_config)
            native = _native_tunnel()
            self._native = native
            started = int(time.time())
            native.start(profile)
        except (OSError, ValueError, RuntimeError) as error:
            self.teardown()
            # Native adapters return sanitized diagnostics, not raw tool output/configs.
            self.statusChanged.emit(str(error) or tr("awg.start_failed"), True)
            return False
        with self._lock:
            self.current_server = server
            self.last_exit_code = None
            self.session += 1
            session = self.session
            self._alive = True
            self._ready = False
            self._watch_stop = stop = threading.Event()
        threading.Thread(target=self._observe, args=(native, session, started, stop), daemon=True).start()
        return True

    def _observe(self, native, session, started, stop):
        previous = None
        try:
            while not stop.is_set() and native.is_running():
                handshake, rx, tx = native.status()
                now = time.monotonic()
                with self._lock:
                    if native is not self._native or stop.is_set():
                        return
                    if handshake >= started and handshake > 0:
                        self._ready = True
                if previous is not None:
                    when, old_rx, old_tx = previous
                    if now > when and rx >= old_rx and tx >= old_tx:
                        limit = 2 ** 31 - 1
                        self.trafficRates.emit(session, min(limit, int((tx - old_tx) / (now - when))),
                                               min(limit, int((rx - old_rx) / (now - when))))
                previous = now, rx, tx
                if stop.wait(1):
                    return
        except (OSError, ValueError, RuntimeError):
            pass
        with self._lock:
            if stop.is_set() or self._native is not native:
                return
            self._alive = False
            self._ready = False
            self.last_exit_code = 1
        self.connectionStateChanged.emit(False)

    def handshake_ready(self) -> bool:
        with self._lock:
            return self._alive and self._ready

    def is_running(self):
        with self._lock:
            return self._alive or self.cleanup_pending

    def teardown(self):
        with self._lock:
            self._watch_stop.set()
            self._ready = self._alive = self.is_connected = False
            native = self._native
        if native is not None:
            try:
                native.stop()
            except (OSError, ValueError, RuntimeError):
                with self._lock:
                    self.cleanup_pending = True
                self.statusChanged.emit(tr("awg.cleanup_failed"), True)
                return False
        with self._lock:
            self.cleanup_pending = False
            self._native = self.current_server = None
        return True

    def disconnect_from_server(self):
        ok = self.teardown()
        if ok:
            self.connectionStateChanged.emit(False)
            self.statusChanged.emit(tr("engine.disconnected"), False)
        return ok
