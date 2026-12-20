from __future__ import annotations

import base64
import binascii
import json
import re
import zlib

_CONTAINERS = {"amnezia-awg", "amnezia-awg2"}
_VERSIONS = {"1", "1.0", "1.5", "2", "2.0", "3", "3.0", "3.1"}
_MANAGEMENT_KEYS = {
    "username", "password", "sshprivatekey", "sshkey", "sshport", "sshuser", "sshpassword",
    "rootpassword", "secretdata", "configversion", "apiconfig", "apikey", "subscriptionurl",
    "token", "accesstoken", "refreshtoken", "managementcredentials",
}
_SCRIPT_KEYS = {"preup", "postup", "predown", "postdown", "saveconfig", "table", "fwmark"}
_CLIENT_INTERFACE = {"client_priv_key": "PrivateKey", "client_ip": "Address", "mtu": "MTU"}
_CLIENT_PEER = {"server_pub_key": "PublicKey", "psk_key": "PresharedKey",
                "allowed_ips": "AllowedIPs", "persistent_keep_alive": "PersistentKeepalive"}
_CLIENT_METADATA = {"clientId", "client_id", "client_pub_key", "config", "hostName", "host",
                    "port", "protocol_version", "isObfuscationEnabled", "isThirdPartyConfig",
                    "endpoint"}


def _unique_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result = {}
    seen = set()
    for key, value in pairs:
        folded = key.lower()
        compact = re.sub(r"[_-]", "", folded)
        if folded in seen:
            raise ValueError("Duplicate field in AmneziaWG connection link.")
        if compact in _MANAGEMENT_KEYS | _SCRIPT_KEYS:
            raise ValueError("Only connect-only AmneziaWG links without scripts are supported.")
        seen.add(folded)
        result[key] = value
    return result


def _object(raw: object, size: int) -> dict:
    if isinstance(raw, dict):
        return raw
    if not isinstance(raw, (str, bytes)) or len(raw) > size:
        raise ValueError("Invalid AmneziaWG connection link.")
    try:
        result = json.loads(raw, object_pairs_hook=_unique_pairs)
    except (UnicodeError, json.JSONDecodeError, RecursionError):
        raise ValueError("Invalid AmneziaWG connection link.") from None
    if not isinstance(result, dict):
        raise ValueError("Invalid AmneziaWG connection link.")
    return result


def _decode(text: str, size: int) -> bytes:
    payload = text.removeprefix("vpn://")
    if not re.fullmatch(r"[a-zA-Z0-9_-]+={0,2}", payload):
        raise ValueError("Invalid AmneziaWG connection link encoding.")
    try:
        raw = base64.b64decode(payload + "=" * (-len(payload) % 4), altchars=b"-_", validate=True)
        if raw.startswith(b"{"):
            return raw
        declared = int.from_bytes(raw[:4], "big")
        if not 0 < declared <= size:
            raise ValueError("Invalid AmneziaWG connection link size.")
        stream = zlib.decompressobj()
        content = stream.decompress(raw[4:], declared + 1)
    except (binascii.Error, zlib.error):
        raise ValueError("Invalid AmneziaWG connection link encoding.") from None
    if len(content) != declared or not stream.eof or stream.unused_data or stream.unconsumed_tail:
        raise ValueError("Invalid AmneziaWG connection link size.")
    return content


def _value(value: object, *, boolean: bool = False) -> str:
    if isinstance(value, str) and value.isascii() and len(value) <= 8192 and re.fullmatch(r"[ -~]*", value):
        if "#" not in value:
            return value.strip()
    if type(value) is int:
        return str(value)
    if boolean and isinstance(value, bool):
        return "true" if value else "false"
    raise ValueError("Unsupported field value in AmneziaWG connection link.")


def _values(value: object) -> str:
    return ", ".join(_value(item) for item in value) if isinstance(value, list) else _value(value)


def read_share(text: str, awg_fields: dict[str, str], size: int) -> tuple[str, str, dict[str, str], dict[str, str]]:
    envelope = _object(_decode(text, size), size)
    containers = envelope.get("containers")
    if not isinstance(containers, list) or len(containers) != 1:
        raise ValueError("Expected one connect-only AmneziaWG tunnel, not an account or subscription.")
    container = _object(containers[0], size)
    kind = container.get("container")
    if not isinstance(kind, str) or kind not in _CONTAINERS or envelope.get("defaultContainer") != kind:
        raise ValueError("Unsupported AmneziaWG container.")
    config = _object(container.get("awg"), size)
    client = _object(config.get("last_config"), size)
    versions = [item["protocol_version"] for item in (config, client) if "protocol_version" in item]
    if any(not isinstance(version, str) or version not in _VERSIONS for version in versions):
        raise ValueError("Unsupported AmneziaWG protocol version.")
    if len(set(versions)) > 1:
        raise ValueError("Conflicting AmneziaWG protocol versions.")
    if "isObfuscationEnabled" in client and _value(client["isObfuscationEnabled"], boolean=True).lower() not in (
        "on", "true", "1"
    ):
        raise ValueError("The connection link disables AmneziaWG.")
    aliases = {*awg_fields, *_CLIENT_INTERFACE, *_CLIENT_PEER, *_CLIENT_METADATA}
    if not client.keys() <= aliases:
        raise ValueError("Unsupported AmneziaWG client field in connection link.")

    interface = {
        key: _value(client[key], boolean=key in ("RandomTrailers", "DisableCookies"))
        for key in awg_fields if key in client
    }
    for key, canonical in _CLIENT_INTERFACE.items():
        if key in client and client[key] is not None and client[key] != "":
            interface[canonical] = _values(client[key])
    peer = {
        canonical: _values(client[key]) for key, canonical in _CLIENT_PEER.items()
        if key in client and client[key] is not None and client[key] != ""
    }
    dns = [_value(envelope[key]) for key in ("dns1", "dns2") if envelope.get(key)]
    if dns:
        interface["DNS"] = ", ".join(dict.fromkeys(dns))
    host = client.get("hostName") or client.get("host") or envelope.get("hostName")
    port = client.get("port") or config.get("port")
    if "endpoint" in client:
        peer["Endpoint"] = _value(client["endpoint"])
    elif host is not None and port is not None:
        host = _value(host)
        if ":" in host and not host.startswith("["):
            host = f"[{host}]"
        peer["Endpoint"] = f"{host}:{_value(port)}"
    conf = client.get("config", "")
    if not isinstance(conf, str) or len(conf) > size:
        raise ValueError("Invalid AmneziaWG configuration in connection link.")
    name = envelope.get("description", "")
    if not isinstance(name, str) or len(name) > 160 or not all(ch.isprintable() for ch in name):
        raise ValueError("Invalid AmneziaWG profile name.")
    return conf, name, interface, peer
