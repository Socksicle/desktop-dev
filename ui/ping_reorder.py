"""Paint-only FLIP transition for the rows the real viewport has materialized."""

from dataclasses import dataclass
from math import exp

from PySide6.QtCore import QElapsedTimer, QEvent, QPoint, QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QContextMenuEvent, QPainter, QPixmap, QRegion
from PySide6.QtWidgets import QApplication, QWidget

from utils.server_model import server_identity
from .animated_radio_button import is_multihop_gesture


def row_identity(item):
    # A provider can repeat a configuration. Disambiguate collisions by the
    # surviving model object rather than ever merging two rows into one sprite.
    return (server_identity(item.server), id(item.server))


@dataclass
class _Row:
    item: QWidget
    pixmap: QPixmap
    x: float
    y: float
    target: float
    band: QRectF
    velocity: float

    def rect(self):
        return QRectF(self.x, self.y, self.item.width(), self.item.height())


class PingReorder(QWidget):
    """Retained, bounded sprites above the committed list; no per-frame Qt layout."""

    def __init__(self, viewport):
        super().__init__(viewport)
        self._rows = {}
        self._bands = []
        self._background = QColor()
        self._pressed = None
        self._clock = QElapsedTimer()
        self._timer = QTimer(self)
        self._timer.setInterval(16)
        self._timer.timeout.connect(self._step)
        self.setMouseTracking(True)
        self.hide()

    def cancel(self):
        if not self._rows:
            return
        self._timer.stop()
        self._pressed = None
        self._rows.clear()
        self._bands.clear()
        self.hide()
        QApplication.instance().removeEventFilter(self)

    def positions(self):
        return {key: (row.y, row.velocity) for key, row in self._rows.items()}

    def play(self, entries, background):
        if not entries:
            self.cancel()
            return
        was_active = bool(self._rows)
        self._rows = {}
        self._background = QColor(background)
        self.setGeometry(self.parentWidget().rect())
        painted = QRegion()
        bands = {}
        for item, x, y, target, velocity, band in entries:
            key = row_identity(item)
            # Render without the default QWidget background.
            scale = item.devicePixelRatioF()
            pm = QPixmap(item.size() * scale)
            pm.setDevicePixelRatio(scale)
            pm.fill(Qt.transparent)
            item.render(pm, QPoint(), QRegion(), QWidget.RenderFlag.DrawChildren)
            self._rows[key] = _Row(item, pm, x, y, target, QRectF(band), velocity)
            bands[tuple(band.getRect())] = band
        self._bands = list(bands.values())
        for band in self._bands:
            painted = painted.united(QRegion(band))
        self.setMask(painted)
        self.raise_()
        self.show()
        if not was_active:
            QApplication.instance().installEventFilter(self)
        self._clock.start()
        self._timer.start()
        self.update()

    def update_item(self, item):
        row = self._rows.get(row_identity(item))
        if row:
            row.pixmap.fill(Qt.transparent)
            item.render(row.pixmap, QPoint(), QRegion(), QWidget.RenderFlag.DrawChildren)
            self.update()

    def _step(self):
        dt = min(0.064, self._clock.restart() / 1000)
        rate = 21.0
        decay = exp(-rate * dt)
        still_moving = False
        for row in self._rows.values():
            error = row.y - row.target
            trajectory = row.velocity + rate * error
            row.y = row.target + (error + trajectory * dt) * decay
            row.velocity = (row.velocity - rate * trajectory * dt) * decay
            if abs(row.y - row.target) < 0.045 and abs(row.velocity) < 1:
                row.y, row.velocity = row.target, 0.0
            else:
                still_moving = True
        if still_moving or self._pressed:
            self.update()
        else:
            self.cancel()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        for band in self._bands:
            painter.fillRect(band, self._background)
        for key in sorted(self._rows):
            row = self._rows[key]
            painter.setClipRect(row.band)
            painter.drawPixmap(QPointF(row.x, row.y), row.pixmap)

    def row_at(self, point):
        for key in sorted(self._rows, reverse=True):
            row = self._rows[key]
            if row.band.contains(point) and row.rect().contains(point):
                return row.item
        return None

    def mousePressEvent(self, event):
        row = self.row_at(event.position())
        self._pressed = (row_identity(row), event.button(), event.position(),
                         is_multihop_gesture(event.modifiers())) if row else None
        event.accept()

    def mouseReleaseEvent(self, event):
        pressed, self._pressed = self._pressed, None
        row = None
        if pressed and pressed[1] == event.button():
            if (event.position() - pressed[2]).manhattanLength() <= QApplication.startDragDistance():
                sprite = self._rows.get(pressed[0])
                row = sprite.item if sprite else None
        if row and event.button() == Qt.LeftButton:
            self.cancel()
            if pressed[3]:
                row.radio.altActivated.emit()
            else:
                row.radio.setFocus(Qt.MouseFocusReason)
                row.radio.click()
        elif row and event.button() == Qt.RightButton:
            point = event.globalPosition().toPoint()
            self.cancel()
            context = QContextMenuEvent(QContextMenuEvent.Mouse, row.mapFromGlobal(point), point)
            QApplication.sendEvent(row, context)
        event.accept()

    def contextMenuEvent(self, event):
        # The release handler resolves the painted row, not the widget beneath it.
        event.accept()

    def eventFilter(self, watched, event):
        viewport = self.parentWidget()
        kind = event.type()
        inside = isinstance(watched, QWidget) and (watched is viewport or viewport.isAncestorOf(watched))
        if inside and kind in (QEvent.Wheel, QEvent.KeyPress, QEvent.TouchBegin):
            self.cancel()
        elif watched is viewport and kind in (QEvent.Resize, QEvent.Hide):
            self.cancel()
        return False
