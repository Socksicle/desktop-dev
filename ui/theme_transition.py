import logging

from PySide6.QtCore import QEasingCurve, QEvent, Property, QPropertyAnimation, QRunnable, Qt
from PySide6.QtGui import QColor, QPainter, QPixmap
from PySide6.QtWidgets import QWidget

from utils.hct import _linearize, _delinearize
from utils.theme import M3Theme

log = logging.getLogger(__name__)

THEME_FADE_MS = 220

THEME_COLOR_KEYS = (
    "primary",
    "on_primary",
    "primary_container",
    "on_primary_container",
    "inverse_primary",
    "secondary",
    "on_secondary",
    "secondary_container",
    "on_secondary_container",
    "tertiary",
    "on_tertiary",
    "tertiary_container",
    "on_tertiary_container",
    "surface",
    "surface_dim",
    "surface_bright",
    "surface_container_lowest",
    "surface_container_low",
    "surface_container",
    "surface_container_high",
    "surface_container_highest",
    "surface_variant",
    "surface_elevated",
    "on_surface",
    "on_surface_variant",
    "inverse_surface",
    "inverse_on_surface",
    "outline",
    "outline_variant",
    "error",
    "on_error",
    "error_container",
    "on_error_container",
    "success",
    "on_success",
    "success_container",
    "on_success_container",
    "warning",
    "on_warning",
    "warning_container",
    "on_warning_container",
    "scrim",
    "shadow",
)


def lerp_color_hex(a_hex: str, b_hex: str, t: float) -> str:
    t = max(0.0, min(1.0, t))
    ca, cb = QColor(a_hex), QColor(b_hex)
    if not ca.isValid() or not cb.isValid():
        return b_hex
    # Linear light (gamma-corrected) interpolation prevents muddy/gray midpoints
    ra_lin = _linearize(ca.red())
    ga_lin = _linearize(ca.green())
    ba_lin = _linearize(ca.blue())

    rb_lin = _linearize(cb.red())
    gb_lin = _linearize(cb.green())
    bb_lin = _linearize(cb.blue())

    r = _delinearize(ra_lin + (rb_lin - ra_lin) * t)
    g = _delinearize(ga_lin + (gb_lin - ga_lin) * t)
    b = _delinearize(ba_lin + (bb_lin - ba_lin) * t)
    return QColor(r, g, b).name()


def theme_tokens(theme) -> dict:
    return {
        k: v for k in THEME_COLOR_KEYS
        if isinstance((v := getattr(theme, k, None)), str)
    }


def apply_theme_tokens(theme, tokens: dict) -> None:
    for k, v in tokens.items():
        if k in THEME_COLOR_KEYS:
            setattr(theme, k, v)


def lerp_theme_tokens(start: dict, end: dict, t: float) -> dict:
    out = {}
    for k in set(start) | set(end):
        if k in start and k in end:
            out[k] = lerp_color_hex(start[k], end[k], t)
        elif k in end:
            out[k] = end[k]
        else:
            out[k] = start[k]
    return out


class ThemePaletteJob(QRunnable):
    """Build the target palette without waiting in the GUI event loop."""

    def __init__(self, generation: int, preset: str, seed, spec: str, ready, *, cached_primary=None):
        super().__init__()
        self._generation = generation
        self._preset = preset
        self._seed = seed
        self._spec = spec
        self._ready = ready
        self._cached_primary = cached_primary

    def run(self):
        try:
            target = M3Theme(preset_key=self._preset, seed=self._seed, spec=self._spec,
                             cached_primary=self._cached_primary)
        except Exception:
            log.exception("Could not calculate theme palette")
            return
        try:
            self._ready.emit(self._generation, target)
        except RuntimeError:
            pass  # The window may have been destroyed during shutdown.


class ThemeSnapshotFade(QWidget):
    """Blend two fixed frames; no child restyling or layout work on ticks."""

    def __init__(self, host):
        super().__init__(host)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WA_OpaquePaintEvent)
        self._old = QPixmap()
        self._new = QPixmap()
        self._opacity = 0.0
        self._animation = QPropertyAnimation(self, b"oldOpacity", self)
        self._animation.setDuration(THEME_FADE_MS)
        self._animation.setEasingCurve(QEasingCurve.Type.InOutCubic)
        self._animation.setStartValue(1.0)
        self._animation.setEndValue(0.0)
        self._animation.finished.connect(self.stop)
        host.installEventFilter(self)
        self.hide()

    def _get_opacity(self):
        return self._opacity

    def _set_opacity(self, value):
        self._opacity = value
        self.update()

    oldOpacity = Property(float, _get_opacity, _set_opacity)

    def capture(self):
        # If interrupted, start the next fade from what is currently visible.
        return self.grab() if self.isVisible() else self.parentWidget().grab()

    def play(self, previous: QPixmap):
        self.stop()
        host = self.parentWidget()
        if previous.isNull() or not host.isVisible():
            return
        current = host.grab()
        if current.isNull() or previous.size() != current.size():
            return
        self._old, self._new = previous, current
        self.setGeometry(host.rect())
        self._set_opacity(1.0)
        self.show()
        self.raise_()
        self._animation.start()

    def stop(self):
        self._animation.stop()
        self.hide()
        self._old = QPixmap()
        self._new = QPixmap()

    def eventFilter(self, watched, event):
        if watched is self.parentWidget() and event.type() in (QEvent.Resize, QEvent.Hide):
            self.stop()
        return False

    def paintEvent(self, _event):
        if not self._new.isNull():
            painter = QPainter(self)
            painter.drawPixmap(0, 0, self._new)
            painter.setOpacity(self._opacity)
            painter.drawPixmap(0, 0, self._old)
