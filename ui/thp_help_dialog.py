from PySide6.QtCore import QByteArray, Qt
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from ui.message_box import MessageBox
from utils.i18n import tr
from utils.platform_utils import get_app_dir
from utils.theme import M3Theme


def show_thp_help(parent: QWidget, theme: M3Theme) -> None:
    dialog = MessageBox(
        parent, MessageBox.Icon.Information, tr("ping.thp_help_title"),
        text=tr("ping.thp_help_legend").format(failed=tr("item.unreachable")),
        buttons=MessageBox.StandardButton.Ok, theme=theme,
    )
    dialog.card_layout.setSpacing(10)

    lanes = (
        ("direct", "TCP", "port"),
        ("profile", "TCP + TLS", "host"),
    )
    for mode, protocol, destination in lanes:
        lane = QFrame(dialog.card)
        lane.setObjectName("thpLane")
        lane.setStyleSheet(
            f"QFrame#thpLane {{ background: {theme.surface_container_high}; border-radius: 14px; }}"
            f"QLabel {{ background: transparent; border: none; color: {theme.on_surface}; font-size: 12px; }}"
        )
        layout = QVBoxLayout(lane)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(4)

        heading = QLabel(f"{tr(f'ping.thp_help_{mode}')} · {protocol}", lane)
        heading.setWordWrap(True)
        heading.setAlignment(Qt.AlignCenter)
        heading.setStyleSheet(f"font-weight: 600; color: {theme.primary}; font-size: 13px;")
        layout.addWidget(heading)

        svg = QSvgWidget(lane)
        svg.setObjectName(f"thp_{mode}_route")
        source = (get_app_dir() / "assets" / "icons" / f"thp_{mode}.svg").read_bytes()
        svg.load(QByteArray(source.replace(b"currentColor", theme.primary.encode("ascii"))))
        svg.setFixedSize(svg.sizeHint())
        layout.addWidget(svg, alignment=Qt.AlignHCenter)

        labels = QHBoxLayout()
        labels.setSpacing(0)
        labels.addStretch(1)
        keys = ("app", "profile_node" if mode == "profile" else "", destination)
        for key in keys:
            label = QLabel(tr(f"ping.thp_help_{key}") if key else "", lane)
            label.setWordWrap(True)
            label.setFixedWidth(svg.width() // len(keys))
            label.setAlignment(Qt.AlignHCenter | Qt.AlignTop)
            labels.addWidget(label)
        labels.addStretch(1)
        layout.addLayout(labels)

        detail = QLabel(tr(f"ping.thp_help_{mode}_detail"), lane)
        detail.setAlignment(Qt.AlignCenter)
        detail.setWordWrap(True)
        detail.setStyleSheet(f"color: {theme.on_surface_variant};")
        layout.addWidget(detail)
        dialog.card_layout.insertWidget(dialog.card_layout.indexOf(dialog.lbl_text), lane)

    dialog.exec()
    dialog.deleteLater()
