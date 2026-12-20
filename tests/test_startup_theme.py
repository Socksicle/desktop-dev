"""Linux startup keeps dynamic wallpaper work off the first paint path."""
import json
from pathlib import Path
import sys
from threading import get_ident
from unittest.mock import Mock

import pytest
from PySide6.QtCore import QEventLoop, QTimer
from PySide6.QtGui import QColor, QPalette

from ui.main_window import RoundedWindow
from ui.theme_transition import theme_tokens
from utils.theme import M3Theme

pytestmark = pytest.mark.skipif(not sys.platform.startswith("linux"), reason="Linux startup theme")


@pytest.fixture(autouse=True)
def _isolate_icons_and_version(monkeypatch, tmp_path):
    monkeypatch.setattr("utils.icons.get_config_dir", lambda: tmp_path)
    monkeypatch.setattr("ui.screen_about.get_real_core_engine", lambda _engine: "sing-box")


def _await_palette(win, start):
    loop = QEventLoop()
    received = []

    def on_palette(generation, target):
        received.append(generation)
        QTimer.singleShot(0, loop.quit)

    timeout = QTimer()
    timeout.setSingleShot(True)
    timeout.timeout.connect(loop.quit)
    win._themePaletteReady.connect(on_palette)
    try:
        start()
        timeout.start(2000)
        loop.exec()
        assert received, "palette worker did not complete"
    finally:
        timeout.stop()
        win._themePaletteReady.disconnect(on_palette)
    return received


def test_deferred_dynamic_uses_spec_fallback_without_discovering_desktop(monkeypatch):
    def unexpected(_theme):
        pytest.fail("first-paint or custom theme must not resolve the desktop")

    monkeypatch.setattr(M3Theme, "_get_linux_wallpaper_accent_color", unexpected)
    fast = M3Theme("dynamic", spec="2025", defer_dynamic=True)
    assert fast.preset_key == "dynamic"
    assert fast.spec == "2025"
    assert theme_tokens(fast) == theme_tokens(M3Theme("lavender", spec="2025"))
    assert theme_tokens(M3Theme("dynamic", defer_dynamic=True, cached_primary="not a color")) == theme_tokens(
        M3Theme("lavender")
    )
    assert theme_tokens(M3Theme("custom", seed="#236B58", defer_dynamic=True)) == theme_tokens(
        M3Theme("custom", seed="#236B58")
    )


@pytest.mark.parametrize("tray_only", [False, True])
def test_startup_applies_one_wallpaper_palette_off_the_gui_thread(main_win, qapp, monkeypatch, tray_only):
    threads = []
    accent = QColor("#236B58")

    def get_wallpaper(_theme):
        threads.append(get_ident())
        return accent, "tonal-spot", None

    monkeypatch.setattr(M3Theme, "_get_linux_wallpaper_accent_color", get_wallpaper)
    win = main_win
    qapp.processEvents()
    assert threads == []
    assert win.theme.primary == M3Theme("lavender").primary
    start = win.schedule_initial_theme if tray_only else win.show
    assert _await_palette(win, start) == [0]
    assert theme_tokens(win.theme) == theme_tokens(M3Theme("custom", seed=accent))
    assert qapp.palette().color(QPalette.ColorRole.Highlight) == QColor(win.theme.primary)
    assert win.isVisible() is not tray_only
    win.schedule_initial_theme()
    win.update()
    qapp.processEvents()
    assert len(threads) == 1 and threads[0] != get_ident()


def test_newer_selection_wins_before_queued_startup_palette(main_win, monkeypatch):
    def unexpected(_theme):
        pytest.fail("the stale startup request must not resolve the desktop")

    monkeypatch.setattr(M3Theme, "_get_linux_wallpaper_accent_color", unexpected)
    win = main_win

    def start():
        win.schedule_initial_theme()
        win._on_settings_theme_changed("coral")

    assert _await_palette(win, start) == [1]
    assert theme_tokens(win.theme) == theme_tokens(M3Theme("coral"))
    assert "theme_dynamic_color" not in win.settings


def test_cold_start_saves_color_and_warm_start_uses_it_until_wallpaper_changes(main_win, qapp, monkeypatch):
    accent = QColor("#236B58")
    searches = []

    def get_wallpaper(_theme):
        searches.append(accent.name())
        return QColor(accent), "tonal-spot", None

    monkeypatch.setattr(M3Theme, "_get_linux_wallpaper_accent_color", get_wallpaper)
    first = main_win
    settings_path = Path(first.server_manager.settings_file)
    first._geometry_save_timer.setInterval(0)
    _await_palette(first, first.schedule_initial_theme)
    qapp.processEvents()
    initial = first.theme.primary
    assert json.loads(settings_path.read_text(encoding="utf-8"))["theme_dynamic_color"] == initial

    accent = QColor("#B34923")
    second = RoundedWindow()
    try:
        assert second.theme.primary == initial
        assert searches == ["#236b58"]
        second._geometry_save_timer.setInterval(0)
        _await_palette(second, second.schedule_initial_theme)
        qapp.processEvents()
        assert theme_tokens(second.theme) == theme_tokens(M3Theme("custom", seed=accent))
        assert second.theme.primary != initial
        assert json.loads(settings_path.read_text(encoding="utf-8"))["theme_dynamic_color"] == second.theme.primary
        assert searches == ["#236b58", "#b34923"]
    finally:
        second.hide()
        second.deleteLater()


def test_unchanged_or_unavailable_wallpaper_does_not_save_and_keeps_good_color(main_win, qapp, monkeypatch):
    win = main_win
    accent = QColor("#236B58")
    expected = M3Theme("custom", seed=accent).primary
    win.settings["theme_dynamic_color"] = expected
    win._geometry_save_timer.stop()
    win._geometry_save_timer.setInterval(0)
    save = Mock()
    monkeypatch.setattr(win.server_manager, "save_settings", save)
    monkeypatch.setattr(M3Theme, "_get_linux_wallpaper_accent_color", lambda _: (accent, "tonal-spot", None))
    _await_palette(win, win.schedule_initial_theme)
    qapp.processEvents()
    save.assert_not_called()

    monkeypatch.setattr(M3Theme, "_get_linux_wallpaper_accent_color", lambda _: (None, "tonal-spot", None))
    monkeypatch.setattr(M3Theme, "_get_linux_portal_accent_color", lambda _: None)
    _await_palette(win, win._start_theme_palette)
    qapp.processEvents()
    assert win.theme.primary == expected
    assert win.settings["theme_dynamic_color"] == expected
    save.assert_not_called()
