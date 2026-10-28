import pytest
from PySide6.QtGui import QIcon, QImage
from PySide6.QtCore import Qt

from utils.icons import app_icon, _tint_app_icon_svg, clear_cache
from utils.theme import M3Theme
from ui.tray_manager import TrayManager
import utils.twinsock as tw


def test_tint_app_icon_svg_with_new_colors():
    sample_svg = """<svg viewBox="0 0 128 128">
  <path d="M0 0" fill="#6750A4"/>
  <path d="M1 1" fill="#4B3FA3"/>
</svg>"""
    tinted = _tint_app_icon_svg(sample_svg, "#112233", "#445566")
    assert 'fill="#112233"' in tinted
    assert 'fill="#445566"' in tinted
    assert "#6750A4" not in tinted
    assert "#4B3FA3" not in tinted


def test_tint_app_icon_svg_with_legacy_colors():
    sample_svg = """<svg viewBox="0 0 128 128">
  <path d="M0 0" fill="#4b3fa3"/>
  <path d="M1 1" fill="#352c83"/>
</svg>"""
    tinted = _tint_app_icon_svg(sample_svg, "#112233", "#445566")
    assert 'fill="#112233"' in tinted
    assert 'fill="#445566"' in tinted
    assert "#4b3fa3" not in tinted
    assert "#352c83" not in tinted


def test_tint_app_icon_svg_fallback():
    sample_svg = """<svg viewBox="0 0 128 128">
  <path d="M0 0" fill="#AABBCC"/>
  <path d="M1 1" fill="#DDEEFF"/>
</svg>"""
    tinted = _tint_app_icon_svg(sample_svg, "#112233", "#445566")
    assert "#112233" in tinted
    assert "#445566" in tinted


def test_app_icon_renders_valid_pixmaps_for_all_presets(qapp):
    clear_cache()
    for preset in ("lavender", "ocean", "emerald", "coral", "amoled"):
        theme = M3Theme(preset_key=preset)
        ic = app_icon(theme)
        assert isinstance(ic, QIcon)
        assert not ic.isNull()

        for size in (16, 24, 32, 64):
            pm = ic.pixmap(size, size)
            assert not pm.isNull()
            assert pm.width() == size
            assert pm.height() == size


def test_app_icon_colors_differ_between_themes(qapp):
    clear_cache()
    ic_emerald = app_icon(M3Theme(preset_key="emerald"))
    ic_coral = app_icon(M3Theme(preset_key="coral"))

    img_emerald = ic_emerald.pixmap(32, 32).toImage()
    img_coral = ic_coral.pixmap(32, 32).toImage()

    # Compare non-transparent pixel samples
    colors_differ = False
    for y in range(img_emerald.height()):
        for x in range(img_emerald.width()):
            c_e = img_emerald.pixelColor(x, y)
            c_c = img_coral.pixelColor(x, y)
            if c_e.alpha() > 100 and c_c.alpha() > 100:
                if (c_e.red(), c_e.green(), c_e.blue()) != (c_c.red(), c_c.green(), c_c.blue()):
                    colors_differ = True
                    break
        if colors_differ:
            break

    assert colors_differ, "Emerald and Coral themed icons should have distinct colors"


def test_tray_manager_updates_icon_on_theme_change(qapp):
    clear_cache()
    theme_a = M3Theme(preset_key="ocean")
    theme_b = M3Theme(preset_key="coral")

    tray = TrayManager(theme_a, "icon.svg")
    assert tray._current_icon is not None
    assert not tray._current_icon.isNull()
    icon_a = tray._current_icon

    tray.apply_theme(theme_b)
    assert tray._current_icon is not None
    assert not tray._current_icon.isNull()
    # The new theme should produce a different QIcon
    assert tray._current_icon is not icon_a


def test_main_window_app_icon_updates(qapp, monkeypatch, tmp_path):
    from ui.main_window import RoundedWindow

    monkeypatch.setattr("utils.server_manager.get_config_dir", lambda: tmp_path)
    monkeypatch.setattr("utils.subscription_store.get_config_dir", lambda: tmp_path)
    monkeypatch.setattr("utils.platform_utils.get_config_dir", lambda: tmp_path)
    tw._reset()

    win = RoundedWindow()
    assert not win.windowIcon().isNull()
    initial_icon = win.windowIcon()

    win.theme = M3Theme(preset_key="emerald")
    win._update_app_icon()
    new_icon = win.windowIcon()
    assert not new_icon.isNull()


def test_launcher_foreground_matches_new_icon(qapp):
    clear_cache()
    from utils.icons import pixmap
    from utils.platform_utils import get_app_dir

    svg_path = get_app_dir() / "assets" / "icons" / "launcher_foreground.svg"
    assert svg_path.is_file()
    content = svg_path.read_text(encoding="utf-8")

    # Contains path data from the new faceted icon
    assert "M34 10 L78 21" in content
    assert "M112 54 L55 54" in content
    assert "currentColor" in content

    # Renders into pixmap cleanly
    pm = pixmap("launcher_foreground", "#D0BCFF", 64)
    assert pm is not None
    assert not pm.isNull()
    assert pm.width() // int(pm.devicePixelRatio()) == 64


def test_icon_ico_loads_and_has_all_sizes(qapp):
    from pathlib import Path
    from PIL import Image

    ico_path = Path(__file__).resolve().parent.parent / "icon.ico"
    assert ico_path.is_file(), "icon.ico must exist"

    im = Image.open(str(ico_path))
    assert im.format == "ICO"
    assert hasattr(im, "ico")
    frame_sizes = {e.dim for e in im.ico.entry}

    # Must contain standard Windows application icon resolutions
    for expected in [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]:
        assert expected in frame_sizes, f"Frame {expected} missing from icon.ico"

    # Must be valid for QIcon
    ic = QIcon(str(ico_path))
    assert not ic.isNull()
    for s in (16, 32, 48, 64, 128, 256):
        pm = ic.pixmap(s, s)
        assert not pm.isNull()
        assert pm.width() == s and pm.height() == s


