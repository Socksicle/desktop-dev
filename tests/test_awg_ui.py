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


def test_picker_reads_local_conf(main_win, tmp_path, monkeypatch):
    main_win.settings["amneziawg_beta_enabled"] = True
    profile_file = tmp_path / "example.conf"
    profile_file.write_text(CONFIG, encoding="utf-8")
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
