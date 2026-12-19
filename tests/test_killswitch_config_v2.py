import json
from unittest.mock import Mock

import pytest

from utils.engines.killswitch_config import KILL_MARK, endpoint_transport
from utils.engines.singbox_engine import SingBoxEngine
from utils.engines.singbox_config import TUN_ADAPTER_NAME
from utils.server_model import ProxyProtocol, Server


def guarded_engine():
    engine = SingBoxEngine()
    engine.tun_mode = True
    engine.kill_switch_endpoint = ("192.0.2.45", 443, "tcp")
    return engine


def vless(**overrides):
    options = {
        "host": "entry.example",
        "protocol": ProxyProtocol.VLESS,
        "security": "tls",
        "transport": "ws",
        "uuid": "8e609c11-92d3-4f28-a686-a096a5a65929",
    }
    options.update(overrides)
    return Server(**options)


@pytest.mark.parametrize("platform", ["linux", "win32"])
def test_guarded_tun_only_dials_pinned_endpoint_and_remote_dns(platform, monkeypatch):
    engine = guarded_engine()
    engine.available_servers = [Server(host="unrelated.example")]
    engine.bypass_lan = True
    engine.bypass_torrents = True
    engine.custom_dns = "https://resolver.example/dns-query"
    engine._api_port = 1234
    engine._api_secret = "a"
    server = vless(server_name="tls.example", host_header="ws.example")
    monkeypatch.setattr("utils.engines.killswitch_config.sys.platform", platform)
    config = engine.build_config(server)
    tun, mixed = config["inbounds"]
    assert tun["route_exclude_address"] == ["192.0.2.45/32"]
    assert any(":" in address for address in tun["address"])
    assert tun["strict_route"] is True and not tun.get("auto_redirect")
    assert mixed["listen"] == "127.0.0.1"
    proxy, = config["outbounds"]
    assert proxy["server"] == "192.0.2.45"
    assert proxy["tls"]["server_name"] == "tls.example"
    assert proxy["transport"]["headers"]["Host"] == "ws.example"
    assert server.host == "entry.example"
    assert server.port == 443
    if platform == "linux":
        assert proxy["routing_mark"] == KILL_MARK
    else:
        assert tun["interface_name"] == TUN_ADAPTER_NAME
        assert "routing_mark" not in proxy
    assert "unrelated.example" not in json.dumps(config)
    assert '"direct"' not in json.dumps(config)
    assert "experimental" not in config
    remote, bootstrap = config["dns"]["servers"]
    assert remote["domain_resolver"] == "bootstrap-in-tunnel"
    assert remote["detour"] == bootstrap["detour"] == "proxy"
    assert bootstrap["server"] == "1.1.1.1"


def test_guarded_multihop_limits_physical_dial_to_entry_and_ipv6(monkeypatch):
    monkeypatch.setattr("utils.engines.killswitch_config.sys.platform", "linux")
    engine = guarded_engine()
    engine.kill_switch_endpoint = ("2001:db8::11", 443, "tcp")
    engine._multihop_entry = vless()
    exit_node = vless(host="exit.example")
    config = engine.build_config(exit_node)
    entry, exit_proxy = config["outbounds"]
    assert entry["server"] == "2001:db8::11"
    assert entry["transport"]["headers"]["Host"] == "entry.example:443"
    assert entry["routing_mark"] == KILL_MARK
    assert exit_proxy["server"] == "exit.example" and exit_proxy["detour"] == "entry"
    assert "routing_mark" not in exit_proxy
    assert config["inbounds"][0]["route_exclude_address"] == ["2001:db8::11/128"]
    assert config["dns"]["servers"][0]["detour"] == "proxy"


@pytest.mark.parametrize("server", [
    vless(transport="xhttp"), vless(transport="kcp"), vless(transport="raw"),
    Server(protocol=ProxyProtocol.HYSTERIA2, ports="2000-4000"),
    Server(protocol=ProxyProtocol.SHADOWSOCKS, plugin="obfs-local"),
])
def test_guarded_start_rejects_unsupported_before_any_subprocess(server, monkeypatch):
    engine = guarded_engine()
    process = Mock(side_effect=AssertionError("unsupported server launched a subprocess"))
    monkeypatch.setattr("utils.engines.singbox_engine.subprocess.Popen", process)
    monkeypatch.setattr(engine, "_start_xray_bridge", process)
    monkeypatch.setattr(engine, "find_binary", process)
    assert engine.start(server) is False
    process.assert_not_called()


def test_guarded_split_routes_can_reject_but_not_go_direct():
    engine = guarded_engine()
    server = vless()
    denied = {"id": "test-block", "target_type": "ip", "value": "198.51.100.0/24", "action": "block"}
    engine.routing_rules = [denied]
    rules = engine.build_config(server)["route"]["rules"]
    assert {"ip_cidr": ["198.51.100.0/24"], "action": "reject"} in rules
    engine.routing_rules = [dict(denied, action="direct")]
    with pytest.raises(ValueError, match="Direct split-tunneling"):
        engine.build_config(server)


@pytest.mark.parametrize("endpoint", [
    ("::ffff:192.0.2.45", 443, "tcp"), ("127.0.0.1", 443, "tcp"),
    ("192.0.2.45", 8443, "tcp"), ("192.0.2.45", 443, "udp"),
])
def test_guard_rejects_invalid_endpoint(endpoint):
    engine = guarded_engine()
    engine.kill_switch_endpoint = endpoint
    with pytest.raises(ValueError, match="endpoint"):
        engine.build_config(vless())


def test_native_udp_transports_have_a_udp_only_physical_endpoint():
    assert endpoint_transport(vless(transport="quic")) == "udp"
    assert endpoint_transport(Server(protocol=ProxyProtocol.HYSTERIA2)) == "udp"
    assert endpoint_transport(Server(protocol=ProxyProtocol.TUIC)) == "udp"
