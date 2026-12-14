"""Short, paint-only transitions between the major desktop destinations."""
from PySide6.QtCore import QPoint, QPointF, Qt, QVariantAnimation
from PySide6.QtGui import QPainter, QPixmap, QRegion
from PySide6.QtWidgets import QStackedWidget, QWidget

from .anim_utils import fluid_easing, motion_enabled


# Park the prototype without deleting a previously stored choice.
EXPERIMENTAL_UI_AVAILABLE = False


class _OutgoingPage(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.pixmap = None
        self.progress = 0.0
        self.direction = 1

    def paintEvent(self, event):
        if self.pixmap is None:
            return
        painter = QPainter(self)
        painter.setOpacity(1.0 - self.progress)
        painter.drawPixmap(QPointF(-18.0 * self.direction * self.progress, 0), self.pixmap)


class ExpressiveStack(QStackedWidget):
    """Use one outgoing snapshot, without animating page layouts or focus."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._outgoing = _OutgoingPage(self)
        self._outgoing.hide()
        self._transition = QVariantAnimation(self)
        self._transition.setStartValue(0.0)
        self._transition.setEndValue(1.0)
        self._transition.setDuration(210)
        self._transition.setEasingCurve(fluid_easing())
        self._transition.valueChanged.connect(self._apply_frame)
        self._transition.finished.connect(self._clear_outgoing)

    def setCurrentIndex(self, index):
        previous = self.currentIndex()
        if previous == index or not 0 <= index < self.count():
            return
        animate = self.isVisible() and self.currentWidget() is not None and motion_enabled(self)
        # Reversing mid-flight starts from the composition the user saw.
        snapshot = None
        if animate:
            rect = self.contentsRect()
            scale = self.devicePixelRatioF()
            snapshot = QPixmap(rect.size() * scale)
            snapshot.setDevicePixelRatio(scale)
            snapshot.fill(Qt.transparent)
            self.render(snapshot, QPoint(), QRegion(rect), QWidget.RenderFlag.DrawChildren)
        self._transition.stop()
        self._clear_outgoing()
        super().setCurrentIndex(index)
        if snapshot is not None and not snapshot.isNull():
            self._outgoing.pixmap = snapshot
            self._outgoing.direction = 1 if index > previous else -1
            self._outgoing.setGeometry(self.contentsRect())
            self._apply_frame(0.0)
            self._outgoing.raise_()
            self._outgoing.show()
            self._transition.start()

    def _apply_frame(self, progress):
        self._outgoing.progress = progress
        self._outgoing.update()

    def _clear_outgoing(self):
        self._outgoing.hide()
        self._outgoing.pixmap = None

    def resizeEvent(self, event):
        self._transition.stop()
        self._clear_outgoing()
        super().resizeEvent(event)

    def hideEvent(self, event):
        self._transition.stop()
        self._clear_outgoing()
        super().hideEvent(event)
