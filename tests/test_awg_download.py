import hashlib
import io
import json
from dataclasses import replace
from urllib.request import Request
from unittest.mock import Mock

import pytest
from PySide6.QtCore import QThreadPool
from PySide6.QtWidgets import QFileDialog

from ui import screen_settings
from utils import awg_download, updater
from utils.i18n import tr


_BODY = b"pinned-package"


@pytest.fixture
def package(monkeypatch):
    pinned = awg_download.AwgPackage(
        "test.msi", "https://github.com/example/project/releases/download/1/test.msi",
        hashlib.sha256(_BODY).hexdigest(), len(_BODY),
    )
    monkeypatch.setattr(awg_download, "_PACKAGES", {"test": pinned})
    return pinned


class _Response(io.BytesIO):
    def __init__(self, body, headers=None):
        super().__init__(body)
        self.headers = headers or {}

    def getcode(self):
        return 200


def test_pinned_packages_are_platform_specific(monkeypatch):
    monkeypatch.setattr(awg_download, "platform", Mock(machine=lambda: "AMD64"))
    monkeypatch.setattr(awg_download, "sys", Mock(platform="win32"))
    package = awg_download.current_awg_package()
    assert package.filename == "amneziawg-amd64-3.1.0.msi"
    assert package.size == 3641344
    monkeypatch.setattr(awg_download, "sys", Mock(platform="linux"))
    package = awg_download.current_awg_package()
    assert package.filename == "amneziawg-go-v3.1.20260814-linux-amd64_socksicle.tar.xz"
    assert package.url == (
        "https://github.com/Socksicle/desktop-dev/releases/download/awg-engine-3.1.20260814-socksicle/"
        + package.filename
    )
    assert package.size == 1182972
    assert package.sha256 == "124dce1b5a61bc1a0d89572542759a4d4a2133832262831b5ef245df71fbd8ba"
    monkeypatch.setattr(awg_download, "platform", Mock(machine=lambda: "ARM64"))
    assert awg_download.current_awg_package() is None


def test_unpinned_url_rejected_before_fetch(monkeypatch, tmp_path, package):
    opener = Mock()
    monkeypatch.setattr(awg_download, "_open_github_url", opener)
    with pytest.raises(ValueError):
        awg_download.save_awg_package(replace(package, url=package.url + "?different=1"), tmp_path / package.filename)
    opener.assert_not_called()


@pytest.mark.parametrize(("body", "headers"), [
    (b"x" * len(_BODY), {}),
    (_BODY + b"x", {}),
    (_BODY[:-1], {}),
    (_BODY, {"Content-Length": "999"}),
    (_BODY, {"Content-Encoding": "gzip"}),
])
def test_invalid_download_leaves_original_file_and_no_partial(monkeypatch, tmp_path, package, body, headers):
    monkeypatch.setattr(awg_download, "_open_github_url", Mock(return_value=_Response(body, headers)))
    target = tmp_path / package.filename
    target.write_bytes(b"existing file")
    with pytest.raises(ValueError):
        awg_download.save_awg_package(package, target)
    assert target.read_bytes() == b"existing file"
    assert list(tmp_path.iterdir()) == [target]


@pytest.mark.parametrize("filename", ["test.msi", "test.tar.xz"])
def test_experiments_saves_verified_package(main_win, qapp, tmp_path, monkeypatch, package, filename):
    package = replace(package, filename=filename)
    monkeypatch.setattr(awg_download, "_PACKAGES", {"test": package})
    monkeypatch.setattr(screen_settings, "current_awg_package", lambda: package)
    opener = Mock(return_value=_Response(_BODY, {"Content-Length": str(len(_BODY))}))
    monkeypatch.setattr(awg_download, "_open_github_url", opener)
    target = tmp_path / package.filename
    picker = Mock(side_effect=[("", ""), (str(target), "")])
    monkeypatch.setattr(QFileDialog, "getSaveFileName", picker)

    screen = main_win.screen_settings
    screen.open_section("experiments", tr("set.hub_experiments"), animated=False)
    screen.btn_awg_download.click()
    opener.assert_not_called()
    screen.btn_awg_download.click()
    assert not screen.btn_awg_download.isEnabled()
    assert QThreadPool.globalInstance().waitForDone(3000)
    qapp.processEvents()
    opener.assert_called_once_with(
        package.url, accept="application/octet-stream", timeout=12, headers={"Accept-Encoding": "identity"},
    )
    assert target.read_bytes() == _BODY
    assert picker.call_args.args[-1] == f"{filename} (*{filename.removeprefix('test')})"
    assert screen.btn_awg_download.isEnabled()
    assert screen.lbl_awg_download.text() == tr("awg.download_saved")


def test_experiments_linux_uses_published_pin_and_keeps_existing_file(main_win, qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(awg_download, "platform", Mock(machine=lambda: "x86_64"))
    monkeypatch.setattr(awg_download, "sys", Mock(platform="linux"))
    package = awg_download.current_awg_package()
    assert package is not None
    opener = Mock(return_value=_Response(_BODY))
    monkeypatch.setattr(awg_download, "_open_github_url", opener)
    downloads = tmp_path / "downloads"
    downloads.mkdir()
    target = downloads / package.filename
    target.write_bytes(b"existing file")
    picker = Mock(return_value=(str(target), ""))
    monkeypatch.setattr(QFileDialog, "getSaveFileName", picker)

    screen = main_win.screen_settings
    screen.open_section("experiments", tr("set.hub_experiments"), animated=False)
    opener.assert_not_called()
    screen.btn_awg_download.click()
    assert QThreadPool.globalInstance().waitForDone(3000)
    qapp.processEvents()
    opener.assert_called_once_with(
        "https://github.com/Socksicle/desktop-dev/releases/download/awg-engine-3.1.20260814-socksicle/"
        "amneziawg-go-v3.1.20260814-linux-amd64_socksicle.tar.xz",
        accept="application/octet-stream", timeout=12, headers={"Accept-Encoding": "identity"},
    )
    assert picker.call_args.args[-1].endswith("(*.tar.xz)")
    assert target.read_bytes() == b"existing file"
    assert list(downloads.iterdir()) == [target]
    assert screen.lbl_awg_download.text() == tr("awg.download_invalid")
    assert screen.btn_awg_download.isEnabled()


def test_published_linux_asset_uses_existing_github_redirect_policy():
    handler = updater._SafeRedirectHandler()
    request = Request(awg_download._LINUX_X64.url)
    approved = "https://release-assets.githubusercontent.com/github-production-release-asset/1/asset"
    redirect = handler.redirect_request(request, None, 302, "Found", {}, approved)
    assert redirect.full_url == approved
    for rejected in ("http://github.com/Socksicle/desktop-dev/", "https://downloads.example.invalid/awg.tar.xz"):
        with pytest.raises(ValueError):
            handler.redirect_request(request, None, 302, "Found", {}, rejected)


def test_linux_engine_prerelease_is_not_a_desktop_update(monkeypatch):
    package = awg_download._LINUX_X64
    engine_tag = package.url.split("/")[-2]
    response = _Response(json.dumps([
        {"tag_name": engine_tag, "prerelease": True, "assets": [
            {"name": package.filename, "browser_download_url": package.url},
        ]},
        {"tag_name": "v0.1.4-dev.1", "prerelease": True},
    ]).encode())
    monkeypatch.setattr(updater, "_open_github_url", Mock(return_value=response))
    app_update = updater.fetch_latest_release(channel="dev")
    assert app_update.tag_name == "v0.1.4-dev.1"
    assert app_update.delta_zip_url is None and app_update.installer_url is None
