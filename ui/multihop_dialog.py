"""Explicit session-only selection of the two hops."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QComboBox, QLabel, QSizePolicy, QVBoxLayout, QWidget

from utils.engines.singbox_multihop import valid_multihop_pair
from utils.i18n import tr
from utils.server_model import server_identity

from .message_box import MessageBox
from .screen_settings import SettingsScreen, _SettingsComboBox


class MultiHopDialog(MessageBox):
    def __init__(self, servers, selected_exit, parent, theme, selected_entry=None, allow_connect=True):
        super().__init__(parent, title="Multi-Hop", text=tr("multihop.help"), theme=theme)
        form = QWidget(self.card)
        layout = QVBoxLayout(form)
        layout.setContentsMargins(0, 4, 0, 4)
        self.entry = _SettingsComboBox(form)
        self.exit = _SettingsComboBox(form)
        form.setStyleSheet(SettingsScreen._combobox_stylesheet(self.theme))
        entry_index = exit_index = -1
        for index, server in enumerate(servers, start=1):
            label = f"{server.name} \u00b7 {server.protocol.value.upper()}"
            if len(label) > 40:
                label = label[:39] + "\u2026"
            label = f"{index}. {label}"
            self.entry.addItem(label, server)
            self.exit.addItem(label, server)
            identity = server_identity(server)
            if identity == selected_entry:
                entry_index = index - 1
            if identity == selected_exit:
                exit_index = index - 1
        self.entry.setAccessibleName(tr("multihop.entry"))
        self.exit.setAccessibleName(tr("multihop.exit"))
        self.entry.setPlaceholderText(tr("multihop.choose"))
        self.exit.setPlaceholderText(tr("multihop.choose"))
        self.entry.setCurrentIndex(entry_index)
        self.exit.setCurrentIndex(exit_index)
        for label_key, picker in (("multihop.entry", self.entry), ("multihop.exit", self.exit)):
            label = QLabel(tr(label_key), form)
            label.setWordWrap(True)
            label.setStyleSheet(f"color: {self.theme.on_surface_variant}; background: transparent;")
            label.setBuddy(picker)
            picker.set_chevron_color(self.theme.on_surface_variant)
            picker.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
            picker.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
            picker.setMinimumContentsLength(12)
            layout.addWidget(label)
            layout.addWidget(picker)
        self.card_layout.insertWidget(self.card_layout.indexOf(self.btn_layout), form)
        self.setStandardButtons(MessageBox.Cancel)
        action_key = "tray.connect" if allow_connect else "multihop.apply"
        self.confirm_button = self.addButton(tr(action_key), MessageBox.ButtonRole.AcceptRole)
        self.setDefaultButton(self.confirm_button)
        self.entry.currentIndexChanged.connect(self._sync_controls)
        self.exit.currentIndexChanged.connect(self._sync_controls)
        self._sync_controls()
        self.entry.setFocus(Qt.OtherFocusReason)

    def pair(self):
        return self.entry.currentData(), self.exit.currentData()

    def _sync_controls(self):
        entry, exit_node = self.pair()
        self.confirm_button.setEnabled(bool(entry and exit_node and valid_multihop_pair(entry, exit_node)))
