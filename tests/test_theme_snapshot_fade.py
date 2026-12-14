"""Theme switching avoids restyling the native widget tree at every frame."""

from unittest import mock

import pytest
from PySide6.QtCore import QEventLoop, QTimer, Qt
from utils.theme import M3Theme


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
        transition = win._theme_transition
        assert transition.testAttribute(Qt.WA_TransparentForMouseEvents)
        animation = transition._animation
        animation.setCurrentTime(animation.duration() // 2)
        assert style.call_count == 1
        win.resize(win.width() + 10, win.height())
        assert transition.isHidden()
    win.hide()
    assert win._theme_transition.isHidden()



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
