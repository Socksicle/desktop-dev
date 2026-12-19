"""Regression tests for the two-hop chain without network access."""

import time
from unittest import mock

import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest

from ui.multihop_dialog import MultiHopDialog
from utils.connection_manager import CONNECTED, DISCONNECTED, ConnectionManager, _AsyncProbeJob
from utils.engines.singbox_multihop import build_multihop_config, supported_multihop_server
from utils.server_model import ProxyProtocol, Server
from utils.theme import M3Theme


@pytest.fixture
def pair():
    return (
        Server(key="entry", name="Fake Entry", host="entry.example.invalid"),
        Server(key="exit", name="Fake Exit", host="exit.example.invalid"),
    )


def _chain_config(pair, tun_mode=False, custom_dns=None):
    return build_multihop_config(
        *pair, 1080, tun_mode=tun_mode, custom_dns=custom_dns, tls_fragment=False,
        mux_enabled=False, mux_protocol="h2mux", mux_max_connections=4,
    )


@pytest.mark.parametrize("tun_mode", [False, True])
def test_config_has_no_direct_or_single_hop_route(pair, tun_mode):
    cfg = _chain_config(pair, tun_mode, "https://dns.example.invalid/dns-query")
    entry, exit_node = cfg["outbounds"]
    assert entry["tag"] == exit_node["detour"] == "entry"
    assert exit_node["tag"] == cfg["route"]["final"] == "proxy"
    assert [o["type"] for o in cfg["outbounds"]] == ["shadowsocks", "shadowsocks"]
    assert "detour" not in entry and "domain_resolver" not in exit_node
    assert "experimental" not in cfg
    remote, bootstrap = cfg["dns"]["servers"]
    assert remote["tag"] == cfg["dns"]["final"] == "remote-dns"
    assert remote["detour"] == "proxy" and "domain_resolver" not in remote
    assert entry["domain_resolver"] == bootstrap["tag"]
    assert bootstrap["server"] == "1.1.1.1" and "detour" not in bootstrap
    assert {rule["action"] for rule in cfg["route"].get("rules", [])} <= {"sniff", "hijack-dns"}
    if tun_mode:
        assert cfg["route"]["auto_detect_interface"]
        assert "route_exclude_address" not in cfg["inbounds"][0]


def test_ip_entry_needs_no_direct_dns(pair):
    pair[0].host = "192.0.2.1"
    cfg = _chain_config(pair)
    assert len(cfg["dns"]["servers"]) == 1
    assert "domain_resolver" not in cfg["outbounds"][0]


def test_unsupported_expired_or_same_endpoint_fails_before_build(pair):
    entry, exit_node = pair
    with pytest.raises(ValueError):
        _chain_config((entry, entry))
    for changes in (
        {"transport": "xhttp"}, {"protocol": ProxyProtocol.TUIC},
        {"plugin": "v2ray-plugin"}, {"expires_at": int(time.time()) - 1},
    ):
        node = Server(key="bad", host="bad.example.invalid", **changes)
        assert not supported_multihop_server(node)
        with pytest.raises(ValueError):
            _chain_config((entry, node))
    exit_node.host = entry.host
    with pytest.raises(ValueError):
        _chain_config(pair)


def test_dialog_requires_distinct_hops_and_preserves_choice(qapp, pair):
    dialog = MultiHopDialog(pair, "exit", None, M3Theme())
    assert not dialog.confirm_button.isEnabled()
    dialog.entry.setCurrentIndex(1)
    assert not dialog.confirm_button.isEnabled()
    dialog.entry.setCurrentIndex(0)
    assert dialog.confirm_button.isEnabled()
    QTest.mouseClick(dialog.confirm_button, Qt.LeftButton)
    assert dialog.clickedButton() is dialog.confirm_button
    assert dialog.pair() == pair
    dialog.close()


def test_main_action_starts_selected_pair_only(main_win, pair, monkeypatch):
    win = main_win
    win._on_setting_value_changed("multihop_enabled", True)
    win.manual_servers = list(pair)
    win._selected_server_key = "exit"
    picked = mock.Mock()
    picked.clickedButton.return_value = picked.confirm_button
    picked.pair.return_value = pair
    monkeypatch.setattr("ui.multihop_dialog.MultiHopDialog", lambda *args: picked)
    backend = mock.Mock(return_value=True)
    win._ensure_backend = backend
    with mock.patch("ui.main_window.QThreadPool") as pool:
        win.multihop_config_action.trigger()
        job = pool.globalInstance.return_value.start.call_args.args[0]
    with mock.patch.object(win.connection_manager, "toggle") as toggle:
        job.run()
    toggle.assert_called_once_with(pair[1], True, entry_server=pair[0])
    assert win.screen_main.multihop_badge.isHidden()


def test_manager_retry_reuses_both_nodes_and_never_downgrades(qapp, pair, monkeypatch):
    entry, exit_node = pair
    mgr = ConnectionManager({"engine": "sing-box", "multihop_enabled": True})
    monkeypatch.setattr(mgr.engine, "is_running", lambda: False)
    monkeypatch.setattr(mgr, "_run_on_owner_thread", lambda job: None)
    mgr.set_available_servers(list(pair))
    with mock.patch.object(mgr.engine, "start", return_value=True) as start:
        assert mgr.toggle(exit_node, True, entry_server=entry)
        start.assert_called_once_with(exit_node, entry_server=entry)
        mgr.state = CONNECTED
        assert not mgr.toggle(exit_node, True)
        assert mgr.pause_blocked

        mgr.state = DISCONNECTED
        mgr._retry_connection(exit_node, mgr._generation, True)
        assert start.call_count == 2
        start.assert_called_with(exit_node, entry_server=entry)

        mgr.state = DISCONNECTED
        mgr.set_available_servers([exit_node])
        mgr._retry_connection(exit_node, mgr._generation, True)
        assert start.call_count == 2
        assert not mgr.is_connecting and mgr.multihop_entry is None


def test_chain_readiness_checks_end_to_end(qapp):
    mgr = ConnectionManager()
    with (mock.patch("utils.connection_manager.socks5_proxy_ready", return_value=True),
          mock.patch("utils.connection_manager.http_ping_via_socks5_once", side_effect=[None, 42]) as ping,
          mock.patch.object(mgr, "asyncProbeFinished") as finished):
        job = _AsyncProbeJob(mgr, 17, 1080, probe_chain=True)
        job.run()
        job.run()
    assert [args.args for args in finished.emit.call_args_list] == [(17, False), (17, True)]
    assert ping.call_args.args[1] == 1080



def test_failed_chain_start_cannot_retry_exit_on_its_own(qapp, pair, monkeypatch):
    entry, exit_node = pair
    mgr = ConnectionManager({"engine": "sing-box", "multihop_enabled": True})
    monkeypatch.setattr(mgr.engine, "is_running", lambda: False)
    mgr.set_available_servers(list(pair))
    with mock.patch.object(mgr.engine, "start", return_value=False) as start:
        assert not mgr.toggle(exit_node, True, entry_server=entry)
        assert not mgr.is_connecting and mgr.multihop_entry is None
        mgr._retry_connection(exit_node, mgr._generation, True)
        start.assert_called_once_with(exit_node, entry_server=entry)


def test_wake_reconnect_keeps_both_roles(main_win, pair, monkeypatch):
    win = main_win
    win._on_setting_value_changed("multihop_enabled", True)
    entry, exit_node = pair
    win.manual_servers = list(pair)
    mgr = win.connection_manager
    mgr.state = CONNECTED
    mgr._multihop_entry = entry
    monkeypatch.setattr(mgr.engine, "get_current_server", lambda: exit_node)

    def simulate_disconnect(*, preserve_kill_switch):
        assert preserve_kill_switch
        mgr.state = DISCONNECTED
        mgr._multihop_entry = None

    monkeypatch.setattr(mgr, "disconnect", simulate_disconnect)
    win.reconnect_after_resume()
    assert win._wake_reconnect_timer.isActive()
    with mock.patch.object(win, "toggle_connection") as toggle:
        win._reconnect_after_wake()
    toggle.assert_called_once_with(True, target_identity="exit", entry_identity="entry")
    assert not win._wake_reconnect_timer.isActive()


def test_linux_tun_chain_uses_native_redirect_without_bypass(pair, monkeypatch):
    monkeypatch.setattr("sys.platform", "linux")
    tun, mixed = _chain_config(pair, tun_mode=True)["inbounds"]
    assert tun["auto_redirect"] and tun["strict_route"]
    assert tun["dns_mode"] == "hijack"
    assert "route_exclude_address" not in tun
    assert mixed["listen"] == "127.0.0.1"


def test_linux_engine_starts_chain_with_both_nodes(qapp, pair, monkeypatch):
    from utils.engines.singbox_engine import SingBoxEngine

    monkeypatch.setattr("sys.platform", "linux")
    engine = SingBoxEngine()
    entry, exit_node = pair
    with (mock.patch("utils.engines.singbox_engine.get_singbox_version", return_value=("1.14.7", (1, 14, 7))),
          mock.patch("utils.engines.base.ProxyEngine.start", return_value=True)):
        assert engine.start(exit_node, entry_server=entry)
    first, second = engine.build_config(exit_node)["outbounds"]
    assert first["server"] == entry.host
    assert second["server"] == exit_node.host
    assert second["detour"] == first["tag"]
