from unittest.mock import Mock

import pytest

from utils import killswitch, killswitch_dns, killswitch_linux, killswitch_windows
from utils.server_model import ProxyProtocol, Server


def node(host="192.0.2.1"):
    return Server(key="test", name="test", protocol=ProxyProtocol.VLESS, host=host, port=443)


@pytest.fixture
def guard(tmp_path, monkeypatch):
    monkeypatch.setattr(killswitch.platform_utils, "is_admin", lambda: True)
    monkeypatch.setattr(killswitch_linux, "legacy_present", lambda: False)
    monkeypatch.setattr(killswitch_linux, "remove", Mock())
    monkeypatch.setattr(killswitch_windows, "remove", Mock())
    manager = killswitch.KillSwitchManager(runtime_dir=tmp_path)
    monkeypatch.setattr(manager, "_apply", Mock())
    yield manager
    if manager._lease is not None:
        manager._lease.close()


def test_singleton_and_no_privileges(guard, monkeypatch, tmp_path):
    assert killswitch.KillSwitchManager.get_instance() is killswitch.KillSwitchManager.get_instance()
    monkeypatch.setattr(killswitch.platform_utils, "is_admin", lambda: False)
    with pytest.raises(PermissionError):
        guard.arm()
    assert not guard.is_active and not list(tmp_path.iterdir())
    guard._apply.assert_not_called()


def test_guard_is_verified_before_allowing_proxy_or_tun(guard):
    with pytest.raises(RuntimeError):
        guard.prepare(node(), None)
    guard._apply.side_effect = OSError("readback")
    with pytest.raises(OSError, match="readback"):
        guard.arm()
    assert guard.is_active  # Guard state is uncertain, not permission to fall back.
    with pytest.raises(RuntimeError):
        guard.prepare(node(), None)
    with pytest.raises(RuntimeError):
        guard.set_tunnel(True)


def test_literal_scope_no_dns_and_explicit_release(guard, monkeypatch):
    resolver = Mock(side_effect=AssertionError("literal must not resolve"))
    monkeypatch.setattr(killswitch, "resolve_endpoint", resolver)
    guard.arm()
    assert guard.prepare(node(), None) == ("192.0.2.1", 443, "tcp")
    guard.set_tunnel(True)
    guard.set_tunnel(False)
    calls = [(c.args, c.kwargs) for c in guard._apply.call_args_list]
    assert calls == [((None,), {}), ((("192.0.2.1", 443, "tcp"),), {}),
                     ((("192.0.2.1", 443, "tcp"),), {"tunnel": True}), ((None,), {"tunnel": False})]
    with pytest.raises(RuntimeError):
        guard.set_tunnel(True)
    guard.disable()
    guard.disable()
    assert not guard.is_active and not guard._file("active").exists()
    resolver.assert_not_called()


def test_bootstrap_exception_only_during_lookup(guard, monkeypatch):
    def resolver(host):
        assert host == "edge.example"
        guard._apply.assert_called_with(None, bootstrap=True)
        return "2606:4700:4700::1111"

    monkeypatch.setattr(killswitch, "resolve_endpoint", resolver)
    guard.arm()
    ep = guard.prepare(node("edge.example"), None)
    assert ep == ("2606:4700:4700::1111", 443, "tcp")
    guard._apply.assert_called_with(ep)
    guard.set_tunnel(True)
    guard._apply.assert_called_with(ep, tunnel=True)


def test_failed_bootstrap_leaves_blank_deny(guard, monkeypatch):
    monkeypatch.setattr(killswitch, "resolve_endpoint", Mock(side_effect=OSError("bad TLS")))
    guard.arm()
    with pytest.raises(OSError, match="bad TLS"):
        guard.prepare(node("edge.example"), None)
    assert guard.is_active and guard._file("active").exists()
    guard._apply.assert_called_with(None)
    with pytest.raises(RuntimeError):
        guard.set_tunnel(True)


def test_failed_remove_keeps_recovery_journal(guard, monkeypatch):
    guard.arm()
    backend = killswitch_windows if killswitch.platform_utils.is_windows() else killswitch_linux
    monkeypatch.setattr(backend, "remove", Mock(side_effect=OSError("cannot confirm removal")))
    with pytest.raises(OSError):
        guard.disable()
    assert guard.is_active and guard._file("active").exists()


def test_recovery_drops_stale_allowances_not_guard(guard):
    guard._file("active").touch()
    guard.discover()
    assert guard.is_active
    guard.recover()
    guard._apply.assert_called_once_with(None)
    guard.prepare(node(), None)
    guard.recover()  # A late startup worker cannot revoke a newer connection.
    guard._apply.assert_called_with(("192.0.2.1", 443, "tcp"))
    guard.disable()
    guard.recover()
    assert not guard.is_active


def test_second_instance_cannot_release_first_guard(guard, tmp_path):
    guard.arm()
    other = killswitch.KillSwitchManager(runtime_dir=tmp_path)
    other.discover()
    assert other.is_active
    with pytest.raises(OSError, match="Another Socksicle"):
        other.disable()
    assert guard.is_active and guard._file("active").exists()


def test_debug_launch_never_claims_another_guard(guard):
    guard._file("active").touch()
    guard.discover(read_only=True)
    guard.recover()
    assert guard.is_active
    with pytest.raises(RuntimeError):
        guard.disable()
    guard._apply.assert_not_called()


def test_legacy_journal_never_restores_global_profiles(guard, tmp_path, monkeypatch):
    monkeypatch.setattr(killswitch.platform_utils, "is_windows", lambda: True)
    monkeypatch.setattr(killswitch.platform_utils, "is_linux", lambda: False)
    monkeypatch.setattr(killswitch.platform_utils, "get_config_dir", lambda: tmp_path)
    monkeypatch.setattr(guard, "_acquire", Mock())
    path = tmp_path / "killswitch_state.json"
    path.write_text('{"profiles":{"Private":"Block"}}')
    guard.discover()
    with pytest.raises(RuntimeError):
        guard.arm()
    assert guard.legacy_warning and path.read_text() == '{"profiles":{"Private":"Block"}}'
    guard._apply.assert_not_called()


def answer(name, rrtype, records):
    return {"Status": 0, "TC": False, "Question": [{"name": name + ".", "type": rrtype}], "Answer": records}


def test_bootstrap_follows_only_matching_answer_chain(monkeypatch):
    host = "edge.example"
    records = [
        {"name": "unrelated.example.", "type": 28, "data": "2001:4860:4860::8844"},
        {"name": "edge.example.", "type": 5, "data": "region.example."},
        {"name": "region.example.", "type": 28, "data": "2606:4700:4700::1111"},
    ]
    query = Mock(side_effect=[answer(host, 1, []), answer(host, 28, records)])
    monkeypatch.setattr(killswitch_dns, "_query", query)
    assert killswitch_dns.resolve_endpoint("Edge.Example.") == "2606:4700:4700::1111"
    assert [call.args[1] for call in query.call_args_list] == [1, 28]


@pytest.mark.parametrize("data", [
    {"Status": 3},
    answer("unrelated.example", 1, []),
    answer("edge.example", 1, [{"name": "edge.example", "type": 1, "data": "192.168.1.1"}]),
    answer("edge.example", 1, [{"name": "edge.example", "type": 5, "data": "edge.example"}]),
])
def test_bad_answer_does_not_trigger_plain_dns_fallback(monkeypatch, data):
    monkeypatch.setattr(killswitch_dns, "_query", lambda *args: data)
    monkeypatch.setattr(killswitch_dns.socket, "getaddrinfo", Mock(side_effect=AssertionError("system DNS")))
    with pytest.raises(ValueError):
        killswitch_dns.resolve_endpoint("edge.example")


@pytest.mark.parametrize("host", ["bad name.example", "example.com\r\nX: v", "router.local", "a" * 64 + ".com"])
def test_malformed_and_local_names_never_leave_the_process(monkeypatch, host):
    monkeypatch.setattr(killswitch_dns, "_query", Mock(side_effect=AssertionError("must not query")))
    with pytest.raises(ValueError):
        killswitch_dns.resolve_endpoint(host)
