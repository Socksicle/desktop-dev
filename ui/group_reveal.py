"""Animate only painted pixels of groups; never animate list item geometry."""

from PySide6.QtCore import QEvent, QPointF, Qt, QVariantAnimation
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import QWidget

from .anim_utils import fluid_easing


class GroupReveal(QWidget):
    def __init__(self, viewport):
        super().__init__(viewport)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self._old = None
        self._direction = 1
        self._progress = 0.0
        self._motion = QVariantAnimation(self)
        self._motion.setStartValue(0.0)
        self._motion.setEndValue(1.0)
        self._motion.setDuration(240)
        self._motion.setEasingCurve(fluid_easing())
        self._motion.valueChanged.connect(self._set_progress)
        self._motion.finished.connect(self.reset)
        viewport.installEventFilter(self)
        self.hide()

    def play(self, rect, snapshot, expanding: bool):
        self._old = snapshot
        self._direction = 1 if expanding else -1
        self.setGeometry(rect)
        self._set_progress(0.0)
        self.raise_()
        self.show()
        self._motion.start()

    def reset(self):
        if self._old is None:
            return
        self._motion.stop()
        self._old = None
        self.hide()

    def _set_progress(self, progress):
        self._progress = progress
        self.update()

    def eventFilter(self, watched, event):
        if watched is self.parentWidget() and event.type() in (QEvent.Resize, QEvent.Hide, QEvent.Wheel):
            self.reset()
        return super().eventFilter(watched, event)

    def paintEvent(self, event):
        if self._old is None:
            return
        painter = QPainter(self)
        painter.setOpacity(1.0 - self._progress)
        painter.drawPixmap(QPointF(0.0, 20.0 * self._direction * self._progress), self._old)
