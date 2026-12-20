import asyncio
import json
from pathlib import Path
import sys
from unittest.mock import Mock

import pytest

from tests.test_awg_profile import CONFIG, PRIVATE
from utils.awg_import import server_from_awg
from utils.connection_manager import CONNECTED, CONNECTING, DISCONNECTED, ConnectionManager
from utils.engines import awg_engine, engine_manager
from utils.engines.base import CheckResult, EngineType
from utils.i18n import tr
from utils.killswitch import KillSwitchManager
from utils.server_manager import ServerManager
from utils.server_model import Server, server_identity
from utils import startup_utils
from utils import ping


@pytest.fixture
def guard(monkeypatch, tmp_path):
    guard = KillSwitchManager(runtime_dir=tmp_path)
    monkeypatch.setattr(KillSwitchManager, "_instance", guard)
    return guard


@pytest.fixture
def native_setup(monkeypatch, guard):
    native = awg_engine.AmneziaWGEngine()
    runtime = Mock()
    monkeypatch.setattr(awg_engine, "_native_tunnel", lambda: runtime)
    monkeypatch.setattr(engine_manager, "_INSTANCES", {EngineType.AMNEZIAWG: native})
    monkeypatch.setattr(engine_manager, "check_engine", lambda _: CheckResult(True, ""))
    return native, runtime


def test_registry_and_secure_manual_roundtrip(qapp, tmp_path, monkeypatch):
    if sys.platform == "win32":
        monkeypatch.setattr("utils.engines.base._secure_config_file", Mock())
    manager = ServerManager()
    server = server_from_awg(CONFIG, "my tunnel")
    assert EngineType.AMNEZIAWG not in engine_manager.get_all_engine_types()
    assert EngineType.AMNEZIAWG in engine_manager.get_all_engine_types({"amneziawg_beta_enabled": True})
    assert engine_manager.resolve_engine_for_server(server, {}) == EngineType.AMNEZIAWG
    with pytest.raises(ValueError):
        engine_manager.switch_engine({}, EngineType.AMNEZIAWG)
    assert not manager.add_awg_server(server)
    manager.settings["amneziawg_beta_enabled"] = True
    assert manager.add_awg_server(server)
    assert not manager.add_awg_server(server)
    saved = Path(manager.config_file).read_text(encoding="utf-8")
    assert PRIVATE not in saved and PRIVATE not in repr(server) and server_identity(server) != CONFIG
    restored, = manager.load_manual_servers()
    assert restored.awg_config == server.awg_config and restored.key == server.key
    assert restored.lock_export and restored.name == "my tunnel"
    export = tmp_path / "export.json"
    manager.export_profiles(export, [])
    assert json.loads(export.read_text(encoding="utf-8"))["manual_servers"] == []
    monkeypatch.setattr(manager, "save_manual_servers", lambda: False)
    assert not manager.add_awg_server(server_from_awg(CONFIG.replace(":51820", ":51821")))
    assert manager.manual_servers == [server]


@pytest.mark.parametrize("enabled,configured,active,key", [
    (False, False, False, "awg.disabled"), (True, True, False, "awg.guard_conflict"),
    (True, False, True, "awg.guard_conflict"),
])
def test_refusal_precedes_any_switch_or_protection_change(enabled, configured, active, key,
                                                          qapp, monkeypatch, guard):
    manager = ConnectionManager({"amneziawg_beta_enabled": enabled, "kill_switch_enabled": configured})
    manager.state = CONNECTED
    old = manager.engine
    monkeypatch.setattr(guard, "_active", active)
    for name in ("disable", "arm", "set_tunnel", "prepare"):
        monkeypatch.setattr(guard, name, Mock(side_effect=AssertionError(name)))
    monkeypatch.setattr(old, "disconnect_from_server", Mock(side_effect=AssertionError("old tunnel")))
    monkeypatch.setattr(engine_manager, "check_engine", Mock(side_effect=AssertionError("binary probe")))
    seen = []
    manager.statusChanged.connect(lambda msg, error: seen.append((msg, error)))
    assert not manager.toggle(server_from_awg(CONFIG), True)
    assert manager.state == CONNECTED and manager.engine is old
    assert seen == [(tr(key), True)] and guard.is_active == active


def test_missing_native_binary_names_required_pins(monkeypatch):
    engine = Mock()
    engine.find_binary.return_value = None
    monkeypatch.setattr(engine_manager, "get_engine", lambda _: engine)
    usable, reason = engine_manager.check_engine(EngineType.AMNEZIAWG)
    assert not usable and "3.1.20260814" in reason and "3.1.0" in reason
    engine.start.assert_not_called()


def test_unavailable_binary_never_starts_another_engine(qapp, guard, monkeypatch):
    manager = ConnectionManager({"amneziawg_beta_enabled": True})
    missing = Mock(return_value=CheckResult(False, "missing pinned AWG"))
    monkeypatch.setattr(engine_manager, "check_engine", missing)
    old = manager.engine
    monkeypatch.setattr(old, "start", Mock(side_effect=AssertionError("no substitution")))
    assert not manager.toggle(server_from_awg(CONFIG), True)
    assert manager.engine is old and manager.state == DISCONNECTED
    missing.assert_called_once_with(EngineType.AMNEZIAWG)


def test_guard_retained_by_another_process_blocks_native(qapp, guard, monkeypatch):
    manager = ConnectionManager({"amneziawg_beta_enabled": True})
    marker = guard._file("active")
    marker.touch()
    monkeypatch.setattr(guard, "disable", Mock(side_effect=AssertionError("release")))
    monkeypatch.setattr(engine_manager, "check_engine", Mock(side_effect=AssertionError("binary probe")))
    assert not guard.is_active and guard.blocks_external_tunnel
    assert not manager.toggle(server_from_awg(CONFIG), True)
    assert marker.exists()


def test_guard_enabled_during_native_preflight_never_arms_or_downgrades(qapp, guard, monkeypatch):
    manager = ConnectionManager({"amneziawg_beta_enabled": True})
    def preflight(_):
        manager._settings["kill_switch_enabled"] = True
        return CheckResult(True, "")
    monkeypatch.setattr(engine_manager, "check_engine", preflight)
    monkeypatch.setattr(guard, "arm", Mock(side_effect=AssertionError("do not mutate guard")))
    old = manager.engine
    assert not manager.toggle(server_from_awg(CONFIG), True)
    assert manager.engine is old and manager.state == DISCONNECTED


def test_awg_retry_blocks_a_different_target_but_not_its_own_profile(qapp, guard, monkeypatch):
    manager = ConnectionManager({"amneziawg_beta_enabled": True})
    active = server_from_awg(CONFIG)
    other = server_from_awg(CONFIG.replace(":51820", ":51821"))
    manager.state = DISCONNECTED
    manager.is_connecting = True
    manager._last_connected_server = active
    manager._auto_reconnect_attempts = 1
    seen = []
    manager.awgSwitchBlocked.connect(seen.append)
    preflight = Mock(return_value=CheckResult(False, "test stops before engine start"))
    monkeypatch.setattr(engine_manager, "check_engine", preflight)
    monkeypatch.setattr(manager, "disconnect", Mock(side_effect=AssertionError("unexpected disconnect")))

    assert not manager.toggle(other, True)
    assert seen == [other]
    assert manager._last_connected_server is active and manager._auto_reconnect_attempts == 1
    preflight.assert_not_called()
    manager._retry_connection(active, manager._generation, True)
    preflight.assert_called_once_with(EngineType.AMNEZIAWG)
    assert seen == [other]


def test_native_session_waits_for_peer_not_socks(qapp, monkeypatch, native_setup, guard):
    native, runtime = native_setup
    # Drive the sampler deterministically rather than starting an asynchronous OS watcher.
    worker = Mock()
    monkeypatch.setattr(awg_engine.threading, "Thread", Mock(return_value=worker))
    manager = ConnectionManager({"amneziawg_beta_enabled": True, "tun_mode": False,
                                 "lan_enabled": True, "custom_dns": "unused.example.test"})
    monkeypatch.setattr(manager, "_update_ping", Mock(side_effect=AssertionError("SOCKS ping")))
    monkeypatch.setattr(manager, "_fetch_geo", Mock(side_effect=AssertionError("SOCKS geo")))
    monkeypatch.setattr(manager, "_start_traffic_monitor", Mock(side_effect=AssertionError("Clash stats")))
    server = server_from_awg(CONFIG)
    assert manager.toggle(server, True)
    assert manager.engine is native and manager.state == CONNECTING and worker.start.called
    applied, = runtime.start.call_args.args
    assert applied.dns == ("10.42.0.1",) and not manager._settings["tun_mode"]
    assert not native.handshake_ready()
    manager._probe_locked()
    assert manager.state == CONNECTING and not manager._probing_in_flight
    monkeypatch.setattr(native, "_ready", True)
    manager._probe_locked()
    assert manager.state == CONNECTED and not manager.ping_timer.isActive()
    numbers = []
    manager.trafficUpdated.connect(lambda up, down: numbers.append((up, down)))
    native.trafficRates.emit(native.session - 1, 150, 300)
    native.trafficRates.emit(native.session, 150, 300)
    assert numbers == [(150, 300)]
    manager.apply_settings({"tun_mode": True})
    assert manager.engine is native and manager.state == CONNECTED
    monkeypatch.setattr(guard, "_active", True)
    monkeypatch.setattr(guard, "disable", Mock(side_effect=AssertionError("release")))
    queued_stop = Mock(side_effect=manager.disconnect)
    monkeypatch.setattr(manager, "disconnect_async", queued_stop)
    manager.apply_settings()
    queued_stop.assert_called_once_with(preserve_kill_switch=True)
    assert manager.state == DISCONNECTED and guard.is_active
    runtime.stop.assert_called_once()


def test_guard_activated_while_waiting_for_handshake_is_not_modified(qapp, native_setup, guard, monkeypatch):
    native, runtime = native_setup
    manager = ConnectionManager({"amneziawg_beta_enabled": True})
    assert manager.switch_engine(native)
    native._native = runtime
    native._alive = native._ready = True
    manager.state = CONNECTING
    manager._probe_deadline = float("inf")
    manager.kill_switch_enabled = True
    monkeypatch.setattr(guard, "_active", True)
    for action in ("disable", "arm", "set_tunnel", "prepare"):
        monkeypatch.setattr(guard, action, Mock(side_effect=AssertionError(action)))
    monkeypatch.setattr(manager, "_queue_guard_failure", lambda *_: False)
    manager._probe_locked()
    runtime.stop.assert_called_once()
    assert manager.state == DISCONNECTED and guard.is_active


def test_native_sampler_fresh_handshake_and_byte_deltas(qapp, native_setup, monkeypatch):
    native, runtime = native_setup
    native._native = runtime
    native._alive = True
    stop = Mock()
    stop.is_set.return_value = False
    observed = []
    stop.wait.side_effect = lambda _: observed.append(native.handshake_ready()) or len(observed) == 2
    runtime.is_running.return_value = True
    runtime.status.side_effect = [(49, 100, 100), (51, 300, 180)]
    monkeypatch.setattr(awg_engine.time, "monotonic", Mock(side_effect=[10.0, 12.0]))
    counts = []
    native.trafficRates.connect(lambda session, up, down: counts.append((session, up, down)))
    native._observe(runtime, 7, 50, stop)
    assert observed == [False, True] and counts == [(7, 40, 100)]


def test_native_only_install_allows_opening_settings_without_auto_opt_in(qapp, monkeypatch, tmp_path):
    settings = {"engine": "auto", "amneziawg_beta_enabled": False}
    monkeypatch.setattr("utils.server_manager.ServerManager", lambda: Mock(settings=settings))
    absent, awg = Mock(), Mock()
    absent.find_binary.return_value = None
    awg.find_binary.return_value = tmp_path / "trusted-native"
    awg.check_usable.return_value = CheckResult(True, "")
    engines = {EngineType.SINGBOX: absent, EngineType.AMNEZIAWG: awg}
    monkeypatch.setattr(startup_utils, "get_engine", engines.__getitem__)
    assert startup_utils.find_usable_backend() == tmp_path / "trusted-native"
    assert not settings["amneziawg_beta_enabled"]
    assert startup_utils.find_usable_backend(EngineType.SINGBOX) is None
    awg.start.assert_not_called()


def test_native_is_never_an_about_cli_command_or_tcp_ping(qapp, monkeypatch, tmp_path):
    from ui.screen_about import get_real_core_engine
    native = Mock()
    native.find_binary.return_value = tmp_path / "trusted-native"
    monkeypatch.setattr(engine_manager, "get_engine", lambda _: native)
    monkeypatch.setattr("subprocess.run", Mock(side_effect=AssertionError("not a version CLI")))
    assert get_real_core_engine("amneziawg") == tr("awg.title")
    for probe in ("async_direct_tcp_ping", "async_direct_http_ping", "async_direct_quic_ping",
                  "async_socks5_proxy_ready"):
        monkeypatch.setattr(ping, probe, Mock(side_effect=AssertionError(probe)))
    server = server_from_awg(CONFIG)
    result = asyncio.run(ping.async_ping_all([server], socks5_port=1080, direct=False))
    assert result == {0: ping.PING_ERROR_SENTINEL}


def test_native_cleanup_failure_blocks_replacement(qapp, native_setup, monkeypatch, guard):
    native, runtime = native_setup
    manager = ConnectionManager({"amneziawg_beta_enabled": True})
    assert manager.switch_engine(native)
    native._native = runtime
    native._alive = True
    manager.state = CONNECTED
    runtime.stop.side_effect = OSError("test stop failure")
    assert not manager.toggle(Server(), True)
    assert manager.engine is native and native.cleanup_pending
    runtime.stop.side_effect = None
    assert manager.disconnect() and not native.cleanup_pending
