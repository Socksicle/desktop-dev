"""Theme switching avoids restyling the native widget tree at every frame."""

from unittest import mock

import pytest
from PySide6.QtCore import QEventLoop, QPoint, QTimer, Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QToolTip, QWidget

from ui.theme_transition import ThemeSnapshotFade
from utils.theme import M3Theme


def test_snapshot_interruption_blends_current_frame(qapp):
    host = QWidget()
    host.resize(120, 80)
    host.setStyleSheet("background: #ff0000")
    host.show()
    fade = ThemeSnapshotFade(host)
    previous = fade.capture()
    host.setStyleSheet("background: #0000ff")
    fade.play(previous)
    fade._animation.setCurrentTime(fade._animation.duration() // 2)
    assert fade.isVisible()
    assert fade.testAttribute(Qt.WA_TransparentForMouseEvents)
    midpoint = fade.capture().toImage().pixelColor(60, 40)
    assert midpoint.red() in (127, 128) and midpoint.blue() in (127, 128)
    host.resize(100, 100)
    assert fade.isHidden() and fade._old.isNull() and fade._new.isNull()
    host.close()


@pytest.mark.parametrize("reduced", [False, True])
def test_one_style_pass_per_latest_palette_only(main_win, qapp, monkeypatch, reduced):
    win = main_win
    win.show()
    qapp.processEvents()
    win._theme_request_generation = 3
    monkeypatch.setattr("ui.main_window.motion_enabled", lambda _: not reduced)
    style = mock.Mock(wraps=win.apply_theme_styles)
    monkeypatch.setattr(win, "apply_theme_styles", style)
    stale = M3Theme("coral")
    latest = M3Theme("ocean")
    win._apply_theme_palette(2, stale)
    assert win.theme.preset_key != "coral"
    assert not style.called
    win._apply_theme_palette(3, latest)
    assert win.theme.primary == latest.primary
    style.assert_called_once_with(refresh=False, visible_only=True)
    assert win._theme_transition.isVisible() is not reduced
    if not reduced:
        win._theme_transition._animation.setCurrentTime(70)
        win._theme_transition._animation.setCurrentTime(120)
        assert style.call_count == 1
        assert win._theme_transition.capture().toImage().pixelColor(200, 30) != QColor()
    win.hide()
    assert win._theme_transition.isHidden()



def test_qt_tooltip_remains_dark_without_global_stylesheet_change(qapp):
    host = QWidget()
    host.resize(300, 140)
    host.show()
    qapp.processEvents()
    old_stylesheet, old_palette = qapp.styleSheet(), QToolTip.palette()
    themes = [M3Theme("ocean"), M3Theme("emerald")]
    assert themes[0].get_tooltip_style() == themes[1].get_tooltip_style()
    qapp.setStyleSheet(themes[0].get_tooltip_style())
    try:
        for i, theme in enumerate(themes):
            theme.apply_tooltip_palette()
            QToolTip.showText(host.mapToGlobal(QPoint(15, 15 + i * 18)), f"Theme {i}", host)
            tip = next(w for w in qapp.allWidgets() if w.objectName() == "qtooltip_label")
            bg = tip.grab().toImage().pixelColor(4, tip.height() // 2)
            assert bg.name() == "#36343b"
    finally:
        QToolTip.hideText()
        QToolTip.setPalette(old_palette)
        qapp.setStyleSheet(old_stylesheet)
        host.close()


def test_async_rapid_selection_commits_last_color(main_win, qapp, monkeypatch):
    win = main_win
    win.show()
    qapp.processEvents()
    targets = {key: M3Theme(key) for key in ("ocean", "coral", "emerald")}
    monkeypatch.setattr("ui.theme_transition.M3Theme", lambda preset_key, **_kw: targets[preset_key])
    loop = QEventLoop()
    committed = []
    real = win.apply_theme_styles

    def track(*args, **kwargs):
        committed.append(win.theme.preset_key)
        return real(*args, **kwargs)

    monkeypatch.setattr(win, "apply_theme_styles", track)
    win._themePaletteReady.connect(lambda _gen, probe: loop.quit() if probe.preset_key == "emerald" else None)
    for key in targets:
        win._on_settings_theme_changed(key)
    QTimer.singleShot(2000, loop.quit)
    loop.exec()
    assert committed == ["emerald"]
    assert win.theme.primary == targets["emerald"].primary
