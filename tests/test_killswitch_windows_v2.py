from unittest.mock import Mock

import pytest

from utils import killswitch_windows as wfp


@pytest.fixture
def api(monkeypatch):
    native = Mock()
    native.socksicle_wfp_apply.return_value = 0
    native.socksicle_wfp_remove.return_value = 0
    native.socksicle_wfp_present.return_value = 0
    monkeypatch.setattr(wfp, "_load", lambda: native)
    return native


def test_prestart_policy_has_no_interface_or_proxy_wildcard(api):
    wfp.apply(None, engine_path=None)
    api.socksicle_wfp_apply.assert_called_once_with(None, 0, 0, None, False, None)


def test_interface_and_endpoint_are_passed_exactly(api, tmp_path):
    exe = tmp_path / "sing-box.exe"
    exe.touch()
    wfp.apply(("2001:0db8::1", 443, "udp"), engine_path=str(exe), tunnel=True)
    api.socksicle_wfp_apply.assert_called_once_with("2001:db8::1", 443, 17, str(exe), False, "socksicle-tun")


@pytest.mark.parametrize("endpoint", [
    ("example.com", 443, "tcp"),
    ("fe80::1%12", 443, "tcp"),
    ("::ffff:192.0.2.1", 443, "tcp"),
    ("192.0.2.1", 0, "tcp"),
    ("192.0.2.1", False, "tcp"),
    ("192.0.2.1", 65536, "udp"),
    ("192.0.2.1", 443, "icmp"),
])
def test_bad_peer_does_not_replace_current_policy(api, endpoint):
    with pytest.raises(ValueError):
        wfp.apply(endpoint, engine_path=None)
    api.socksicle_wfp_apply.assert_not_called()


def test_executable_cannot_be_relative(api):
    with pytest.raises(ValueError, match="absolute"):
        wfp.apply(("192.0.2.1", 443, "tcp"), engine_path="sing-box.exe")
    api.socksicle_wfp_apply.assert_not_called()


def test_bootstrap_refuses_general_purpose_python(api, monkeypatch):
    monkeypatch.setattr(wfp.sys, "executable", "python.exe")
    with pytest.raises(OSError, match="packaged"):
        wfp.apply(None, engine_path=None, bootstrap=True)
    api.socksicle_wfp_apply.assert_not_called()


def test_bootstrap_does_not_open_tunnel(api, monkeypatch):
    monkeypatch.setattr(wfp.sys, "executable", "Socksicle.exe")
    wfp.apply(None, engine_path=None, bootstrap=True)
    api.socksicle_wfp_apply.assert_called_once_with(None, 0, 0, None, True, None)


@pytest.mark.parametrize("name", ["apply", "present", "remove"])
def test_wfp_errors_propagate_instead_of_falling_back(api, name):
    getattr(api, f"socksicle_wfp_{name}").return_value = 5
    with pytest.raises(OSError, match="0x00000005"):
        if name == "apply":
            wfp.apply(None, engine_path=None)
        else:
            getattr(wfp, name)()
    if name != "remove":
        api.socksicle_wfp_remove.assert_not_called()


def test_read_back_crash_state_does_not_remove_rules(api):
    def present(out):
        out._obj.value = 1
        return 0
    api.socksicle_wfp_present.side_effect = present
    assert wfp.present()
    api.socksicle_wfp_remove.assert_not_called()
