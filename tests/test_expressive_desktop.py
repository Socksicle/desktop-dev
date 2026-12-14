"""Offscreen behavior checks for desktop expressive controls and motion."""
import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest

from ui.hero_power_button import HeroPowerButton
from ui.experimental_power_button import ExperimentalPowerButton
from ui.taskbar_view import TaskbarView
from utils.theme import M3Theme


def test_reduced_motion_connect_and_cancel(qapp, monkeypatch):
    monkeypatch.setenv("SOCKSICLE_REDUCE_MOTION", "1")
    button = ExperimentalPowerButton(theme=M3Theme())
    button.setText("Connect")
    clicks = []
    button.clicked.connect(lambda: clicks.append(True))
    button.show()
    QTest.keyClick(button, Qt.Key_Space)
    assert clicks == [True]
    button.set_connecting(True)
    assert button.is_connecting()
    assert not button._spin_timer.isActive()
    button.set_connected(False)
    assert not button.is_connecting() and not button.is_connected()


def test_keyboard_nav_and_search_respect_reduced_motion(qapp, monkeypatch):
    monkeypatch.setenv("SOCKSICLE_REDUCE_MOTION", "1")
    theme = M3Theme()
    theme.experimental_ui = True
    toolbar = TaskbarView(theme=theme)
    chosen = []
    toolbar.tabChanged.connect(chosen.append)
    toolbar.show()
    tabs = toolbar.capsule._tabs
    assert all(tab.accessibleName() for tab in tabs)
    QTest.keyClick(tabs[1], Qt.Key_Space)
    assert chosen == [1]
    toolbar.set_search_open(True)
    assert toolbar.is_search_open()
    assert all(tab.isHidden() for tab in tabs)
    toolbar.set_search_open(False)
    assert all(not tab.isHidden() for tab in tabs)


@pytest.mark.parametrize("stored", [None, True])
def test_experiment_hidden_at_start_even_if_saved(main_win, stored):
    from ui.main_window import RoundedWindow

    # Start another window with isolated, controlled config to verify both cases.
    main_win.settings.pop("window_geometry", None)
    if stored is None:
        main_win.settings.pop("experimental_ui", None)
    else:
        main_win.settings["experimental_ui"] = stored
    main_win.server_manager.save_settings()
    win = RoundedWindow()
    try:
        assert win.settings.get("experimental_ui") is stored
        assert not win.theme.experimental_ui
        assert isinstance(win.screen_main.hero_btn, HeroPowerButton)
        win.screen_settings.open_section("appearance", "Appearance", animated=False)
        assert not hasattr(win.screen_settings, "sw_experimental_ui")
    finally:
        win.close()
        win.deleteLater()


def test_experiment_gate_does_not_replace_saved_window_geometry(main_win):
    from ui.main_window import RoundedWindow

    original = {"x": 12, "y": 14, "w": 510, "h": 590}
    main_win.settings["window_geometry"] = original.copy()
    main_win.settings["experimental_ui"] = True
    main_win.server_manager.save_settings()
    win = RoundedWindow()
    try:
        assert (win.x(), win.y(), win.width(), win.height()) == (12, 14, 510, 590)
        assert win.settings["window_geometry"] == original
        assert win.settings["experimental_ui"] is True
        assert not win.theme.experimental_ui
    finally:
        win.close()
        win.deleteLater()

def test_dashboard_has_no_summary_or_ip_even_with_saved_card_options(main_win, monkeypatch):
    from PySide6.QtWidgets import QLabel
    from ui.card_active_server import CardActiveServer
    from ui.bento_telemetry_card import BentoTelemetryCard
    from ui.main_window import RoundedWindow
    from utils.connection_manager import CONNECTED

    main_win.settings.update(show_active_server_card=True, show_ip_card=True)
    main_win.server_manager.save_settings()
    win = RoundedWindow()
    try:
        notifications = []
        monkeypatch.setattr(win.notification_manager, "notify_connected", lambda ip, **info: notifications.append((ip, info)))
        win.connection_manager.engine.current_server = main_win._current_servers()[0]
        win.connection_manager.state = CONNECTED
        win.on_status_changed("Started", False)
        win.connection_manager.geoInfoReady.emit({"ip": "203.0.113.24", "city": "Helsinki", "country": "Finland"})
        assert notifications[0][0] == "203.0.113.24"
        assert notifications[0][1]["location"] == "Helsinki, Finland"
        assert not win.screen_main.findChildren(CardActiveServer)
        assert not win.screen_main.findChildren(BentoTelemetryCard)
        assert not any("203.0.113.24" in label.text() for label in win.screen_main.findChildren(QLabel))
        win.screen_settings.open_section("appearance", "Appearance", animated=False)
        assert not hasattr(win.screen_settings, "sw_show_server_card")
        assert not hasattr(win.screen_settings, "sw_show_ip_card")
    finally:
        win.close()
        win.deleteLater()
