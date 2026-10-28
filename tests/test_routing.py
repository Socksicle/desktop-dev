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

    # Change theme and verify propagation
    new_theme = M3Theme(preset_key="ocean")
    screen.apply_theme(new_theme)
    assert screen.routing_view.theme == new_theme
    assert screen.routing_view.filter_bar.theme == new_theme


def test_segmented_pill_bar(qapp):
    from ui.segmented_pill_bar import SegmentedPillBar
    from utils.theme import M3Theme

    theme = M3Theme(preset_key="coral")
    bar = SegmentedPillBar(["Tab1", "Tab2", "Tab3"], theme=theme)
    bar.resize(300, 34)

    assert bar.current_index() == 0
    signals = []
    bar.currentChanged.connect(signals.append)

    bar.set_current_index(1, animated=False)
    assert bar.current_index() == 1
    assert signals == [1]

    # Theme update
    emerald = M3Theme(preset_key="emerald")
    bar.apply_theme(emerald)
    assert bar._color_indicator.name().lower() == emerald.primary.lower()


def test_routing_screen_empty_state_and_theme(qapp):
    from ui.screen_routing import RoutingScreenView
    from utils.theme import M3Theme

    theme = M3Theme(preset_key="ocean")
    settings = {"routing_rules": []}
    view = RoutingScreenView(settings, theme=theme)

    # Empty state should be visible when rules list is empty
    assert not view.empty_widget.isHidden()
    # Check that labels do not have 50px forced width constraint
    assert view.lbl_empty_title.wordWrap() is True
    assert view.lbl_empty_sub.wordWrap() is True
    assert view.lbl_empty_title.sizeHint().width() > 50

    # Switch filters
    view.filter_bar.set_current_index(1, animated=False)
    assert view._filter_type == RULE_TYPE_APP


def test_add_routing_rule_dialog(qapp):
    from ui.add_routing_rule_dialog import AddRoutingRuleDialog
    from utils.theme import M3Theme

    theme = M3Theme(preset_key="emerald")
    dlg = AddRoutingRuleDialog(theme=theme)

    assert dlg.tab_bar.current_index() == 0
    assert dlg.stack.currentIndex() == 0

    # Switch to Domain tab
    dlg.tab_bar.set_current_index(1, animated=False)
    assert dlg._current_type == RULE_TYPE_DOMAIN
    assert dlg.stack.currentIndex() == 1

    # Switch to IP tab
    dlg.tab_bar.set_current_index(2, animated=False)
    assert dlg._current_type == RULE_TYPE_IP
    assert dlg.stack.currentIndex() == 2

    # Verify theme applied and not hardcoded to purple
    coral = M3Theme(preset_key="coral")
    dlg.apply_theme(coral)
    assert coral.primary.lower() in dlg.btn_save.styleSheet().lower()
    # Check that Save button has explicit border-radius: 18px and height 36
    assert "border-radius: 18px" in dlg.btn_save.styleSheet()
    assert dlg.btn_save.height() == 36
    # Check action title is centered
    assert dlg.act_title.alignment() == Qt.AlignCenter


def test_segmented_pill_bar_rapid_clicks(qapp):
    from ui.segmented_pill_bar import SegmentedPillBar

    bar = SegmentedPillBar(["A", "B", "C"])
    events = []
    bar.currentChanged.connect(events.append)

    # First change
    bar.set_current_index(1, animated=False)
    assert events == [1]

    # Redundant / spam calls to the same tab
    bar.set_current_index(1, animated=True)
    bar.set_current_index(1, animated=True)
    bar.set_current_index(1, animated=False)
    assert events == [1]  # No duplicate signals emitted


def test_slide_container_sizing_and_transitions(qapp):
    from ui.slide_container import SlideContainer
    from PySide6.QtWidgets import QLabel, QFrame

    container = SlideContainer()
    p0 = QFrame()
    p0.setFixedHeight(100)
    p1 = QFrame()
    p1.setFixedHeight(250)
    container.addWidget(p0)
    container.addWidget(p1)
    container.resize(300, 100)
    container.show()

    assert container.count() == 2
    assert container.currentIndex() == 0
    assert container.currentWidget() == p0

    # Switching index changes current widget and sizes
    container.slide_to_index(1, animated=False)
    assert container.currentIndex() == 1
    assert container.currentWidget() == p1
    assert p1.isVisible()
    assert not p0.isVisible()

    # Out of bounds and rapid switch safety
    container.slide_to_index(-1)
    assert container.currentIndex() == 1
    container.slide_to_index(100)
    assert container.currentIndex() == 1
    container.slide_to_index(0)
    assert container.currentIndex() == 0



def test_settings_screen_card_routing_theme(qapp):
    from ui.screen_settings import SettingsScreen
    from utils.theme import M3Theme

    theme = M3Theme(preset_key="emerald")
    settings = {"routing_rules": []}
    view = SettingsScreen(settings, theme=theme)
    view.apply_theme(theme)

    card_routing_css = view.card_routing.styleSheet().lower()
    assert theme.surface_container.lower() in card_routing_css


def test_routing_rule_auto_id_and_load_dedup():
    # Empty ID auto-generates
    r1 = RoutingRule("", RULE_TYPE_APP, "chrome")
    assert bool(r1.id)
    assert len(r1.id) >= 6

    # Loading corrupted rules with empty IDs assigns distinct unique IDs
    raw_settings = {
        "routing_rules": [
            {"id": "", "target_type": "domain", "value": "site1.com", "action": "proxy"},
            {"id": "", "target_type": "domain", "value": "site2.com", "action": "direct"},
            {"id": "duplicate_id", "target_type": "ip", "value": "1.1.1.1", "action": "block"},
            {"id": "duplicate_id", "target_type": "ip", "value": "2.2.2.2", "action": "direct"},
        ]
    }
    loaded = load_routing_rules(raw_settings)
    assert len(loaded) == 4
    ids = [r.id for r in loaded]
    assert len(set(ids)) == 4
    assert all(bool(i) for i in ids)


def test_routing_screen_rule_deletion_isolated(qapp):
    from ui.screen_routing import RoutingScreenView

    settings = {
        "routing_rules": [
            {"id": "rule_a", "target_type": "app", "value": "app_a", "action": "proxy", "enabled": True},
            {"id": "rule_b", "target_type": "app", "value": "app_b", "action": "direct", "enabled": True},
            {"id": "rule_c", "target_type": "domain", "value": "site_c.com", "action": "block", "enabled": True},
        ]
    }
    view = RoutingScreenView(settings)
    assert len(view._rules) == 3

    # Delete only rule_b
    view._on_rule_deleted("rule_b")
    assert len(view._rules) == 2
    remaining_ids = [r.id for r in view._rules]
    assert remaining_ids == ["rule_a", "rule_c"]


def test_add_routing_rule_dialog_action_bar(qapp):
    from ui.add_routing_rule_dialog import AddRoutingRuleDialog

    dlg = AddRoutingRuleDialog()
    assert dlg.act_bar is not None
    assert dlg.act_bar.current_index() == 1  # Default proxy

    # Switch to direct
    dlg.act_bar.set_current_index(0, animated=False)
    assert dlg.act_bar.current_index() == 0

    # Fill domain and save
    dlg.tab_bar.set_current_index(1, animated=False)
    dlg.domain_edit.setText("test.example.com")

    saved_rules = []
    dlg.ruleCreated.connect(saved_rules.append)
    dlg._on_save()

    assert len(saved_rules) == 1
    rule = saved_rules[0]
    assert rule.action == ACTION_DIRECT
    assert rule.value == "test.example.com"
    assert bool(rule.id)


def test_routing_rule_row_app_subtitle(qapp):
    from ui.screen_routing import RoutingRuleRow
    from utils.i18n import tr

    app_rule = RoutingRule("1", RULE_TYPE_APP, "telegram-desktop", name="Telegram")
    row = RoutingRuleRow(app_rule)
    assert row.lbl_sub.text() == tr("routing.dlg_app_tab")

    domain_rule = RoutingRule("2", RULE_TYPE_DOMAIN, "youtube.com", name="YouTube")
    row_dom = RoutingRuleRow(domain_rule)
    assert "•" in row_dom.lbl_sub.text()
    assert "youtube.com" in row_dom.lbl_sub.text()

    ip_rule = RoutingRule("3", RULE_TYPE_IP, "1.1.1.1")
    row_ip = RoutingRuleRow(ip_rule)
    assert row_ip.icon_widget._pixmap is not None
    assert not row_ip.icon_widget._pixmap.isNull()


def test_routing_screen_dynamic_live_height_updates(qapp):
    from ui.screen_settings import SettingsScreen
    from utils.theme import M3Theme

    r1 = RoutingRule("1", RULE_TYPE_APP, "qbittorrent", name="qBittorrent", action=ACTION_DIRECT)
    r2 = RoutingRule("2", RULE_TYPE_DOMAIN, "2ip.io", name="2ip.io", action=ACTION_DIRECT)
    r3 = RoutingRule("3", RULE_TYPE_DOMAIN, "gemini.google.com", name="Gemini", action=ACTION_DIRECT)

    screen = SettingsScreen({"routing_rules": [r1.to_dict(), r2.to_dict(), r3.to_dict()]}, theme=M3Theme())
    screen.open_section("routing", "Routing", animated=False)

    h_3 = screen.deck.height()
    assert screen.card_routing.height() == h_3

    # Switch to Apps (1 rule): height must shrink
    screen.routing_view._on_filter_tab_changed(1)
    h_1 = screen.deck.height()
    assert h_1 < h_3
    assert screen.card_routing.height() == h_1

    # Switch to IPs (0 rules): height adapts to empty state
    screen.routing_view._on_filter_tab_changed(3)
    h_0 = screen.deck.height()
    assert screen.card_routing.height() == h_0

    # Add a 4th rule and switch to All: height must expand to accommodate all 4 rules
    r4 = RoutingRule("4", RULE_TYPE_APP, "ark", name="Ark", action=ACTION_PROXY)
    screen.routing_view._on_rule_created(r4)
    screen.routing_view._on_filter_tab_changed(0)
    h_4 = screen.deck.height()
    assert h_4 > h_3
    assert screen.card_routing.height() == h_4





