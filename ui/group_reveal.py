"""Animate only painted pixels of groups; never animate list item geometry."""

from PySide6.QtCore import QEvent, Qt, QVariantAnimation
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QWidget

from .anim_utils import fluid_easing


class GroupReveal(QWidget):
    def __init__(self, viewport):
        super().__init__(viewport)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self._old = None
        self._card = None
        self._progress = 0.0
        self._motion = QVariantAnimation(self)
        self._motion.setDuration(190)
        self._motion.setEasingCurve(fluid_easing())
        self._motion.valueChanged.connect(self._set_progress)
        self._motion.finished.connect(self.reset)
        viewport.installEventFilter(self)
        self.hide()

    def interrupt(self, card, start: float) -> float:
        if self._old is not None and self._card is card:
            start = self._progress
        self.reset()
        return start

    def play(self, rect, snapshot, card, start: float, expanding: bool, distance: int):
        self._old = snapshot
        self._card = card
        self._surface = QColor(card.theme.surface)
        self._distance = min(distance, rect.height())
        # The live rows are already in their final positions. Slide the collapsed
        # list over the exposed rows without resizing or recycling them per frame.
        self._collapsed = snapshot if expanding else self.parentWidget().grab(rect)
        self.setGeometry(rect)
        self._motion.setStartValue(start)
        self._motion.setEndValue(float(expanding))
        self._set_progress(start)
        self.raise_()
        self.show()
        self._motion.start()

    def reset(self):
        if self._old is None:
            return
        self._motion.stop()
        self._card.chevron.set_angle(0 if self._motion.endValue() else -90)
        self._card = None
        self._old = None
        self._collapsed = None
        self.hide()

    def _set_progress(self, progress):
        self._progress = progress
        self._card.chevron.set_angle(-90 * (1 - progress))
        self.update()

    def eventFilter(self, watched, event):
        if watched is self.parentWidget() and event.type() in (QEvent.Resize, QEvent.Hide, QEvent.Wheel):
            self.reset()
        return super().eventFilter(watched, event)

    def paintEvent(self, event):
        if self._old is None:
            return
        edge = round(self._distance * self._progress)
        with QPainter(self) as painter:
            if not self._motion.endValue():
                painter.setClipRect(0, 0, self.width(), edge)
                painter.fillRect(self.rect(), self._surface)
                painter.drawPixmap(0, 0, self._old)
            painter.setClipRect(0, edge, self.width(), self.height() - edge)
            painter.fillRect(self.rect(), self._surface)
            painter.drawPixmap(0, edge, self._collapsed)
