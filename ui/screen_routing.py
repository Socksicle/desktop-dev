"""Routing Screen: Per-App, Domain, and IP traffic management."""

from PySide6.QtCore import Qt, Signal, Slot, QSize
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame, QSizePolicy
)

from ui.add_routing_rule_dialog import AddRoutingRuleDialog
from ui.toggle_switch import AnimatedToggleSwitch
from utils.i18n import tr
from utils.icon_resolver import (
    SquircleIconWidget, FaviconResolver, resolve_process_icon, render_squircle_pixmap
)
from utils.routing_rules import (
    RoutingRule, RULE_TYPE_APP, RULE_TYPE_DOMAIN, RULE_TYPE_IP,
    ACTION_DIRECT, ACTION_PROXY, ACTION_BLOCK,
    load_routing_rules, save_routing_rules
)


class _WrappingLabel(QLabel):
    """A QLabel with wordWrap that does not force parent layout width expansion."""

    def __init__(self, text: str = "", parent=None):
        super().__init__(text, parent)
        self.setWordWrap(True)

    def sizeHint(self) -> QSize:
        return QSize(50, super().sizeHint().height())

    def minimumSizeHint(self) -> QSize:
        return QSize(50, 16)


class RoutingRuleRow(QFrame):
    """Card row displaying an individual routing rule with squircle icon."""

    actionChanged = Signal(str, str)  # rule_id, new_action
    toggled = Signal(str, bool)       # rule_id, enabled
    deleted = Signal(str)             # rule_id

    def __init__(self, rule: RoutingRule, theme=None, parent=None):
        super().__init__(parent)
        self.rule = rule
        self.theme = theme

        self.setFixedHeight(58)
        self.setStyleSheet(
            "RoutingRuleRow { background: rgba(255,255,255,0.035); border: none; border-radius: 12px; } "
            "RoutingRuleRow:hover { background: rgba(255,255,255,0.06); }"
        )

        row_lay = QHBoxLayout(self)
        row_lay.setContentsMargins(10, 8, 12, 8)
        row_lay.setSpacing(12)

        # 1. Squircle icon
        self.icon_widget = SquircleIconWidget(size=40, radius=10, parent=self)
        self._load_icon()
        row_lay.addWidget(self.icon_widget, 0, Qt.AlignVCenter)

        # 2. Titles
        text_lay = QVBoxLayout()
        text_lay.setSpacing(2)
        text_lay.setAlignment(Qt.AlignVCenter)

        self.lbl_title = QLabel(rule.name or rule.value)
        self.lbl_title.setStyleSheet("font-size: 13px; font-weight: bold; color: #E6E0E9; background: transparent;")
        self.lbl_title.setMinimumWidth(0)
        self.lbl_title.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        text_lay.addWidget(self.lbl_title)

        type_text = tr("routing.dlg_app_tab") if rule.target_type == RULE_TYPE_APP else (
            tr("routing.dlg_domain_tab") if rule.target_type == RULE_TYPE_DOMAIN else tr("routing.dlg_ip_tab")
        )
        sub_display = f"{type_text} • {rule.value}" if rule.name != rule.value else type_text
        self.lbl_sub = QLabel(sub_display)
        self.lbl_sub.setStyleSheet("font-size: 11px; color: #938F99; background: transparent;")
        self.lbl_sub.setMinimumWidth(0)
        self.lbl_sub.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        text_lay.addWidget(self.lbl_sub)
        row_lay.addLayout(text_lay, stretch=1)

        # 3. Action pill button (clean badge, no emoji)
        self.btn_action = QPushButton(self)
        self.btn_action.setCursor(Qt.PointingHandCursor)
        self.btn_action.setFixedHeight(28)
        self._update_action_btn()
        self.btn_action.clicked.connect(self._cycle_action)
        row_lay.addWidget(self.btn_action, 0, Qt.AlignVCenter)

        # 4. Toggle switch
        self.switch_enabled = AnimatedToggleSwitch(parent=self)
        self.switch_enabled.setChecked(rule.enabled)
        self.switch_enabled.toggled.connect(lambda s: self.toggled.emit(self.rule.id, s))
        row_lay.addWidget(self.switch_enabled, 0, Qt.AlignVCenter)

        # 5. Delete button
        self.btn_delete = QPushButton("✕", self)
        self.btn_delete.setFixedSize(26, 26)
        self.btn_delete.setCursor(Qt.PointingHandCursor)
        self.btn_delete.setStyleSheet(
            "QPushButton { background: transparent; color: #938F99; border: none; font-size: 13px; font-weight: bold; border-radius: 13px; } "
            "QPushButton:hover { background: rgba(242,184,181,0.18); color: #F2B8B5; }"
        )
        self.btn_delete.clicked.connect(lambda: self.deleted.emit(self.rule.id))
        row_lay.addWidget(self.btn_delete, 0, Qt.AlignVCenter)

    def _load_icon(self):
        t_type = self.rule.target_type
        if t_type == RULE_TYPE_APP:
            pm = resolve_process_icon(self.rule.value, size=40)
            self.icon_widget.set_pixmap(pm)
        elif t_type == RULE_TYPE_DOMAIN:
            resolver = FaviconResolver.instance()
            pm = resolver.get_favicon(self.rule.value, size=40)
            self.icon_widget.set_pixmap(pm)
            resolver.faviconReady.connect(self._on_favicon_ready)
        else:
            sq = render_squircle_pixmap(None, size=40, radius=10, fallback_text="IP", bg_color="#2E3B4E")
            self.icon_widget.set_pixmap(sq)

    @Slot(str, object)
    def _on_favicon_ready(self, domain: str, pixmap):
        if self.rule.target_type == RULE_TYPE_DOMAIN:
            clean = self.rule.value.strip().lower()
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
        self.actionChanged.emit(self.rule.id, new_action)

    def _update_action_btn(self):
        act = self.rule.action
        if act == ACTION_DIRECT:
            text = tr("routing.action_direct")
            style = "background: rgba(129,199,132,0.18); color: #81C784;"
        elif act == ACTION_PROXY:
            text = tr("routing.action_proxy")
            style = "background: rgba(208,188,255,0.18); color: #D0BCFF;"
        else:
            text = tr("routing.action_block")
            style = "background: rgba(242,184,181,0.18); color: #F2B8B5;"

        self.btn_action.setText(text)
        self.btn_action.setStyleSheet(
            f"QPushButton {{ {style} border: none; font-size: 11px; font-weight: bold; padding: 4px 10px; border-radius: 7px; }}"
        )


class RoutingScreenView(QWidget):
    """Main view for the Routing section in Settings."""

    rulesChanged = Signal(list)

    def __init__(self, settings: dict, theme=None, parent=None):
        super().__init__(parent)
        self.settings = settings
        self.theme = theme

        self._rules: list[RoutingRule] = load_routing_rules(self.settings)
        self._filter_type: str | None = None

        self._setup_ui()
        self._rebuild_list()

    def _setup_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)

        # 1. Top action header
        header_row = QHBoxLayout()
        header_row.setSpacing(10)

        info_lay = QVBoxLayout()
        info_lay.setSpacing(2)
        lbl_desc = _WrappingLabel(tr("routing.desc"))
        lbl_desc.setStyleSheet("font-size: 12px; color: #938F99; background: transparent;")
        info_lay.addWidget(lbl_desc)
        header_row.addLayout(info_lay, stretch=1)

        btn_add = QPushButton(f"+ {tr('routing.add_rule')}", self)
        btn_add.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        btn_add.setCursor(Qt.PointingHandCursor)
        btn_add.setStyleSheet(
            "QPushButton { background: #D0BCFF; color: #381E72; border: none; "
            "padding: 7px 14px; font-size: 12px; font-weight: bold; border-radius: 9px; } "
            "QPushButton:hover { background: #EADDFF; }"
        )
        btn_add.clicked.connect(self._open_add_dialog)
        header_row.addWidget(btn_add)
        lay.addLayout(header_row)

        # 2. Filter pill row (no overflow, search removed)
        filter_row = QHBoxLayout()
        filter_row.setSpacing(6)

        self._btn_all = self._make_pill_btn(tr("routing.tab_all"), None)
        self._btn_apps = self._make_pill_btn(tr("routing.tab_apps"), RULE_TYPE_APP)
        self._btn_domains = self._make_pill_btn(tr("routing.tab_domains"), RULE_TYPE_DOMAIN)
        self._btn_ips = self._make_pill_btn(tr("routing.tab_ips"), RULE_TYPE_IP)

        filter_row.addWidget(self._btn_all)
        filter_row.addWidget(self._btn_apps)
        filter_row.addWidget(self._btn_domains)
        filter_row.addWidget(self._btn_ips)
        filter_row.addStretch()
        lay.addLayout(filter_row)

        # 3. Rules container
        self.rules_container = QVBoxLayout()
        self.rules_container.setSpacing(8)
        lay.addLayout(self.rules_container)

        # 4. Empty state
        self.empty_widget = QWidget(self)
        empty_lay = QVBoxLayout(self.empty_widget)
        empty_lay.setContentsMargins(12, 28, 12, 28)
        empty_lay.setSpacing(6)
        empty_lay.setAlignment(Qt.AlignCenter)

        self.lbl_empty_title = _WrappingLabel(tr("routing.empty_title"), self.empty_widget)
        self.lbl_empty_title.setAlignment(Qt.AlignCenter)
        self.lbl_empty_title.setStyleSheet("font-size: 13px; font-weight: bold; color: #E6E0E9; background: transparent;")
        empty_lay.addWidget(self.lbl_empty_title)

        self.lbl_empty_sub = _WrappingLabel(tr("routing.empty_sub"), self.empty_widget)
        self.lbl_empty_sub.setAlignment(Qt.AlignCenter)
        self.lbl_empty_sub.setStyleSheet("font-size: 12px; color: #938F99; background: transparent;")
        empty_lay.addWidget(self.lbl_empty_sub)

        self.lbl_empty = self.empty_widget
        lay.addWidget(self.empty_widget)

        self._update_filter_pill_styles()

    def _make_pill_btn(self, label: str, t_type: str | None) -> QPushButton:
        btn = QPushButton(label, self)
        btn.setCursor(Qt.PointingHandCursor)
        btn.clicked.connect(lambda: self._set_type_filter(t_type))
        return btn

    def _set_type_filter(self, t_type: str | None):
        self._filter_type = t_type
        self._update_filter_pill_styles()
        self._rebuild_list()

    def _update_filter_pill_styles(self):
        for btn, t in ((self._btn_all, None), (self._btn_apps, RULE_TYPE_APP),
                       (self._btn_domains, RULE_TYPE_DOMAIN), (self._btn_ips, RULE_TYPE_IP)):
            is_active = (t == self._filter_type)
            bg = "#4F378B" if is_active else "rgba(255,255,255,0.06)"
            color = "#FFFFFF" if is_active else "#938F99"
            btn.setStyleSheet(
                f"QPushButton {{ background: {bg}; color: {color}; border: none; "
                f"padding: 6px 12px; font-size: 12px; font-weight: bold; border-radius: 7px; }}"
            )

    def _rebuild_list(self):
        while self.rules_container.count():
            item = self.rules_container.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

        filtered = [
            r for r in self._rules
            if self._filter_type is None or r.target_type == self._filter_type
        ]

        self.lbl_empty.setVisible(len(filtered) == 0)

        for rule in filtered:
            row = RoutingRuleRow(rule, theme=self.theme, parent=self)
            row.actionChanged.connect(self._on_rule_action_changed)
            row.toggled.connect(self._on_rule_toggled)
            row.deleted.connect(self._on_rule_deleted)
            self.rules_container.addWidget(row)

    def _open_add_dialog(self):
        dlg = AddRoutingRuleDialog(parent=self.window(), theme=self.theme)
        dlg.ruleCreated.connect(self._on_rule_created)
        dlg.show()

    def _on_rule_created(self, rule: RoutingRule):
        self._rules.insert(0, rule)
        self._save_and_emit()
        self._rebuild_list()

    def _on_rule_action_changed(self, rule_id: str, new_action: str):
        for r in self._rules:
            if r.id == rule_id:
                r.action = new_action
                break
        self._save_and_emit()

    def _on_rule_toggled(self, rule_id: str, enabled: bool):
        for r in self._rules:
            if r.id == rule_id:
                r.enabled = enabled
                break
        self._save_and_emit()

    def _on_rule_deleted(self, rule_id: str):
        self._rules = [r for r in self._rules if r.id != rule_id]
        self._save_and_emit()
        self._rebuild_list()

    def _save_and_emit(self):
        save_routing_rules(self.settings, self._rules)
        serialized = [r.to_dict() for r in self._rules]
        self.rulesChanged.emit(serialized)
