from PySide6.QtCore import Qt, Signal, Slot
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QPushButton

from ui.elided_label import ElidedLabel
from ui.toggle_switch import AnimatedToggleSwitch
from utils.i18n import tr
from utils.icon_resolver import (
    SquircleIconWidget, FaviconResolver, resolve_process_icon, render_squircle_pixmap
)
from utils.routing_rules import (
    RoutingRule, RULE_TYPE_APP, RULE_TYPE_DOMAIN, ACTION_DIRECT, ACTION_PROXY,
    ACTION_BLOCK, clean_rule_value,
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
        if not self.theme:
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
