from __future__ import annotations

import base64
import binascii
import ipaddress
import re
from dataclasses import dataclass, field, replace

from .awg_share import read_share

MAX_PROFILE_SIZE = 64 * 1024

# Keys common to the pinned Windows .conf parser and Go UAPI.
AWG_FIELDS = {
    **{key: key.lower() for key in ("Jc", "Jmin", "Jmax", "S1", "S2", "S3", "S4",
                                     "H1", "H2", "H3", "H4", "I1", "I2", "I3", "I4", "I5")},
    "HeaderProtectionKey": "header_protection_key",
    "ContentPaddingAddition": "content_padding_addition",
    "RekeyAfterTime": "rekey_after_time",
    "RekeyTimeout": "rekey_timeout",
    "RejectAfterTime": "reject_after_time",
    "KeepaliveTimeout": "keepalive_timeout",
    "MaxHandshakeAttempts": "max_handshake_attempts",
    "RandomTrailers": "random_trailers",
    "DisableCookies": "disable_cookies",
}
_INTERFACE_FIELDS = (
    "PrivateKey", "Address", "DNS", "ListenPort", "MTU", *AWG_FIELDS,
)
_PEER_FIELDS = ("PublicKey", "PresharedKey", "AllowedIPs", "Endpoint", "PersistentKeepalive")
_SCRIPTS = {"preup", "postup", "predown", "postdown", "saveconfig", "table", "fwmark"}
_NAME_PART = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", re.ASCII)
# Socksicle Beta input limits, not the native protocol's numeric maxima.
_PACKET_LIMIT = 2048
_BASIC_LIMITS = {"Jc": 32, **dict.fromkeys(("Jmin", "Jmax", "S1", "S2", "S3", "S4"), _PACKET_LIMIT)}
_RANGE_LIMITS = {
    "ContentPaddingAddition": _PACKET_LIMIT, "RekeyAfterTime": 120, "RekeyTimeout": 120,
    "RejectAfterTime": 180, "KeepaliveTimeout": 180, "MaxHandshakeAttempts": 120,
}
_PACKET_TAG = re.compile(r" *<(b 0[xX][0-9a-fA-F]+|r[cd]? [0-9]{1,4}|t)>", re.ASCII)


class AwgProfileError(ValueError):
    """Invalid or unsupported AmneziaWG Beta input; message contains no credentials."""


@dataclass(frozen=True)
class AwgProfile:
    host: str
    port: int
    addresses: tuple[str, ...]
    allowed_ips: tuple[str, ...]
    dns: tuple[str, ...]
    mtu: int | None
    private_key: str = field(repr=False)
    public_key: str = field(repr=False)
    preshared_key: str | None = field(repr=False)
    protocol_fields: tuple[tuple[str, str], ...] = field(repr=False)
    listen_port: int | None = None
    keepalive: str | None = None
    name: str = ""

    @property
    def endpoint(self) -> str:
        host = f"[{self.host}]" if ":" in self.host else self.host
        return f"{host}:{self.port}"

    def to_conf(self, endpoint: str | None = None) -> str:
        if endpoint is not None:
            _endpoint(endpoint)
        interface = [("PrivateKey", self.private_key), ("Address", ", ".join(self.addresses))]
        if self.dns:
            interface.append(("DNS", ", ".join(self.dns)))
        if self.mtu is not None:
            interface.append(("MTU", str(self.mtu)))
        if self.listen_port is not None:
            interface.append(("ListenPort", str(self.listen_port)))
        interface.extend(self.protocol_fields)
        peer = [("PublicKey", self.public_key)]
        if self.preshared_key is not None:
            peer.append(("PresharedKey", self.preshared_key))
        peer.extend((("AllowedIPs", ", ".join(self.allowed_ips)), ("Endpoint", endpoint or self.endpoint)))
        if self.keepalive is not None:
            peer.append(("PersistentKeepalive", str(self.keepalive)))
        return "[Interface]\n" + "".join(f"{key} = {value}\n" for key, value in interface) + (
            "\n[Peer]\n" + "".join(f"{key} = {value}\n" for key, value in peer)
        )

    def to_uapi(self, endpoint: str, *, fwmark: int | None = None) -> bytes:
        host, _ = _endpoint(endpoint)
        _ip(host)
        lines = ["set=1", f"private_key={_hex_key(self.private_key)}"]
        if self.listen_port is not None:
            lines.append(f"listen_port={self.listen_port}")
        if fwmark is not None:
            if type(fwmark) is not int or not 1 <= fwmark <= 0xFFFFFFFF:
                raise AwgProfileError("Invalid AmneziaWG route mark.")
            lines.append(f"fwmark={fwmark}")
        for key, value in self.protocol_fields:
            if key == "HeaderProtectionKey":
                value = _hex_key(value)
            lines.append(f"{AWG_FIELDS[key]}={value}")
        lines.extend(("replace_peers=true", f"public_key={_hex_key(self.public_key)}"))
        if self.preshared_key is not None:
            lines.append(f"preshared_key={_hex_key(self.preshared_key)}")
        lines.extend((f"endpoint={endpoint}", "replace_allowed_ips=true"))
        lines.extend(f"allowed_ip={prefix}" for prefix in self.allowed_ips)
        if self.keepalive is not None:
            lines.append(f"persistent_keepalive_interval={self.keepalive}")
        return ("\n".join(lines) + "\n\n").encode("ascii")


def _hex_key(value: str) -> str:
    try:
        raw = base64.b64decode(value, validate=True)
    except (binascii.Error, ValueError):
        raise AwgProfileError("Invalid AmneziaWG key encoding.") from None
    if len(raw) != 32 or not any(raw) or base64.b64encode(raw).decode() != value:
        raise AwgProfileError("Invalid AmneziaWG key encoding.")
    return raw.hex()


def _uint(value: str, low: int, high: int, label: str) -> int:
    if re.fullmatch(r"[0-9]{1,10}", value) and low <= (number := int(value)) <= high:
        return number
    raise AwgProfileError(f"Invalid AmneziaWG {label}.")


def _ip(value: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address:
    try:
        ip = ipaddress.ip_address(value)
    except ValueError:
        raise AwgProfileError("Expected a literal IP address.") from None
    if ("%" in value or ip.is_unspecified or ip.is_multicast or ip.is_loopback
            or getattr(ip, "ipv4_mapped", None) is not None):
        raise AwgProfileError("Unsupported AmneziaWG IP address.")
    return ip


def _endpoint(value: str) -> tuple[str, int]:
    bracket = value.startswith("[")
    host, sep, port = value.rpartition(":")
    if not sep or not host:
        raise AwgProfileError("Invalid AmneziaWG endpoint.")
    if bracket and host.endswith("]") and ":" in host:
        host = str(_ip(host[1:-1]))
    elif not bracket and ":" not in host:
        host = host.lower()
        if re.fullmatch(r"[0-9.]+", host):
            host = str(_ip(host))
        elif len(host) > 253 or not all(_NAME_PART.fullmatch(x) for x in host.removesuffix(".").split(".")):
            raise AwgProfileError("Invalid AmneziaWG endpoint host.")
    else:
        raise AwgProfileError("Invalid AmneziaWG endpoint host.")
    return host, _uint(port, 1, 65535, "endpoint port")


def _items(value: str) -> tuple[str, ...]:
    items = tuple(part.strip() for part in value.split(","))
    if not 1 <= len(items) <= 16 or not all(items) or len(set(items)) != len(items):
        raise AwgProfileError("Invalid or duplicate AmneziaWG list entries.")
    return items


def _addresses(raw: str) -> tuple[str, ...]:
    result = []
    for value in _items(raw):
        _ip(value.split("/", 1)[0])
        try:
            address = ipaddress.ip_interface(value)
        except ValueError:
            raise AwgProfileError("Invalid AmneziaWG tunnel address.") from None
        if address.network.prefixlen == 0:
            raise AwgProfileError("A tunnel address cannot have a default-route prefix.")
        result.append(str(address))
    if len(set(result)) != len(result):
        raise AwgProfileError("Duplicate AmneziaWG tunnel addresses.")
    return tuple(result)


def _range(value: str, limit: int, label: str) -> str:
    low, dash, high = value.partition("-")
    start = _uint(low, 0, limit, label)
    return f"{start}-{_uint(high, start, limit, label)}" if dash else str(start)


def _ends(value: str) -> tuple[int, int]:
    left, _, right = value.partition("-")
    return int(left), int(right or left)


def _packet_size(value: str, key: str) -> int:
    remaining = 0
    size = 0
    timestamp = False
    for _ in range(64):
        tag = _PACKET_TAG.match(value, remaining)
        if tag is None:
            break
        token = tag[1]
        if token.startswith("b "):
            digits = len(token) - 4
            if digits % 2:
                raise AwgProfileError(f"Invalid AmneziaWG {key} hex packet bytes.")
            size += digits // 2
        elif token == "t":
            if timestamp:
                raise AwgProfileError(f"Duplicate AmneziaWG {key} packet timestamp.")
            timestamp = True
            size += 4
        else:
            size += _uint(token.split(" ")[1], 1, 1000, key)
        remaining = tag.end()
        if size > _PACKET_LIMIT:
            raise AwgProfileError(f"AmneziaWG {key} exceeds the Beta packet limit.")
        if remaining == len(value):
            return size
    raise AwgProfileError(f"Invalid or unsupported AmneziaWG {key} packet template.")


def _check_protocol_combinations(fields: dict[str, str], template_bytes: int):
    count, minimum, maximum = (int(fields.get(key, "0")) for key in ("Jc", "Jmin", "Jmax"))
    if minimum > maximum or (count and not minimum):
        raise AwgProfileError("AmneziaWG requires 1 <= Jmin <= Jmax when Jc is enabled.")
    if count * maximum + template_bytes > 64 * 1024:
        raise AwgProfileError("AmneziaWG exceeds the Beta handshake packet budget.")
    headers = sorted(
        _ends(str(num) if (value := fields.get(f"H{num}", "0")) in ("0", "0-0") else value)
        for num in range(1, 5)
    )
    if any(left[1] >= right[0] for left, right in zip(headers, headers[1:])):
        raise AwgProfileError("AmneziaWG H1–H4 ranges must not overlap.")
    if "HeaderProtectionKey" in fields and any(int(fields.get(f"S{num}", "0")) < 12 for num in range(1, 5)):
        raise AwgProfileError("AmneziaWG HeaderProtectionKey requires all S1–S4 values to be at least 12.")
    if ("HeaderProtectionKey" in fields and fields.get("RandomTrailers") == "true"
            and _ends(fields.get("ContentPaddingAddition", "0"))[1] > 0):
        raise AwgProfileError(
            "AmneziaWG Beta does not support combining header protection, content padding and random trailers."
        )


def _protocol_fields(interface: dict[str, str]) -> tuple[tuple[str, str], ...]:
    if interface.get("DisableCookies", "").lower() not in ("", "off", "false", "0"):
        raise AwgProfileError("AmneziaWG Beta does not support disabling handshake cookies.")
    result = {}
    template_bytes = 0
    for key in AWG_FIELDS:
        if key not in interface:
            continue
        value = interface[key]
        if not value and (key.startswith("I") or len(key) > 4):
            continue
        if key == "HeaderProtectionKey":
            _hex_key(value)
        elif key in ("RandomTrailers", "DisableCookies"):
            if value.lower() not in ("on", "off", "true", "false", "1", "0"):
                raise AwgProfileError(f"Invalid AmneziaWG {key}.")
            value = "true" if value.lower() in ("on", "true", "1") else "false"
        elif key.startswith("I"):
            template_bytes += _packet_size(value, key)
        elif key in _BASIC_LIMITS:
            value = str(_uint(value, 0, _BASIC_LIMITS[key], key))
        else:
            value = _range(value, _RANGE_LIMITS.get(key, 0xFFFFFFFF), key)
        result[key] = value
    _check_protocol_combinations(result, template_bytes)
    def has_awg_value(key: str, value: str) -> bool:
        if key.startswith("H") and len(key) == 2:
            default = key[1:]
            return value not in ("0", "0-0", default, f"{default}-{default}")
        if key in {"Jmin", "Jmax", "RekeyAfterTime", "RekeyTimeout", "RejectAfterTime",
                   "KeepaliveTimeout", "MaxHandshakeAttempts"}:
            return False
        return value not in ("0", "0-0", "false")
    if not any(has_awg_value(key, value) for key, value in result.items()):
        raise AwgProfileError("No active AmneziaWG fields; plain WireGuard is not supported.")
    return tuple(result.items())


def _read_conf(text: str) -> tuple[dict[str, str], dict[str, str]]:
    expected = {"interface": _INTERFACE_FIELDS, "peer": _PEER_FIELDS}
    sections: dict[str, dict[str, str]] = {}
    section = ""
    if any(ord(ch) < 32 and ch not in "\r\n\t" for ch in text):
        raise AwgProfileError("Invalid control characters in AmneziaWG configuration.")
    for raw in text.split("\n"):
        line = raw.partition("#")[0].strip(" \r\t")
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].lower()
            if section not in expected or section in sections or (section == "peer" and not sections):
                raise AwgProfileError("AmneziaWG Beta requires one Interface and one Peer.")
            sections[section] = {}
            continue
        key, sep, value = line.partition("=")
        key = key.strip().lower()
        value = value.strip()
        if not section or not sep or (value and not value.isascii()) or re.search(r"[\x00-\x1f\x7f]", value):
            raise AwgProfileError("Malformed AmneziaWG configuration field.")
        if key in _SCRIPTS:
            raise AwgProfileError("AmneziaWG Beta does not accept scripts or routing overrides.")
        canonical = next((name for name in expected[section] if name.lower() == key), None)
        if canonical is None:
            raise AwgProfileError("Unsupported AmneziaWG configuration field.")
        if canonical in sections[section]:
            raise AwgProfileError("Duplicate AmneziaWG configuration field.")
        sections[section][canonical] = value
    if sections.keys() != expected.keys():
        raise AwgProfileError("AmneziaWG Beta requires one Interface and one Peer.")
    return sections["interface"], sections["peer"]


def _from_fields(interface: dict[str, str], peer: dict[str, str]) -> AwgProfile:
    if not {"PrivateKey", "Address"} <= interface.keys() or not {
        "PublicKey", "Endpoint", "AllowedIPs"
    } <= peer.keys():
        raise AwgProfileError("Required AmneziaWG client fields are missing.")
    private_key, public_key = interface["PrivateKey"], peer["PublicKey"]
    preshared_key = peer.get("PresharedKey")
    for key in (private_key, public_key, preshared_key):
        if key is not None:
            _hex_key(key)
    host, port = _endpoint(peer["Endpoint"])
    addresses = _addresses(interface["Address"])
    allowed_ips = _items(peer["AllowedIPs"])
    if "0.0.0.0/0" not in allowed_ips or not set(allowed_ips) <= {"0.0.0.0/0", "::/0"}:
        raise AwgProfileError("AmneziaWG Beta requires full-tunnel AllowedIPs.")
    families = {ipaddress.ip_interface(x).version for x in addresses}
    if families != ({4, 6} if "::/0" in allowed_ips else {4}):
        raise AwgProfileError("AmneziaWG address families must match full-tunnel routes.")
    dns_ips = tuple(_ip(x) for x in _items(interface["DNS"])) if "DNS" in interface else ()
    if any(ip.version not in families or ip.is_link_local for ip in dns_ips):
        raise AwgProfileError("AmneziaWG DNS must be reachable inside the tunnel.")
    mtu = _uint(interface["MTU"], 1280 if 6 in families else 576, 65535, "MTU") if "MTU" in interface else None
    listen_port = _uint(interface["ListenPort"], 0, 65535, "ListenPort") if "ListenPort" in interface else None
    keepalive = peer.get("PersistentKeepalive")
    if keepalive is not None:
        keepalive = "0" if keepalive.lower() in ("off", "(off)") else keepalive
    return AwgProfile(
        host, port, addresses, allowed_ips, tuple(map(str, dns_ips)), mtu, private_key,
        public_key, preshared_key, _protocol_fields(interface), listen_port,
        _range(keepalive, 65535, "PersistentKeepalive") if keepalive is not None else None,
    )


def parse_awg_profile(text: str) -> AwgProfile:
    if not isinstance(text, str) or len(text) > MAX_PROFILE_SIZE:
        raise AwgProfileError("AmneziaWG profile exceeds the size limit.")
    text = text.removeprefix("\ufeff").strip(" \r\n\t")
    if not text.startswith("vpn://"):
        return _from_fields(*_read_conf(text))
    try:
        conf, name, extra_interface, extra_peer = read_share(text, AWG_FIELDS, MAX_PROFILE_SIZE)
    except ValueError as exc:
        raise AwgProfileError(*exc.args) from None
    interface, peer = _read_conf(conf) if conf else ({}, {})
    primary = _from_fields({**extra_interface, **interface}, {**extra_peer, **peer})
    secondary = _from_fields({**interface, **extra_interface}, {**peer, **extra_peer})
    if primary != secondary:
        raise AwgProfileError("Conflicting fields in AmneziaWG connection link.")
    return replace(primary, name=name)
