"""Configuration for a tunnel guarded by the OS kill switch."""
import ipaddress
import sys
from typing import Any

from .. import linux_tun
from ..killswitch_linux import KILL_MARK
from ..routing_rules import ACTION_DIRECT, RoutingRule, build_singbox_rules
from ..server_model import ProxyProtocol, Server
from .common import needs_xray_bridge
from .singbox_config import (
    _apply_tunnel_options,
    _build_mux_block,
    _build_node_outbound,
    _build_singbox_dns_server,
    _windows_tun_inbound,
)
from .singbox_multihop import valid_multihop_pair

GuardedEndpoint = tuple[str, int, str]

_TCP = {
    ProxyProtocol.SHADOWSOCKS, ProxyProtocol.VLESS, ProxyProtocol.VMESS,
    ProxyProtocol.TROJAN, ProxyProtocol.SOCKS, ProxyProtocol.HTTP,
    ProxyProtocol.SSH, ProxyProtocol.ANYTLS,
}
_V2RAY = {ProxyProtocol.VLESS, ProxyProtocol.VMESS, ProxyProtocol.TROJAN}
_TLS_DNS = "https://1.1.1.1/dns-query"


def endpoint_transport(server: Server) -> str:
    """Return one physical socket protocol for the guard, or reject the profile."""
    transport = (server.transport or "tcp").strip().lower()
    if needs_xray_bridge(server):
        raise ValueError("Kill Switch does not support servers requiring the Xray bridge.")
    if server.protocol == ProxyProtocol.SHADOWSOCKS and server.plugin:
        raise ValueError("Kill Switch does not support Shadowsocks plugins.")
    if server.protocol == ProxyProtocol.HYSTERIA2 and server.ports:
        raise ValueError("Kill Switch does not support Hysteria 2 port hopping.")
    if server.protocol in {ProxyProtocol.HYSTERIA2, ProxyProtocol.TUIC}:
        if transport not in {"tcp", "udp", "quic", "none"}:
            raise ValueError("Kill Switch cannot determine the physical QUIC endpoint.")
        return "udp"
    if server.protocol in _V2RAY and transport == "quic":
        return "udp"
    supported = {"tcp", "none"}
    if server.protocol in _V2RAY:
        supported.update({"ws", "grpc", "http", "httpupgrade"})
    if server.protocol not in _TCP or transport not in supported:
        raise ValueError("Kill Switch does not support the selected server transport.")
    return "tcp"


def guarded_rules(routing_rules: list | None, *, lan_enabled: bool) -> list[dict]:
    if lan_enabled:
        raise ValueError("Turn off LAN sharing to use Kill Switch.")
    rules = [
        rule if isinstance(rule, RoutingRule) else RoutingRule.from_dict(rule)
        for rule in (routing_rules or [])
    ]
    if any(rule.enabled and rule.value and rule.action == ACTION_DIRECT for rule in rules):
        raise ValueError("Turn off enabled Direct split-tunneling rules to use Kill Switch.")
    return build_singbox_rules([*rules], tun_mode=True)


def _pin_outbound(outbound: dict, original: Server, endpoint: GuardedEndpoint) -> str:
    host, port, transport = endpoint
    ip = ipaddress.ip_address(host)
    if (getattr(ip, "scope_id", None) is not None or ip.is_unspecified
            or ip.is_multicast or ip.is_loopback or ip.is_link_local
            or getattr(ip, "ipv4_mapped", None) is not None
            or type(port) is not int or not 1 <= port <= 65535
            or port != original.port or transport != endpoint_transport(original)):
        raise ValueError("Kill Switch endpoint does not match the selected server.")

    # Builders ran with the original profile, preserving TLS names and options.
    # An implicit HTTP authority would otherwise be regenerated from the pinned IP.
    carrier = outbound.get("transport", {})
    original_host = original.host
    if ":" in original_host:
        original_host = f"[{original_host}]"
    authority = f"{original_host}:{port}"
    if carrier.get("type") == "ws":
        carrier.setdefault("headers", {}).setdefault("Host", authority)
    elif carrier.get("type") == "http" and not carrier.get("host"):
        carrier["host"] = [authority]
    elif carrier.get("type") == "httpupgrade" and not carrier.get("host"):
        carrier["host"] = authority

    outbound["server"] = str(ip)
    if sys.platform.startswith("linux"):
        outbound["routing_mark"] = KILL_MARK
    return f"{ip}/{ip.max_prefixlen}"


def build_killswitch_config(
    server: Server, local_port: int, endpoint: GuardedEndpoint, *, entry_server: Server | None,
    custom_dns: str | None, hy2_insecure: bool, tls_fragment: bool, mux_enabled: bool,
    mux_protocol: str, mux_max_connections: int, routing_rules: list | None, lan_enabled: bool,
) -> dict:
    rules = guarded_rules(routing_rules, lan_enabled=lan_enabled)
    if entry_server is not None and not valid_multihop_pair(entry_server, server):
        raise ValueError("Kill Switch does not support this multi-hop pair.")

    first = entry_server or server
    first_out = _build_node_outbound(first, hy2_insecure)
    mux = _build_mux_block(mux_enabled, mux_protocol, mux_max_connections)
    _apply_tunnel_options(first_out, tls_fragment, mux)
    cidr = _pin_outbound(first_out, first, endpoint)
    outbounds = [first_out]
    if entry_server is not None:
        first_out["tag"] = "entry"
        exit_out = _build_node_outbound(server, hy2_insecure)
        _apply_tunnel_options(exit_out, tls_fragment, mux)
        exit_out.update(tag="proxy", detour="entry")
        outbounds.append(exit_out)

    target = (custom_dns or "").strip()
    remote_dns = _build_singbox_dns_server(
        target if target and target.lower() != "default" else _TLS_DNS,
    )
    dns_servers = [remote_dns]
    if "domain_resolver" in remote_dns:
        # A domain-based custom resolver may only bootstrap through the tunnel.
        remote_dns["domain_resolver"] = "bootstrap-in-tunnel"
        dns_servers.append(_build_singbox_dns_server(_TLS_DNS, "bootstrap-in-tunnel"))

    addresses = ["172.19.0.1/30", "fdfe:dcba:9876::1/126"]
    if sys.platform.startswith("linux"):
        tun = linux_tun.build_tun_inbound(addresses=addresses, exclude_cidrs=[cidr])
        # sing-box's auto_redirect owns socket marks; our nft output guard owns
        # this endpoint mark. strict_route still handles normal IP/DNS routing.
        tun["auto_redirect"] = False
    else:
        tun = _windows_tun_inbound([cidr])
        tun["address"] = addresses

    route: dict[str, Any] = {
        "final": "proxy",
        "auto_detect_interface": True,
        "default_domain_resolver": "remote-dns",
        "rules": [
            {"action": "sniff"},
            {"inbound": ["tun-in", "mixed-in"], "protocol": "dns", "action": "hijack-dns"},
            *rules,
        ],
    }
    return {
        "log": {"level": "warn", "timestamp": True},
        "dns": {"servers": dns_servers, "final": "remote-dns", "strategy": "prefer_ipv4",
                "reverse_mapping": True},
        "inbounds": [
            tun,
            {"type": "mixed", "tag": "mixed-in", "listen": "127.0.0.1", "listen_port": int(local_port)},
        ],
        "outbounds": outbounds,
        "route": route,
    }
