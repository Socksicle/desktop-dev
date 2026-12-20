from html import escape

from PySide6.QtWidgets import (
    QWidget, QFrame, QGridLayout, QVBoxLayout, QHBoxLayout, QLabel, QSizePolicy, QSpacerItem
)
from PySide6.QtCore import Qt, Signal

from .hero_power_button import HeroPowerButton
from .experimental_power_button import ExperimentalPowerButton
from .theme_qss import set_role
from .traffic_speed_widget import TrafficSpeedWidget
from .server_filter_bar import ServerFilterBar
from .server_list_panel import ServerListPanel
from .m3_scroll_area import M3ScrollArea
from utils.i18n import tr


class ScreenMain(QWidget):
    """Main (Home) screen - 1:1 port of Android screenMain (activity_main.xml).

    One QScrollArea holds the hero block (padding: sides 20, top 8 + hero
    mt14, bottom 14 + first group card top margin 6 = 20) and the server
    list (side 20, bottom 96 for the floating taskbar), so scrolling
    collapses the hero just like the AppBarLayout in the app. The header
    bar lives above the scroll area (main_window layout), so scroll minimum
    is the true top: nothing hides behind the header.

    Hero vertical rhythm (layoutMainHero children):
      power button mt14, status mt14, status hint mt3 (only while
      connecting), then traffic if enabled and the server filter bar.
    """

    connectClicked = Signal()
    filterChanged = Signal(int)
    SPLIT_VIEW_BREAKPOINT = 720

    def __init__(self, theme, parent=None, invert_scroll: bool = False, ping_display_mode: int = 0):
        super().__init__(parent)
        self.theme = theme
        self._experimental_ui = bool(getattr(theme, "experimental_ui", False))
        self._invert_scroll = bool(invert_scroll)
        self._ping_display_mode = int(ping_display_mode)
        self._is_split_mode = None
        self._status_state = {"text": tr("status.disconnected"), "connected": False,
                              "connecting": False, "error": False}
        self._multihop_names: tuple[str, str] | None = None
        self._multihop_active = False
        self._setup_ui()
        self.set_status(tr("status.disconnected"), False)

    def _setup_ui(self):
        self._show_traffic_speed = True
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        self._root_layout = root

        self.scroll = M3ScrollArea(self, invert_scroll=self._invert_scroll)
        root.addWidget(self.scroll)

        self.content = QWidget()
        self.content.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.scroll.setWidget(self.content)

        self._single_layout = QVBoxLayout(self.content)
        self._single_layout.setContentsMargins(20, 8, 20, 0)
        self._single_layout.setSpacing(0)

        self._split_container = QWidget(self)
        split_layout = QHBoxLayout(self._split_container)
        split_layout.setContentsMargins(20, 8, 20, 0)
        split_layout.setSpacing(20)
        self._split_left_host = QVBoxLayout()
        self._split_left_host.setContentsMargins(0, 0, 0, 0)
        if self._experimental_ui:
            self._split_left_host.addSpacing(6)
        else:
            self._split_left_host.addStretch(1)
        self._split_left_host.addStretch(1)
        split_layout.addLayout(self._split_left_host, 0)

        self._split_scroll = M3ScrollArea(self._split_container, invert_scroll=self._invert_scroll)
        self._split_right_content = QWidget()
        self._split_right_content.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self._split_scroll.setWidget(self._split_right_content)
        self._split_right_layout = QVBoxLayout(self._split_right_content)
        self._split_right_layout.setContentsMargins(0, 0, 0, 0)
        self._split_right_layout.setSpacing(0)
        split_layout.addWidget(self._split_scroll, 1)
        self._split_container.hide()
        root.addWidget(self._split_container)

        self._hero_pane = QWidget()
        hero = QVBoxLayout(self._hero_pane)
        hero.setContentsMargins(0, 0, 0, 14)  # 14 + first card top 6 = 20
        hero.setSpacing(0)
        self._hero_layout = hero
        self.multihop_badge = QLabel("Multi-Hop", self._hero_pane)
        self.multihop_badge.setObjectName("multiHopBadge")
        self.multihop_badge.setTextFormat(Qt.PlainText)
        self.multihop_badge.setFixedHeight(17)
        self.multihop_badge.hide()
        self._style_multihop_badge()

        if self._experimental_ui:
            self._add_experimental_connection_panel(hero)
        else:
            self.hero_btn = HeroPowerButton(theme=self.theme)
            self.hero_btn.clicked.connect(self.connectClicked.emit)
            hero.addSpacing(14)
            hero.addWidget(self.hero_btn, 0, Qt.AlignCenter)

            status_box = QVBoxLayout()
            status_box.setContentsMargins(0, 0, 0, 0)
            status_box.setSpacing(3)
            self.status_label = QLabel(tr("status.disconnected"))
            self.status_label.setAlignment(Qt.AlignCenter)
            self.status_label.setTextFormat(Qt.PlainText)
            status_box.addWidget(self.status_label, 0, Qt.AlignCenter)
            status_box.addWidget(self.multihop_badge, 0, Qt.AlignCenter)

            self.status_hint = QLabel(tr("status.tunnel"))
            self.status_hint.setAlignment(Qt.AlignCenter)
            self.status_hint.setTextFormat(Qt.PlainText)
            self.status_hint.hide()
            status_box.addWidget(self.status_hint, 0, Qt.AlignCenter)

            status_wrapper = QWidget()
            sw_lay = QVBoxLayout(status_wrapper)
            sw_lay.setContentsMargins(0, 0, 0, 0)
            sw_lay.addLayout(status_box)
            hero.addSpacing(14)
            hero.addWidget(status_wrapper)

        self.traffic_widget = TrafficSpeedWidget(theme=self.theme, parent=self)
        self._traffic_top_spacer = QSpacerItem(1, 0, QSizePolicy.Minimum, QSizePolicy.Fixed)
        hero.addItem(self._traffic_top_spacer)
        hero.addWidget(self.traffic_widget, 0, Qt.AlignCenter)
        self.traffic_widget.hide()

        self._list_pane = QWidget()
        list_lay = QVBoxLayout(self._list_pane)
        list_lay.setContentsMargins(0, 0, 0, 0)
        list_lay.setSpacing(0)

        self.filter_bar = ServerFilterBar(theme=self.theme)
        self.filter_bar.filterChanged.connect(self.filterChanged.emit)
        list_lay.addSpacing(6)
        list_lay.addWidget(self.filter_bar, 0, Qt.AlignCenter)
        list_lay.addSpacing(12)

        self.server_panel = ServerListPanel(self.theme, ping_display_mode=self._ping_display_mode)
        list_lay.addWidget(self.server_panel)

        bottom_pad = QWidget()
        bottom_pad.setFixedHeight(96)  # floating taskbar clearance
        list_lay.addWidget(bottom_pad)

        self._apply_responsive_layout(force=True)
        self._apply_status_style()

    def _add_experimental_connection_panel(self, hero):
        self._connection_panel = QFrame(self._hero_pane)
        self._connection_panel.setObjectName("experimentConnectionPanel")
        grid = QGridLayout(self._connection_panel)
        grid.setContentsMargins(15, 11, 12, 11)
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(2)
        grid.setColumnStretch(0, 1)
        self._connection_kicker = QLabel(tr("set.group_network"), self._connection_panel)
        set_role(self._connection_kicker, "experiment-kicker")
        grid.addWidget(self._connection_kicker, 0, 0)
        self.status_label = QLabel(tr("status.disconnected"), self._connection_panel)
        self.status_label.setTextFormat(Qt.PlainText)
        self.status_label.setWordWrap(True)
        grid.addWidget(self.status_label, 1, 0)

        self.hero_btn = ExperimentalPowerButton(theme=self.theme)
        self.hero_btn.clicked.connect(self.connectClicked.emit)
        grid.addWidget(self.hero_btn, 0, 1, 2, 1, Qt.AlignRight | Qt.AlignVCenter)

        self.status_hint = QLabel(tr("status.tunnel"), self._connection_panel)
        self.status_hint.setTextFormat(Qt.PlainText)
        self.status_hint.setWordWrap(True)
        self.status_hint.hide()
        grid.addWidget(self.multihop_badge, 2, 0, 1, 2, Qt.AlignLeft)
        grid.addWidget(self.status_hint, 3, 0, 1, 2)
        hero.addWidget(self._connection_panel)

    def _apply_responsive_layout(self, force: bool = False):
        split = self.width() >= self.SPLIT_VIEW_BREAKPOINT
        if not force and split == self._is_split_mode:
            return
        self._is_split_mode = split
        if split:
            self._single_layout.removeWidget(self._hero_pane)
            self._single_layout.removeWidget(self._list_pane)
            self._hero_pane.setFixedWidth(340)
            self._split_left_host.insertWidget(1, self._hero_pane)
            self._split_right_layout.addWidget(self._list_pane)
            self.scroll.hide()
            self._split_container.show()
        else:
            self._split_left_host.removeWidget(self._hero_pane)
            self._split_right_layout.removeWidget(self._list_pane)
            self._hero_pane.setMinimumWidth(0)
            self._hero_pane.setMaximumWidth(16777215)
            self._single_layout.addWidget(self._hero_pane)
            self._single_layout.addWidget(self._list_pane)
            self._split_container.hide()
            self.scroll.show()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._apply_responsive_layout()

    def showEvent(self, event):
        super().showEvent(event)
        self._apply_responsive_layout()

    def set_multihop_pair(self, names: tuple[str, str] | None):
        self._multihop_names = names
        self._sync_multihop_badge()

    def set_multihop_state(self, active: bool):
        self._multihop_active = active
        self._sync_multihop_badge()

    def _sync_multihop_badge(self):
        names = self._multihop_names
        connected = self._status_state["connected"]
        live_chain = connected and self._multihop_active
        stable_status = not (self._status_state["connecting"] or self._status_state["error"])
        visible = stable_status and (names is not None or live_chain)
        label = tr("multihop.ready") if connected and not live_chain else "Multi-Hop"
        if live_chain:
            description = tr("multihop.active")
        elif connected:
            description = tr("multihop.prepared_only")
        else:
            description = tr("multihop.ready")
        if names is not None:
            description = tr("multihop.pair_tip").format(entry=names[0], exit=names[1]) + "\n" + description
        self.multihop_badge.setText(label)
        self.multihop_badge.setAccessibleName(label)
        self.multihop_badge.setAccessibleDescription(description)
        self.multihop_badge.setToolTip("<qt>" + escape(description).replace("\n", "<br>") + "</qt>")
        self.multihop_badge.setVisible(visible)

    def _style_multihop_badge(self):
        theme = self.theme
        self.multihop_badge.setStyleSheet(f"""
            QLabel#multiHopBadge {{
                color: {theme.on_secondary_container};
                background: {theme.secondary_container};
                border: 1px solid transparent;
                border-radius: 7px;
                padding: 0 6px;
                font-size: 10px;
                font-weight: 600;
            }}
        """)

    def set_ping_display_mode(self, mode: int):
        self._ping_display_mode = int(mode)
        self.server_panel.set_ping_display_mode(mode)

    def set_active_path_check(self, reachable):
        self._active_path_check = reachable
        self._render_active_path_check()

    def _render_active_path_check(self):
        verdict = getattr(self, "_active_path_check", None)
        key = "ping.active_ok" if verdict is True else "ping.active_failed" if verdict is False else "ping.active_unchecked"
        self.status_hint.setText(tr(key))
        self.status_hint.setToolTip(tr("ping.active_scope"))
        self.status_hint.show()

    def set_status(self, text: str, is_connected: bool,
                   is_connecting: bool = False, is_error: bool = False):
        if not is_connected:
            self._active_path_check = None
        self.status_hint.setToolTip("")
        self._status_state = {"text": text, "connected": bool(is_connected),
                              "connecting": bool(is_connecting),
                              "error": bool(is_error)}
        if is_connecting:
            self.hero_btn.set_connecting(True)
        else:
            self.hero_btn.set_connecting(False)
            self.hero_btn.set_connected(is_connected, animated=True)

        if is_error:
            self.status_label.setText(text or tr("status.error"))
            self.status_hint.setText(tr("status.error_hint"))
            self.status_hint.show()
            self._set_traffic_visible(False)
        elif is_connected:
            self.status_label.setText(text or tr("status.connected"))
            self._render_active_path_check()
            self._set_traffic_visible(self._show_traffic_speed)
        elif is_connecting:
            self.status_label.setText(text or tr("status.connecting_alt"))
            self.status_hint.setText(tr("status.tunnel"))
            self.status_hint.show()
            self._set_traffic_visible(False)
        else:
            self.status_label.setText(tr("status.disconnected"))
            self.status_hint.hide()
            self._set_traffic_visible(False)

        self._sync_multihop_badge()
        self._apply_status_style()

    def set_show_traffic_speed(self, show: bool):
        self._show_traffic_speed = bool(show)
        self._set_traffic_visible(self._status_state.get("connected", False) and self._show_traffic_speed)

    def _set_traffic_visible(self, visible: bool):
        self.traffic_widget.setVisible(bool(visible))
        self._traffic_top_spacer.changeSize(
            1, 10 if visible else 0, QSizePolicy.Minimum, QSizePolicy.Fixed
        )
        if not visible:
            self.traffic_widget.reset()
        self._hero_layout.invalidate()

    def update_traffic_speed(self, up_bps: int, down_bps: int):
        self.traffic_widget.set_speed(up_bps, down_bps)

    def _apply_status_style(self):
        from ui.theme_qss import set_role
        state = self._status_state
        if state["error"]:
            role = "status-error"
        elif state["connected"]:
            role = "status-ok"
        else:
            role = "status-idle"
        if self._experimental_ui:
            visual_state = "working" if state["connecting"] else role.removeprefix("status-")
            set_role(self._connection_panel, f"experiment-{visual_state}", repolish=True)
            set_role(self.status_label, f"experiment-state-{visual_state}", repolish=True)
            set_role(self.status_hint, "experiment-hint", repolish=True)
            action = tr("tray.disconnect" if state["connected"] or state["connecting"] else "tray.connect")
            self.hero_btn.setText(action)
            self.hero_btn.setAccessibleName(action)
            self.hero_btn.update()
            return
        set_role(self.status_label, role, repolish=True)
        set_role(self.status_hint, "status-hint")



    def retranslate_ui(self):
        state = self._status_state
        if state["error"]:
            self.status_hint.setText(tr("status.error_hint"))
        elif state["connecting"]:
            self.status_label.setText(tr("status.connecting_alt"))
            self.status_hint.setText(tr("status.tunnel"))
        elif state["connected"]:
            self.status_label.setText(tr("status.connected"))
            self._render_active_path_check()
        else:
            self.status_label.setText(tr("status.disconnected"))
        self.filter_bar.retranslate_ui()
        self._sync_multihop_badge()
        if self._experimental_ui:
            self._connection_kicker.setText(tr("set.group_network"))
            self._apply_status_style()

    def apply_theme_fast(self, theme):
        self.theme = theme
        if hasattr(self, "hero_btn") and self.hero_btn:
            self.hero_btn.apply_theme(theme)
        if hasattr(self, "traffic_widget") and self.traffic_widget:
            self.traffic_widget.apply_theme(theme)
        self._apply_status_style()

    def apply_theme(self, theme):
        self.theme = theme
        self.scroll.apply_theme(theme)
        self._split_scroll.apply_theme(theme)
        self.hero_btn.apply_theme(theme)
        self.traffic_widget.apply_theme(theme)
        self.filter_bar.apply_theme(theme)
        self.server_panel.apply_theme(theme)
        self._style_multihop_badge()
        self._apply_status_style()
