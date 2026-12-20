from PySide6.QtCore import Qt, Signal, QPoint, QSize, QVariantAnimation
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame, QMenu,
)

from ui.anim_utils import fluid_easing, motion_enabled
from ui.chevron_view import ChevronView
from ui.elided_label import ElidedLabel
from utils import icons
from utils.i18n import tr
from utils.routing_profiles import MAIN_SECTION_NAME


class RoutingSectionHeader(QFrame):
    """Collapsible section header card for a routing rule group (Main or custom)."""

    collapseToggled = Signal(str)
    addRuleRequested = Signal(str)
    renameRequested = Signal(str)
    exportRequested = Signal(str)
    deleteRequested = Signal(str)

    def __init__(self, section_name: str, total_count: int, active_count: int,
                 expanded: bool = True, theme=None, parent=None):
        super().__init__(parent)
        self.section_name = section_name
        self.is_main = section_name == MAIN_SECTION_NAME
        self.theme = theme

        self.setFixedHeight(52)
        self.setCursor(Qt.PointingHandCursor)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 8, 10, 8)
        lay.setSpacing(8)

        self.chevron = ChevronView(20, parent=self)
        self.chevron.set_angle(0.0 if expanded else -90.0)
        lay.addWidget(self.chevron, 0, Qt.AlignVCenter)
        text_col = QVBoxLayout()
        text_col.setSpacing(1)
        self.lbl_name = ElidedLabel(section_name, self)
        self.lbl_name.setStyleSheet("font-size: 13.5px; font-weight: bold; background: transparent;")
        text_col.addWidget(self.lbl_name)

        sub_txt = tr("routing.section_sub").format(total=total_count, active=active_count)
        self.lbl_sub = QLabel(sub_txt, self)
        self.lbl_sub.setStyleSheet("font-size: 11px; background: transparent;")
        text_col.addWidget(self.lbl_sub)
        lay.addLayout(text_col, 1)

        self.btn_add_here = QPushButton(self)
        self.btn_add_here.setFixedSize(28, 28)
        self.btn_add_here.setCursor(Qt.PointingHandCursor)
        self.btn_add_here.setToolTip(tr("routing.add_rule"))
        self.btn_add_here.clicked.connect(lambda: self.addRuleRequested.emit(self.section_name))
        lay.addWidget(self.btn_add_here, 0, Qt.AlignVCenter)

        self.btn_more = QPushButton(self)
        self.btn_more.setFixedSize(28, 28)
        self.btn_more.setCursor(Qt.PointingHandCursor)
        self.btn_more.clicked.connect(self._show_menu)
        lay.addWidget(self.btn_more, 0, Qt.AlignVCenter)

        if theme:
            self.apply_theme(theme)

    def _show_menu(self):
        menu = QMenu(self)
        menu.setAttribute(Qt.WA_TranslucentBackground, True)
        menu.setWindowFlags(menu.windowFlags() | Qt.FramelessWindowHint | Qt.NoDropShadowWindowHint)
        if not self.is_main:
            menu.addAction(tr("routing.rename_section"), lambda: self.renameRequested.emit(self.section_name))
        menu.addAction(tr("routing.export_section"), lambda: self.exportRequested.emit(self.section_name))
        if not self.is_main:
            menu.addSeparator()
            menu.addAction(tr("routing.delete_section"), lambda: self.deleteRequested.emit(self.section_name))

        if self.theme:
            surf_high = getattr(self.theme, "surface_container_high", "#2B2930")
            on_surf = getattr(self.theme, "on_surface", "#E6E0E9")
            pri = getattr(self.theme, "primary", "#D0BCFF")
            c = QColor(pri)
            sel_bg = f"rgba({c.red()}, {c.green()}, {c.blue()}, 0.25)"
            pal = menu.palette()
            pal.setColor(QPalette.Window, QColor(surf_high))
            pal.setColor(QPalette.WindowText, QColor(on_surf))
            menu.setPalette(pal)
            menu.setStyleSheet(f"""
                QMenu {{
                    background-color: {surf_high};
                    color: {on_surf};
                    border: 1px solid rgba(255, 255, 255, 0.12);
                    border-radius: 12px;
                    padding: 6px;
                }}
                QMenu::item {{
                    background: transparent;
                    padding: 6px 14px;
                    border-radius: 6px;
                    font-size: 12px;
                    color: {on_surf};
                }}
                QMenu::item:selected {{
                    background-color: {sel_bg};
                    color: #FFFFFF;
                }}
                QMenu::separator {{
                    height: 1px;
                    background: rgba(255, 255, 255, 0.08);
                    margin: 4px 6px;
                }}
            """)
        menu.exec(self.btn_more.mapToGlobal(QPoint(0, self.btn_more.height() + 4)))

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            pos = event.position().toPoint()
            if not self.btn_add_here.geometry().contains(pos) and not self.btn_more.geometry().contains(pos):
                self.collapseToggled.emit(self.section_name)
                event.accept()
                return
        super().mousePressEvent(event)

    def apply_theme(self, theme):
        self.theme = theme
        if not theme:
            return
        on_surf = getattr(theme, "on_surface", "#E6E0E9")
        on_surf_var = getattr(theme, "on_surface_variant", "#938F99")
        surf_high = getattr(theme, "surface_container_high", "#2B2930")
        # Leave room for the bottom stroke when Qt rounds fractional display coordinates.
        self.setStyleSheet(
            f"RoutingSectionHeader {{ background-color: {surf_high}; margin-bottom: 1px; "
            f"border: 1px solid rgba(255,255,255,0.08); border-radius: 16px; }} "
            f"RoutingSectionHeader:hover {{ border-color: rgba(255,255,255,0.16); }}"
        )
        self.lbl_name.setStyleSheet(f"font-size: 13.5px; font-weight: bold; color: {on_surf}; background: transparent;")
        self.lbl_sub.setStyleSheet(f"font-size: 11px; color: {on_surf_var}; background: transparent;")
        btn_css = (
            f"QPushButton {{ background: rgba(255,255,255,0.06); color: {on_surf}; border: none; "
            f"border-radius: 14px; font-size: 14px; font-weight: bold; }} "
            f"QPushButton:hover {{ background: rgba(255,255,255,0.14); }}"
        )
        self.btn_add_here.setStyleSheet(btn_css)
        self.btn_more.setStyleSheet(btn_css)
        for btn, name, fallback in (
            (self.btn_add_here, "add", "+"),
            (self.btn_more, "more_vert", "⋯"),
        ):
            ic = icons.icon(name, on_surf, 16)
            if ic is not None:
                btn.setIcon(ic)
                btn.setIconSize(QSize(16, 16))
                btn.setText("")
            else:
                btn.setText(fallback)
        self.chevron.set_color(on_surf_var)


class RoutingSection(QWidget):
    resized = Signal()

    def __init__(self, header, rows, expanded, parent):
        super().__init__(parent)
        self.header = header
        self.rows = rows
        # Clip a full-height layout so Qt never compresses the rows during a transition.
        self.content = QWidget(self)
        layout = QVBoxLayout(self.content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        layout.setAlignment(Qt.AlignTop)
        layout.addWidget(header)
        for row in rows:
            layout.addWidget(row)
        self.animation = QVariantAnimation(self)
        self.animation.setDuration(190)
        self.animation.setEasingCurve(fluid_easing())
        self.animation.valueChanged.connect(self._set_progress)
        self.progress = 0.0
        self._set_progress(float(expanded))

    def resizeEvent(self, event):
        self.content.resize(self.width(), self.content.sizeHint().height())

    def _set_progress(self, progress: float):
        if progress == 0 or self.progress == 0:
            for row in self.rows:
                row.setVisible(progress > 0)
        self.progress = progress
        self.header.chevron.set_angle(-90 * (1 - progress))
        height = self.header.height()
        self.setFixedHeight(height + round(progress * (self.content.sizeHint().height() - height)))
        self.resized.emit()

    def set_expanded(self, expanded: bool):
        self.animation.stop()
        if not self.isVisible() or not motion_enabled(self):
            self._set_progress(float(expanded))
            return
        self.animation.setStartValue(self.progress)
        self.animation.setEndValue(float(expanded))
        self.animation.start()
