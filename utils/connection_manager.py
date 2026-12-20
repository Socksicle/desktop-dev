"""High-level connection orchestration using the engine abstraction.

Connection flow:

    DISCONNECTED -> CONNECTING -> [engine running?] -> [local SOCKS5 proxy
    responds to a handshake?] -> CONNECTED

On startup failure the manager tears the engine down and returns to DISCONNECTED.
A failed hot switch can instead leave the current tunnel up. Connected-ness is
verified by probing the local proxy rather than assuming success after a delay.
"""
import logging
import threading
import time

from PySide6.QtCore import QObject, QTimer, Signal, Slot, QThread, QThreadPool, QRunnable

from .geo_utils import fetch_ip_info_via_proxy
from .i18n import tr
from .routing_rules import ACTION_DIRECT, build_singbox_rules
from .engines.common import needs_xray_bridge
from .ping import (
    ACTIVE_CHECK_URL, DEFAULT_PING_TIMEOUT, ProxyPingJob, http_ping_via_socks5_once,
    parse_ping_url, socks5_proxy_ready,
)
from .engines.engine_manager import get_current_engine
from .engines.base import DEFAULT_LOCAL_PORT, EngineType, check_local_port
from .engines.singbox_engine import SingBoxEngine
from .engines.singbox_multihop import valid_multihop_pair
from .engines.xray_bridge import BridgeSwitchResult
from .lan_utils import DEFAULT_LAN_PORT
from .engines.singbox_config import (
    MUX_DEFAULT_PROTOCOL,
    MUX_MAX_CONNECTIONS_DEFAULT,
)

from .server_model import ProxyProtocol, Server, server_identity

log = logging.getLogger("connection_manager")

PROBE_INTERVAL_MS = 250
PROBE_TIMEOUT_S = 25.0

GEO_RETRY_ATTEMPTS = 3
GEO_RETRY_PAUSE_S = 1.5
GEO_RETRY_INTERVAL_S = 10.0

DISCONNECTED = "disconnected"
CONNECTING = "connecting"
CONNECTED = "connected"
BRIDGE_UNAVAILABLE = "bridge_unavailable"


class _AsyncProbeJob(QRunnable):
    """Probe SOCKS5 proxy readiness in a worker thread without blocking the GUI event loop."""

    def __init__(self, manager, gen: int, port: int, *, probe_chain: bool = False):
        super().__init__()
        self.manager = manager
        self.gen = gen
        self.port = port
        self.probe_chain = probe_chain

    def run(self):
        ready = False
        try:
            ready = socks5_proxy_ready(self.port, timeout=0.25)
            if ready and self.probe_chain:
                url = self.manager._settings.get("ping_url") or None
                host, _, _, _ = parse_ping_url(url)
                ready = http_ping_via_socks5_once(host, self.port, timeout=3.0, method="HEAD", url=url) is not None
            if ready and not self.manager._verify_kill_switch(self.gen):
                return
        except (OSError, ValueError, TypeError):
            ready = False
        self.manager.asyncProbeFinished.emit(self.gen, ready)


class _WorkerJob(QRunnable):
    """Run a short-lived background manager task in QThreadPool."""

    def __init__(self, fn, *args):
        super().__init__()
        self._fn = fn
        self._args = args

    def run(self):
        self._fn(*self._args)


class ConnectionManager(QObject):
    statusChanged = Signal(str, bool)      # message, is_error
    connectionStateChanged = Signal(bool)  # connected
    logUpdated = Signal(str)               # engine output line
    geoInfoReady = Signal(dict)            # {ip, flag} after connect
    geoError = Signal(str)                 # reason when geo lookup failed
    pingResultReady = Signal(object)       # active SOCKS route check: True / False / None
    pathCheckReset = Signal()
    pathCheckFinished = Signal(int, int, object)  # generation, check number, result
    trafficUpdated = Signal(int, int)      # (up_bps, down_bps)
    asyncProbeFinished = Signal(int, bool)  # (generation, ready) from probe thread
    killSwitchFailed = Signal(str)         # reason; firewall is left in place on connection failures
    killSwitchDisabled = Signal(bool)
    awgSwitchBlocked = Signal(object)

    def __init__(self, settings=None):
        super().__init__()
        self._settings = settings if settings is not None else {}
        self.state = DISCONNECTED
        self.is_connecting = False
        self.current_geo = None
        self.kill_switch_enabled = False
        self._generation = 0
        self._cancel_event = threading.Event()
        self._telemetry_cancel = threading.Event()
        self._geo_last_attempt = 0.0
        self._probing_in_flight = False
        self._traffic_monitor = None
        self._last_connected_server = None
        self._multihop_entry = None
        self._auto_reconnect_attempts = 0
        self.MAX_AUTO_RECONNECTS = 3
        # Single automatic retry for a stale wintun adapter (see engine hint):
        # the driver usually releases the name within seconds, so one delayed
        # retry succeeds where the first start raced it.
        self._tun_retries = 1
        # Serializes toggle()/disconnect() from any thread: rapid UI clicks
        # queue up instead of racing for the engine subprocess / local port.
        self._toggle_lock = threading.RLock()

        self._probe_deadline = 0.0
        self.probe_timer = QTimer(self)
        self.probe_timer.setInterval(PROBE_INTERVAL_MS)
        self.probe_timer.timeout.connect(self._probe)

        self._path_check_sequence = 0
        self.ping_timer = QTimer(self)
        self.ping_timer.setInterval(60000)  # Ping once per minute
        self.ping_timer.timeout.connect(self._update_ping)
        self.pathCheckFinished.connect(self._publish_path_check)

        self._engine = get_current_engine(self._settings)
        self._engine.statusChanged.connect(self._on_status_changed)
        self._engine.connectionStateChanged.connect(self._on_connection_state_changed)
        self._engine.logUpdated.connect(self.logUpdated)
        # Auto-connection delivers across threads (queued) and directly
        # within the GUI thread - replaces the QMetaObject.invokeMethod calls.
        self.asyncProbeFinished.connect(self._on_async_probe_result)
        self.apply_settings()

    def _rotate_cancel_token(self) -> tuple[int, threading.Event]:
        """Cancel any in-flight tasks for the current generation and advance to the next."""
        self._cancel_event.set()
        self._generation += 1
        self._cancel_event = threading.Event()
        self._reset_telemetry()
        return self._generation, self._cancel_event

    def _reset_telemetry(self):
        self._path_check_sequence += 1
        self._telemetry_cancel.set()
        self._telemetry_cancel = threading.Event()

    def _run_on_owner_thread(self, fn):
        """Run timer/UI work only while the generation that queued it is current."""
        generation = self._generation
        if QThread.currentThread() == self.thread():
            self._run_current_callback(generation, fn)
        else:
            QTimer.singleShot(0, self, lambda: self._run_current_callback(generation, fn))

    def _run_current_callback(self, generation, fn):
        if generation != self._generation:
            return
        if not self._toggle_lock.acquire(blocking=False):
            QTimer.singleShot(10, self, lambda: self._run_current_callback(generation, fn))
            return
        try:
            if generation == self._generation:
                fn()
        finally:
            self._toggle_lock.release()

    @property
    def engine(self):
        return self._engine

    @property
    def is_connected(self):
        return self.state == CONNECTED

    @property
    def is_bridge_unavailable(self):
        return self.state == BRIDGE_UNAVAILABLE

    @property
    def is_reconnecting(self):
        return self._auto_reconnect_attempts > 0 and self.state != CONNECTED

    @property
    def local_port(self):
        return self._engine.local_port

    @local_port.setter
    def local_port(self, port):
        try:
            self._engine.local_port = check_local_port(port)
        except (TypeError, ValueError, OverflowError):
            log.warning("Invalid local port %r in settings; falling back to %s",
                        port, DEFAULT_LOCAL_PORT)
            self._engine.local_port = DEFAULT_LOCAL_PORT

    def apply_settings(self, settings=None):
        """Read settings and apply them to the engine."""
        if settings is not None:
            self._settings.update(settings)
        self.kill_switch_enabled = self._settings.get("kill_switch_enabled") is True
        if self._is_native_awg():
            issue = self.awg_unavailable_reason()
            if issue and (self.is_connecting or self.is_connected):
                self.disconnect_async(preserve_kill_switch=True)
                self.statusChanged.emit(tr(issue), True)
            return
        self._apply_proxy_options()
        tun_mode = self._settings.get("tun_mode", False)
        engine_val = self._settings.get("engine", "auto")
        if tun_mode:
            from .engines.engine_manager import get_engine
            if getattr(self._engine, "engine_type", None) != EngineType.SINGBOX:
                self.switch_engine(get_engine(EngineType.SINGBOX))
            if hasattr(self._engine, "tun_mode"):
                self._engine.tun_mode = True
        else:
            if not self.is_connected and engine_val in ("xray", "sing-box"):
                from .engines.engine_manager import get_engine
                target_et = EngineType(engine_val)
                if getattr(self._engine, "engine_type", None) != target_et:
                    self.switch_engine(get_engine(target_et))
            if hasattr(self._engine, "tun_mode"):
                self._engine.tun_mode = False

    def _apply_proxy_options(self):
        self.local_port = self._settings.get("local_port", DEFAULT_LOCAL_PORT)
        custom_dns = self._settings.get("custom_dns", None)
        if hasattr(self._engine, "custom_dns"):
            self._engine.custom_dns = custom_dns
        if hasattr(self._engine, "hy2_insecure"):
            self._engine.hy2_insecure = bool(self._settings.get("hy2_insecure", False))
        if hasattr(self._engine, "bypass_lan"):
            self._engine.bypass_lan = bool(self._settings.get("bypass_lan", True))
        if hasattr(self._engine, "bypass_torrents"):
            self._engine.bypass_torrents = bool(self._settings.get("bypass_torrents", False))
        if hasattr(self._engine, "routing_rules"):
            self._engine.routing_rules = self._settings.get("routing_rules", [])
        if hasattr(self._engine, "tls_fragment"):
            self._engine.tls_fragment = bool(self._settings.get("tls_fragment", False))
        if hasattr(self._engine, "mux_enabled"):
            self._engine.mux_enabled = bool(self._settings.get("mux_enabled", False))
            self._engine.mux_protocol = self._settings.get(
                "mux_protocol", MUX_DEFAULT_PROTOCOL)
            self._engine.mux_max_connections = self._settings.get(
                "mux_max_connections", MUX_MAX_CONNECTIONS_DEFAULT)
        if hasattr(self._engine, "lan_enabled"):
            self._engine.lan_enabled = bool(self._settings.get("lan_enabled", False))
            raw_lan_port = self._settings.get("lan_port", DEFAULT_LAN_PORT)
            try:
                self._engine.lan_port = check_local_port(raw_lan_port)
            except (TypeError, ValueError, OverflowError):
                log.warning("Invalid LAN port %r in settings; falling back to %s",
                            raw_lan_port, DEFAULT_LAN_PORT)
                self._engine.lan_port = DEFAULT_LAN_PORT
            self._engine.lan_auth_enabled = bool(self._settings.get("lan_auth_enabled", False))
            self._engine.lan_username = str(self._settings.get("lan_username", "") or "")
            self._engine.lan_password = str(self._settings.get("lan_password", "") or "")

    def _is_native_awg(self):
        return getattr(self._engine, "engine_type", None) == EngineType.AMNEZIAWG

    def awg_unavailable_reason(self):
        from .killswitch import KillSwitchManager
        if (self.kill_switch_enabled or self._settings.get("kill_switch_enabled") is True
                or KillSwitchManager.get_instance().blocks_external_tunnel):
            return "awg.guard_conflict"
        if self._settings.get("amneziawg_beta_enabled") is not True:
            return "awg.disabled"
        return ""

    @property
    def current_server(self):
        return self._engine.get_current_server()

    def awg_switch_blocker(self, target: Server | None) -> Server | None:
        if target is None or not (self.is_connecting or self.is_connected):
            return None
        # A native engine may not expose the new server until authorization returns.
        current = self._last_connected_server or self.current_server
        if (current is not None
                and ProxyProtocol.AMNEZIAWG in (getattr(current, "protocol", None), getattr(target, "protocol", None))
                and server_identity(current) != server_identity(target)):
            return current
        return None

    def switch_engine(self, engine):
        """Switch to a different engine instance."""
        native = getattr(engine, "engine_type", None) == EngineType.AMNEZIAWG
        if native and (issue := self.awg_unavailable_reason()):
            self.statusChanged.emit(tr(issue), True)
            return False
        old_native = self._is_native_awg()
        if (self.is_connected or self.is_connecting or self.is_bridge_unavailable
                or (old_native and self._engine.cleanup_pending)):
            if not self.disconnect(preserve_kill_switch=True):
                return False
        old_port = getattr(self._engine, "local_port", DEFAULT_LOCAL_PORT)
        old = self._engine
        try:
            old.statusChanged.disconnect(self._on_status_changed)
        except (RuntimeError, TypeError):
            pass
        try:
            old.connectionStateChanged.disconnect(self._on_connection_state_changed)
        except (RuntimeError, TypeError):
            pass
        try:
            old.logUpdated.disconnect(self.logUpdated)
        except (RuntimeError, TypeError):
            pass
        self._engine = engine
        if old_native:
            old.trafficRates.disconnect(self._on_awg_traffic)
        if native:
            engine.trafficRates.connect(self._on_awg_traffic)
        engine.statusChanged.connect(self._on_status_changed)
        engine.connectionStateChanged.connect(self._on_connection_state_changed)
        engine.logUpdated.connect(self.logUpdated)
        engine.local_port = old_port
        if old_native:
            self._apply_proxy_options()
        # apply_settings() and _toggle_locked() set engine-level options on
        # the active engine before (or independently of) a switch; without
        # this carry-over a dropped engine takes custom_dns and the toggles
        # with it and the replacement silently falls back to defaults.
        for attr in ("custom_dns", "hy2_insecure", "tun_mode",
                     "bypass_lan", "bypass_torrents", "tls_fragment", "mux_enabled", "mux_protocol",
                     "mux_max_connections", "routing_rules",
                     "lan_enabled", "lan_port", "lan_auth_enabled",
                     "lan_username", "lan_password"):
            if not (old_native or native) and hasattr(old, attr) and hasattr(engine, attr):
                setattr(engine, attr, getattr(old, attr))
        if hasattr(self._engine, "set_available_servers") and hasattr(self, "_available_servers"):
            self._engine.set_available_servers(self._available_servers)
        return True

    @Slot(int, int, int)
    def _on_awg_traffic(self, session, up, down):
        if (self.state == CONNECTED and self.sender() is self._engine and self._is_native_awg()
                and session == self._engine.session):
            self.trafficUpdated.emit(up, down)

    def set_available_servers(self, servers: list):
        """Register the list of available servers with the manager and engine."""
        self._available_servers = list(servers) if servers else []
        if hasattr(self._engine, "set_available_servers"):
            self._engine.set_available_servers(self._available_servers)

    @property
    def multihop_entry(self):
        return self._multihop_entry

    @property
    def killswitch_blocks_pause(self):
        from .killswitch import KillSwitchManager
        return self.kill_switch_enabled or KillSwitchManager.get_instance().is_active

    @property
    def pause_blocked(self):
        """Do not resume a chain as a one-hop tray connection."""
        return self._multihop_entry is not None or self.killswitch_blocks_pause

    def multihop_unavailable_reason(self):
        if self._settings.get("multihop_enabled") is not True:
            return "multihop.disabled"
        if self._settings.get("engine") == "xray":
            return "multihop.core_required"
        if self._settings.get("lan_enabled", False):
            return "multihop.settings_conflict"
        return ""

    def pause_connection(self, identity, cancel_event):
        with self._toggle_lock:
            active = self.current_server
            if (cancel_event.is_set() or self.state != CONNECTED or self.pause_blocked
                    or active is None or active.is_expired or server_identity(active) != identity):
                return False
            self._last_connected_server = None
            self._auto_reconnect_attempts = 0
            self.disconnect(preserve_kill_switch=True)
            return not self._engine.is_running()

    def resume_paused_connection(self, identity, cancel_event):
        with self._toggle_lock:
            if (cancel_event.is_set() or self.state != DISCONNECTED or self.is_connecting
                    or self._engine.is_running() or self.pause_blocked):
                return False
            matches = [
                s for s in getattr(self, "_available_servers", [])
                if server_identity(s) == identity
            ]
            if len(matches) != 1 or matches[0].is_expired:
                return False
            return self._toggle_locked(matches[0], True)

    def is_xray_bridge_change(self, server):
        if self.state not in (CONNECTING, CONNECTED):
            return False
        current = self.current_server
        return (server is not None and current is not None and server_identity(current) != server_identity(server)
                and (needs_xray_bridge(current) or needs_xray_bridge(server)))

    @property
    def xray_bridge_switch_enabled(self) -> bool:
        return self._settings.get("xray_bridge_switch_enabled") is True

    def can_switch_xray_bridge(self, server):
        from .killswitch import KillSwitchManager
        enabled = self.xray_bridge_switch_enabled
        return (enabled and self.state == CONNECTED and self._multihop_entry is None
                and isinstance(self._engine, SingBoxEngine) and not self.kill_switch_enabled
                and self._settings.get("kill_switch_enabled") is not True
                and self._engine.can_switch_xray_bridge(server, enabled=enabled)
                and not KillSwitchManager.get_instance().blocks_external_tunnel)

    def switch_xray_bridge(self, server) -> BridgeSwitchResult:
        with self._toggle_lock:
            if not self.can_switch_xray_bridge(server):
                return BridgeSwitchResult.UNSUPPORTED
            result = self._engine.switch_xray_bridge(server, enabled=self.xray_bridge_switch_enabled)
            if not self._engine.is_running():
                self._handle_process_stopped()
                return BridgeSwitchResult.UNAVAILABLE
            if result == BridgeSwitchResult.SWITCHED:
                self._finish_hot_switch(server)
            elif result == BridgeSwitchResult.UNAVAILABLE:
                self.state = BRIDGE_UNAVAILABLE
                self.is_connecting = False
                self._last_connected_server = None
                self._auto_reconnect_attempts = 0
                self.current_geo = None
                self._rotate_cancel_token()
                self._run_on_owner_thread(self._stop_timers)
                self.statusChanged.emit(tr("conn.bridge_unavailable"), True)
            return result

    def _finish_hot_switch(self, server):
        self._last_connected_server = server
        self._reset_telemetry()
        self.current_geo = None
        self._geo_last_attempt = time.monotonic()
        self.statusChanged.emit("Started", False)
        self.refresh_path_check()
        QThreadPool.globalInstance().start(
            _WorkerJob(self._fetch_geo, self._generation, self._telemetry_cancel)
        )

    def toggle(self, server, connect=None, *, entry_server=None):
        """Start or stop the proxy. Returns True when a connect was initiated.

        The whole operation runs under _toggle_lock, so overlapping calls
        from rapid UI clicks serialize instead of fighting over the engine
        subprocess. A superseded in-flight connect is dropped via
        _generation once its successor takes over.
        """
        with self._toggle_lock:
            return self._toggle_locked(server, connect, entry_server=entry_server)

    def _toggle_locked(self, server, connect=None, *, entry_server=None, reset_tun_retries=True):
        if connect is None:
            if self.state == CONNECTING:
                self.disconnect()
                return False
            connect = not self.is_connected

        if connect:
            if server is None:
                return False

            native = getattr(server, "protocol", None) == ProxyProtocol.AMNEZIAWG
            if native or getattr(entry_server, "protocol", None) == ProxyProtocol.AMNEZIAWG:
                issue = self.awg_unavailable_reason()
                if not issue and entry_server is not None:
                    issue = "multihop.invalid_pair"
                if issue:
                    self.statusChanged.emit(tr(issue), True)
                    return False

            if entry_server is not None:
                if self.state != DISCONNECTED:
                    return False
                issue = self.multihop_unavailable_reason()
                if not issue and not valid_multihop_pair(entry_server, server):
                    issue = "multihop.invalid_pair"
                if issue:
                    self._last_connected_server = None
                    self._multihop_entry = None
                    self.is_connecting = False
                    self.statusChanged.emit(tr(issue), True)
                    return False
            elif self._multihop_entry is not None:
                # Any normal/tray request during a chain must not downgrade it.
                return False

            if self.awg_switch_blocker(server) is not None:
                self.awgSwitchBlocked.emit(server)
                return False
            if (entry_server is None and isinstance(self._engine, SingBoxEngine)
                    and self.is_xray_bridge_change(server)):
                return self.switch_xray_bridge(server) == BridgeSwitchResult.SWITCHED
            if native:
                from .engines.engine_manager import check_engine
                check = check_engine(EngineType.AMNEZIAWG)
                if not check.usable:
                    self.statusChanged.emit(check.reason, True)
                    return False

            from .killswitch import KillSwitchManager
            manager = KillSwitchManager.get_instance()
            guarded = self.kill_switch_enabled or self._settings.get("kill_switch_enabled") is True
            if native and (guarded or manager.blocks_external_tunnel):
                self.statusChanged.emit(tr("awg.guard_conflict"), True)
                return False
            if manager.is_active and not guarded:
                self._kill_switch_error(tr("killswitch.reason_recovery"))
                return False
            if guarded:
                try:
                    manager.arm()
                    if not self._settings.get("tun_mode", False):
                        raise ValueError(tr("killswitch.reason_tun"))
                    if needs_xray_bridge(server) or (entry_server is not None and needs_xray_bridge(entry_server)):
                        raise ValueError(tr("killswitch.reason_bridge"))
                    if (self._settings.get("lan_enabled", False)
                            or any(rule.get("outbound") == ACTION_DIRECT for rule in
                                   build_singbox_rules(self._settings.get("routing_rules", [])))):
                        raise ValueError(tr("killswitch.reason_conflict"))
                except (OSError, RuntimeError, TypeError, ValueError) as error:
                    self.disconnect(preserve_kill_switch=True)
                    self._kill_switch_error(str(error))
                    return False

            # A guarded switch must update the allowlist before starting any new engine.
            if (
                not native and not guarded and entry_server is None and self.state == CONNECTED
                and hasattr(self._engine, "can_switch_server")
                and self._engine.can_switch_server(server)
            ):
                log.info("Hot-switching server to %s without restarting tunnel", getattr(server, "name", server))
                if self._engine.switch_server(server):
                    self._finish_hot_switch(server)
                    return True
                log.info("Hot-switch failed, falling back to full reconnect")

            self._last_connected_server = server

            # Hot-reconnect: if already connecting or connected, gracefully disconnect previous instance first
            if self.state in (CONNECTING, CONNECTED) or self._engine.is_running():
                if not self.disconnect(preserve_kill_switch=True):
                    return False
                self._last_connected_server = server

            from .engines.engine_manager import get_engine, resolve_engine_for_server
            target_engine_type = (EngineType.SINGBOX if guarded or entry_server is not None
                                  else resolve_engine_for_server(server, self._settings))
            current_engine_type = getattr(self._engine, "engine_type", None)
            if current_engine_type is not None and current_engine_type != target_engine_type:
                log.info("Auto-switching engine to %s for server %s", target_engine_type.value, getattr(server, "name", server))
                if self.switch_engine(get_engine(target_engine_type)) is False:
                    return False

            tun_mode = self._settings.get("tun_mode", False)
            if hasattr(self._engine, "tun_mode"):
                self._engine.tun_mode = bool(tun_mode)
            if hasattr(self._engine, "hy2_insecure"):
                self._engine.hy2_insecure = bool(self._settings.get("hy2_insecure", False))
            if hasattr(self._engine, "bypass_lan"):
                self._engine.bypass_lan = not guarded and bool(self._settings.get("bypass_lan", True))
            if hasattr(self._engine, "bypass_torrents"):
                self._engine.bypass_torrents = not guarded and bool(self._settings.get("bypass_torrents", False))
            if hasattr(self._engine, "tls_fragment"):
                self._engine.tls_fragment = bool(self._settings.get("tls_fragment", False))
            if hasattr(self._engine, "mux_enabled"):
                self._engine.mux_enabled = bool(self._settings.get("mux_enabled", False))
                self._engine.mux_protocol = self._settings.get(
                    "mux_protocol", MUX_DEFAULT_PROTOCOL)
                self._engine.mux_max_connections = self._settings.get(
                    "mux_max_connections", MUX_MAX_CONNECTIONS_DEFAULT)

            self._multihop_entry = entry_server
            self.state = CONNECTING
            self.is_connecting = True
            self.current_geo = None
            if reset_tun_retries:
                self._tun_retries = 1
            curr_gen, _ = self._rotate_cancel_token()

            engine = self._engine
            try:
                if guarded:
                    binary = engine.find_binary()
                    if not binary or getattr(engine, "engine_type", None) != EngineType.SINGBOX:
                        raise RuntimeError(tr("killswitch.reason_engine"))
                    engine.kill_switch_endpoint = manager.prepare(entry_server or server, str(binary))
                elif hasattr(engine, "kill_switch_endpoint"):
                    engine.kill_switch_endpoint = None
                started = (engine.start(server) if entry_server is None
                           else engine.start(server, entry_server=entry_server))
            except (OSError, RuntimeError, TypeError, ValueError) as error:
                if not guarded:
                    raise
                self.disconnect(preserve_kill_switch=True)
                self._kill_switch_error(str(error))
                return False
            if started:
                # Polkit or SCM setup may finish after the user disables the experiment.
                if native and (issue := self.awg_unavailable_reason()):
                    self.disconnect(preserve_kill_switch=True)
                    self.statusChanged.emit(tr(issue), True)
                    return False
                # Verify that no disconnect/new connect happened while start() was executing
                if self.state == CONNECTING and self._generation == curr_gen:
                    # Re-arm the connecting UI: a hot-reconnect emits
                    # "Disconnected" first, which would otherwise leave the
                    # button stuck in the idle state during the handshake.
                    self._run_on_owner_thread(self._announce_connection_attempt)
                    return True
                else:
                    # switch_engine() may have replaced self._engine while
                    # start() was running; stop the instance that actually
                    # started, not the replacement.
                    engine.teardown()
                    return False
            if self.state == CONNECTING and self._generation == curr_gen:
                if guarded:
                    self._park_kill_switch()
                    self.disconnect(preserve_kill_switch=True)
                    self.statusChanged.emit(tr("status.error"), True)
                else:
                    self.state = DISCONNECTED
                    self.is_connecting = False
            if entry_server is not None:
                self._last_connected_server = None
                self._multihop_entry = None
        else:
            self._last_connected_server = None
            self._auto_reconnect_attempts = 0
            self.disconnect()
        return False

    def _announce_connection_attempt(self):
        self.statusChanged.emit(tr("status.connecting"), False)
        self._start_probe()

    @Slot()
    def _start_probe(self):
        self._stop_timers()
        self._probing_in_flight = False
        self._probe_deadline = time.monotonic() + PROBE_TIMEOUT_S
        self.probe_timer.start()

    @Slot()
    def _stop_timers(self):
        self.probe_timer.stop()
        self.ping_timer.stop()
        self._stop_traffic_monitor()

    def _start_traffic_monitor(self):
        self._stop_traffic_monitor()
        get_api = getattr(self._engine, "get_clash_api_info", None)
        api_info = get_api() if callable(get_api) else None
        if not api_info:
            return
        port, secret = api_info
        from .clash_traffic import ClashTrafficMonitor
        gen = self._generation
        monitor = ClashTrafficMonitor(
            port,
            secret,
            lambda up, down, g=gen: self._emit_traffic(g, up, down),
        )
        self._traffic_monitor = monitor
        monitor.start()

    def _stop_traffic_monitor(self):
        monitor = self._traffic_monitor
        self._traffic_monitor = None
        if monitor is not None:
            monitor.stop()

    def _emit_traffic(self, gen: int, up: int, down: int):
        if gen == self._generation and self.state == CONNECTED:
            self.trafficUpdated.emit(up, down)

    def _kill_switch_error(self, reason):
        reason = reason or tr("killswitch.reason_unknown")
        log.warning("Kill Switch: %s", reason)
        self.statusChanged.emit(reason, True)
        self.killSwitchFailed.emit(reason)

    def disconnect_async(self, *, preserve_kill_switch=False, cancel_event=None, finished=None):
        generation = self._generation
        QThreadPool.globalInstance().start(
            _WorkerJob(self._disconnect_generation, generation, preserve_kill_switch, cancel_event, finished)
        )

    def _disconnect_generation(self, generation, preserve_kill_switch, cancel_event, finished):
        ok = False
        with self._toggle_lock:
            if self._generation == generation and (cancel_event is None or not cancel_event.is_set()):
                if preserve_kill_switch:
                    self._park_kill_switch()
                ok = self.disconnect(preserve_kill_switch=preserve_kill_switch) and not self._engine.is_running()
        if finished is not None:
            finished.emit(cancel_event, ok)

    def disable_kill_switch_async(self):
        QThreadPool.globalInstance().start(_WorkerJob(self._disable_kill_switch))

    def _disable_kill_switch(self):
        with self._toggle_lock:
            self.disconnect(preserve_kill_switch=True)
            ok = self._release_kill_switch(force=True)
            if ok:
                self._settings["kill_switch_enabled"] = False
                self.kill_switch_enabled = False
            self.killSwitchDisabled.emit(ok)

    def disconnect(self, preserve_kill_switch=False):
        """Stop the engine before any intentional release of protection."""
        with self._toggle_lock:
            self._probing_in_flight = False
            self._multihop_entry = None
            self.state = DISCONNECTED
            self.is_connecting = False
            self.current_geo = None
            self._rotate_cancel_token()
            self._run_on_owner_thread(self._stop_timers)
            if self._engine.disconnect_from_server() is False:
                return False
            if preserve_kill_switch:
                return True
            self._last_connected_server = None
            self._auto_reconnect_attempts = 0
            if self._is_native_awg():
                # The native Beta never owns or releases Socksicle guard rules.
                return True
            return self._release_kill_switch()

    def _release_kill_switch(self, *, force=False):
        from .killswitch import KillSwitchManager
        manager = KillSwitchManager.get_instance()
        if force or manager.is_active:
            try:
                if self._engine.is_running():
                    raise RuntimeError(tr("killswitch.reason_recovery"))
                manager.disable()
            except (OSError, RuntimeError, ValueError) as error:
                self._kill_switch_error(str(error))
                return False
        return True

    def _park_kill_switch(self):
        if not self.kill_switch_enabled or self._is_native_awg():
            return
        from .killswitch import KillSwitchManager
        manager = KillSwitchManager.get_instance()
        if manager.is_active:
            try:
                manager.set_tunnel(False)
            except (OSError, RuntimeError, ValueError) as error:
                self._kill_switch_error(str(error))

    def _queue_guard_failure(self, failure, *args):
        if QThread.currentThread() != self.thread() or not (self.kill_switch_enabled or self._is_native_awg()):
            return False
        QThreadPool.globalInstance().start(
            _WorkerJob(self._run_guard_failure, self._generation, failure, args)
        )
        return True

    def _run_guard_failure(self, generation, failure, args):
        with self._toggle_lock:
            if generation == self._generation and self.state in (CONNECTING, CONNECTED):
                failure(*args)

    def _probe(self):
        if not self._toggle_lock.acquire(blocking=False):
            return
        try:
            self._probe_locked()
        finally:
            self._toggle_lock.release()

    def _probe_locked(self):
        if self.state != CONNECTING:
            return
        if not self._engine.is_running():
            self._handle_process_stopped()
            return
        if time.monotonic() > self._probe_deadline:
            self._fail(tr("awg.no_handshake" if self._is_native_awg() else
                          "multihop.unreachable" if self._multihop_entry else "conn.proxy_not_responding"))
            return
        if self._is_native_awg():
            if self._engine.handshake_ready():
                if issue := self.awg_unavailable_reason():
                    self._fail(tr(issue))
                else:
                    self._on_proxy_ready()
            return
        if self._probing_in_flight:
            return
        self._probing_in_flight = True
        QThreadPool.globalInstance().start(
            _AsyncProbeJob(self, self._generation, int(self.local_port),
                           probe_chain=self._multihop_entry is not None)
        )

    @Slot(int, bool)
    def _on_async_probe_result(self, gen: int, ready: bool):
        if not self._toggle_lock.acquire(blocking=False):
            QTimer.singleShot(10, self, lambda: self._on_async_probe_result(gen, ready))
            return
        try:
            if gen != self._generation or self.state != CONNECTING:
                return
            self._probing_in_flight = False
            if not self._engine.is_running():
                self._handle_process_stopped()
                return
            if ready:
                self._on_proxy_ready()
            elif time.monotonic() > self._probe_deadline:
                self._fail(tr("multihop.unreachable" if self._multihop_entry else "conn.proxy_not_responding"))
        finally:
            self._toggle_lock.release()

    def _on_proxy_ready(self):
        self._probing_in_flight = False
        self._auto_reconnect_attempts = 0
        self.probe_timer.stop()
        self.state = CONNECTED
        self.is_connecting = False
        self._engine.confirm_connected()
        self.statusChanged.emit("Started", False)
        if self._is_native_awg():
            return
        self.ping_timer.start()
        self._start_traffic_monitor()
        self._geo_last_attempt = time.monotonic()
        self._update_ping()
        QThreadPool.globalInstance().start(
            _WorkerJob(self._fetch_geo, self._generation, self._telemetry_cancel)
        )

    def _verify_kill_switch(self, generation):
        if not (self.kill_switch_enabled or self._settings.get("kill_switch_enabled") is True):
            return True
        with self._toggle_lock:
            if self.state != CONNECTING or self._generation != generation:
                return False
            from .killswitch import KillSwitchManager
            try:
                KillSwitchManager.get_instance().set_tunnel(True)
            except (OSError, RuntimeError, ValueError) as error:
                self.disconnect(preserve_kill_switch=True)
                self._kill_switch_error(str(error))
                return False
            return True

    def _clear_multihop(self):
        if self._multihop_entry is not None:
            self._last_connected_server = None
            self._multihop_entry = None

    def _fail(self, msg):
        if self._queue_guard_failure(self._fail, msg):
            return
        self._park_kill_switch()
        self._clear_multihop()
        self._probing_in_flight = False
        self.state = DISCONNECTED
        self.is_connecting = False
        self._rotate_cancel_token()
        self._run_on_owner_thread(self._stop_timers)
        self._engine.teardown()
        self.statusChanged.emit(msg, True)

    def _handle_process_stopped(self):
        if self._queue_guard_failure(self._handle_process_stopped):
            return
        self._park_kill_switch()
        self._probing_in_flight = False
        if self.state == CONNECTING:
            was_multihop = self._multihop_entry is not None
            self._clear_multihop()
            self._engine.teardown()
            self.state = DISCONNECTED
            self.is_connecting = False
            self._rotate_cancel_token()
            self._run_on_owner_thread(self._stop_timers)
            code = self._engine.last_exit_code
            if code is not None:
                msg_fn = getattr(self._engine, 'exit_message', None)
                if msg_fn:
                    self.statusChanged.emit(msg_fn(code), True)
                else:
                    self.statusChanged.emit(
                        tr("conn.engine_exit").format(code=code), True)
            else:
                self.statusChanged.emit(tr("status.error"), True)
            if not was_multihop:
                self._maybe_retry_tun_adapter()
        elif self.state == CONNECTED:
            last_server = self._last_connected_server
            self._engine.teardown()
            self.state = DISCONNECTED
            self._rotate_cancel_token()
            self._run_on_owner_thread(self._stop_timers)
            if last_server and self._auto_reconnect_attempts < self.MAX_AUTO_RECONNECTS:
                self._auto_reconnect_attempts += 1
                self.is_connecting = True
                log.info("Engine exited unexpectedly while connected. Auto-reconnecting immediately (attempt %d/%d)...",
                         self._auto_reconnect_attempts, self.MAX_AUTO_RECONNECTS)
                self.statusChanged.emit(tr("conn.reconnecting").format(
                    n=self._auto_reconnect_attempts, max=self.MAX_AUTO_RECONNECTS), False)
                self._run_on_owner_thread(lambda: self._schedule_retry(last_server, 150))
            else:
                self.is_connecting = False
                self._last_connected_server = None
                self._multihop_entry = None
                self._auto_reconnect_attempts = 0
                self._run_on_owner_thread(lambda: self.statusChanged.emit(tr("conn.lost"), True))

    def _on_connection_state_changed(self, conn):
        if conn:
            return
        # A queued process-exit event from the previous engine may arrive while
        # the replacement is starting. The new probe owns that generation.
        if self._toggle_lock.acquire(blocking=False):
            try:
                if self.state in (CONNECTING, CONNECTED) and not self._engine.is_running():
                    self._handle_process_stopped()
                elif self.is_bridge_unavailable and not self._engine.is_running():
                    self.disconnect(preserve_kill_switch=True)
            finally:
                self._toggle_lock.release()

    @Slot(str, bool)
    def _on_status_changed(self, msg, err):
        self._dispatch_engine_status(self._generation, self.sender(), msg, err)

    def _dispatch_engine_status(self, generation, sender, msg, err):
        if not self._toggle_lock.acquire(blocking=False):
            QTimer.singleShot(10, self, lambda: self._dispatch_engine_status(generation, sender, msg, err))
            return
        try:
            if generation != self._generation or (sender is not None and sender != self._engine):
                return
            if sender is not None and self.state in (CONNECTING, CONNECTED):
                if not err or self._engine.is_running():
                    # A queued startup error cannot own a living replacement.
                    # A current fatal startup hint is logged by the engine;
                    # its process exit or the readiness timeout owns teardown.
                    return
            self._engine_status_locked(msg, err)
        finally:
            self._toggle_lock.release()

    def _engine_status_locked(self, msg, err):
        if err and self.state in (CONNECTING, CONNECTED):
            if self._queue_guard_failure(self._engine_status_locked, msg, err):
                return
            if self.state == CONNECTED and self._last_connected_server and self._auto_reconnect_attempts < self.MAX_AUTO_RECONNECTS:
                pass
            else:
                self._park_kill_switch()
                self.state = DISCONNECTED
                self.is_connecting = False
                self._rotate_cancel_token()
                self._run_on_owner_thread(self._stop_timers)
                self._engine.teardown()
                if self._multihop_entry is None:
                    self._maybe_retry_tun_adapter()
                else:
                    self._clear_multihop()
        self.statusChanged.emit(msg, err)

    def _maybe_retry_tun_adapter(self):
        """Schedule one delayed retry after a stale-TUN-adapter failure."""
        pop = getattr(self._engine, "pop_tun_adapter_conflict", None)
        try:
            conflict = bool(pop()) if callable(pop) else False
        except (AttributeError, TypeError, ValueError, RuntimeError):
            conflict = False
        if not conflict or self._tun_retries <= 0:
            return
        server = self._last_connected_server
        if server is None:
            return
        self._tun_retries -= 1
        log.info("Stale TUN adapter detected, retrying connect in 3s...")
        self.statusChanged.emit(tr("conn.tun_retry"), False)
        self._run_on_owner_thread(lambda: self._schedule_retry(server, 3000, reset_tun_retries=False))

    def _schedule_retry(self, server, delay_ms, *, reset_tun_retries=True):
        gen = self._generation
        QTimer.singleShot(delay_ms, self, lambda: QThreadPool.globalInstance().start(
            _WorkerJob(self._retry_connection, server, gen, reset_tun_retries)
        ))

    def _retry_connection(self, server, gen, reset_tun_retries):
        with self._toggle_lock:
            if self.state != DISCONNECTED or gen != self._generation:
                return
            if self._last_connected_server is not server:
                return
            entry = self._multihop_entry
            if entry is not None:
                # Never auto-resume with a missing, replaced, or expired hop.
                keys = {server_identity(entry), server_identity(server)}
                candidates = [s for s in getattr(self, "_available_servers", ()) if server_identity(s) in keys]
                if (len(candidates) != 2 or not any(s is entry for s in candidates)
                        or not any(s is server for s in candidates)):
                    self._clear_multihop()
                    self.is_connecting = False
                    self.statusChanged.emit(tr("multihop.invalid_pair"), True)
                    return
            self._toggle_locked(server, True, entry_server=entry, reset_tun_retries=reset_tun_retries)

    def _fetch_geo(self, gen=None, cancel_event=None):
        if self._is_native_awg():
            return
        if gen is None:
            gen = self._generation
        if cancel_event is None:
            cancel_event = self._telemetry_cancel
        for _ in range(GEO_RETRY_ATTEMPTS):
            if self.state != CONNECTED or gen != self._generation or cancel_event.is_set():
                return
            info = fetch_ip_info_via_proxy(self.local_port)
            if info:
                if self.state == CONNECTED and gen == self._generation and not cancel_event.is_set():
                    self.current_geo = info
                    try:
                        self.geoInfoReady.emit(info)
                    except (RuntimeError, ReferenceError):
                        return
                return
            if cancel_event.wait(timeout=GEO_RETRY_PAUSE_S):
                return
        if self.state == CONNECTED and gen == self._generation and not cancel_event.is_set():
            try:
                self.geoError.emit("geo unavailable")
            except (RuntimeError, ReferenceError):
                return

    def refresh_path_check(self):
        self._path_check_sequence += 1
        self.pathCheckReset.emit()
        self._update_ping()

    def _update_ping(self):
        if not self.is_connected or self._is_native_awg():
            return
        gen = self._generation
        cancel_ev = self._telemetry_cancel
        self._path_check_sequence += 1
        request = self._path_check_sequence
        url = self._settings.get("ping_url") or ACTIVE_CHECK_URL
        try:
            timeout = float(self._settings.get("ping_timeout", DEFAULT_PING_TIMEOUT))
            host, _, _, is_tls = parse_ping_url(url)
        except (ValueError, TypeError):
            self._on_ping_result(gen, None)
            return
        if not is_tls:
            self._on_ping_result(gen, None)
            return

        def publish(reachable):
            self.pathCheckFinished.emit(gen, request, reachable)

        QThreadPool.globalInstance().start(ProxyPingJob(
            host, int(self.local_port), publish,
            method="http_head", timeout=timeout, url=url, cancel_event=cancel_ev,
            verify_path=True))

    @Slot(int, int, object)
    def _publish_path_check(self, gen, request, reachable):
        if request == self._path_check_sequence:
            self._on_ping_result(gen, reachable, self._telemetry_cancel)

    def _on_ping_result(self, gen, ms, cancel_event=None):
        """Forward a ping result only for the current connection and server."""
        if gen != self._generation or not self.is_connected or (cancel_event is not None and cancel_event.is_set()):
            return
        try:
            self.pingResultReady.emit(ms)
        except RuntimeError:
            log.debug("Ping result dropped: manager is shutting down")
