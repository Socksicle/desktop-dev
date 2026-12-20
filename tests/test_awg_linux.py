import hashlib
import os
from pathlib import Path
import stat
import struct
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest

from utils.engines import awg_linux as client, awg_linux_runtime as linux


def test_awg_requires_privilege_before_touching_processes(monkeypatch):
    monkeypatch.setattr(linux, "require_inactive_kill_switch", Mock())
    monkeypatch.setattr(linux.os, "geteuid", lambda: 1000, raising=False)
    launch = Mock()
    monkeypatch.setattr(linux.subprocess, "Popen", launch)

    with pytest.raises(linux.LinuxAwgError, match="privileged"):
        linux.PrivilegedLinuxAwgTunnel().start(Mock())
    launch.assert_not_called()


def test_awg_rejects_unknown_build_even_at_trusted_location(monkeypatch, tmp_path):
    binary = tmp_path / "amneziawg-go"
    monkeypatch.setattr(linux, "_trusted", Mock(return_value=binary))
    binary.write_bytes(b"\x7fELFmod\tgithub.com/amnezia-vpn/amneziawg-go/v3\t(devel)\t")
    assert linux.find_linux_awg_binary() is None

    binary.write_bytes(b"\x7fELF" + linux._AWG_MODULE.partition(b"h1:")[0] + b"h1:wrong\n")
    assert linux.find_linux_awg_binary() is None

    binary.write_bytes(b"\x7fELF" + linux._AWG_MODULE)
    assert linux.find_linux_awg_binary() == binary


def test_awg_published_build_requires_exact_bytes_in_app_and_helper(monkeypatch, tmp_path):
    assert linux._AWG_RELEASE == (
        3403960, "904f6b360ea18be05a91ffa7a7e361595537199c174757f5e301e1a90fb78d4f",
    )
    fixture = b"\x7fELF\nmod\tgithub.com/amnezia-vpn/amneziawg-go/v3\t(devel)\t\n"
    binary = tmp_path / "amneziawg-go"
    binary.write_bytes(fixture)
    monkeypatch.setattr(linux, "_AWG_RELEASE", (len(fixture), hashlib.sha256(fixture).hexdigest()))
    monkeypatch.setattr(linux, "_trusted", Mock(return_value=binary))
    monkeypatch.setattr(linux, "_system_tool", Mock())
    monkeypatch.setattr(linux.os, "geteuid", lambda: 0, raising=False)
    assert client.find_linux_awg_binary() == binary
    assert linux._check_privileged() == binary

    binary.write_bytes(fixture[:-1] + b"\x00")
    assert client.find_linux_awg_binary() is None
    with pytest.raises(linux.LinuxAwgError, match="system package is missing"):
        linux._check_privileged()


def test_awg_never_sends_config_to_foreign_uapi_peer(monkeypatch):
    listener = Mock()
    transport = Mock()
    transport.__enter__ = Mock(return_value=listener)
    transport.__exit__ = Mock(return_value=False)
    monkeypatch.setattr(linux.socket, "socket", Mock(return_value=transport))
    monkeypatch.setattr(linux.socket, "AF_UNIX", 1, raising=False)
    monkeypatch.setattr(linux.socket, "SO_PEERCRED", 17, raising=False)
    listener.getsockopt.return_value = struct.pack("3i", 19, 1000, 1000)

    with pytest.raises(linux.LinuxAwgError, match="another process"):
        linux._uapi(Path("/run/fake.sock"), 18, b"set=1\n\n")
    listener.sendall.assert_not_called()


@pytest.mark.parametrize("peer_pid", [18, 19])
def test_awg_claims_only_the_authenticated_pinned_socket(monkeypatch, peer_pid):
    listener = Mock()
    transport = Mock()
    transport.__enter__ = Mock(return_value=listener)
    transport.__exit__ = Mock(return_value=False)
    monkeypatch.setattr(linux.socket, "socket", Mock(return_value=transport))
    monkeypatch.setattr(linux.socket, "AF_UNIX", 1, raising=False)
    monkeypatch.setattr(linux.socket, "SO_PEERCRED", 17, raising=False)
    listener.getsockopt.return_value = struct.pack("3i", peer_pid, 0, 0)
    listener.recv.return_value = b"errno=0\n\n"
    fs = SimpleNamespace(
        O_PATH=1, O_NOFOLLOW=2, open=Mock(return_value=20), close=Mock(),
        fstat=Mock(return_value=SimpleNamespace(st_mode=stat.S_IFSOCK)), dup=Mock(return_value=21),
    )
    monkeypatch.setattr(linux, "os", fs)
    path = Path("/run/fake.sock")
    claim = Mock()

    if peer_pid == 18:
        assert linux._uapi(path, 18, b"set=1\n\n", claim=claim) == {"errno": "0"}
        claim.assert_called_once_with(21)
        listener.sendall.assert_called_once_with(b"set=1\n\n")
    else:
        with pytest.raises(linux.LinuxAwgError, match="another process"):
            linux._uapi(path, 18, b"set=1\n\n", claim=claim)
        fs.dup.assert_not_called()
        claim.assert_not_called()
        listener.sendall.assert_not_called()
    fs.open.assert_called_once_with(path, fs.O_PATH | fs.O_NOFOLLOW)
    listener.connect.assert_called_once_with(str(Path("/proc/self/fd") / "20"))
    fs.close.assert_called_once_with(20)


@pytest.mark.parametrize("case", ["owned", "unclaimed", "missing", "replacement", "regular", "symlink"])
def test_awg_stop_only_unlinks_its_own_stale_socket(monkeypatch, case):
    own = os.stat_result((stat.S_IFSOCK, 10, 1, 0, 0, 0, 0, 0, 0, 0))
    current = {
        "owned": own,
        "unclaimed": own,
        "replacement": os.stat_result((stat.S_IFSOCK, 11, 1, 0, 0, 0, 0, 0, 0, 0)),
        "regular": os.stat_result((stat.S_IFREG, 11, 1, 0, 0, 0, 0, 0, 0, 0)),
        "symlink": os.stat_result((stat.S_IFLNK, 11, 1, 0, 0, 0, 0, 0, 0, 0)),
    }
    close = Mock()
    monkeypatch.setattr(linux, "os", SimpleNamespace(fstat=Mock(return_value=own), close=close, path=os.path))
    path, process = Mock(spec=Path), Mock()
    process.poll.return_value = None
    process.wait.return_value = 0
    path.lstat.return_value = current.get(case)
    if case == "missing":
        path.lstat.side_effect = FileNotFoundError
    path.unlink.side_effect = lambda **_: process.wait.assert_called_once_with(timeout=2)
    tunnel = linux.PrivilegedLinuxAwgTunnel()
    tunnel._proc, tunnel._socket = process, path
    if case != "unclaimed":
        tunnel._claim_socket(20)

    tunnel.stop()
    tunnel.stop()

    if case == "owned":
        path.unlink.assert_called_once_with(missing_ok=True)
    else:
        path.unlink.assert_not_called()
    if case == "unclaimed":
        path.lstat.assert_not_called()
        close.assert_not_called()
    else:
        close.assert_called_once_with(20)


def test_awg_keeps_socket_if_process_exit_is_not_confirmed():
    path, process = Mock(spec=Path), Mock()
    process.poll.return_value = None
    process.wait.side_effect = linux.subprocess.TimeoutExpired("engine", 2)
    tunnel = linux.PrivilegedLinuxAwgTunnel()
    tunnel._proc, tunnel._socket = process, path
    tunnel._claim_socket(20)

    with pytest.raises(linux.subprocess.TimeoutExpired):
        tunnel.stop()
    path.unlink.assert_not_called()
    assert tunnel._socket_fd == 20


def test_awg_reads_live_uapi_counters_without_using_proxy_probe(monkeypatch):
    listener = Mock()
    transport = Mock()
    transport.__enter__ = Mock(return_value=listener)
    transport.__exit__ = Mock(return_value=False)
    monkeypatch.setattr(linux.socket, "socket", Mock(return_value=transport))
    monkeypatch.setattr(linux.socket, "AF_UNIX", 1, raising=False)
    monkeypatch.setattr(linux.socket, "SO_PEERCRED", 17, raising=False)
    listener.getsockopt.return_value = struct.pack("3i", 18, 0, 0)
    listener.recv.side_effect = [
        b"last_handshake_time_sec=45\nrx_bytes=123\n",
        b"tx_bytes=678\nerrno=0\n\n",
    ]

    tunnel = linux.PrivilegedLinuxAwgTunnel()
    tunnel._proc = SimpleNamespace(pid=18, poll=lambda: None)
    tunnel._socket = Path("/run/fake.sock")
    assert tunnel.status() == (45, 123, 678)
    listener.sendall.assert_called_once_with(b"get=1\n\n")


def test_awg_refuses_earlier_host_policy_rules(monkeypatch):
    run = Mock(return_value='[{"priority":1000,"table":"100"}]')
    monkeypatch.setattr(linux, "_command", run)

    with pytest.raises(linux.LinuxAwgError, match="earlier policy"):
        linux.PrivilegedLinuxAwgTunnel()._plan()
    assert [op.args[3] for op in run.call_args_list] == ["rule", "rule"]


@pytest.fixture
def isolated_runtime(monkeypatch, tmp_path):
    class Runner:
        pid = 123

        def __init__(self):
            self.exit_code = None

        def poll(self):
            return self.exit_code

        def terminate(self):
            self.exit_code = 0

        def wait(self, *, timeout):
            return self.exit_code

    def route_output(_binary, *args):
        if "route" in args and "get" in args:
            name = "physical0" if args[-1] == "192.0.2.10" or "mark" in args else "scawg1234abcd"
            return '[{"dev":"%s"}]' % name
        return "[]"

    runner = Runner()
    run = Mock(side_effect=route_output)
    control = Mock(return_value={"errno": "0"})
    launch = Mock(return_value=runner)
    binary = Path("/usr/lib/socksicle/amneziawg-go")
    monkeypatch.setattr(linux, "_check_privileged", lambda: binary)
    monkeypatch.setattr(linux, "require_inactive_kill_switch", Mock())
    monkeypatch.setattr(linux, "_system_tool", lambda tool: Path("/usr/bin") / tool)
    monkeypatch.setattr(linux, "_trusted", lambda *_args, **_kwargs: tmp_path)
    monkeypatch.setattr(linux, "_command", run)
    monkeypatch.setattr(linux, "_uapi", control)
    monkeypatch.setattr(linux, "_endpoint", lambda *_args: ("192.0.2.10:50", "192.0.2.10", 4))
    monkeypatch.setattr(linux.PrivilegedLinuxAwgTunnel, "_check_reverse_path_filter", staticmethod(Mock()))
    monkeypatch.setattr(linux.subprocess, "Popen", launch)
    monkeypatch.setattr(linux, "_start_watchdog", Mock(return_value=Mock(stdin=None)))
    monkeypatch.setattr(linux.Path, "is_socket", lambda _path: True)
    monkeypatch.setattr(linux.secrets, "token_hex", lambda _: "1234abcd")
    monkeypatch.setattr(linux.secrets, "randbelow", lambda _: 10)
    profile = SimpleNamespace(
        addresses=("10.1.1.2/32",), dns=("10.1.1.1",), mtu=1380,
        host="example.test", port=50, to_uapi=Mock(return_value=b"set=1\n\n"),
    )
    return linux.PrivilegedLinuxAwgTunnel(), profile, run, control, launch


def test_ipv4_profile_captures_ipv6_without_changing_main_or_killswitch(isolated_runtime):
    tunnel, profile, run, control, launch = isolated_runtime
    tunnel.start(profile)
    assert tunnel.is_running()
    profile.to_uapi.assert_called_once_with("192.0.2.10:50", fwmark=100010)
    assert launch.call_args.args[0][-2:] == ["--foreground", "scawg1234abcd"]
    assert call(Path("/usr/bin/ip"), "-4", "address", "add", "10.1.1.2/32",
                "dev", "scawg1234abcd", "noprefixroute") in run.call_args_list
    assert call(Path("/usr/bin/ip"), "-6", "route", "add",
                "default", "dev", "scawg1234abcd", "table", "100010") in run.call_args_list
    assert call(Path("/usr/bin/resolvectl"), "dns",
                "scawg1234abcd", "10.1.1.1") in run.call_args_list
    assert control.call_args.args[1] == 123

    tunnel.stop()
    assert not tunnel.is_running()
    assert call(Path("/usr/bin/resolvectl"), "revert", "scawg1234abcd") in run.call_args_list
    for family in ("-4", "-6"):
        assert call(Path("/usr/bin/ip"), family, "rule", "del", "priority", "10010", "not",
                    "fwmark", "100010", "table", "100010") in run.call_args_list


def test_rollback_removes_only_successfully_added_rule(isolated_runtime):
    tunnel, profile, run, _, _ = isolated_runtime
    route_output = run.side_effect

    def fail_ipv6_route(binary, *args):
        if args[:3] == ("-6", "route", "add"):
            raise linux.LinuxAwgError("test IPv6 route failure")
        return route_output(binary, *args)

    run.side_effect = fail_ipv6_route
    with pytest.raises(linux.LinuxAwgError, match="test IPv6 route failure"):
        tunnel.start(profile)

    assert not tunnel.is_running()
    assert [op.args[1] for op in run.call_args_list if op.args[2:4] == ("rule", "del")] == ["-4"]


def test_normal_user_launches_only_trusted_helper_and_sends_config_after_auth(monkeypatch):
    tunnel = client.LinuxAwgTunnel()
    helper = Mock(returncode=0)
    launch = Mock(return_value=helper)
    use = Mock()
    monkeypatch.setattr(client, "check_linux_awg_usable", use)
    monkeypatch.setattr(client, "_system_tool", Mock(return_value=Path("/usr/bin/pkexec")))
    monkeypatch.setattr(client.subprocess, "Popen", launch)

    def verify_order(output, _timeout):
        assert output is helper.stdout
        if not helper.stdin.write.called:
            return {"ok": True, "abi": linux.LINUX_AWG_HELPER_ABI}
        assert helper.stdin.write.call_args.args[0].startswith(b'{"start": ')
        return {"ok": True}

    monkeypatch.setattr(client, "_reply", verify_order)
    tunnel.start(SimpleNamespace(to_conf=lambda: "[Interface]\n# synthetic test payload"))
    assert launch.call_args.args[0] == [
        str(Path("/usr/bin/pkexec")), "--disable-internal-agent",
        str(Path("/usr/lib/socksicle/awg-linux-helper")),
    ]
    helper.poll.return_value = None
    assert tunnel.is_running()
    tunnel.stop()
    helper.stdin.close.assert_called_once_with()


def test_denied_authorization_never_sends_profile(monkeypatch):
    tunnel = client.LinuxAwgTunnel()
    helper = Mock(returncode=126)
    monkeypatch.setattr(client, "check_linux_awg_usable", Mock())
    monkeypatch.setattr(client, "_system_tool", Mock(return_value=Path("/usr/bin/pkexec")))
    monkeypatch.setattr(client.subprocess, "Popen", Mock(return_value=helper))
    monkeypatch.setattr(client, "_reply", Mock(side_effect=client.LinuxAwgError("declined")))

    profile = Mock()
    with pytest.raises(client.LinuxAwgError, match="declined"):
        tunnel.start(profile)
    profile.to_conf.assert_not_called()
    helper.stdin.write.assert_not_called()
    helper.stdin.close.assert_called_once_with()


def test_rejects_duplicate_tunnel_address_before_process_start(isolated_runtime):
    tunnel, profile, run, _, launch = isolated_runtime
    route_output = run.side_effect

    def occupied_address(binary, *args):
        if args == ("-j", "address", "show"):
            return '[{"addr_info":[{"local":"10.1.1.2"}]}]'
        return route_output(binary, *args)

    run.side_effect = occupied_address
    with pytest.raises(linux.LinuxAwgError, match="already assigned"):
        tunnel.start(profile)
    launch.assert_not_called()


@pytest.mark.parametrize(
    ("error", "reason"), [(None, "protection is active"), (PermissionError, "cannot verify")],
)
def test_retained_kill_switch_marker_refuses_privileged_start(monkeypatch, error, reason):
    marker = Mock()
    if error is not None:
        marker.lstat.side_effect = error
    verify_binary = Mock()
    monkeypatch.setattr(linux, "_KILL_SWITCH_MARKER", marker)
    monkeypatch.setattr(linux, "_check_privileged", verify_binary)

    with pytest.raises(linux.LinuxAwgError, match=reason):
        linux.PrivilegedLinuxAwgTunnel().start(Mock())
    verify_binary.assert_not_called()
    marker.unlink.assert_not_called()


def test_kill_switch_marker_absent_is_only_allowed_state(monkeypatch):
    marker = Mock()
    marker.lstat.side_effect = FileNotFoundError
    monkeypatch.setattr(linux, "_KILL_SWITCH_MARKER", marker)
    assert linux.require_inactive_kill_switch() is None


@pytest.mark.parametrize("reply", [{"ok": True, "ready": True}, {"ok": True, "abi": True}, {"ok": True, "abi": linux.LINUX_AWG_HELPER_ABI - 1}])
def test_old_linux_helper_abi_never_receives_profile(monkeypatch, reply):
    tunnel = client.LinuxAwgTunnel()
    helper = Mock(returncode=0)
    monkeypatch.setattr(client, "check_linux_awg_usable", Mock())
    monkeypatch.setattr(client, "_system_tool", Mock(return_value=Path("/usr/bin/pkexec")))
    monkeypatch.setattr(client.subprocess, "Popen", Mock(return_value=helper))
    monkeypatch.setattr(client, "_reply", Mock(return_value=reply))

    profile = Mock()
    with pytest.raises(client.LinuxAwgError, match="Reinstall the Linux AWG privilege helper"):
        tunnel.start(profile)
    profile.to_conf.assert_not_called()
    helper.stdin.write.assert_not_called()


@pytest.mark.parametrize("exit_code", [linux.LINUX_AWG_CLEANUP_FAILED, -9])
def test_linux_adapter_latches_cleanup_failure_and_refuses_replacement(monkeypatch, exit_code):
    tunnel = client.LinuxAwgTunnel()
    helper = Mock(returncode=exit_code)
    launch = Mock(return_value=helper)
    monkeypatch.setattr(client, "check_linux_awg_usable", Mock())
    monkeypatch.setattr(client, "_system_tool", Mock(return_value=Path("/usr/bin/pkexec")))
    monkeypatch.setattr(client.subprocess, "Popen", launch)
    monkeypatch.setattr(
        client, "_reply",
        Mock(side_effect=[{"ok": True, "abi": linux.LINUX_AWG_HELPER_ABI}, {"ok": True}]),
    )
    profile = SimpleNamespace(to_conf=lambda: "[Interface]\n# synthetic test payload")
    tunnel.start(profile)

    for action in (tunnel.stop, tunnel.stop, lambda: tunnel.start(profile)):
        with pytest.raises(client.LinuxAwgError, match="cleanup error"):
            action()
    launch.assert_called_once()
    helper.stdin.close.assert_called_once()


def test_linux_adapter_does_not_latch_pre_network_refusal(monkeypatch):
    tunnel = client.LinuxAwgTunnel()
    refused = Mock(returncode=2)
    accepted = Mock(returncode=0)
    launch = Mock(side_effect=[refused, accepted])
    monkeypatch.setattr(client, "check_linux_awg_usable", Mock())
    monkeypatch.setattr(client, "_system_tool", Mock(return_value=Path("/usr/bin/pkexec")))
    monkeypatch.setattr(client.subprocess, "Popen", launch)
    monkeypatch.setattr(
        client, "_reply",
        Mock(side_effect=[
            client.LinuxAwgError("Socksicle Kill Switch protection is active"),
            {"ok": True, "abi": linux.LINUX_AWG_HELPER_ABI}, {"ok": True},
        ]),
    )
    profile = SimpleNamespace(to_conf=lambda: "[Interface]\n# synthetic test payload")
    with pytest.raises(client.LinuxAwgError, match="protection is active"):
        tunnel.start(profile)
    refused.stdin.write.assert_not_called()
    tunnel.stop()
    tunnel.start(profile)
    tunnel.stop()
    assert launch.call_count == 2
