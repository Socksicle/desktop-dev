import base64
import json
import os
from unittest.mock import Mock
import zlib

import pytest
from PySide6.QtWidgets import QApplication, QFileDialog

from ui.add_server_dialog import AddServerDialog
from ui.main_window import MessageBox
from utils.awg_import import server_from_awg
from utils.connection_manager import CONNECTED, CONNECTING, DISCONNECTED
from utils.i18n import tr
from utils.engines.base import EngineType
from utils.server_model import server_identity


PRIVATE = base64.b64encode(bytes(range(1, 33))).decode()
PUBLIC = base64.b64encode(bytes(range(33, 65))).decode()
CONFIG = f"""[Interface]
PrivateKey = {PRIVATE}
Address = 10.42.0.2/32
Jc = 3
Jmin = 10
Jmax = 30

[Peer]
PublicKey = {PUBLIC}
AllowedIPs = 0.0.0.0/0
Endpoint = vpn.example.test:51820
"""


def _share_link():
    raw = json.dumps({
        "defaultContainer": "amnezia-awg2",
        "containers": [{
            "container": "amnezia-awg2",
            "awg": {"last_config": json.dumps({"config": CONFIG}), "port": "51820", "protocol_version": "3.1"},
        }],
        "hostName": "vpn.example.test",
    }).encode()
    packed = len(raw).to_bytes(4, "big") + zlib.compress(raw)
    return "vpn://" + base64.urlsafe_b64encode(packed).decode().rstrip("=")


def test_experiments_defaults_off_and_warns(main_win):
    screen = main_win.screen_settings
    screen.open_section("experiments", tr("set.hub_experiments"), animated=False)
    assert not screen.sw_awg_beta.isChecked()
    assert "Kill Switch" in tr("awg.warning")
    assert "DNS" in tr("awg.warning")
    screen.sw_awg_beta.toggled.emit(True)
    assert main_win.settings["amneziawg_beta_enabled"] is True
    dialog = AddServerDialog(main_win)
    assert dialog.awg_file_button.text() == tr("awg.import_file")
    assert dialog.awg_paste_button.text() == tr("awg.import_paste")


@pytest.mark.parametrize("newline", ["\n", "\r\n"])
def test_picker_reads_local_conf(main_win, tmp_path, monkeypatch, newline):
    main_win.settings["amneziawg_beta_enabled"] = True
    profile_file = tmp_path / "example.conf"
    profile_file.write_bytes(CONFIG.replace("\n", newline).encode("utf-8"))
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *args: (str(profile_file), ""))
    dialog = AddServerDialog(main_win)
    dialog.awg_file_button.click()
    assert dialog.awg_input == (CONFIG, "example")


def test_picker_rejects_fifo_before_open(main_win, tmp_path, monkeypatch):
    if not hasattr(os, "mkfifo"):
        pytest.skip("FIFO is a Unix file type")
    main_win.settings["amneziawg_beta_enabled"] = True
    profile_file = tmp_path / "fifo.conf"
    os.mkfifo(profile_file)
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *args: (str(profile_file), ""))
    dialog = AddServerDialog(main_win)
    opener = Mock(side_effect=AssertionError("must not open named pipe"))
    monkeypatch.setattr(os, "open", opener)
    dialog.awg_file_button.click()
    assert dialog.awg_input is None
    assert dialog.hint_label.text() == tr("awg.import_error")
    opener.assert_not_called()


def test_clipboard_import_rejects_disabled_then_imports_profile(main_win, monkeypatch):
    warn = Mock()
    monkeypatch.setattr(MessageBox, "warning", warn)
    monkeypatch.setattr("utils.engines.base._secure_config_file", Mock())
    clipboard = QApplication.clipboard()
    clipboard.setText(CONFIG)
    assert main_win.auto_import_from_clipboard() is False
    assert warn.call_args.args[2] == tr("awg.disabled")
    main_win.settings["amneziawg_beta_enabled"] = True
    assert main_win.auto_import_from_clipboard() is True
    awg = main_win.server_manager.manual_servers[-1]
    assert awg.awg_config == server_from_awg(CONFIG).awg_config
    row = main_win.server_panel.index_for_identity(server_identity(awg))
    main_win._on_server_selected(row)
    assert main_win.header_bar.tun_bar.isEnabled() is False
    assert main_win.settings["tun_mode"] is False
    assert not main_win.screen_settings.hub_row_routing.isEnabled()


def test_awg_start_refuses_guard_before_queue(main_win, monkeypatch):
    main_win.settings["amneziawg_beta_enabled"] = True
    server = server_from_awg(CONFIG)
    main_win.server_manager.manual_servers.append(server)
    main_win._refresh_server_list()
    warn = Mock()
    queue = Mock()
    monkeypatch.setattr(MessageBox, "warning", warn)
    monkeypatch.setattr(main_win.connection_manager, "awg_unavailable_reason", lambda: "awg.guard_conflict")
    monkeypatch.setattr(main_win, "_queue_awg_connection", queue)
    assert main_win.toggle_connection(True, target_identity=server_identity(server)) is False
    assert warn.call_args.args[2] == tr("awg.guard_conflict")
    queue.assert_not_called()


@pytest.mark.parametrize("state", [CONNECTED, CONNECTING])
@pytest.mark.parametrize("source,destination", [("proxy", "awg"), ("awg", "proxy"), ("awg", "second-awg")])
@pytest.mark.parametrize("path", ["list", "tray", "explicit"])
def test_awg_switch_requires_manual_disconnect(main_win, monkeypatch, state, source, destination, path):
    win = main_win
    win.settings["amneziawg_beta_enabled"] = True
    nodes = {
        "proxy": win.server_manager.manual_servers[0],
        "awg": server_from_awg(CONFIG, "AWG 1"),
        "second-awg": server_from_awg(CONFIG.replace(":51820", ":51821"), "AWG 2"),
    }
    active, target = nodes[source], nodes[destination]
    win.server_manager.manual_servers.extend((nodes["awg"], nodes["second-awg"]))
    win._refresh_server_list()
    current_key, target_key = server_identity(active), server_identity(target)
    win._save_selected_server_key(current_key)
    win.server_panel.set_selected_index(win.server_panel.index_for_identity(current_key))
    manager = win.connection_manager
    manager.state = state
    manager.is_connecting = state == CONNECTING
    # A connecting AWG adapter doesn't expose current_server until start returns.
    monkeypatch.setattr(manager.engine, "current_server", active if state == CONNECTED else None)
    manager._last_connected_server = active
    monkeypatch.setattr(manager, "awg_unavailable_reason", lambda: "")
    info, queue, check = Mock(), Mock(), Mock(return_value=False)
    monkeypatch.setattr(MessageBox, "information", info)
    monkeypatch.setattr(win, "_queue_awg_connection", queue)
    monkeypatch.setattr(win, "_ensure_backend", check)

    if path == "list":
        idx = win.server_panel.index_for_identity(target_key)
        win.server_panel.set_selected_index(idx)
        win._on_server_selected(idx)
    elif path == "tray":
        win.tray_manager._on_server_action_triggered(target)
    else:
        assert win.toggle_connection(True, target_identity=target_key) is False

    info.assert_called_once_with(win, tr("dlg.hotswap_unsupported_title"), tr("dlg.hotswap_awg_text"), theme=win.theme)
    queue.assert_not_called()
    check.assert_not_called()
    assert manager.state == state
    assert manager._last_connected_server is active
    assert win.settings["selected_server_key"] == win._selected_server_key == current_key
    assert win.server_panel.get_selected_index() == win.server_panel.index_for_identity(current_key)
    assert win.tray_manager._is_server_selected(active)
    assert not win.tray_manager._is_server_selected(target)


def test_awg_switch_clears_the_rejected_radio_when_active_is_hidden(main_win, monkeypatch):
    win = main_win
    active = server_from_awg(CONFIG)
    target = win.subscription_manager.subscriptions[0]["servers"][0]
    win.server_panel.refresh([win.server_manager.manual_servers[0], target])
    win.server_panel.set_selected_index(0)
    monkeypatch.setattr(win.connection_manager.engine, "current_server", active)
    win.connection_manager.state = CONNECTED
    win._save_selected_server_key(server_identity(active))
    monkeypatch.setattr(MessageBox, "information", Mock())
    monkeypatch.setattr(win, "toggle_connection", Mock(side_effect=AssertionError("unexpected reconnect")))

    win.server_panel._button_group.button(1).click()

    assert win.server_panel.get_selected_index() == -1
    assert win._selected_server_key == server_identity(active)
    assert win.tray_manager._is_server_selected(active)


@pytest.mark.parametrize("connected", [False, True])
def test_awg_same_server_or_fresh_connection_does_not_show_switch_dialog(main_win, monkeypatch, connected):
    win = main_win
    active = server_from_awg(CONFIG)
    other = server_from_awg(CONFIG.replace(":51820", ":51821"))
    win.server_manager.manual_servers.extend((active, other))
    win._refresh_server_list()
    monkeypatch.setattr(win.connection_manager.engine, "current_server", active)
    win.connection_manager.state = CONNECTED if connected else DISCONNECTED
    monkeypatch.setattr(win.connection_manager, "awg_unavailable_reason", lambda: "")
    info, queue = Mock(), Mock(return_value=True)
    monkeypatch.setattr(MessageBox, "information", info)
    monkeypatch.setattr(win, "_queue_awg_connection", queue)

    target = active if connected else other
    assert win.toggle_connection(True, target_identity=server_identity(target))
    assert queue.call_args.args[0] is target
    info.assert_not_called()


def test_awg_worker_rejection_restores_selection_and_shows_dialog(main_win, monkeypatch):
    win = main_win
    active, target = server_from_awg(CONFIG), win.server_manager.manual_servers[0]
    win.server_manager.manual_servers.append(active)
    win._refresh_server_list()
    win._save_selected_server_key(server_identity(target))
    manager = win.connection_manager
    monkeypatch.setattr(manager.engine, "current_server", active)
    manager.state = CONNECTED
    info = Mock()
    monkeypatch.setattr(MessageBox, "information", info)
    monkeypatch.setattr(manager, "disconnect", Mock(side_effect=AssertionError("unexpected disconnect")))

    assert not manager.toggle(target, True)
    QApplication.processEvents()

    info.assert_called_once()
    assert info.call_args.args[2] == tr("dlg.hotswap_awg_text")
    assert win._selected_server_key == server_identity(active)
    assert win.tray_manager._is_server_selected(active)
    assert manager.state == CONNECTED


def test_vpn_share_link_keeps_awg_import_path(main_win, monkeypatch):
    main_win.settings["amneziawg_beta_enabled"] = True
    store = Mock(return_value=True)
    monkeypatch.setattr(main_win.server_manager, "add_awg_server", store)
    assert main_win.import_from_text(_share_link())
    assert store.call_args.args[0].awg_config == server_from_awg(CONFIG).awg_config


def test_legacy_reconnect_does_not_grant_capabilities_to_retained_awg_engine(main_win, monkeypatch, tmp_path):
    awg = Mock(engine_type=EngineType.AMNEZIAWG)
    legacy = Mock(engine_type=EngineType.SINGBOX)
    legacy.find_binary.return_value = tmp_path / "sing-box"
    monkeypatch.setattr(main_win.connection_manager, "_engine", awg)
    ensure = Mock(return_value=True)
    grant = Mock(return_value=False)
    warning = Mock()
    monkeypatch.setattr(main_win, "_ensure_backend", ensure)
    monkeypatch.setattr("ui.main_window.get_engine", lambda engine_type: legacy)
    monkeypatch.setattr("utils.platform_utils.is_linux", lambda: True)
    monkeypatch.setattr("utils.platform_utils.is_windows", lambda: False)
    monkeypatch.setattr("utils.platform_utils.grant_tun_capabilities", grant)
    monkeypatch.setattr(MessageBox, "warning", warning)
    main_win.settings.update(tun_mode=True, kill_switch_enabled=False)
    main_win.toggle_connection(True)
    ensure.assert_called_once_with(legacy)
    grant.assert_called_once_with(legacy.find_binary.return_value, parent_window=main_win)
    awg.find_binary.assert_not_called()
    warning.assert_called_once()
