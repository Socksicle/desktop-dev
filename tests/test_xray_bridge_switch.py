import json
from pathlib import Path
from unittest.mock import Mock

import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QLabel

from utils.connection_manager import CONNECTED, ConnectionManager
from utils.engines import singbox_engine as sb
from utils.engines import xray_bridge as bridge
from utils.engines.xray_bridge import BridgeSwitchResult
from utils.i18n import tr
from utils.killswitch import KillSwitchManager
from utils.server_model import ProxyProtocol, Server


def profile(key, host="198.51.100.40", port=18081, **kwargs):
    return Server(key=key, name=key, host=host, port=port, transport="xhttp",
                  protocol=ProxyProtocol.VLESS, uuid="00000000-0000-4000-8000-000000000001", **kwargs)


def child(pid):
    process = Mock(pid=pid)
    process.poll.return_value = None
    process.wait.side_effect = lambda **_: setattr(process.poll, "return_value", 0)
    return process


@pytest.fixture
def live_bridge(qapp, tmp_path, monkeypatch):
    engine = sb.SingBoxEngine()
    first, second = profile("A"), profile("B", port=18082)
    old = tmp_path / "old.json"
    old.write_text("previous exact config", encoding="utf-8")
    engine.current_server = first
    engine.process = child(10)
    engine.is_connected = True
    engine._xray_process = child(11)
    engine._xray_binary = tmp_path / "xray"
    engine._xray_config_path = old
    engine._xray_port = 20801
    engine._xray_session_host = first.host
    monkeypatch.setattr(sb.tempfile, "tempdir", str(tmp_path))
    monkeypatch.setattr(sb, "start_linux_death_guard", lambda _: Mock())
    for member in ("_secure_config_file", "assign_process_to_job", "write_pid_marker", "remove_pid_marker"):
        monkeypatch.setattr(sb, member, Mock())
    monkeypatch.setattr(sb, "sys", Mock(platform="linux"))
    return engine, first, second


@pytest.mark.parametrize("outcome", [BridgeSwitchResult.SWITCHED, BridgeSwitchResult.RETAINED,
                                    BridgeSwitchResult.UNAVAILABLE])
def test_bridge_replacement_preserves_singbox_and_rolls_back(live_bridge, monkeypatch, outcome):
    engine, first, second = live_bridge
    singbox, old, old_path = engine.process, engine._xray_process, engine._xray_config_path
    launched = []

    def validate(_, path):
        assert old.poll() is None
        config = json.loads(path.read_text(encoding="utf-8"))
        assert config["inbounds"][0]["port"] == 20801
        assert config["outbounds"][0]["settings"]["vnext"][0]["port"] == second.port
        return True

    def launch(args, **_):
        assert old.poll() == 0
        launched.append(Path(args[-1]))
        if len(launched) == 2:
            assert launched[-1].read_text(encoding="utf-8") == "previous exact config"
        return child(11 + len(launched))

    def ready(proc, port, **_):
        assert port == 20801
        return (proc is old or (proc.pid == 12 and outcome == BridgeSwitchResult.SWITCHED)
                or (proc.pid == 13 and outcome == BridgeSwitchResult.RETAINED))

    monkeypatch.setattr(sb, "validate_bridge_config", validate)
    monkeypatch.setattr(sb, "wait_for_owned_bridge", ready)
    monkeypatch.setattr(sb.subprocess, "Popen", launch)
    monkeypatch.setattr("utils.connection_manager.get_current_engine", lambda _: engine)
    monkeypatch.setattr(KillSwitchManager, "_instance", KillSwitchManager(runtime_dir=old_path.parent))
    manager = ConnectionManager({"xray_bridge_switch_enabled": True})
    manager.state = CONNECTED
    monkeypatch.setattr(manager, "_finish_hot_switch", Mock())
    monkeypatch.setattr(engine, "disconnect_from_server", Mock(side_effect=AssertionError("TUN stopped")))

    assert manager.switch_xray_bridge(second) == outcome
    assert engine.process is singbox and singbox.poll() is None
    assert engine.current_server is (second if outcome == BridgeSwitchResult.SWITCHED else first)
    assert manager.is_bridge_unavailable is (outcome == BridgeSwitchResult.UNAVAILABLE)
    if outcome == BridgeSwitchResult.SWITCHED:
        assert len(launched) == 1 and launched[0].exists() and not old_path.exists()
        assert manager._finish_hot_switch.call_args.args == (second,)
    else:
        assert len(launched) == 2 and not launched[0].exists()
        assert old_path.exists() is (outcome == BridgeSwitchResult.RETAINED)
        manager._finish_hot_switch.assert_not_called()


def test_preflight_failure_and_ineligible_pairs_leave_owned_child(live_bridge, monkeypatch):
    engine, first, second = live_bridge
    old = engine._xray_process
    monkeypatch.setattr(sb, "wait_for_owned_bridge", lambda *_a, **_kw: True)
    monkeypatch.setattr(sb, "validate_bridge_config", Mock(return_value=False))
    assert engine.switch_xray_bridge(second, enabled=True) == BridgeSwitchResult.RETAINED
    for blocked in (profile("C", host="192.0.2.41"), profile("D", host="test.invalid"),
                    profile("E", host="2001:db8::1"), Server(key="SS", host=first.host),
                    profile("F", expires_at=1)):
        assert not engine.can_switch_xray_bridge(blocked, enabled=True)
    first.host = second.host = "192.0.2.40"
    assert not engine.can_switch_xray_bridge(second, enabled=True)  # mutable rows cannot change the running policy
    first.host = second.host = "198.51.100.40"
    engine.kill_switch_endpoint = (first.host, first.port, "tcp")
    assert not engine.can_switch_xray_bridge(second, enabled=True)
    engine.kill_switch_endpoint = None
    engine._multihop_entry = first
    assert not engine.can_switch_xray_bridge(second, enabled=True)
    engine._multihop_entry = None
    monkeypatch.setattr(sb, "sys", Mock(platform="win32"))
    assert not engine.can_switch_xray_bridge(second, enabled=True)
    old.terminate.assert_not_called()
    assert engine.current_server is first
    assert list(engine._xray_config_path.parent.glob("xray-sb-bridge-*.json")) == []


def test_manager_does_not_reconnect_for_ineligible_bridge_switch(live_bridge, monkeypatch, tmp_path):
    engine, _, second = live_bridge
    monkeypatch.setattr("utils.connection_manager.get_current_engine", lambda _: engine)
    guard = KillSwitchManager(runtime_dir=tmp_path)
    monkeypatch.setattr(KillSwitchManager, "_instance", guard)
    switch = Mock(side_effect=AssertionError("ineligible bridge switched"))
    disconnect = Mock(side_effect=AssertionError("ineligible bridge tore down sing-box"))
    monkeypatch.setattr(engine, "switch_xray_bridge", switch)
    monkeypatch.setattr(engine, "disconnect_from_server", disconnect)
    manager = ConnectionManager({"xray_bridge_switch_enabled": True})
    manager.state = CONNECTED
    assert manager.toggle(profile("different", host="192.0.2.41"), True) is False
    assert manager.toggle(Server(key="SS", host=second.host), True) is False
    guard._active = True
    assert manager.toggle(second, True) is False
    assert manager.state == CONNECTED
    switch.assert_not_called()
    disconnect.assert_not_called()


def test_does_not_probe_listener_owned_by_another_process(monkeypatch, tmp_path):
    proc = tmp_path / "42"
    (proc / "net").mkdir(parents=True)
    (proc / "fd").mkdir()
    (proc / "fd" / "1").touch()
    (proc / "net" / "tcp").write_text(
        "header\n 0: 0100007F:5131 00000000:0000 0A 0 0 0 0 0 123\n", encoding="ascii",
    )
    monkeypatch.setattr(bridge, "Path", lambda _: tmp_path)
    monkeypatch.setattr(bridge.os, "readlink", lambda _: "socket:[456]")
    assert not bridge._owns_loopback_listener(42, 0x5131)
    monkeypatch.setattr(bridge.os, "readlink", lambda _: "socket:[123]")
    assert bridge._owns_loopback_listener(42, 0x5131)


@pytest.mark.parametrize("tray", [False, True])
def test_ui_displays_previous_profile_until_bridge_switch_commits(main_win, qapp, monkeypatch, tray):
    win = main_win
    manager = win.connection_manager
    first, second = profile("A"), profile("B", port=18082)
    win.manual_servers.extend((first, second))
    win._refresh_server_list()
    win._save_selected_server_key(first.key)
    win.settings["xray_bridge_switch_enabled"] = True
    manager.state = CONNECTED
    monkeypatch.setattr(manager.engine, "current_server", first)
    monkeypatch.setattr(manager, "can_switch_xray_bridge", lambda _: True)
    queued = []
    pool = Mock(start=queued.append)
    monkeypatch.setattr("ui.main_window.QThreadPool.globalInstance", lambda: pool)

    def switch(target):
        assert target is second
        manager.engine.current_server = target
        return BridgeSwitchResult.SWITCHED

    monkeypatch.setattr(manager, "switch_xray_bridge", switch)
    if tray:
        win._on_connect_from_tray(second)
    else:
        win._on_server_selected(win.server_panel.index_for_identity(second.key))
    assert win._selected_server_key == first.key and len(queued) == 1
    assert win.server_panel.get_selected_index() == win.server_panel.index_for_identity(first.key)
    queued[0].run()
    qapp.processEvents()
    assert win._selected_server_key == second.key
    assert win.server_panel.get_selected_index() == win.server_panel.index_for_identity(second.key)


@pytest.mark.parametrize("settings", [{}, {"xray_bridge_switch_enabled": False}, {"xray_bridge_switch_enabled": 1}])
def test_off_refuses_bridge_switch_without_reconnect(live_bridge, monkeypatch, settings):
    engine, first, second = live_bridge
    old = engine._xray_process
    monkeypatch.setattr("utils.connection_manager.get_current_engine", lambda _: engine)
    manager = ConnectionManager(settings)
    manager.state = CONNECTED
    monkeypatch.setattr(engine, "disconnect_from_server", Mock(side_effect=AssertionError("TUN stopped")))
    assert engine.can_switch_xray_bridge(second, enabled=True)
    assert engine.switch_xray_bridge(second) == BridgeSwitchResult.UNSUPPORTED
    assert manager.toggle(second, True) is False
    assert manager.switch_xray_bridge(second) == BridgeSwitchResult.UNSUPPORTED
    assert manager.state == CONNECTED and manager.current_server is first
    old.terminate.assert_not_called()


def test_experiment_switch_saves_setting_without_touching_live_connection(main_win, monkeypatch):
    win, manager = main_win, main_win.connection_manager
    manager.state = CONNECTED
    monkeypatch.setattr(manager.engine, "current_server", profile("A"))
    apply_settings = Mock(side_effect=AssertionError("experiment setting reapplied engine settings"))
    monkeypatch.setattr(manager, "apply_settings", apply_settings)
    monkeypatch.setattr("ui.screen_settings.is_linux", lambda: True)
    screen = win.screen_settings
    screen.open_section("experiments", tr("set.hub_experiments"), animated=False)
    sw = screen.sw_xray_bridge_switch
    assert not sw.isChecked() and not manager.xray_bridge_switch_enabled
    assert tr("set.xray_bridge_switch_sub") in [label.text() for label in sw.row_widget.findChildren(QLabel)]
    for expected in (True, False):
        QTest.mouseClick(sw, Qt.MouseButton.LeftButton)
        assert sw.isChecked() is expected and manager.xray_bridge_switch_enabled is expected
        assert win.server_manager.load_settings()["xray_bridge_switch_enabled"] is expected
        assert manager.state == CONNECTED and manager.current_server.key == "A"
    apply_settings.assert_not_called()


def test_experiment_switch_is_not_rendered_on_windows(main_win, monkeypatch):
    screen = main_win.screen_settings
    monkeypatch.setattr("ui.screen_settings.is_linux", lambda: False)
    screen.open_section("experiments", tr("set.hub_experiments"), animated=False)
    assert screen.sw_xray_bridge_switch is None


def test_ui_keeps_manual_disconnect_path_when_experiment_is_off(main_win, monkeypatch):
    win = main_win
    first, second = profile("A"), profile("B", port=18082)
    win.manual_servers.extend((first, second))
    win._refresh_server_list()
    win._save_selected_server_key(first.key)
    win.connection_manager.state = CONNECTED
    monkeypatch.setattr(win.connection_manager.engine, "current_server", first)
    monkeypatch.setattr(win.connection_manager, "can_switch_xray_bridge", lambda _: True)
    inform = Mock()
    monkeypatch.setattr("ui.main_window.MessageBox.information", inform)
    win._on_server_selected(win.server_panel.index_for_identity(second.key))
    assert win._selected_server_key == first.key and win._connect_jobs_pending == 0
    assert win.server_panel.get_selected_index() == win.server_panel.index_for_identity(first.key)
    assert inform.call_args.args[2] == tr("dlg.hotswap_xhttp_text")
