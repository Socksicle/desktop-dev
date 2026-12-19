"""Strict two-hop config for native sing-box outbounds."""

import sys

from .. import linux_tun
from ..i18n import tr
from ..server_model import ProxyProtocol, Server, server_identity
from .common import needs_xray_bridge
from .singbox_config import (
    _apply_tunnel_options,
    _build_dns_servers,
    _build_mux_block,
    _build_node_outbound,
    _set_domain_resolver,
    _windows_tun_inbound,
)

_TCP_PROTOCOLS = {
    ProxyProtocol.SHADOWSOCKS, ProxyProtocol.VLESS, ProxyProtocol.VMESS,
    ProxyProtocol.TROJAN, ProxyProtocol.SOCKS, ProxyProtocol.HTTP, ProxyProtocol.ANYTLS,
}


def supported_multihop_server(server: Server) -> bool:
    """Only allow natively chained transports that can pass a domain to the next hop."""
    if (server.protocol not in _TCP_PROTOCOLS or not server.host or server.is_expired
            or needs_xray_bridge(server)):
        return False
    if server.protocol == ProxyProtocol.SHADOWSOCKS:
        return not server.plugin
    if server.protocol == ProxyProtocol.SOCKS:
        return server.method == "5"
    return server.transport in ("", "tcp", "ws", "grpc", "http", "httpupgrade")


def valid_multihop_pair(entry: Server, exit_node: Server) -> bool:
    def endpoint(node: Server) -> tuple[str, int]:
        return node.host.casefold().rstrip("."), node.port

    return (
        supported_multihop_server(entry) and supported_multihop_server(exit_node)
        and server_identity(entry) != server_identity(exit_node)
        and endpoint(entry) != endpoint(exit_node)
    )


def build_multihop_config(
    entry: Server, exit_node: Server, local_port: int, *, tun_mode: bool,
    custom_dns: str | None, tls_fragment: bool, mux_enabled: bool,
    mux_protocol: str, mux_max_connections: int,
) -> dict:
    if not valid_multihop_pair(entry, exit_node):
        raise ValueError(tr("multihop.invalid_pair"))
    mux = _build_mux_block(mux_enabled, mux_protocol, mux_max_connections)
    entry_out = _build_node_outbound(entry, False)
    exit_out = _build_node_outbound(exit_node, False)
    for outbound in (entry_out, exit_out):
        _apply_tunnel_options(outbound, tls_fragment, mux)
    entry_out["tag"] = "entry"
    _set_domain_resolver(entry_out, entry.host)
    exit_out.update(tag="proxy", detour="entry")

    # Exit and remote DNS names are handed to their respective detours,
    # never resolved through the direct resolver used to bootstrap entry.
    remote_dns = _build_dns_servers(custom_dns)[0]
    remote_dns.pop("domain_resolver", None)
    dns_servers = [remote_dns]
    if "domain_resolver" in entry_out:
        dns_servers.append({
            "tag": "local-dns", "type": "https", "server": "1.1.1.1", "path": "/dns-query",
        })

    dns: dict[str, object] = {"servers": dns_servers, "final": "remote-dns", "strategy": "prefer_ipv4"}
    route: dict[str, object] = {"final": "proxy", "default_domain_resolver": "remote-dns"}
    inbounds = [{"type": "mixed", "tag": "mixed-in", "listen": "127.0.0.1",
                 "listen_port": int(local_port)}]
    if tun_mode:
        route["rules"] = [
            {"action": "sniff"},
            {"inbound": ["tun-in"], "protocol": "dns", "action": "hijack-dns"},
        ]
        route["auto_detect_interface"] = True
        dns["reverse_mapping"] = True
        tun = linux_tun.build_tun_inbound() if sys.platform.startswith("linux") else _windows_tun_inbound()
        inbounds.insert(0, tun)
    return {
        "log": {"level": "warn", "timestamp": True},
        "dns": dns,
        "inbounds": inbounds,
        "outbounds": [entry_out, exit_out],
        "route": route,
    }
