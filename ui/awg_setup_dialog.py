"""Read-only setup instructions shown after saving the verified Linux archive."""

from pathlib import Path

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QApplication, QDialog, QHBoxLayout, QLabel, QPlainTextEdit, QPushButton, QVBoxLayout

from utils.awg_setup import LINUX_PACKAGE_NOTES, linux_setup_commands, linux_setup_files
from utils.i18n import tr


class AwgLinuxSetupDialog(QDialog):
    def __init__(self, archive: Path, parent, theme):
        super().__init__(parent)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setWindowTitle(tr("awg.setup_button"))
        self.resize(620, 480)
        layout = QVBoxLayout(self)

        def info(text: str) -> QLabel:
            label = QLabel(text, self)
            label.setTextFormat(Qt.PlainText)
            label.setWordWrap(True)
            label.setTextInteractionFlags(Qt.TextSelectableByMouse | Qt.TextSelectableByKeyboard)
            layout.addWidget(label)
            return label

        path_text = str(archive)
        shown_path = path_text if path_text.isprintable() else repr(path_text)
        self.archive_label = info(tr("awg.setup_archive").format(path=shown_path))
        commands = linux_setup_commands(archive)
        info(tr("awg.setup_manual" if commands else "awg.setup_missing_helper"))

        self.instructions = QPlainTextEdit(self)
        self.instructions.setReadOnly(True)
        self.instructions.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.instructions.setPlainText(commands or linux_setup_files())
        self.instructions.setStyleSheet(
            f"QPlainTextEdit {{ background: {theme.surface_variant}; color: {theme.on_surface}; "
            f"border: 1px solid {theme.outline_variant}; border-radius: 8px; padding: 6px; "
            'font-family: "monospace"; }'
        )
        layout.addWidget(self.instructions, 1)
        info(tr("awg.setup_polkit"))

        buttons = QHBoxLayout()
        layout.addLayout(buttons)
        self.copy_button = None
        if commands is not None:
            self.copy_button = QPushButton(tr("awg.setup_copy"), self)
            self.copy_button.setStyleSheet(theme.get_button_style("tonal"))
            self.copy_button.clicked.connect(lambda: QApplication.clipboard().setText(commands))
            buttons.addWidget(self.copy_button)
        notes = QPushButton(tr("awg.setup_release"), self)
        notes.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(LINUX_PACKAGE_NOTES)))
        buttons.addWidget(notes)
        buttons.addStretch()
        close = QPushButton(tr("dlg.close"), self)
        close.setStyleSheet(theme.get_button_style("filled"))
        close.clicked.connect(self.reject)
        buttons.addWidget(close)
