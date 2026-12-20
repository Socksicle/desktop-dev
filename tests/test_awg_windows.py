from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from utils.engines import awg_windows as awg


@pytest.fixture
def tunnel(tmp_path, monkeypatch):
    binary = tmp_path / "amneziawg.exe"
    profile = SimpleNamespace(
        addresses=("10.0.0.2/32", "fd00::2/128"),
        allowed_ips=("0.0.0.0/0", "::/0"),
        dns=("10.0.0.1",),
        to_conf=Mock(return_value="[Interface]\n[Peer]\n"),
    )
    registry = {}
    calls = []

    def sc(command, *args):
        calls.append(command)
        if command == "create":
            registry["image"] = args[1]
        elif command == "delete":
            del registry["image"]
        return 0

    directory = tmp_path / "private"
    directory.mkdir()
    monkeypatch.setattr(awg, "_registered_image", lambda: registry.get("image"))
    monkeypatch.setattr(awg, "find_binary", lambda: binary)
    monkeypatch.setattr(awg, "check_usable", Mock())
    monkeypatch.setattr(awg, "check_host_installation", Mock())
    monkeypatch.setattr(awg, "_make_config_dir", lambda: directory)
    monkeypatch.setattr(awg, "_set_admin_owner", Mock())
    monkeypatch.setattr(awg, "_check_path_security", Mock())
    monkeypatch.setattr(awg, "_wait_state", Mock())
    monkeypatch.setattr(awg, "_running", lambda: True)
    monkeypatch.setattr(awg, "_sc", sc)
    monkeypatch.setattr(awg, "_stats", lambda _binary, _query, fields: (7,) * fields)
    return awg.WindowsAwgTunnel(), profile, registry, calls, directory


def test_tunnel_owns_service_and_deletes_plain_profile_after_start(tunnel):
    engine, profile, registry, calls, directory = tunnel
    engine.start(profile)
    assert engine.status() == (7, 7, 7)
    assert "/tunnelservice" in registry["image"]
    assert calls == ["create", "start"]
    assert list(directory.iterdir()) == []
    engine.stop()
    assert not directory.exists()
    assert not engine.is_running()
    assert not registry
    assert calls == ["create", "start", "stop", "delete"]


def test_tunnel_rolls_back_start_failure(tunnel, monkeypatch):
    engine, profile, registry, calls, directory = tunnel
    monkeypatch.setattr(awg, "_stats", Mock(side_effect=RuntimeError("IPC unavailable")))
    with pytest.raises(RuntimeError, match="IPC unavailable"):
        engine.start(profile)
    assert calls == ["create", "start", "stop", "delete"]
    assert not registry
    assert not directory.exists()


def test_windows_rejects_dns_for_family_without_an_address(tunnel):
    engine, profile, _, calls, _ = tunnel
    profile.addresses = ("10.0.0.2/32",)
    profile.allowed_ips = ("0.0.0.0/0",)
    profile.dns = ("fd00::1",)
    with pytest.raises(ValueError, match="matching DNS"):
        engine.start(profile)
    assert calls == []


def test_windows_accepts_ipv4_only_full_tunnel(tunnel):
    engine, profile, _, calls, _ = tunnel
    profile.addresses = ("10.0.0.2/32",)
    profile.allowed_ips = ("0.0.0.0/0",)
    engine.start(profile)
    assert calls == ["create", "start"]
    engine.stop()


def test_host_preflight_failure_never_creates_service(tunnel, monkeypatch):
    engine, profile, _, calls, directory = tunnel
    monkeypatch.setattr(awg, "check_host_installation", Mock(side_effect=PermissionError("untrusted")))
    with pytest.raises(PermissionError, match="untrusted"):
        engine.start(profile)
    assert calls == []
    assert list(directory.iterdir()) == []


def test_windows_does_not_remove_foreign_service(tunnel):
    engine, profile, registry, calls, _ = tunnel
    engine.start(profile)
    registry["image"] = "unrelated.exe"
    assert not engine.is_running()
    with pytest.raises(RuntimeError, match="unrecognized"):
        engine.stop()
    assert calls == ["create", "start"]
    assert registry["image"] == "unrelated.exe"


@pytest.mark.parametrize("output", [
    b"invalid",
    b"A" * 44 + b"\t1\t2\r\n" + b"A" * 44 + b"\t3\t4\r\n",
    b"A" * 44 + b"\t1\t18446744073709551616\n",
])
def test_stats_rejects_malformed_counter_output(monkeypatch, output):
    monkeypatch.setattr(awg, "_run", Mock(return_value=SimpleNamespace(returncode=0, stdout=output)))
    with pytest.raises(RuntimeError, match="Unexpected"):
        awg._stats(Path("awg.exe"), "transfer", 2)


def test_create_timeout_cleans_up_only_its_registered_image(tunnel, monkeypatch):
    engine, profile, registry, calls, directory = tunnel
    sc = awg._sc

    def timed_out_after_create(command, *args):
        result = sc(command, *args)
        if command == "create":
            raise OSError("sc.exe timed out")
        return result

    monkeypatch.setattr(awg, "_sc", timed_out_after_create)
    with pytest.raises(OSError, match="timed out"):
        engine.start(profile)
    assert not registry
    assert calls == ["create", "stop", "delete"]
    assert not directory.exists()


def test_binary_provenance_checks_every_installed_component(tmp_path, monkeypatch):
    folder = tmp_path / "AmneziaWG"
    folder.mkdir()
    files = tuple(folder / name for name in ("amneziawg.exe", "awg.exe", "wintun.dll"))
    for entry in files:
        entry.write_bytes(entry.name.encode())
    monkeypatch.setattr(awg, "_program_files", lambda: tmp_path)
    monkeypatch.setattr(awg, "_check_path_security", Mock())
    monkeypatch.setattr(Path, "lstat", lambda _path: SimpleNamespace(st_file_attributes=0))
    monkeypatch.setattr(awg, "_PINNED_MSI_FILES", tuple(awg._file_sha256(entry) for entry in files))
    awg.check_usable(files[0])
    files[-1].write_bytes(b"tampered loader")
    with pytest.raises(RuntimeError, match="official x64 3.1.0 MSI"):
        awg.check_usable(files[0])
