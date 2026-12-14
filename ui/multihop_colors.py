"""Role-specific Material tones for the compact server rows."""

from functools import lru_cache

from PySide6.QtGui import QColor

from utils.hct import rgb_to_hct
from utils.theme import _palette_tone


def _hct(color: str) -> tuple[float, float, float]:
    rgb = QColor(color)
    return rgb_to_hct(rgb.red(), rgb.green(), rgb.blue())


_ENTRY_HUE, _, _ = _hct("#D0BCFE")
_EXIT_HUE, _EXIT_CHROMA, _EXIT_TONE = _hct("#94EBDC")
_HUE_OFFSET = _EXIT_HUE - _ENTRY_HUE


@lru_cache(maxsize=64)
def _exit_palette(primary: str, tertiary: str, tertiary_container: str) -> tuple[str, str]:
    hue, chroma, _ = _hct(primary)
    if chroma < 8:
        return tertiary, tertiary_container
    return (
        _palette_tone(hue + _HUE_OFFSET, _EXIT_CHROMA, _EXIT_TONE).name(),
        _palette_tone(hue + _HUE_OFFSET, _EXIT_CHROMA, 30).name(),
    )


def role_colors(theme, role: str) -> tuple[QColor, QColor]:
    if theme.preset_key == "lavender":
        pair = ("#D0BCFE", "#4F3D71") if role == "entry" else ("#94EBDC", "#23473F")
    elif role == "entry":
        pair = theme.primary, theme.primary_container
    else:
        pair = _exit_palette(theme.primary, theme.tertiary, theme.tertiary_container)
    return QColor(pair[0]), QColor(pair[1])
