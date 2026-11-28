"""Routing Screen: Per-App, Domain, and IP traffic management."""

from PySide6.QtCore import Qt, Signal, Slot, QPropertyAnimation
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame,
    QSizePolicy, QGraphicsOpacityEffect
)

from ui.add_routing_rule_dialog import AddRoutingRuleDialog
from ui.elided_label import ElidedLabel
from ui.routing_profile_bar import RoutingProfileBar
from ui.routing_virtualizer import RoutingVirtualizer
from ui.segmented_pill_bar import SegmentedPillBar
from ui.toggle_switch import AnimatedToggleSwitch
from utils.i18n import tr
from utils.icon_resolver import (
    SquircleIconWidget, FaviconResolver, resolve_process_icon, render_squircle_pixmap
)
from utils.routing_rules import (
    RoutingRule, RULE_TYPE_APP, RULE_TYPE_DOMAIN, RULE_TYPE_IP,
    ACTION_DIRECT, ACTION_PROXY, ACTION_BLOCK,
    clean_rule_value, load_routing_rules, save_routing_rules
)


def _color_alpha(color_val, alpha: float) -> str:
    c = QColor(color_val)
    if not c.isValid():
        return f"rgba(208, 188, 255, {alpha})"
    return f"rgba({c.red()}, {c.green()}, {c.blue()}, {alpha})"


class RoutingRuleRow(QFrame):
    """Card row displaying an individual routing rule with squircle icon."""

    actionChanged = Signal(str, str)  # rule_id, new_action
    toggled = Signal(str, bool)       # rule_id, enabled
    deleted = Signal(str)             # rule_id

    def __init__(self, rule: RoutingRule, theme=None, parent=None):
        super().__init__(parent)
        self.rule = rule
        self.theme = theme

        self.setFixedHeight(60)
        self._setup_ui()
        if theme:
            self.apply_theme(theme)

    def _setup_ui(self):
        row_lay = QHBoxLayout(self)
        row_lay.setContentsMargins(12, 9, 14, 9)
        row_lay.setSpacing(12)

        # 1. Circular accent icon
        self.icon_widget = SquircleIconWidget(size=40, radius=20, parent=self)
        self._load_icon()
        row_lay.addWidget(self.icon_widget, 0, Qt.AlignVCenter)

        # 2. Titles
        text_lay = QVBoxLayout()
        text_lay.setSpacing(2)
        text_lay.setAlignment(Qt.AlignVCenter)

        self.lbl_title = ElidedLabel(self.rule.name or self.rule.value, self)
        self.lbl_title.setStyleSheet("font-size: 13px; font-weight: bold; background: transparent;")
        text_lay.addWidget(self.lbl_title)

        self.lbl_sub = ElidedLabel(self._subtitle_text(), self)
        self.lbl_sub.setStyleSheet("font-size: 11px; background: transparent;")
        text_lay.addWidget(self.lbl_sub)
        row_lay.addLayout(text_lay, stretch=1)

        # 3. Action pill button
        self.btn_action = QPushButton(self)
        self.btn_action.setCursor(Qt.PointingHandCursor)
        self.btn_action.setFixedHeight(28)
        self._update_action_btn()
        self.btn_action.clicked.connect(self._cycle_action)
        row_lay.addWidget(self.btn_action, 0, Qt.AlignVCenter)

        # 4. Toggle switch
        self.switch_enabled = AnimatedToggleSwitch(parent=self)
        self.switch_enabled.setChecked(self.rule.enabled)
        self.switch_enabled.toggled.connect(lambda s: self.toggled.emit(self.rule.id, s))
        row_lay.addWidget(self.switch_enabled, 0, Qt.AlignVCenter)

        # 5. Delete button
        self.btn_delete = QPushButton("✕", self)
        self.btn_delete.setFixedSize(28, 28)
        self.btn_delete.setCursor(Qt.PointingHandCursor)
        self.btn_delete.clicked.connect(lambda: self.deleted.emit(self.rule.id))
        row_lay.addWidget(self.btn_delete, 0, Qt.AlignVCenter)

        FaviconResolver.instance().faviconReady.connect(self._on_favicon_ready)

    def apply_theme(self, theme):
        self.theme = theme
        if not theme:
            return

        on_surf = getattr(theme, "on_surface", "#E6E0E9")
        on_surf_var = getattr(theme, "on_surface_variant", "#938F99")
        outline = getattr(theme, "outline", "#938F99")
        err = getattr(theme, "error", "#F2B8B5")

        self.setStyleSheet(
            "RoutingRuleRow { background: rgba(255,255,255,0.035); border: 1px solid rgba(255,255,255,0.04); border-radius: 16px; } "
            "RoutingRuleRow:hover { background: rgba(255,255,255,0.06); border-color: rgba(255,255,255,0.08); }"
        )
        self.lbl_title.setStyleSheet(f"font-size: 13px; font-weight: bold; color: {on_surf}; background: transparent;")
        self.lbl_sub.setStyleSheet(f"font-size: 11px; color: {on_surf_var}; background: transparent;")
        self.btn_delete.setStyleSheet(
            f"QPushButton {{ background: transparent; color: {outline}; border: none; font-size: 13px; font-weight: bold; border-radius: 14px; }} "
            f"QPushButton:hover {{ background: {_color_alpha(err, 0.16)}; color: {err}; }}"
        )
        self.switch_enabled.apply_theme(theme)
        self._update_action_btn()
        self._load_icon()

    def _subtitle_text(self) -> str:
        tt = self.rule.target_type
        t = tr("routing.dlg_app_tab") if tt == RULE_TYPE_APP else (
            tr("routing.dlg_domain_tab") if tt == RULE_TYPE_DOMAIN else tr("routing.dlg_ip_tab")
        )
        return t if tt == RULE_TYPE_APP or self.rule.name == self.rule.value else f"{t} • {self.rule.value}"

    def update_rule(self, rule: RoutingRule):
        self.rule = rule
        self.lbl_title.setText(rule.name or rule.value)
        self.lbl_sub.setText(self._subtitle_text())
        self.switch_enabled.blockSignals(True)
        self.switch_enabled.setChecked(rule.enabled)
        self.switch_enabled.blockSignals(False)
        self._update_action_btn()
        self._load_icon()

    def _load_icon(self):
        t_type = self.rule.target_type
        bg_color = getattr(self.theme, "primary_container", "#354479") if self.theme else "#354479"
        fg_color = getattr(self.theme, "on_primary_container", "#DCE1FF") if self.theme else "#DCE1FF"
        if t_type == RULE_TYPE_APP:
            pm = resolve_process_icon(self.rule.value, size=40, bg_color=bg_color)
            self.icon_widget.set_pixmap(pm)
        elif t_type == RULE_TYPE_DOMAIN:
            resolver = FaviconResolver.instance()
            pm = resolver.get_favicon(
                self.rule.value,
                size=40,
                bg_color=bg_color,
                action=self.rule.action,
                radius=20,
                fg_color=fg_color,
            )
            self.icon_widget.set_pixmap(pm)
        else:
            sq = render_squircle_pixmap(
                None, size=40, radius=20, bg_color=bg_color, fallback_text="IP", fg_color=fg_color
            )
            self.icon_widget.set_pixmap(sq)

    @Slot(str, object)
    def _on_favicon_ready(self, domain: str, pixmap):
        if self.rule.target_type == RULE_TYPE_DOMAIN:
            clean = clean_rule_value(RULE_TYPE_DOMAIN, self.rule.value)
            if clean.startswith("*."):
                clean = clean[2:]
            if domain == clean:
                self.icon_widget.set_pixmap(pixmap)

    def _cycle_action(self):
        cycle = [ACTION_DIRECT, ACTION_PROXY, ACTION_BLOCK]
        idx = cycle.index(self.rule.action) if self.rule.action in cycle else 0
        new_action = cycle[(idx + 1) % len(cycle)]
        self.rule.action = new_action
        self._update_action_btn()
        self._load_icon()
        self.actionChanged.emit(self.rule.id, new_action)

    def _update_action_btn(self):
        act = self.rule.action
        theme = self.theme
        pri = getattr(theme, "primary", "#D0BCFF") if theme else "#D0BCFF"
        suc = getattr(theme, "success", "#81C784") if theme else "#81C784"
        err = getattr(theme, "error", "#F2B8B5") if theme else "#F2B8B5"

        if act == ACTION_DIRECT:
            text, style = tr("routing.action_direct"), f"background: rgba(129,199,132,0.18); color: {suc};"
        elif act == ACTION_PROXY:
            text, style = tr("routing.action_proxy"), f"background: {_color_alpha(pri, 0.18)}; color: {pri};"
        else:
            text, style = tr("routing.action_block"), f"background: {_color_alpha(err, 0.18)}; color: {err};"

        self.btn_action.setText(text)
        self.btn_action.setStyleSheet(
            f"QPushButton {{ {style} border: none; font-size: 11px; font-weight: bold; padding: 4px 12px; border-radius: 10px; }}"
        )


class RoutingScreenView(QWidget):
    """Main view for the Routing section in Settings."""

    rulesChanged = Signal(list)
    contentResized = Signal()

    def __init__(self, settings: dict, theme=None, parent=None):
        super().__init__(parent)
        self.settings = settings
        if theme is None:
            from utils.theme import M3Theme
            theme = getattr(parent, "theme", None) or M3Theme()
        self.theme = theme

        self._rules: list[RoutingRule] = load_routing_rules(self.settings)
        self._filter_type: str | None = None

        self._setup_ui()
        self.apply_theme(self.theme)
        self._rebuild_list(animate=False)

    def _setup_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(14)

        # 1. Top action header
        header_row = QHBoxLayout()
        header_row.setSpacing(12)

        self.lbl_desc = QLabel(tr("routing.desc"), self)
        self.lbl_desc.setWordWrap(True)
        self.lbl_desc.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        header_row.addWidget(self.lbl_desc, stretch=1)

        self.btn_add = QPushButton(f"+ {tr('routing.add_rule')}", self)
        self.btn_add.setFixedHeight(34)
        self.btn_add.setCursor(Qt.PointingHandCursor)
        self.btn_add.clicked.connect(self._open_add_dialog)
        header_row.addWidget(self.btn_add)
        lay.addLayout(header_row)

        # 2. Profiles toolbar
        self.profile_bar = RoutingProfileBar(self.settings, theme=self.theme, parent=self)
        self.profile_bar.profileChanged.connect(self._on_profile_changed)
        lay.addWidget(self.profile_bar)

        # 3. Animated Segmented Pill Filter Bar (centered)
        filter_row = QHBoxLayout()
        filter_row.setSpacing(0)
        filter_row.addStretch(1)

        self.filter_bar = SegmentedPillBar(
            [tr("routing.tab_all"), tr("routing.tab_apps"), tr("routing.tab_domains"), tr("routing.tab_ips")],
            theme=self.theme,
            parent=self,
        )
        self.filter_bar.setFixedWidth(340)
        self.filter_bar.setFixedHeight(34)
        self.filter_bar.currentChanged.connect(self._on_filter_tab_changed)
        filter_row.addWidget(self.filter_bar)
        filter_row.addStretch(1)
        lay.addLayout(filter_row)

        # 3. Rules container with smooth fade transition
        self.rules_container_widget = QWidget(self)
        self.rules_opacity_effect = QGraphicsOpacityEffect(self.rules_container_widget)
        self.rules_container_widget.setGraphicsEffect(self.rules_opacity_effect)
        self.rules_container = QVBoxLayout(self.rules_container_widget)
        self.rules_container.setContentsMargins(0, 0, 0, 0)
        self.rules_container.setSpacing(8)
        self.virtualizer = RoutingVirtualizer(self.rules_container_widget, self.rules_container)
        lay.addWidget(self.rules_container_widget)

        self._fade_anim = QPropertyAnimation(self.rules_opacity_effect, b"opacity")
        self._fade_anim.setDuration(160)

        # 4. Empty state (compact, centered)
        self.empty_widget = QWidget(self)
        self.empty_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        empty_lay = QVBoxLayout(self.empty_widget)
        empty_lay.setContentsMargins(16, 20, 16, 20)
        empty_lay.setSpacing(6)
        empty_lay.addStretch(1)

        self.lbl_empty_title = QLabel(tr("routing.empty_title"), self.empty_widget)
        self.lbl_empty_title.setAlignment(Qt.AlignCenter)
        self.lbl_empty_title.setWordWrap(True)
        empty_lay.addWidget(self.lbl_empty_title)

        self.lbl_empty_sub = QLabel(tr("routing.empty_sub"), self.empty_widget)
        self.lbl_empty_sub.setAlignment(Qt.AlignCenter)
        self.lbl_empty_sub.setWordWrap(True)
        self.lbl_empty_sub.setMinimumHeight(40)
        empty_lay.addWidget(self.lbl_empty_sub)
        empty_lay.addStretch(1)

        lay.addWidget(self.empty_widget)

    def apply_theme(self, theme):
        self.theme = theme
        if not theme:
            return

        pri = getattr(theme, "primary", "#D0BCFF")
        on_pri = getattr(theme, "on_primary", "#381E72")
        on_surf = getattr(theme, "on_surface", "#E6E0E9")
        on_surf_var = getattr(theme, "on_surface_variant", "#938F99")
        surface = getattr(theme, "surface", "#141218")

        self.lbl_desc.setStyleSheet(f"font-size: 12.5px; color: {on_surf_var}; background: transparent; line-height: 1.3;")

        self.btn_add.setStyleSheet(
            f"QPushButton {{ background-color: {pri}; color: {on_pri}; border: none; padding: 0px 18px; font-size: 12.5px; font-weight: 600; border-radius: 17px; }} "
            f"QPushButton:hover {{ background-color: {on_surf_var}; color: {surface}; }}"
        )

        self.filter_bar.apply_theme(theme)
        if hasattr(self, "profile_bar") and self.profile_bar:
            self.profile_bar.apply_theme(theme)
        self.lbl_empty_title.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {on_surf}; background: transparent;")
        self.lbl_empty_sub.setStyleSheet(f"font-size: 12.5px; color: {on_surf_var}; background: transparent; line-height: 1.3;")
        self.virtualizer.apply_theme(theme)

    apply_theme_fast = apply_theme

    def showEvent(self, event):
        super().showEvent(event)
        self.virtualizer.ensure_scroll_connected(self._on_scroll)

    def _on_scroll(self):
        self.virtualizer.update_window()

    def _on_filter_tab_changed(self, idx: int):
        type_map = [None, RULE_TYPE_APP, RULE_TYPE_DOMAIN, RULE_TYPE_IP]
        self._filter_type = type_map[idx]
        self._rebuild_list(animate=True)

    def _rebuild_list(self, animate: bool = False):
        filtered = [
            r for r in self._rules
            if self._filter_type is None or r.target_type == self._filter_type
        ]

        self.empty_widget.setVisible(len(filtered) == 0)
        self.rules_container_widget.setVisible(len(filtered) > 0)

        self.virtualizer.set_rules(
            filtered,
            self.theme,
            self._on_rule_action_changed,
            self._on_rule_toggled,
            self._on_rule_deleted,
        )

        self.rules_container_widget.updateGeometry()
        self.empty_widget.updateGeometry()
        self.updateGeometry()
        if self.parentWidget():
            self.parentWidget().updateGeometry()
        self.contentResized.emit()

        if animate and self.isVisible() and len(filtered) > 0:
            self._fade_anim.stop()
            self._fade_anim.setStartValue(0.3)
            self._fade_anim.setEndValue(1.0)
            self._fade_anim.start()
        else:
            self.rules_opacity_effect.setOpacity(1.0)

    def _open_add_dialog(self):
        from utils.window_utils import find_overlay_target
        target = find_overlay_target(self.window()) or self.window()
        dlg = AddRoutingRuleDialog(parent=target, theme=self.theme)
        dlg.ruleCreated.connect(self._on_rule_created)
        dlg.show()

    def _on_rule_created(self, rule: RoutingRule):
        self._rules.insert(0, rule)
        self._save_and_emit()
        self._rebuild_list(animate=False)

    def _on_rule_action_changed(self, rule_id: str, new_action: str):
        for r in self._rules:
            if r.id == rule_id:
                r.action = new_action; break
        self._save_and_emit()

    def _on_rule_toggled(self, rule_id: str, enabled: bool):
        for r in self._rules:
            if r.id == rule_id:
                r.enabled = enabled; break
        self._save_and_emit()

    def _on_rule_deleted(self, rule_id: str):
        if not rule_id:
            return
        self._rules = [r for r in self._rules if r.id != rule_id]
        self._save_and_emit()
        self._rebuild_list(animate=False)

    def _save_and_emit(self):
        save_routing_rules(self.settings, self._rules)
        self.rulesChanged.emit([r.to_dict() for r in self._rules])
        if hasattr(self, "profile_bar") and self.profile_bar:
            self.profile_bar.refresh_profiles()

    def _on_profile_changed(self, profile_name: str):
        self._rules = load_routing_rules(self.settings)
        self._rebuild_list(animate=True)
        self.rulesChanged.emit([r.to_dict() for r in self._rules])
