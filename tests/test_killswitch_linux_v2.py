"""Policy/transaction tests; real packet checks are separate and isolated."""
import copy

import pytest

from utils import killswitch_linux as ks


def test_endpoint_scope_and_device_allowlist():
    rows = ks._policy(("2001:db8::23", 8443, "udp"), False, 42)
    rules = {row["rule"]["comment"]: row["rule"] for row in rows if "rule" in row}
    assert [row["chain"]["policy"] for row in rows if "chain" in row] == ["drop", "drop"]
    assert rules["tunnel"]["expr"] == [
        ks._meta("oif", 42), ks._meta("oifname", ks.TUN_INTERFACE_NAME), {"accept": None},
    ]
    assert rules["endpoint"]["expr"] == [
        ks._meta("skuid", 0), ks._meta("mark", ks.KILL_MARK),
        ks._payload("ip6", "daddr", "2001:db8::23"), ks._payload("udp", "dport", 8443),
        {"accept": None},
    ]
    assert set(rules) == {"loopback", "tunnel", "dhcp4", "dhcp6",
                          "router-solicit", "neighbor-discovery", "endpoint"}


@pytest.mark.parametrize("endpoint", [
    ("server.example", 443, "tcp"),
    ("127.0.0.1", 443, "tcp"),
    ("255.255.255.255", 443, "udp"),
    ("::ffff:127.0.0.1", 443, "tcp"),
    ("fe80::a%eth0", 443, "tcp"),
    ("192.0.2.1", 0, "tcp"),
    ("192.0.2.1", 65536, "tcp"),
    ("192.0.2.1", True, "tcp"),
    ("192.0.2.1", 443, "tcp accept"),
])
def test_invalid_endpoint_is_rejected(endpoint):
    with pytest.raises(ValueError):
        ks._policy(endpoint, False, None)


def test_bootstrap_permit_does_not_allow_tunnel_proxy_or_dns():
    rules = {row["rule"]["comment"]: row["rule"] for row in ks._policy(None, True, None)
             if "rule" in row}
    assert "tunnel" not in rules and "endpoint" not in rules
    assert rules["bootstrap"]["expr"] == [
        ks._meta("skuid", 0), ks._meta("mark", ks.BOOTSTRAP_MARK),
        ks._payload("ip", "daddr", "1.1.1.1"), ks._payload("tcp", "dport", 443),
        {"accept": None},
    ]


def _mock_nft(monkeypatch, initial=None, legacy=False):
    monkeypatch.setattr(ks.os, "geteuid", lambda: 0, raising=False)
    calls = []
    current = copy.deepcopy(initial)

    def fake_run(*args, data=None):
        nonlocal current
        if data is not None:
            calls.append(copy.deepcopy(data))
            current = [copy.deepcopy(command["create"] if "create" in command else command["add"])
                       for command in data if "delete" not in command]
            if current:
                current[0]["table"]["handle"] = 20 + len(calls)
            return []
        tables = [row for row in current or [] if "table" in row]
        if args == ("list", "tables", "inet"):
            if legacy:
                tables.append({"table": {"family": "inet", "name": ks._LEGACY}})
            return copy.deepcopy(tables)
        assert args == ("list", "table", "inet", ks._TABLE)
        return copy.deepcopy(current)

    monkeypatch.setattr(ks, "_run", fake_run)
    return calls


def test_switch_replaces_owned_table_in_one_batch_and_cleanup_is_idempotent(monkeypatch):
    calls = _mock_nft(monkeypatch)
    assert not ks.present()
    ks.apply(("192.0.2.8", 443, "tcp"))
    assert ks.present()
    ks.apply(("192.0.2.9", 8443, "udp"))
    assert len(calls) == 2
    new = calls[1]
    assert new[0] == {"delete": {"table": {"family": "inet", "handle": 21}}}
    assert new[1] == {"create": {"table": {"family": "inet", "name": ks._TABLE,
                                          "comment": ks._OWNER}}}
    ks.remove()
    ks.remove()
    assert len(calls) == 3 and not ks.present()


def test_never_touch_foreign_or_legacy_table(monkeypatch):
    calls = _mock_nft(monkeypatch, [{"table": {"family": "inet", "name": ks._TABLE, "handle": 1}}])
    with pytest.raises(OSError, match="not owned"):
        ks.apply(None)
    with pytest.raises(OSError, match="not owned"):
        ks.remove()
    assert not calls

    calls = _mock_nft(monkeypatch, legacy=True)
    assert ks.legacy_present()
    with pytest.raises(OSError, match="old Socksicle"):
        ks.apply(None)
    assert not calls


def test_invalid_snapshot_stops_start_without_removing_protection(monkeypatch):
    calls = _mock_nft(monkeypatch)
    run = ks._run

    def missing_hook(*args, **kwargs):
        rows = run(*args, **kwargs)
        if args[:2] == ("list", "table"):
            return [row for row in rows if "rule" not in row]
        return rows

    monkeypatch.setattr(ks, "_run", missing_hook)
    with pytest.raises(OSError, match="could not verify"):
        ks.apply(None)
    assert ks.present()
    assert len(calls) == 1
