from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QPainter, QPixmap, QIcon, QPainterPath, QColor, QPen, QBrush
from PySide6.QtWidgets import QWidget


def render_squircle_pixmap(
    source: QPixmap | QIcon | None = None,
    size: int = 40,
    radius: int | None = None,
    bg_color: str | QColor | None = None,
    border_color: str | QColor | None = None,
    fallback_text: str | None = None,
    padding: int = 5,
    fg_color: str | QColor | None = None,
) -> QPixmap:
    """Render an icon or text inside a smooth rounded square (squircle)."""
    if radius is None:
        radius = max(4, size // 4)

    scale = 2
    pixmap = QPixmap(size * scale, size * scale)
    pixmap.setDevicePixelRatio(scale)
    pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

    rect = QRectF(0.0, 0.0, float(size), float(size))
    path = QPainterPath()
    path.addRoundedRect(rect, float(radius), float(radius))

    # 1. Background fill
    bg = QColor(bg_color) if bg_color else QColor(36, 34, 40)
    painter.fillPath(path, QBrush(bg))

    # 2. Icon or text clipping
    painter.save()
    painter.setClipPath(path)

    drawn = False
    source_pixmap = None
    if isinstance(source, QPixmap) and not source.isNull():
        source_pixmap = source
    elif isinstance(source, QIcon) and not source.isNull():
        source_pixmap = source.pixmap(size * scale, size * scale)

    if source_pixmap and not source_pixmap.isNull():
        # Limit enlargement of small favicons while retaining detail on HiDPI screens.
        edge = max(source_pixmap.width(), source_pixmap.height())
        content_size = min(max(10, size - 2 * padding) * scale, edge * 3)
        scaled = source_pixmap.scaled(
            content_size,
            content_size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        scaled.setDevicePixelRatio(scale)
        x = (size - scaled.width() / scale) / 2.0
        y = (size - scaled.height() / scale) / 2.0
        painter.drawPixmap(round(x), round(y), scaled)
        drawn = True

    if not drawn and fallback_text:
        font = painter.font()
        font.setPixelSize(int(size * 0.42))
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QColor(fg_color) if fg_color else QColor(230, 224, 233))
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, fallback_text[:2].upper())

    painter.restore()

    # 3. Outer border only if explicitly provided
    if border_color:
        pen = QPen(QColor(border_color), 1.0)
        pen.setCosmetic(True)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(path)

    painter.end()
    return pixmap


class SquircleIconWidget(QWidget):
    def __init__(self, size: int = 40, radius: int | None = None, parent=None):
        super().__init__(parent)
        self._size = size
        self._radius = radius or max(4, size // 4)
        self._pixmap: QPixmap | None = None
        self.setFixedSize(self._size, self._size)

    def set_pixmap(self, pixmap: QPixmap):
        self._pixmap = pixmap
        self.update()

    def set_icon(self, source=None, fallback_text=None, bg_color=None, border_color=None, fg_color=None):
        self._pixmap = render_squircle_pixmap(
            source, self._size, self._radius, bg_color, border_color, fallback_text, fg_color=fg_color
        )
        self.update()

    def paintEvent(self, event):
        if self._pixmap:
            painter = QPainter(self)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
            path = QPainterPath()
            path.addRoundedRect(QRectF(0.0, 0.0, float(self._size), float(self._size)), float(self._radius), float(self._radius))
            painter.setClipPath(path)
            painter.drawPixmap(0, 0, self._pixmap)
