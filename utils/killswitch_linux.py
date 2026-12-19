"""Private nftables policy for the Linux host's routed IPv4/IPv6 traffic."""
import ipaddress
import json
import os
from pathlib import Path
import socket
import subprocess
from typing import Any

from .killswitch_dns import BOOTSTRAP_IP
from .linux_tun import TUN_INTERFACE_NAME

KILL_MARK = 0x534B53
BOOTSTRAP_MARK = 0x534B44
_TABLE = "socksicle_guard_v2"
_LEGACY = "socksicle_ks"
_OWNER = "Socksicle kill switch v2"
_SCOPE = {"family": "inet", "table": _TABLE}
_IP_PRIORITY = 50  # After normal output NAT and policy-routing marks.

NftObject = dict[str, Any]


def _run(*args: str, data: list[NftObject] | None = None) -> list[NftObject]:
    # An elevated process must not execute a PATH-selected firewall binary.
    binary = next((p for p in ("/usr/sbin/nft", "/usr/bin/nft", "/sbin/nft")
                   if Path(p).is_file()), None)
    if binary is None:
        raise OSError("nftables is not installed")
    try:
        result = subprocess.run(
            [binary, "-j", "-n", "-a", *args],
            input=json.dumps({"nftables": data}) if data is not None else None,
            capture_output=True, text=True, timeout=8, env={"LC_ALL": "C"},
        )
    except subprocess.TimeoutExpired as exc:
        raise OSError("nftables operation timed out") from exc
    if result.returncode:
        raise OSError(result.stderr.strip() or "nftables operation failed")
    if data is not None:
        return []
    try:
        rows = json.loads(result.stdout)["nftables"]
        if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
            raise ValueError("invalid nftables objects")
        return [row for row in rows if "metainfo" not in row]
    except (ValueError, KeyError, TypeError) as exc:
        raise OSError("nftables returned an invalid ruleset") from exc


def _find(name: str) -> NftObject | None:
    for row in _run("list", "tables", "inet"):
        table = row.get("table")
        if isinstance(table, dict) and table.get("family") == "inet" and table.get("name") == name:
            return table
    return None


def _owned() -> NftObject | None:
    table = _find(_TABLE)
    if table is not None and (table.get("comment") != _OWNER or type(table.get("handle")) is not int):
        raise OSError("Refusing to alter an nftables table not owned by Socksicle")
    return table


def present() -> bool:
    """Report persistent protection state; inability to inspect is not absence."""
    return _owned() is not None


def legacy_present() -> bool:
    return _find(_LEGACY) is not None


def _meta(key: str, value: str | int) -> NftObject:
    return {"match": {"op": "==", "left": {"meta": {"key": key}}, "right": value}}


def _payload(proto: str, key: str, value: str | int | NftObject) -> NftObject:
    return {"match": {"op": "==", "left": {"payload": {"protocol": proto, "field": key}}, "right": value}}


def _port_scope(address: str, port: int, proto: str, mark: int) -> tuple[NftObject, ...]:
    ip = ipaddress.ip_address(address)
    if (ip.is_unspecified or ip.is_multicast or ip.is_loopback or ip.is_link_local
            or str(ip) == "255.255.255.255"):
        raise ValueError("Endpoint requires a unicast, non-loopback, non-link-local address")
    if isinstance(ip, ipaddress.IPv6Address) and (ip.ipv4_mapped or ip.scope_id):
        raise ValueError("IPv4-mapped and scoped endpoints are unsupported")
    if type(port) is not int or not 1 <= port <= 65535 or proto not in ("tcp", "udp"):
        raise ValueError("Invalid endpoint port or protocol")
    return (
        _meta("skuid", 0), _meta("mark", mark),
        _payload("ip" if ip.version == 4 else "ip6", "daddr", str(ip)),
        _payload(proto, "dport", port),
    )


def _tun_index() -> int:
    index = socket.if_nametoindex(TUN_INTERFACE_NAME)
    flags_path = Path("/sys/class/net") / TUN_INTERFACE_NAME / "tun_flags"
    try:
        flags = int(flags_path.read_text(encoding="ascii").strip(), 16)
    except ValueError as exc:
        raise OSError("Cannot identify the Socksicle TUN interface") from exc
    if (flags & 3) != 1 or socket.if_nametoindex(TUN_INTERFACE_NAME) != index:
        raise OSError("Cannot identify the Socksicle TUN interface")
    return index


def _policy(endpoint: tuple[str, int, str] | None, bootstrap: bool,
            tun_index: int | None) -> list[NftObject]:
    rows: list[NftObject] = [{"table": {"family": "inet", "name": _TABLE, "comment": _OWNER}}]
    for hook in ("output", "forward"):
        rows.append({"chain": {
            **_SCOPE, "name": hook, "type": "filter", "hook": hook,
            "prio": _IP_PRIORITY, "policy": "drop",
        }})

    def allow(name: str, *matches: NftObject) -> None:
        rows.append({"rule": {**_SCOPE, "chain": "output", "comment": name,
                              "expr": [*matches, {"accept": None}]}})

    allow("loopback", _meta("oifname", "lo"))
    if tun_index is not None:
        allow("tunnel", _meta("oif", tun_index), _meta("oifname", TUN_INTERFACE_NAME))
    # IPv4 renewals can rebind by broadcast; no arbitrary DHCP server destinations.
    allow("dhcp4", _payload("ip", "daddr", "255.255.255.255"), _payload("udp", "sport", 68),
          _payload("udp", "dport", 67))
    allow("dhcp6", _payload("ip6", "saddr", {"prefix": {"addr": "fe80::", "len": 10}}),
          _payload("ip6", "daddr", "ff02::1:2"), _payload("udp", "sport", 546),
          _payload("udp", "dport", 547))
    # Required ICMPv6 link control; a packet with this hop limit cannot be forwarded here.
    nd = _payload("ip6", "hoplimit", 255)
    code = _payload("icmpv6", "code", 0)
    allow("router-solicit", nd, _payload("ip6", "daddr", "ff02::2"),
          _payload("icmpv6", "type", 133), code)
    allow("neighbor-discovery", nd, code, _payload("icmpv6", "type", {"set": [135, 136]}))
    if endpoint is not None:
        allow("endpoint", *_port_scope(*endpoint, KILL_MARK))
    if bootstrap:
        allow("bootstrap", *_port_scope(BOOTSTRAP_IP, 443, "tcp", BOOTSTRAP_MARK))
    return rows


def _batch(commands: list[NftObject]) -> None:
    _run("-f", "-", data=commands)


def _without_handles(rows: list[NftObject]) -> list[NftObject]:
    return [{key: {k: v for k, v in obj.items() if k != "handle"} for key, obj in row.items()}
            for row in rows]


def _delete(table: NftObject) -> NftObject:
    return {"delete": {"table": {"family": "inet", "handle": table["handle"]}}}


def apply(endpoint: tuple[str, int, str] | None, *, bootstrap: bool = False,
          tunnel: bool = False) -> None:
    """Atomically replace only the owned policy and check the kernel snapshot."""
    if os.geteuid() != 0:
        raise PermissionError("nftables protection requires root")
    if legacy_present():
        raise OSError("Remove the old Socksicle Kill Switch policy before starting protected TUN")
    index = _tun_index() if tunnel else None
    rows = _policy(endpoint, bootstrap, index)
    current = _owned()
    # The handle prevents deleting a replacement installed after our ownership check.
    commands = [_delete(current)] if current is not None else []
    commands.append({"create": rows[0]})
    commands.extend({"add": row} for row in rows[1:])
    _batch(commands)
    expected = _policy(endpoint, bootstrap, index)
    if index is not None:
        # The nft JSON dumper may display an ifindex as the interface name.
        actual_index = _tun_index()
        if actual_index != index:
            raise OSError("TUN interface changed while installing protection")
    snapshot = _without_handles(_run("list", "table", "inet", _TABLE))
    for row in snapshot:
        rule = row.get("rule")
        if index is not None and rule is not None and rule.get("comment") == "tunnel":
            for expr in rule.get("expr", []):
                match = expr.get("match")
                if match is not None and match == _meta("oif", TUN_INTERFACE_NAME)["match"]:
                    match["right"] = index
    if snapshot != expected:
        # Do not delete the policy after an uncertain verification: only explicit disconnect can.
        raise OSError("nftables could not verify the installed Socksicle policy")


def remove() -> None:
    """Explicit cleanup only; a process crash does not remove kernel rules."""
    current = _owned()
    if current is None:
        return
    _batch([_delete(current)])
    if _owned() is not None:
        raise OSError("Socksicle nftables policy could not be removed")
