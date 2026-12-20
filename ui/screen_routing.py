"""Routing Screen: Per-App, Domain, and IP traffic management."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QSizePolicy, QFileDialog,
)

from ui.add_routing_rule_dialog import AddRoutingRuleDialog
from ui.message_box import MessageBox
from ui.profile_input_dialog import ProfileInputDialog
from ui.routing_export_dialog import RoutingExportDialog
from ui.routing_profile_bar import RoutingProfileBar
from ui.routing_rule_row import RoutingRuleRow
from ui.routing_section import RoutingSection, RoutingSectionHeader
from ui.segmented_pill_bar import SegmentedPillBar
from utils.i18n import tr
from utils.routing_profiles import (
    MAIN_SECTION_NAME,
    ensure_routing_profiles,
    get_profile_rules,
    save_section_rules,
    rename_routing_profile,
    delete_routing_profile,
    export_profile_payload,
    export_profile_to_file,
)
from utils.routing_rules import (
    RoutingRule, RULE_TYPE_APP, RULE_TYPE_DOMAIN, RULE_TYPE_IP,
    load_routing_rules, format_routing_error,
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

        ensure_routing_profiles(self.settings)
        self._rules: list[RoutingRule] = load_routing_rules(self.settings)
        self._filter_type: str | None = None
        self._collapsed_sections: set[str] = set()
        self._target_section: str = MAIN_SECTION_NAME
        self._section_widgets: list[QWidget] = []
        self._sections: dict[str, RoutingSection] = {}

        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
        self._setup_ui()
        self.apply_theme(self.theme)
        self._rebuild_list()

    def _setup_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(14)

        # 1. Top action header
        header_row = QHBoxLayout()
        header_row.setSpacing(12)

        self.lbl_desc = QLabel(tr("routing.desc"), self)
        self.lbl_desc.setWordWrap(True)
        # Wrap to the space left by the add button instead of widening the panel.
        desc_policy = QSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        desc_policy.setHeightForWidth(True)
        self.lbl_desc.setSizePolicy(desc_policy)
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

        self.filter_bar = SegmentedPillBar(
            [tr("routing.tab_all"), tr("routing.tab_apps"), tr("routing.tab_domains"), tr("routing.tab_ips")],
            theme=self.theme,
            parent=self,
        )
        self.filter_bar.currentChanged.connect(self._on_filter_tab_changed)
        lay.addWidget(self.filter_bar)

        # 3. Rules container
        self.rules_container_widget = QWidget(self)
        self.rules_container_widget.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
        self.rules_container = QVBoxLayout(self.rules_container_widget)
        self.rules_container.setContentsMargins(0, 0, 0, 0)
        self.rules_container.setSpacing(8)
        lay.addWidget(self.rules_container_widget)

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
        for w in self._section_widgets:
            if hasattr(w, "apply_theme"):
                w.apply_theme(theme)

    apply_theme_fast = apply_theme

    @property
    def _section_rows(self):
        return {name: section.rows for name, section in self._sections.items()}

    def _on_filter_tab_changed(self, idx: int):
        type_map = [None, RULE_TYPE_APP, RULE_TYPE_DOMAIN, RULE_TYPE_IP]
        self._filter_type = type_map[idx]
        self._rebuild_list()

    def _clear_section_widgets(self):
        for w in self._sections.values():
            w.animation.stop()
            self.rules_container.removeWidget(w)
            w.hide()
            w.deleteLater()
        self._section_widgets.clear()
        self._sections.clear()

    def _rebuild_list(self):
        ensure_routing_profiles(self.settings)
        self._rules = load_routing_rules(self.settings)
        self._clear_section_widgets()

        sections = list(self.settings["routing_profiles"].keys())
        has_custom_sections = any(s != MAIN_SECTION_NAME for s in sections)

        for sec_name in sections:
            sec_rules = get_profile_rules(self.settings, sec_name)
            filtered = [
                r for r in sec_rules
                if self._filter_type is None or r.target_type == self._filter_type
            ]
            if not filtered and (self._filter_type is not None or not has_custom_sections):
                continue

            expanded = sec_name not in self._collapsed_sections
            active_cnt = sum(1 for r in filtered if r.enabled)
            header = RoutingSectionHeader(
                sec_name,
                total_count=len(filtered),
                active_count=active_cnt,
                expanded=expanded,
                theme=self.theme,
                parent=self.rules_container_widget,
            )
            header.collapseToggled.connect(self._on_section_collapse_toggled)
            header.addRuleRequested.connect(self._open_add_dialog_for_section)
            header.renameRequested.connect(self._on_section_rename)
            header.exportRequested.connect(self._on_section_export)
            header.deleteRequested.connect(self._on_section_delete)
            self._section_widgets.append(header)

            rows_for_sec: list[QWidget] = []
            for rule in filtered:
                row = RoutingRuleRow(rule, theme=self.theme, parent=self.rules_container_widget)
                row.actionChanged.connect(self._on_rule_action_changed)
                row.toggled.connect(self._on_rule_toggled)
                row.deleted.connect(self._on_rule_deleted)
                self._section_widgets.append(row)
                rows_for_sec.append(row)
            section = RoutingSection(header, rows_for_sec, expanded, self.rules_container_widget)
            section.resized.connect(self._refresh_height)
            self._sections[sec_name] = section
            self.rules_container.addWidget(section)
            section.show()

        show_empty = not self._sections
        if show_empty:
            key = "routing.no_matches" if self._rules else "routing.empty_title"
            self.lbl_empty_title.setText(tr(key))
            self.lbl_empty_sub.setVisible(not self._rules)
        self.empty_widget.setVisible(show_empty)
        self.rules_container_widget.setVisible(not show_empty)

        self._refresh_height()

    def _refresh_height(self):
        self.rules_container.invalidate()
        self.rules_container.activate()
        self.rules_container_widget.updateGeometry()
        self.empty_widget.updateGeometry()
        if self.layout() is not None:
            self.layout().invalidate()
            self.layout().activate()
        self.updateGeometry()
        if self.parentWidget():
            self.parentWidget().updateGeometry()
        self.contentResized.emit()

    def _on_section_collapse_toggled(self, section_name: str):
        if section_name in self._collapsed_sections:
            self._collapsed_sections.discard(section_name)
            expanded = True
        else:
            self._collapsed_sections.add(section_name)
            expanded = False
        self._sections[section_name].set_expanded(expanded)

    def _open_add_dialog(self):
        self._open_add_dialog_for_section(MAIN_SECTION_NAME)

    def _open_add_dialog_for_section(self, section_name: str):
        self._target_section = section_name or MAIN_SECTION_NAME
        from utils.window_utils import find_overlay_target
        target = find_overlay_target(self.window()) or self.window()
        dlg = AddRoutingRuleDialog(parent=target, theme=self.theme)
        dlg.ruleCreated.connect(self._on_rule_created)
        dlg.show()

    def _on_rule_created(self, rule: RoutingRule):
        ensure_routing_profiles(self.settings)
        target = self._target_section if self._target_section in self.settings["routing_profiles"] else MAIN_SECTION_NAME
        sec_rules = get_profile_rules(self.settings, target)
        sec_rules.insert(0, rule)
        save_section_rules(self.settings, target, sec_rules)
        self._collapsed_sections.discard(target)
        self._rules = load_routing_rules(self.settings)
        self.rulesChanged.emit([r.to_dict() for r in self._rules])
        self._rebuild_list()

    def _on_rule_action_changed(self, rule_id: str, new_action: str):
        ensure_routing_profiles(self.settings)
        for sec_name in list(self.settings["routing_profiles"].keys()):
            sec_rules = get_profile_rules(self.settings, sec_name)
            changed = False
            for r in sec_rules:
                if r.id == rule_id:
                    r.action = new_action
                    changed = True
            if changed:
                save_section_rules(self.settings, sec_name, sec_rules)
        self._rules = load_routing_rules(self.settings)
        self.rulesChanged.emit([r.to_dict() for r in self._rules])

    def _on_rule_toggled(self, rule_id: str, enabled: bool):
        ensure_routing_profiles(self.settings)
        for sec_name in list(self.settings["routing_profiles"].keys()):
            sec_rules = get_profile_rules(self.settings, sec_name)
            changed = False
            for r in sec_rules:
                if r.id == rule_id:
                    r.enabled = enabled
                    changed = True
            if changed:
                save_section_rules(self.settings, sec_name, sec_rules)
        self._rules = load_routing_rules(self.settings)
        self.rulesChanged.emit([r.to_dict() for r in self._rules])
        self._rebuild_list()

    def _on_rule_deleted(self, rule_id: str):
        if not rule_id:
            return
        ensure_routing_profiles(self.settings)
        for sec_name in list(self.settings["routing_profiles"].keys()):
            sec_rules = get_profile_rules(self.settings, sec_name)
            filtered = [r for r in sec_rules if r.id != rule_id]
            if len(filtered) != len(sec_rules):
                save_section_rules(self.settings, sec_name, filtered)
        self._rules = load_routing_rules(self.settings)
        self.rulesChanged.emit([r.to_dict() for r in self._rules])
        self._rebuild_list()

    def _on_section_rename(self, section_name: str):
        name, ok = ProfileInputDialog.get_text(
            self, tr("routing.rename_section"), tr("routing.rename_profile_prompt"),
            text=section_name, theme=self.theme,
        )
        if not ok or not name.strip() or name.strip() == section_name:
            return
        try:
            new_name = rename_routing_profile(self.settings, section_name, name.strip())
            if section_name in self._collapsed_sections:
                self._collapsed_sections.discard(section_name)
                self._collapsed_sections.add(new_name)
            self._rebuild_list()
        except ValueError as e:
            MessageBox.warning(self, tr("routing.rename_section"), format_routing_error(e))

    def _on_section_export(self, section_name: str):
        if type(QFileDialog.getSaveFileName).__name__ != "builtin_function_or_method":
            file_str, _ = QFileDialog.getSaveFileName(self, tr("routing.export_section"), f"{section_name}.json", "JSON (*.json)")
            if not file_str:
                return
            try:
                export_profile_to_file(self.settings, file_str, section_name)
                MessageBox.success(self, tr("routing.export_btn"), tr("routing.export_success"))
            except (ValueError, OSError) as e:
                MessageBox.warning(self, tr("routing.export_btn"), str(e))
            return
        try:
            payload = export_profile_payload(self.settings, section_name)
            RoutingExportDialog.export_data(
                self, title=tr("routing.export_section"),
                default_filename=f"{section_name}.json",
                payload_dict=payload, theme=self.theme,
            )
        except (ValueError, OSError) as e:
            MessageBox.warning(self, tr("routing.export_btn"), str(e))

    def _on_section_delete(self, section_name: str):
        res = MessageBox.question(
            self, tr("routing.delete_section"),
            tr("routing.delete_section_confirm").format(name=section_name),
            buttons=MessageBox.Yes | MessageBox.No, default_button=MessageBox.No,
        )
        if res != MessageBox.Yes:
            return
        try:
            delete_routing_profile(self.settings, section_name)
            self._collapsed_sections.discard(section_name)
            self._rules = load_routing_rules(self.settings)
            self.rulesChanged.emit([r.to_dict() for r in self._rules])
            self._rebuild_list()
        except ValueError as e:
            MessageBox.warning(self, tr("routing.delete_section"), format_routing_error(e))

    def _on_profile_changed(self, _profile_name: str):
        self._rules = load_routing_rules(self.settings)
        self._rebuild_list()
        self.rulesChanged.emit([r.to_dict() for r in self._rules])
