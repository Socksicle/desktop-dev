"""Tests for centralized QSS builder and widget role helpers."""
from PySide6.QtWidgets import QLabel

from ui.theme_qss import build_app_stylesheet, set_role
from utils.theme import M3Theme


def test_set_role_sets_property_and_repolishes(qapp):
    lbl = QLabel("Ready")
    set_role(lbl, "status-idle")
    assert lbl.property("role") == "status-idle"

    set_role(lbl, "status-ok", repolish=True)
    assert lbl.property("role") == "status-ok"


def test_build_app_stylesheet_contains_theme_tokens_and_roles():
    theme = M3Theme(preset_key="ocean")
    qss = build_app_stylesheet(theme)

    assert "QFrame#rootContainer" in qss
    assert theme.surface in qss
    assert theme.primary in qss
    for role in (
        'role="transparent-box"',
        'role="header-row"',
        'role="header-title"',
        'role="header-close-btn"',
        'role="status-idle"',
        'role="status-ok"',
        'role="status-error"',
        'role="telemetry-card"',
        'role="active-server-card"',
        'role="ping-good"',
    ):
        assert role in qss
