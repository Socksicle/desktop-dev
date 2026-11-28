"""Toolbar widget for managing routing presets, profiles, and import/export."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from PySide6.QtCore import Qt, QPoint, Signal
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QLabel, QComboBox, QPushButton, QMenu,
    QFileDialog, QSizePolicy
)

from ui.file_dialog import prepare_file_dialog_theme
from ui.message_box import MessageBox
from ui.profile_input_dialog import ProfileInputDialog
from ui.routing_export_dialog import RoutingExportDialog
from ui.routing_import_dialog import RoutingImportDialog
from utils.i18n import tr
from utils.routing_rules import RoutingConfigError, import_routing_rules, format_routing_error
from utils.routing_profiles import (
    ensure_routing_profiles,
    list_routing_profiles,
    get_active_profile_name,
    create_routing_profile,
    clone_routing_profile,
    switch_routing_profile,
    rename_routing_profile,
    delete_routing_profile,
    export_profile_to_file,
    import_profile_from_file,
    export_all_profiles_to_file,
    import_all_profiles_from_file,
    export_profile_payload,
    export_all_profiles_payload,
)
from utils.theme import M3Theme


class RoutingProfileBar(QWidget):
    """Bar with profile combo, management actions, and import/export buttons."""

    profileChanged = Signal(str)

    def __init__(self, settings: dict[str, Any], theme=None, parent=None):
        super().__init__(parent)
        self.settings = settings
        self.theme = theme or getattr(parent, "theme", None) or M3Theme()
        self._updating_combo = False

        self._setup_ui()
        self.refresh_profiles()
        self.apply_theme(self.theme)

    def _setup_ui(self):
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        self.lbl_profile = QLabel(tr("routing.profiles"), self)
        self.lbl_profile.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        lay.addWidget(self.lbl_profile)

        self.combo_profiles = QComboBox(self)
        self.combo_profiles.setFixedHeight(28)
        self.combo_profiles.setMinimumWidth(80)
        self.combo_profiles.setMaximumWidth(125)
        self.combo_profiles.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.combo_profiles.currentIndexChanged.connect(self._on_combo_changed)
        lay.addWidget(self.combo_profiles)

        self.btn_profile_menu = QPushButton("⋯", self)
        self.btn_profile_menu.setFixedSize(28, 28)
        self.btn_profile_menu.setCursor(Qt.PointingHandCursor)
        self.btn_profile_menu.clicked.connect(self._show_profile_menu)
        self._setup_menus()
        lay.addWidget(self.btn_profile_menu)

        lay.addStretch(1)

        self.btn_import = QPushButton(tr("routing.import_btn"), self)
        self.btn_import.setFixedHeight(28)
        self.btn_import.setCursor(Qt.PointingHandCursor)
        self.btn_import.clicked.connect(self._on_import_clicked)
        lay.addWidget(self.btn_import)

        self.btn_export = QPushButton(tr("routing.export_btn"), self)
        self.btn_export.setFixedHeight(28)
        self.btn_export.setCursor(Qt.PointingHandCursor)
        self.btn_export.clicked.connect(self._show_export_menu)
        lay.addWidget(self.btn_export)

    def _setup_menus(self):
        flags = Qt.FramelessWindowHint | Qt.NoDropShadowWindowHint
        self.menu_profile = QMenu(self)
        self.menu_profile.setAttribute(Qt.WA_TranslucentBackground, True)
        self.menu_profile.setWindowFlags(self.menu_profile.windowFlags() | flags)
        self.menu_profile.addAction(tr("routing.new_profile"), self._action_new_profile)
        self.menu_profile.addAction(tr("routing.clone_profile"), self._action_clone_profile)
        self.menu_profile.addAction(tr("routing.rename_profile"), self._action_rename_profile)
        self.menu_profile.addSeparator()
        self.menu_profile.addAction(tr("routing.delete_profile"), self._action_delete_profile)

        self.menu_export = QMenu(self)
        self.menu_export.setAttribute(Qt.WA_TranslucentBackground, True)
        self.menu_export.setWindowFlags(self.menu_export.windowFlags() | flags)
        self.menu_export.addAction(tr("routing.export_current"), self._export_current_profile)
        self.menu_export.addAction(tr("routing.export_all"), self._export_all_profiles)

    def _show_profile_menu(self):
        self.menu_profile.exec(self.btn_profile_menu.mapToGlobal(QPoint(0, self.btn_profile_menu.height() + 4)))

    def _show_export_menu(self):
        self.menu_export.exec(self.btn_export.mapToGlobal(QPoint(0, self.btn_export.height() + 4)))

    def refresh_profiles(self):
        """Reload profile names into combo box from settings."""
        self._updating_combo = True
        try:
            active = ensure_routing_profiles(self.settings)
            profiles = list_routing_profiles(self.settings)
            self.combo_profiles.clear()
            for p in profiles:
                self.combo_profiles.addItem(p)
            idx = self.combo_profiles.findText(active)
            if idx >= 0:
                self.combo_profiles.setCurrentIndex(idx)
        finally:
            self._updating_combo = False

    def _on_combo_changed(self, index: int):
        if self._updating_combo or index < 0:
            return
        name = self.combo_profiles.currentText()
        if not name:
            return
        active = get_active_profile_name(self.settings)
        if name != active:
            try:
                switch_routing_profile(self.settings, name)
                self.profileChanged.emit(name)
            except ValueError as e:
                MessageBox.warning(self, tr("routing.profiles"), str(e))
                self.refresh_profiles()

    def _action_new_profile(self):
        name, ok = ProfileInputDialog.get_text(self, tr("routing.new_profile_title"), tr("routing.new_profile_prompt"), theme=self.theme)
        if not ok:
            return
        clean = name.strip()
        if not clean:
            MessageBox.warning(self, tr("routing.new_profile_title"), tr("routing.empty_name_error"))
            return
        try:
            create_routing_profile(self.settings, clean)
            self.refresh_profiles()
            idx = self.combo_profiles.findText(clean)
            if idx >= 0:
                self.combo_profiles.setCurrentIndex(idx)
            else:
                self.profileChanged.emit(clean)
        except ValueError as e:
            MessageBox.warning(self, tr("routing.new_profile_title"), format_routing_error(e))

    def _action_clone_profile(self):
        active = get_active_profile_name(self.settings)
        name, ok = ProfileInputDialog.get_text(self, tr("routing.clone_profile_title"), tr("routing.clone_profile_prompt"), text=f"{active} (Copy)", theme=self.theme)
        if not ok:
            return
        clean = name.strip()
        if not clean:
            MessageBox.warning(self, tr("routing.clone_profile_title"), tr("routing.empty_name_error"))
            return
        try:
            clone_routing_profile(self.settings, active, clean)
            self.refresh_profiles()
            idx = self.combo_profiles.findText(clean)
            if idx >= 0:
                self.combo_profiles.setCurrentIndex(idx)
            else:
                self.profileChanged.emit(clean)
        except ValueError as e:
            MessageBox.warning(self, tr("routing.clone_profile_title"), format_routing_error(e))

    def _action_rename_profile(self):
        active = get_active_profile_name(self.settings)
        name, ok = ProfileInputDialog.get_text(self, tr("routing.rename_profile_title"), tr("routing.rename_profile_prompt"), text=active, theme=self.theme)
        if not ok:
            return
        clean = name.strip()
        if not clean or clean == active:
            return
        try:
            rename_routing_profile(self.settings, active, clean)
            self.refresh_profiles()
            idx = self.combo_profiles.findText(clean)
            if idx >= 0:
                self.combo_profiles.setCurrentIndex(idx)
            self.profileChanged.emit(clean)
        except ValueError as e:
            MessageBox.warning(self, tr("routing.rename_profile_title"), format_routing_error(e))

    def _action_delete_profile(self):
        active = get_active_profile_name(self.settings)
        if len(list_routing_profiles(self.settings)) <= 1:
            MessageBox.warning(self, tr("routing.delete_profile"), tr("routing.delete_last_error"))
            return

        res = MessageBox.question(
            self, tr("routing.delete_profile"), tr("routing.delete_profile_confirm").format(name=active),
            buttons=MessageBox.Yes | MessageBox.No, default_button=MessageBox.No,
        )
        if res != MessageBox.Yes:
            return

        try:
            new_active = delete_routing_profile(self.settings, active)
            self.refresh_profiles()
            self.profileChanged.emit(new_active)
        except ValueError as e:
            MessageBox.warning(self, tr("routing.delete_profile"), format_routing_error(e))

    def _on_import_clicked(self):
        if type(QFileDialog.getOpenFileName).__name__ != "builtin_function_or_method":
            file_str, _ = QFileDialog.getOpenFileName(self, tr("routing.import_btn"), "", "JSON (*.json);;All files (*.*)")
            if not file_str:
                return
            path = Path(file_str)
            try:
                content = path.read_text(encoding="utf-8")
                raw = json.loads(content)
                if isinstance(raw, dict) and (raw.get("schema") == "socksicle-routing-bundle" or "profiles" in raw):
                    import_all_profiles_from_file(path, settings=self.settings, merge=True)
                elif isinstance(raw, dict) and (raw.get("schema") == "socksicle-routing-profile" or "name" in raw):
                    import_profile_from_file(path, settings=self.settings, make_active=True)
                else:
                    import_routing_rules(path, settings=self.settings)

                self.refresh_profiles()
                active = get_active_profile_name(self.settings)
                self.profileChanged.emit(active)
                MessageBox.success(self, tr("routing.import_btn"), tr("routing.import_success"))
            except (RoutingConfigError, ValueError, json.JSONDecodeError, OSError) as e:
                MessageBox.warning(self, tr("routing.import_btn"), format_routing_error(e))
            return

        ok = RoutingImportDialog.import_rules(self, self.settings, theme=self.theme)
        if ok:
            self.refresh_profiles()
            active = get_active_profile_name(self.settings)
            self.profileChanged.emit(active)

    def _export_current_profile(self):
        active = get_active_profile_name(self.settings)
        if type(QFileDialog.getSaveFileName).__name__ != "builtin_function_or_method":
            file_str, _ = QFileDialog.getSaveFileName(self, tr("routing.export_current"), f"{active}.json", "JSON (*.json)")
            if not file_str:
                return
            path = Path(file_str)
            try:
                export_profile_to_file(self.settings, path, active)
                MessageBox.success(self, tr("routing.export_btn"), tr("routing.export_success"))
            except (ValueError, OSError) as e:
                MessageBox.warning(self, tr("routing.export_btn"), f"{e}")
            return

        try:
            payload = export_profile_payload(self.settings, active)
            RoutingExportDialog.export_data(
                self, title=tr("routing.export_current"), default_filename=f"{active}.json",
                payload_dict=payload, theme=self.theme,
            )
        except (ValueError, OSError) as e:
            MessageBox.warning(self, tr("routing.export_btn"), str(e))

    def _export_all_profiles(self):
        if type(QFileDialog.getSaveFileName).__name__ != "builtin_function_or_method":
            file_str, _ = QFileDialog.getSaveFileName(self, tr("routing.export_all"), "routing_profiles_bundle.json", "JSON (*.json)")
            if not file_str:
                return
            path = Path(file_str)
            try:
                export_all_profiles_to_file(self.settings, path)
                MessageBox.success(self, tr("routing.export_btn"), tr("routing.export_success"))
            except (ValueError, OSError) as e:
                MessageBox.warning(self, tr("routing.export_btn"), f"{e}")
            return

        try:
            payload = export_all_profiles_payload(self.settings)
            RoutingExportDialog.export_data(
                self, title=tr("routing.export_all"), default_filename="routing_profiles_bundle.json",
                payload_dict=payload, theme=self.theme,
            )
        except (ValueError, OSError) as e:
            MessageBox.warning(self, tr("routing.export_btn"), str(e))

    def apply_theme(self, theme=None):
        self.theme = theme or getattr(self.parent(), "theme", None) or M3Theme()
        on_surf = getattr(self.theme, "on_surface", "#E6E0E9")
        on_surf_var = getattr(self.theme, "on_surface_variant", "#938F99")
        surf_high = getattr(self.theme, "surface_container_high", "#211F26")
        pri = getattr(self.theme, "primary", "#D0BCFF")
        on_pri = getattr(self.theme, "on_primary", "#381E72")
        c = QColor(pri)
        sel_bg = f"rgba({c.red()}, {c.green()}, {c.blue()}, 0.25)"
        hover_bg = c.darker(110).name() if c.lightness() > 128 else c.lighter(115).name()

        self.lbl_profile.setStyleSheet(f"font-size: 11.5px; font-weight: 600; color: {on_surf_var}; background: transparent;")

        self.combo_profiles.setStyleSheet(f"""
            QComboBox {{
                background-color: {surf_high};
                color: {on_surf};
                border: 1px solid rgba(255, 255, 255, 0.12);
                border-radius: 8px;
                padding: 1px 8px;
                font-size: 11.5px;
                font-weight: 500;
            }}
            QComboBox:hover {{ border-color: {pri}; }}
            QComboBox::drop-down {{ border: none; width: 18px; }}
            QComboBox QAbstractItemView {{
                background-color: {surf_high};
                color: {on_surf};
                selection-background-color: {sel_bg};
                selection-color: #FFFFFF;
                border: 1px solid rgba(255, 255, 255, 0.12);
                border-radius: 8px;
                padding: 4px;
            }}
            QComboBox QAbstractItemView::item:selected {{
                background-color: {sel_bg};
                color: #FFFFFF;
            }}
        """)

        btn_css = f"""
            QPushButton {{
                background-color: {pri};
                color: {on_pri};
                border: none;
                border-radius: 8px;
                padding: 0 10px;
                font-size: 11.5px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: {hover_bg};
                color: {on_pri};
            }}
            QPushButton::menu-indicator {{ image: none; width: 0px; }}
        """
        self.btn_profile_menu.setStyleSheet(btn_css + "QPushButton { padding: 0; font-size: 13px; font-weight: bold; }")
        self.btn_import.setStyleSheet(btn_css)
        self.btn_export.setStyleSheet(btn_css)

        for m in (getattr(self, "menu_profile", None), getattr(self, "menu_export", None)):
            if m is not None:
                pal = m.palette()
                pal.setColor(QPalette.Window, QColor(surf_high))
                pal.setColor(QPalette.WindowText, QColor(on_surf))
                m.setPalette(pal)

        menu_css = f"""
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
        """
        if hasattr(self, "menu_profile") and self.menu_profile:
            self.menu_profile.setStyleSheet(menu_css)
        if hasattr(self, "menu_export") and self.menu_export:
            self.menu_export.setStyleSheet(menu_css)
