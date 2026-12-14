from PySide6.QtWidgets import QAbstractButton
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve, Property, QRectF, QPointF, QTimer
from PySide6.QtGui import QPainter, QColor, QBrush, QPen


from .anim_utils import motion_enabled


class ExperimentalPowerButton(QAbstractButton):
    # Expressive primary action with a stable hit area and a tonal shape morph.

    def __init__(self, parent=None, theme=None):
        super().__init__(parent)
        self.theme = theme
        self._is_connected = False
        self._is_connecting = False
        self._spin_angle = 0.0
        self._m3_phase = 0.0
        self._m3_base_rot = -90.0
        self._settle_start_angle = -90.0
        self._settle_start_sweep = 90.0
        self._disconnect_start_angle = -180.0
        self._progress = 0.0  # 0.0 = Disconnected, 1.0 = Connected

        self._color_accent = QColor("#D0BCFF")
        self._color_on_accent = QColor("#381E72")
        self._color_container = QColor("#354479")
        self._color_on_container = QColor("#DCE1FF")

        self.setMinimumSize(118, 49)
        self.setMaximumSize(148, 49)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setAttribute(Qt.WA_Hover)

        self._anim = QPropertyAnimation(self, b"progress")
        self._anim.setDuration(340)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)

        self._spin_timer = QTimer(self)
        self._spin_timer.setTimerType(Qt.PreciseTimer)
        self._spin_timer.setInterval(16)
        self._spin_timer.timeout.connect(self._on_spin_tick)

        if theme:
            self.apply_theme(theme)

    def _on_spin_tick(self):
        # Decreasing angle: Qt arcs run counter-clockwise, so this spins
        # the connecting arc clockwise (to the right).
        self._spin_angle = (self._spin_angle - 4.0) % 360.0
        prev_phase = self._m3_phase
        self._m3_phase = (self._m3_phase + 0.012) % 1.0
        if self._m3_phase < prev_phase:
            # Advance base offset by 245 deg on wrap so the M3 arc stays continuous.
            self._m3_base_rot = (self._m3_base_rot - 245.0) % 360.0
        self.update()

    def _connecting_m3_arc(self) -> tuple[float, float]:
        """Return (start_deg, sweep_deg) for a single M3 stretchy indeterminate arc."""
        t = self._m3_phase
        if t < 0.5:
            k = t * 2.0
            ease = k * k * (3.0 - 2.0 * k)
            head = ease * 245.0
            tail = 0.0
        else:
            k = (t - 0.5) * 2.0
            ease = k * k * (3.0 - 2.0 * k)
            head = 245.0
            tail = ease * 245.0
        sweep_deg = 25.0 + (head - tail)
        start_deg = self._m3_base_rot + self._spin_angle - tail
        return start_deg, sweep_deg

    def _ring_frame(self, progress: float) -> tuple:
        """Rotation and arc length of the single settling arc as it closes to 360 deg."""
        join_frac = min(1.0, max(0.0, (progress - 0.4) / 0.6))
        rot_deg = self._settle_start_angle - join_frac * 90.0
        arc_len = self._settle_start_sweep + (360.0 - self._settle_start_sweep) * join_frac
        return rot_deg, arc_len

    def _disconnect_ring_frame(self, progress: float) -> tuple:
        """Rotation and arc length of the single dissolving arc during turn-off."""
        t = 1.0 - max(0.0, min(1.0, progress))
        rot_deg = self._disconnect_start_angle - t * 90.0
        arc_len = max(40.0, 260.0 - 220.0 * min(1.0, t * 1.2))
        return rot_deg, arc_len

    def get_progress(self) -> float:
        return self._progress

    def set_progress(self, val: float):
        self._progress = max(0.0, min(1.0, float(val)))
        self.update()

    progress = Property(float, get_progress, set_progress)

    def apply_theme(self, theme):
        self.theme = theme
        self._color_accent = QColor(getattr(theme, "primary", "#D0BCFF"))
        self._color_on_accent = QColor(getattr(theme, "on_primary", "#381E72"))
        raw_container = QColor(getattr(theme, "secondary_container", "#354479"))
        if getattr(theme, "is_dark", True):
            self._color_container = self._blend_color(raw_container, self._color_accent, 0.18)
        else:
            self._color_container = raw_container
        self._color_on_container = QColor(getattr(theme, "on_secondary_container", "#DCE1FF"))
        self.update()

    def is_connected(self) -> bool:
        return self._is_connected

    def is_connecting(self) -> bool:
        return self._is_connecting

    def set_connecting(self, connecting: bool):
        if self._is_connecting == connecting:
            return
        self._is_connecting = connecting
        if connecting:
            self._is_connected = False
            self._anim.stop()
            self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            self._anim.setDuration(240)
            self._anim.setStartValue(self._progress)
            self._anim.setEndValue(0.4)
            if motion_enabled(self):
                self._anim.start()
                if self.isVisible():
                    self._spin_timer.start()
            else:
                self.set_progress(0.4)
        else:
            start_deg, sweep_deg = self._connecting_m3_arc()
            self._settle_start_angle = start_deg
            self._settle_start_sweep = sweep_deg
            self._spin_timer.stop()
            self.update()

    def set_connected(self, connected: bool, animated: bool = True):
        if self._is_connecting:
            self.set_connecting(False)
        target = 1.0 if connected else 0.0
        if self._is_connected == connected and abs(self._progress - target) < 0.001:
            return
        self._is_connected = connected

        if not animated or not motion_enabled(self):
            self._anim.stop()
            self.set_progress(target)
            return

        if not connected:
            self._disconnect_start_angle = self._settle_start_angle - 90.0

        self._anim.stop()
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.setDuration(340 if connected else 320)
        self._anim.setStartValue(self._progress)
        self._anim.setEndValue(target)
        self._anim.start()

    def toggle(self, animated: bool = True):
        self.set_connected(not self._is_connected, animated=animated)

    def showEvent(self, event):
        super().showEvent(event)
        if self._is_connecting and motion_enabled(self):
            self._spin_timer.start()

    def hideEvent(self, event):
        self._spin_timer.stop()
        super().hideEvent(event)

    def _blend_color(self, c1: QColor, c2: QColor, factor: float) -> QColor:
        f = max(0.0, min(1.0, factor))
        r = int(c1.red() + (c2.red() - c1.red()) * f)
        g = int(c1.green() + (c2.green() - c1.green()) * f)
        b = int(c1.blue() + (c2.blue() - c1.blue()) * f)
        a = int(c1.alpha() + (c2.alpha() - c1.alpha()) * f)
        return QColor(r, g, b, a)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        p = self._progress
        inset = 5.0 + (1.0 if self.isDown() else 0.0)
        body = QRectF(self.rect()).adjusted(inset, inset, -inset, -inset)
        radius = 17.0 - 6.0 * p
        fg = self._blend_color(self._color_on_accent, self._color_on_container, p)
        fill = self._blend_color(self._color_accent, self._color_container, p)
        if self.underMouse() or self.isDown():
            fill = self._blend_color(fill, fg, 0.14 if self.isDown() else 0.08)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(fill))
        painter.drawRoundedRect(body, radius, radius)
        if self.hasFocus():
            painter.setBrush(Qt.NoBrush)
            painter.setPen(QPen(self._color_accent, 2.0))
            painter.drawRoundedRect(body.adjusted(-3, -3, 3, 3), radius + 3, radius + 3)

        icon_x = body.left() + 16.0
        icon_y = body.center().y()
        disc = QRectF(icon_x - 12.0, icon_y - 12.0, 24.0, 24.0)
        self._draw_power_icon(painter, icon_x, icon_y, fg)

        if self._is_connecting or 0.01 < p < 0.99:
            if self._is_connecting:
                start, sweep = self._connecting_m3_arc()
            elif self._is_connected:
                start, sweep = self._ring_frame(p)
            else:
                start, sweep = self._disconnect_ring_frame(p)
            arc_color = QColor(fg)
            if not self._is_connecting:
                arc_color.setAlphaF(min(1.0, (1.0 - p) * 2 if self._is_connected else p * 2))
            arc_pen = QPen(arc_color, 2.0)
            arc_pen.setCapStyle(Qt.RoundCap)
            painter.setPen(arc_pen)
            painter.setBrush(Qt.NoBrush)
            painter.drawArc(disc.adjusted(1.5, 1.5, -1.5, -1.5), int(start * 16), -int(sweep * 16))

        label = self.font()
        label.setPixelSize(13)
        label.setWeight(label.Weight.DemiBold)
        painter.setFont(label)
        painter.setPen(fg)
        text_rect = body.adjusted(30, 0, -8, 0)
        text = painter.fontMetrics().elidedText(self.text(), Qt.ElideRight, int(text_rect.width()))
        painter.drawText(text_rect, Qt.AlignVCenter | Qt.AlignLeft, text)

    @staticmethod
    def _draw_power_icon(painter, x, y, color):
        pen = QPen(color, 2.0)
        pen.setCapStyle(Qt.RoundCap)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawArc(QRectF(x - 7, y - 7, 14, 14), 60 * 16, -300 * 16)
        painter.drawLine(QPointF(x, y - 9), QPointF(x, y - 1))
