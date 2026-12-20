"""Profile health-check contracts without external endpoints."""
import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from utils import ping, profile_ping
from utils.server_model import ProxyProtocol, Server


@pytest.mark.parametrize("url", ("", "http://example.test", "https://u:p@example.test", "https://example.test:0"))
def test_probe_target_must_be_explicit_https_authority(url):
    with pytest.raises(ValueError):
        profile_ping.target_from_setting(url)


def test_target_is_host_and_port_only():
    assert profile_ping.target_from_setting("https://example.test:8443/ignored?x=ignored") == ("example.test", 8443)


@pytest.mark.parametrize("protocol,transport,expected", [
    (ProxyProtocol.HYSTERIA2, "tcp", "hysteria2"),
    (ProxyProtocol.TUIC, "tcp", "tuic"),
    (ProxyProtocol.VLESS, "xhttp", "vless"),
])
def test_probe_configuration_has_no_direct_or_system_proxy_route(monkeypatch, protocol, transport, expected):
    monkeypatch.setattr(profile_ping.common, "_find_binary", lambda name: name)
    server = Server(protocol=protocol, transport=transport, host="127.0.0.1",
                    uuid="26156272-d026-4108-8822-d27aad13a1bf", password="fixture")
    _, args, config = profile_ping._build_probe_core(server, 1234, "test-secret")
    assert len(config["outbounds"]) == len(config["inbounds"]) == 1
    assert config["outbounds"][0].get("type", config["outbounds"][0].get("protocol")) == expected
    assert config["inbounds"][0]["listen"] == "127.0.0.1"
    assert config["inbounds"][0].get("port", config["inbounds"][0].get("listen_port")) == 1234
    assert "test-secret" not in repr(args)
    assert "experimental" not in config


@pytest.mark.parametrize("settings,protocol,reason", [
    ({"kill_switch_enabled": True}, ProxyProtocol.TUIC, "ping.profile_policy"),
    ({"routing_rules": [{"action": "block"}]}, ProxyProtocol.HYSTERIA2, "ping.profile_policy"),
    ({}, ProxyProtocol.AMNEZIAWG, "ping.profile_awg_unavailable"),
])
def test_protected_or_unavailable_profiles_do_not_launch_processes(monkeypatch, settings, protocol, reason):
    monkeypatch.setattr(profile_ping.KillSwitchManager, "get_instance",
                        lambda: SimpleNamespace(blocks_external_tunnel=False))
    run = AsyncMock(side_effect=AssertionError("unexpected process launch"))
    monkeypatch.setattr(profile_ping, "_run_probe", run)
    result = asyncio.run(profile_ping.probe_profile(Server(protocol=protocol), "https://example.test", 1, settings))
    assert result.ms == ping.PING_UNSUPPORTED_SENTINEL and result.reason == reason
    run.assert_not_awaited()


def test_group_call_routes_only_configured_thp_through_profile(monkeypatch):
    outbound_probe = AsyncMock(return_value=ping.EndpointPing(24, method="profile_tls"))
    monkeypatch.setattr(profile_ping, "probe_profile", outbound_probe)
    server = Server(protocol=ProxyProtocol.TUIC, host="127.0.0.1", port=1234)
    request = {"host": server.host, "port": server.port, "protocol": server.protocol, "probe_profile": server}
    out = asyncio.run(ping.async_ping_all([request], method="thp", detailed=True, url="https://example.test"))
    assert out == {0: ping.EndpointPing(24, method="profile_tls")}
    outbound_probe.assert_awaited_once()


def test_profile_sends_only_socks_connect_and_tls(monkeypatch):
    writer = MagicMock()
    writer.drain = AsyncMock()
    writer.wait_closed = AsyncMock()
    writer.start_tls = AsyncMock()
    reader = SimpleNamespace(readexactly=AsyncMock(side_effect=[
        b"\x05\x02", b"\x01\x00", b"\x05\x00\x00\x01", b"\x7f\x00\x00\x01\x03\xe8",
    ]))
    monkeypatch.setattr(asyncio, "open_connection", AsyncMock(return_value=(reader, writer)))
    result = asyncio.run(profile_ping._tls_through_socks(1234, "creds", ("example.test", 443)))
    assert result >= 0
    assert writer.write.call_count == 3
    assert writer.write.call_args.args[0] == ping._build_socks5_connect_request("example.test", 443)
    writer.start_tls.assert_awaited_once()
    ctx = writer.start_tls.await_args.args[0]
    assert ctx.check_hostname
    assert writer.start_tls.await_args.kwargs == {"server_hostname": "example.test"}


def test_inflight_profile_result_cannot_attach_to_edited_tls_settings(qapp, monkeypatch):
    from PySide6.QtCore import QThreadPool
    from ui.server_list_panel import ServerListPanel
    from utils.theme import M3Theme

    panel = ServerListPanel(M3Theme("dark"))
    server = Server(protocol=ProxyProtocol.HYSTERIA2, host="127.0.0.1", server_name="old.example.test")
    panel.refresh([server])
    jobs = []
    monkeypatch.setattr(QThreadPool.globalInstance(), "start", jobs.append)
    panel.ping_all("thp", None, servers=[server], url="https://target.example.test")
    server.server_name = "new.example.test"
    jobs[0].callback(0, ping.EndpointPing(24, method="profile_tls"))
    assert not panel._ping_pending
    assert getattr(server, "_last_ping", None) is None
