from __future__ import annotations

import base64
import json
import zlib

import pytest

from utils.awg_profile import AwgProfileError, parse_awg_profile

PRIVATE = base64.b64encode(bytes(range(1, 33))).decode()
PUBLIC = base64.b64encode(bytes(range(33, 65))).decode()
HEADER = base64.b64encode(bytes(range(65, 97))).decode()
CONFIG = f"""[Interface]
PrivateKey = {PRIVATE}
Address = 10.42.0.2/32
DNS = 10.42.0.1
Jc = 3
Jmin = 10
Jmax = 30
H1 = 7-8

[Peer]
PublicKey = {PUBLIC}
AllowedIPs = 0.0.0.0/0
Endpoint = vpn.example.test:51820
PersistentKeepalive = 25
"""


def _encode(raw: bytes, *, length: int | None = None) -> str:
    packed = (len(raw) if length is None else length).to_bytes(4, "big") + zlib.compress(raw)
    return "vpn://" + base64.urlsafe_b64encode(packed).decode().rstrip("=")


def _link(client: dict, **extra) -> str:
    envelope = {
        "defaultContainer": "amnezia-awg2",
        "containers": [{
            "container": "amnezia-awg2",
            "awg": {"last_config": json.dumps(client), "port": "51820", "protocol_version": "3.1"},
        }],
        "hostName": "vpn.example.test",
        "description": "test vpn",
        **extra,
    }
    return _encode(json.dumps(envelope).encode())


def test_native_profile_roundtrip_and_uapi():
    profile = parse_awg_profile("\ufeff" + CONFIG.replace("\n", "\r\n"))
    assert profile.host == "vpn.example.test"
    assert profile.port == 51820
    assert profile.addresses == ("10.42.0.2/32",)
    assert profile.dns == ("10.42.0.1",)
    assert profile.allowed_ips == ("0.0.0.0/0",)
    assert parse_awg_profile(profile.to_conf()) == profile
    assert PRIVATE not in repr(profile)
    assert profile.to_conf("192.0.2.3:51820").endswith("Endpoint = 192.0.2.3:51820\nPersistentKeepalive = 25\n")
    uapi = profile.to_uapi("192.0.2.3:51820", fwmark=42).decode()
    assert uapi.startswith(f"set=1\nprivate_key={bytes(range(1, 33)).hex()}\nfwmark=42\n")
    assert "\nh1=7-8\nreplace_peers=true\n" in uapi
    assert "\nendpoint=192.0.2.3:51820\nreplace_allowed_ips=true\nallowed_ip=0.0.0.0/0\n" in uapi
    assert uapi.endswith("persistent_keepalive_interval=25\n\n")


def test_beta_refuses_unverified_modern_combination_without_stripping_fields():
    fields = "\n".join((f"HeaderProtectionKey = {HEADER}", "ContentPaddingAddition = 1-3",
                        "RandomTrailers = on", "DisableCookies = off",
                        *(f"S{num} = 12" for num in range(1, 5))))
    with pytest.raises(AwgProfileError, match="does not support combining"):
        parse_awg_profile(CONFIG.replace("[Peer]", fields + "\n\n[Peer]"))


def test_share_preserves_supported_31_fields_and_structured_mtu():
    profile = parse_awg_profile(_link({
        "config": CONFIG.replace("PersistentKeepalive = 25", "PersistentKeepalive = 25-35"),
        "client_priv_key": PRIVATE,
        "client_ip": "10.42.0.2",
        "server_pub_key": PUBLIC,
        "allowed_ips": ["0.0.0.0/0"],
        "mtu": "1376",
        "HeaderProtectionKey": HEADER,
        **dict.fromkeys(("S1", "S2", "S3", "S4"), 12),
        "RandomTrailers": "on",
        "DisableCookies": "off",
        "RejectAfterTime": "150-180",
        "persistent_keep_alive": "25-35",
    }, dns1="10.42.0.1"))
    assert profile.name == "test vpn"
    assert profile.mtu == 1376
    assert "PersistentKeepalive = 25-35\n" in profile.to_conf()
    assert "DisableCookies = false\n" in profile.to_conf()
    uapi = profile.to_uapi("192.0.2.3:51820").decode()
    assert f"\nheader_protection_key={bytes(range(65, 97)).hex()}\n" in uapi
    assert "\nrandom_trailers=true\ndisable_cookies=false\n" in uapi


def test_structured_only_connect_link():
    profile = parse_awg_profile(_link({
        "client_priv_key": PRIVATE,
        "client_ip": "10.42.0.2",
        "server_pub_key": PUBLIC,
        "allowed_ips": ["0.0.0.0/0"],
        "Jc": 3,
        "Jmin": 10,
        "Jmax": 30,
    }))
    assert profile.endpoint == "vpn.example.test:51820"
    assert profile.name == "test vpn"


def test_dual_stack_round_trip():
    original = CONFIG.replace("10.42.0.2/32", "10.42.0.2/32, fd00::2/128").replace(
        "0.0.0.0/0", "0.0.0.0/0, ::/0"
    )
    profile = parse_awg_profile(original)
    assert profile.addresses == ("10.42.0.2/32", "fd00::2/128")
    assert profile.allowed_ips == ("0.0.0.0/0", "::/0")
    assert parse_awg_profile(profile.to_conf()) == profile


@pytest.mark.parametrize(("config", "match"), [
    (CONFIG.replace("Jc = 3", "PreUp = script"), "scripts"),
    (CONFIG.replace("Jc = 3", "Table = off"), "routing overrides"),
    (CONFIG.replace("Jc = 3", "Jc = 3\nJC = 4"), "Duplicate"),
    (CONFIG.replace("Jc = 3", "Jc = 3\nItime = 1"), "Unsupported"),
    (CONFIG.replace("Jc = 3", "Jc = 3\nDisableCookies = on"), "handshake cookies"),
    (CONFIG.replace("Jc = 3", "Jc = 3\nRejectAfterTime = 181"), "RejectAfterTime"),
    (CONFIG.replace("Jc = 3", "Jc = 0").replace("H1 = 7-8", "H1 = 1"), "plain WireGuard"),
    (CONFIG.replace("0.0.0.0/0", "10.0.0.0/8"), "full-tunnel"),
    (CONFIG.replace("0.0.0.0/0", "0.0.0.0/0, ::/0"), "address families"),
    (CONFIG + "[Peer]\n", "one Interface and one Peer"),
    (CONFIG.replace("vpn.example.test", "foo.."), "endpoint host"),
    (CONFIG.replace(PRIVATE, "not-a-secret"), "key encoding"),
    (CONFIG.replace("DNS = 10.42.0.1", "DNS = test.example"), "literal IP"),
    (CONFIG.replace("DNS = 10.42.0.1", "DNS = fe80::1"), "DNS must be reachable"),
    (CONFIG.replace("Jc = 3", "Jc = 3\0"), "control characters"),
])
def test_bad_native_input(config, match):
    with pytest.raises(AwgProfileError, match=match) as exc:
        parse_awg_profile(config)
    assert PRIVATE not in str(exc.value)


@pytest.mark.parametrize(("link", "match"), [
    (_link({"config": CONFIG}, userName="root"), "Only connect-only"),
    (_link({"config": CONFIG}, configVersion=1), "Only connect-only"),
    (_link({"config": CONFIG, "PreUp": "script"}), "Only connect-only"),
    (_link({"config": CONFIG, "DisableCookies": "on"}), "handshake cookies"),
    (_link({"config": CONFIG, "protocol_version": "4.0"}), "protocol version"),
    (_link({"config": CONFIG, "Jc": 4}), "Conflicting"),
    (_link({"config": CONFIG, "isObfuscationEnabled": False}), "disables AmneziaWG"),
    (_encode(b'{"containers":[],"CONTAINERS":[]}'), "Duplicate field"),
    (_encode(b" " * (64 * 1024 + 1)), "link size"),
    (_encode(b" " * (64 * 1024 + 1), length=8), "link size"),
    ("vpn://abc%2F", "encoding"),
])
def test_bad_connection_link(link, match):
    with pytest.raises(AwgProfileError, match=match):
        parse_awg_profile(link)


@pytest.mark.parametrize(("field", "match"), [
    ("Jmin = 31", "Jmin"),
    ("Jmin = 0", "Jmin"),
    ("Jc = 33", "Jc"),
    ("S4 = 2049", "S4"),
    ("RekeyTimeout = 121", "RekeyTimeout"),
    ("ContentPaddingAddition = 10-2049", "ContentPaddingAddition"),
    ("H2 = 8-9", "must not overlap"),
    (f"HeaderProtectionKey = {HEADER}", "requires all"),
    ("I1 = <b 0xabc>", "hex packet"),
    ("I1 = <t><t>", "timestamp"),
    ("I1 = <other 20>", "unsupported"),
    ("I1 = <r 1000><rc 1000><rd 49>", "packet limit"),
    ("Jc = 32\nJmax = 2048\nI1 = <b 0x01>", "packet budget"),
])
def test_beta_protocol_bounds(field, match):
    fields = {line.partition(" = ")[0] for line in field.splitlines()}
    config = "\n".join(line for line in CONFIG.split("\n") if line.partition(" = ")[0] not in fields)
    config = config.replace("[Peer]", f"{field}\n\n[Peer]")
    with pytest.raises(AwgProfileError, match=match):
        parse_awg_profile(config)


def test_documented_packet_template_roundtrips():
    template = "<b 0x0fed><r 12><rc 3><rd 4><t>"
    original = CONFIG.replace("[Peer]", f"I2 = {template}\n\n[Peer]")
    profile = parse_awg_profile(original)
    assert ("I2", template) in profile.protocol_fields
    assert parse_awg_profile(profile.to_conf()) == profile
