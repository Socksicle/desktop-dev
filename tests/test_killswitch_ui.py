from unittest.mock import Mock

from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QLabel

from ui.main_window import MessageBox
from ui.screen_settings import SettingsScreen
from utils.i18n import tr
from utils.theme import M3Theme


def test_kill_switch_does_not_inherit_removed_setting(qapp):
    screen = SettingsScreen({"killswitch": True, "tun_mode": False}, M3Theme())
    screen.open_section("tunnel", tr("set.hub_tunnel"), animated=False)
    assert screen.sw_kill_switch is None

    screen.show_legacy_kill_switch_warning()
    screen.hub_row_experiments.clicked.emit()
    assert screen.card_experiments.isAncestorOf(screen.sw_kill_switch)
    assert screen.card_experiments.isAncestorOf(screen.btn_kill_switch_recovery)
    assert screen.card_experiments.isAncestorOf(screen.lbl_legacy_kill_switch)
    assert not screen.lbl_legacy_kill_switch.isHidden()
    assert [lbl.text() for lbl in screen.findChildren(QLabel)].count(tr("killswitch.title")) == 1

    assert not screen.sw_kill_switch.isChecked()
    assert not screen.sw_kill_switch.isEnabled()
    assert not screen.btn_kill_switch_recovery.isHidden()

    screen.set_tun_mode(True)
    assert screen.sw_kill_switch.isEnabled()


def test_recovery_button_keyboard_activation_still_requires_confirmation(main_win, monkeypatch):
    screen = main_win.screen_settings
    screen.open_section("experiments", tr("set.hub_experiments"), animated=False)
    button = screen.btn_kill_switch_recovery
    question = Mock(side_effect=[MessageBox.No, MessageBox.Yes])
    release = Mock()
    monkeypatch.setattr(MessageBox, "question", question)
    monkeypatch.setattr(main_win.connection_manager, "disable_kill_switch_async", release)

    QTest.keyClick(button, Qt.Key.Key_Space)
    assert question.call_args.args[2] == tr("killswitch.recovery_confirm")
    assert question.call_args.args[-1] == MessageBox.No
    release.assert_not_called()
    assert button.isEnabled()

    QTest.keyClick(button, Qt.Key.Key_Space)
    release.assert_called_once_with()
    assert not button.isEnabled()
    main_win.connection_manager.killSwitchDisabled.emit(False)
    assert button.isEnabled()


def test_kill_switch_does_not_enable_during_queued_connect(main_win, monkeypatch):
    main_win.settings["tun_mode"] = True
    main_win._connect_jobs_pending = 1
    warning = Mock()
    monkeypatch.setattr(MessageBox, "warning", warning)
    main_win._on_kill_switch_requested(True)
    assert main_win.settings["kill_switch_enabled"] is False
    assert warning.call_args.args[2] == tr("killswitch.disconnect_first")


def test_kill_switch_disable_persists_only_after_success(main_win, monkeypatch):
    main_win.settings.update(tun_mode=True, kill_switch_enabled=True)
    release = Mock()
    save = Mock()
    monkeypatch.setattr(main_win.connection_manager, "disable_kill_switch_async", release)
    monkeypatch.setattr(main_win.server_manager, "save_settings", save)
    screen = main_win.screen_settings
    screen.open_section("experiments", tr("set.hub_experiments"), animated=False)

    screen.killSwitchRequested.emit(False)
    release.assert_called_once_with()
    save.assert_not_called()
    assert screen.sw_kill_switch.isChecked()
    assert not screen.sw_kill_switch.isEnabled()

    main_win.connection_manager.killSwitchDisabled.emit(False)
    save.assert_not_called()
    assert screen.sw_kill_switch.isChecked()
    assert screen.sw_kill_switch.isEnabled()

    screen.killSwitchRequested.emit(False)
    main_win.connection_manager.killSwitchDisabled.emit(True)
    save.assert_called_once_with()
    assert not screen.sw_kill_switch.isChecked()
    assert not screen.btn_kill_switch_recovery.isHidden()


def test_kill_switch_failure_is_presentation_only(main_win, monkeypatch):
    stop = Mock()
    warning = Mock()
    monkeypatch.setattr(main_win.connection_manager, "disconnect", stop)
    monkeypatch.setattr(MessageBox, "warning", warning)

    main_win.connection_manager.killSwitchFailed.emit("rule rejected")

    stop.assert_not_called()
    assert "rule rejected" in warning.call_args.args[2]


def test_guarded_wake_waits_for_teardown_before_scheduling_reconnect(main_win, qapp, monkeypatch):
    from utils.connection_manager import CONNECTED, DISCONNECTED
    from utils.server_model import server_identity

    manager = main_win.connection_manager
    manager.kill_switch_enabled = True
    manager.state = CONNECTED
    active = main_win._current_servers()[0]
    monkeypatch.setattr(manager.engine, "current_server", active)
    sync_stop = Mock()
    async_stop = Mock()
    monkeypatch.setattr(manager, "disconnect", sync_stop)
    monkeypatch.setattr(manager, "disconnect_async", async_stop)
    reconnect = Mock()
    monkeypatch.setattr(main_win, "toggle_connection", reconnect)

    main_win.reconnect_after_resume()
    main_win.reconnect_after_resume()

    sync_stop.assert_not_called()
    async_stop.assert_called_once()
    request = async_stop.call_args.kwargs
    assert request["preserve_kill_switch"] is True
    assert not main_win._wake_reconnect_timer.isActive()
    assert not request["cancel_event"].is_set()
    reconnect.assert_not_called()

    manager.state = DISCONNECTED
    request["finished"].emit(request["cancel_event"], True)
    qapp.processEvents()
    assert main_win._wake_reconnect_timer.isActive()
    main_win._reconnect_after_wake()
    reconnect.assert_called_once_with(True, target_identity=server_identity(active))


def test_guarded_wake_ignores_late_completion_after_manual_cancel(main_win, qapp, monkeypatch):
    from utils.connection_manager import CONNECTED

    manager = main_win.connection_manager
    manager.kill_switch_enabled = True
    manager.state = CONNECTED
    monkeypatch.setattr(manager.engine, "current_server", main_win._current_servers()[0])
    async_stop = Mock()
    monkeypatch.setattr(manager, "disconnect_async", async_stop)

    main_win.reconnect_after_resume()
    request = async_stop.call_args.kwargs
    main_win._cancel_wake_reconnect()
    assert request["cancel_event"].is_set()
    request["finished"].emit(request["cancel_event"], True)
    qapp.processEvents()

    assert not main_win._wake_reconnect_timer.isActive()
    assert main_win._wake_reconnect_key is None
