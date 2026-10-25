import pytest
from unittest.mock import patch, MagicMock
from PySide6.QtGui import QPixmap, QColor
from PySide6.QtCore import Qt

from utils.routing_rules import (
    RoutingRule,
    RULE_TYPE_APP,
    RULE_TYPE_DOMAIN,
    RULE_TYPE_IP,
    ACTION_DIRECT,
    ACTION_PROXY,
    ACTION_BLOCK,
    validate_rule_value,
    clean_rule_value,
    load_routing_rules,
    save_routing_rules,
    build_singbox_rules,
    build_xray_rules,
)
from utils.icon_resolver import (
    render_squircle_pixmap,
    resolve_process_icon,
    FaviconResolver,
    SquircleIconWidget,
)
from utils.engines.singbox_config import _generate_config
from utils.server_model import Server, ProxyProtocol


@pytest.fixture(autouse=True)
def _qapp_available(qapp):
    return qapp


def test_routing_rule_model():
    rule = RoutingRule(
        id="test-1",
        target_type=RULE_TYPE_APP,
        value="telegram-desktop",
        name="Telegram",
        action=ACTION_PROXY,
        enabled=True,
    )
    d = rule.to_dict()
    assert d["id"] == "test-1"
    assert d["target_type"] == "app"
    assert d["value"] == "telegram-desktop"
    assert d["name"] == "Telegram"
    assert d["action"] == "proxy"
    assert d["enabled"] is True

    restored = RoutingRule.from_dict(d)
    assert restored.id == rule.id
    assert restored.value == rule.value
    assert restored.action == rule.action


def test_validate_rule_value():
    # App
    assert validate_rule_value(RULE_TYPE_APP, "chrome.exe")[0] is True
    assert validate_rule_value(RULE_TYPE_APP, "")[0] is False

    # Domain
    assert validate_rule_value(RULE_TYPE_DOMAIN, "youtube.com")[0] is True
    assert validate_rule_value(RULE_TYPE_DOMAIN, "https://sub.domain.org/path")[0] is True
    assert validate_rule_value(RULE_TYPE_DOMAIN, "invalid_no_dot")[0] is False

    # IP
    assert validate_rule_value(RULE_TYPE_IP, "1.1.1.1")[0] is True
    assert validate_rule_value(RULE_TYPE_IP, "10.0.0.0/8")[0] is True
    assert validate_rule_value(RULE_TYPE_IP, "999.999.999.999")[0] is False


def test_clean_rule_value():
    assert clean_rule_value(RULE_TYPE_APP, "/usr/bin/firefox") == "firefox"
    assert clean_rule_value(RULE_TYPE_DOMAIN, "https://example.com/test?q=1") == "example.com"
    assert clean_rule_value(RULE_TYPE_IP, "  192.168.1.1/24  ") == "192.168.1.1/24"


def test_build_singbox_rules():
    rules = [
        RoutingRule("1", RULE_TYPE_APP, "discord.exe", action=ACTION_PROXY, enabled=True),
        RoutingRule("2", RULE_TYPE_DOMAIN, "gosuslugi.ru", action=ACTION_DIRECT, enabled=True),
        RoutingRule("3", RULE_TYPE_DOMAIN, "*.notion.so", action=ACTION_PROXY, enabled=True),
        RoutingRule("4", RULE_TYPE_IP, "1.1.1.1", action=ACTION_BLOCK, enabled=True),
        RoutingRule("5", RULE_TYPE_IP, "10.0.0.0/8", action=ACTION_DIRECT, enabled=True),
        RoutingRule("6", RULE_TYPE_APP, "disabled.exe", action=ACTION_PROXY, enabled=False),
    ]

    sb_rules = build_singbox_rules(rules, tun_mode=True)
    assert len(sb_rules) == 5  # Rule 6 is disabled

    # Check App rule (proxy)
    assert any("discord.exe" in r.get("process_name", []) and r.get("outbound") == "proxy" for r in sb_rules)

    # Check Domain rule (direct)
    assert any("gosuslugi.ru" in r.get("domain", []) and r.get("outbound") == "direct" for r in sb_rules)

    # Check Wildcard domain rule
    assert any("notion.so" in r.get("domain_suffix", []) and r.get("outbound") == "proxy" for r in sb_rules)

    # Check IP block rule (action reject)
    assert any("1.1.1.1/32" in r.get("ip_cidr", []) and r.get("action") == "reject" for r in sb_rules)

    # Check IP CIDR direct rule
    assert any("10.0.0.0/8" in r.get("ip_cidr", []) and r.get("outbound") == "direct" for r in sb_rules)


def test_build_xray_rules():
    rules = [
        RoutingRule("1", RULE_TYPE_DOMAIN, "youtube.com", action=ACTION_PROXY, enabled=True),
        RoutingRule("2", RULE_TYPE_IP, "8.8.8.8", action=ACTION_DIRECT, enabled=True),
        RoutingRule("3", RULE_TYPE_APP, "ignored_by_xray", action=ACTION_PROXY, enabled=True),
    ]

    xr_rules = build_xray_rules(rules)
    assert len(xr_rules) == 2
    assert xr_rules[0]["domain"] == ["domain:youtube.com"]
    assert xr_rules[0]["outboundTag"] == "proxy"
    assert xr_rules[1]["ip"] == ["8.8.8.8"]
    assert xr_rules[1]["outboundTag"] == "direct"


def test_render_squircle_pixmap():
    # 1. Fallback text
    pm = render_squircle_pixmap(size=40, radius=10, fallback_text="TG", bg_color="#332244")
    assert not pm.isNull()
    assert int(pm.width() / pm.devicePixelRatio()) == 40
    assert int(pm.height() / pm.devicePixelRatio()) == 40

    # 2. Existing pixmap source
    src = QPixmap(32, 32)
    src.fill(QColor("blue"))
    pm_src = render_squircle_pixmap(src, size=48, radius=12)
    assert not pm_src.isNull()
    assert int(pm_src.width() / pm_src.devicePixelRatio()) == 48


def test_squircle_icon_widget(qapp):
    widget = SquircleIconWidget(size=40, radius=10)
    assert widget.width() == 40
    assert widget.height() == 40

    widget.set_icon(fallback_text="AB", bg_color="#112233")
    assert widget._pixmap is not None
    assert not widget._pixmap.isNull()


def test_favicon_resolver_offline(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr("utils.icon_resolver.get_config_dir", lambda: tmp_path)
    # Prevent background network thread in test isolation
    started = []
    monkeypatch.setattr("PySide6.QtCore.QThreadPool.start", lambda self, worker: started.append(worker))
    resolver = FaviconResolver.instance()

    # In tests without network, requesting favicon returns an immediate fallback squircle
    pm = resolver.get_favicon("example.com", size=40)
    assert not pm.isNull()
    assert int(pm.width() / pm.devicePixelRatio()) == 40
    assert len(started) == 1


def test_singbox_config_includes_routing_rules():
    server = Server(
        key="test_srv",
        name="Test",
        host="1.2.3.4",
        port=443,
        protocol=ProxyProtocol.VLESS,
        uuid="00000000-0000-0000-0000-000000000000",
    )
    routing_rules = [
        {"id": "1", "target_type": "app", "value": "chrome", "action": "direct", "enabled": True},
        {"id": "2", "target_type": "domain", "value": "blocked.com", "action": "block", "enabled": True},
    ]

    cfg = _generate_config(
        server,
        local_port=1080,
        tun_mode=True,
        routing_rules=routing_rules,
    )
    rules = cfg["route"]["rules"]

    # Verify chrome rule is present
    assert any("chrome" in r.get("process_name", []) and r.get("outbound") == "direct" for r in rules)
    # Verify blocked.com rule is present as reject
    assert any("blocked.com" in r.get("domain", []) and r.get("action") == "reject" for r in rules)


def test_settings_screen_routing_section(qapp):
    from ui.screen_settings import SettingsScreen
    from utils.theme import M3Theme

    theme = M3Theme(preset_key="lavender")
    settings = {
        "routing_rules": [
            {"id": "r1", "target_type": "app", "value": "telegram", "name": "Telegram", "action": "proxy", "enabled": True}
        ]
    }
    screen = SettingsScreen(settings, theme)

    assert hasattr(screen, "hub_row_routing")
    assert screen.hub_row_routing is not None

    screen._ensure_section("routing")
    assert hasattr(screen, "card_routing")
    assert hasattr(screen, "routing_view")
    assert screen.routing_view is not None

    # Open routing section
    screen.open_section("routing", "Маршрутизация")
    assert not screen.card_routing.isHidden()
    assert screen.card_hub.isHidden()
