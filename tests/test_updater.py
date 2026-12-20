"""Unit tests for OTA update checking, delta verification, and UpdateDialog."""

from __future__ import annotations

import hashlib
import io
import json
import zipfile
from unittest import mock

import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest

from ui.screen_about import ScreenAbout
from ui.screen_settings import SettingsScreen
from ui.update_dialog import UpdateDialog
from utils.ota_bundle import build_bundle
from utils.ota_manifest import runtime_id
from utils.ota_transfer import download_archive
from utils.theme import M3Theme
from utils.updater import (
    ReleaseInfo,
    apply_git_update,
    can_apply_git_update,
    download_and_stage_delta,
    fetch_latest_release,
    get_releases_api_url,
    get_releases_base_url,
    is_newer_version,
    normalize_update_channel,
    validate_delta_relpath,
    validate_github_url,
)


def _make_fake_resp(payload: bytes, headers: dict[str, str] | None = None):
    resp = mock.MagicMock()
    buf = io.BytesIO(payload)
    resp.read.side_effect = buf.read
    resp.read1.side_effect = buf.read1
    resp.headers = headers or {"Content-Length": str(len(payload))}
    resp.__enter__.return_value = resp
    resp.__exit__.return_value = False
    return resp


def test_semver_comparison():
    assert is_newer_version("0.1.3", "v0.1.4") is True
    assert is_newer_version("0.1.3-dev.2", "v0.1.3") is True
    assert is_newer_version("0.1.3", "v0.1.3-dev.2") is False
    assert is_newer_version("0.1.3", "v0.1.3") is False


def test_validate_github_url_allowlist():
    assert validate_github_url("https://api.github.com/repos/Socksicle/desktop/releases").startswith("https://")
    assert validate_github_url("https://objects.githubusercontent.com/github-production-release-asset-123/foo")

    for bad in (
        "http://api.github.com/repos/Socksicle/desktop/releases",
        "https://evil.example.com/delta.zip",
        "https://user:pass@github.com/Socksicle/desktop",
        "file:///C:/Windows/System32/calc.exe",
    ):
        with pytest.raises(ValueError):
            validate_github_url(bad)


def test_validate_delta_relpath():
    assert validate_delta_relpath("utils.cp311-win_amd64.pyd").as_posix() == "utils.cp311-win_amd64.pyd"
    assert validate_delta_relpath("ui.cp311-win_amd64.pyd").as_posix() == "ui.cp311-win_amd64.pyd"
    assert validate_delta_relpath("socksicle_core.cp311-win_amd64.pyd").as_posix() == "socksicle_core.cp311-win_amd64.pyd"
    assert validate_delta_relpath("assets/icons/add.svg").as_posix() == "assets/icons/add.svg"
    assert validate_delta_relpath("pyproject.toml").as_posix() == "pyproject.toml"

    for bad in (
        "",
        "../evil.pyd",
        "assets/../../evil.txt",
        "/etc/passwd",
        "C:/Windows/win.ini",
        "Socksicle.exe",
        "unknown/file.txt",
    ):
        with pytest.raises(ValueError):
            validate_delta_relpath(bad)


def test_fetch_latest_release_parses_markdown_and_assets():
    api_payload = json.dumps([
        {
            "tag_name": "v0.1.4",
            "html_url": "https://github.com/Socksicle/desktop/releases/tag/v0.1.4",
            "body": "## What's New\n- Faster **delta** updates\n- Fixed bug",
            "assets": [
                {
                    "name": "delta-manifest.json",
                    "browser_download_url": "https://github.com/Socksicle/desktop/releases/download/v0.1.4/delta-manifest.json",
                },
                {
                    "name": "Socksicle-0.1.4-Windows-Delta-x64.zip",
                    "browser_download_url": "https://github.com/Socksicle/desktop/releases/download/v0.1.4/Socksicle-0.1.4-Windows-Delta-x64.zip",
                },
                {
                    "name": "SHA256SUMS",
                    "browser_download_url": "https://github.com/Socksicle/desktop/releases/download/v0.1.4/SHA256SUMS",
                },
                {
                    "name": "malicious.zip",
                    "browser_download_url": "https://evil.example.com/Socksicle-0.1.4-Windows-Delta-x64.zip",
                },
            ],
        }
    ]).encode("utf-8")

    with mock.patch("utils.updater._open_github_url", return_value=_make_fake_resp(api_payload)):
        rel = fetch_latest_release()

    assert rel.tag_name == "v0.1.4"
    assert "Faster **delta** updates" in rel.body
    assert rel.delta_zip_name == "Socksicle-0.1.4-Windows-Delta-x64.zip"
    assert rel.delta_zip_url.startswith("https://github.com/")
    assert rel.manifest_url.endswith("/delta-manifest.json")
    assert rel.sha256sums_url.endswith("/SHA256SUMS")


def _fake_runtime(root):
    root.mkdir()
    (root / "Socksicle.exe").write_bytes(b"synthetic launcher")
    (root / "python311.dll").write_bytes(b"synthetic Python runtime")
    (root / "pyproject.toml").write_text('version = "0.1.3"', encoding="utf-8")
    for mod in ("utils", "ui", "socksicle_core"):
        (root / f"{mod}.cp311-win_amd64.pyd").write_bytes(b"installed module")


def _synthetic_release(tmp_path, *, change_manifest=None):
    app = tmp_path / "app"
    _fake_runtime(app)
    stage = tmp_path / "bundle"
    stage.mkdir()
    (stage / "pyproject.toml").write_text('version = "0.1.4"', encoding="utf-8")
    for path in app.glob("*.pyd"):
        (stage / path.name).write_bytes(b"candidate module")
    filename = "Socksicle-0.1.4-Windows-Delta-x64.zip"
    archive = tmp_path / filename
    manifest = tmp_path / "delta-manifest.json"
    sums = tmp_path / "SHA256SUMS"
    build_bundle(stage, app, "v0.1.4", archive, manifest, sums)
    payload = archive.read_bytes()
    if change_manifest is not None:
        source = io.BytesIO(payload)
        dest = io.BytesIO()
        with zipfile.ZipFile(source) as before, zipfile.ZipFile(dest, "w") as after:
            for name in before.namelist():
                body = before.read(name)
                if name == "delta-manifest.json":
                    doc = json.loads(body)
                    change_manifest(doc)
                    body = json.dumps(doc).encode()
                after.writestr(name, body)
        payload = dest.getvalue()
    release = ReleaseInfo(
        tag_name="v0.1.4",
        html_url="https://github.com/Socksicle/desktop/releases/tag/v0.1.4",
        delta_zip_url=f"https://github.com/Socksicle/desktop/releases/download/v0.1.4/{filename}",
        delta_zip_name=filename,
        delta_zip_sha256=hashlib.sha256(payload).hexdigest(),
    )
    return app, release, payload


class TransferResponse(io.BytesIO):
    def __init__(self, content, status=200, headers=None):
        super().__init__(content)
        self.status = status
        self.headers = {"Content-Length": str(len(content)), **(headers or {})}

    def getcode(self):
        return self.status


def test_download_and_stage_delta_stages_verified_files_without_installing(tmp_path):
    app, release, payload = _synthetic_release(tmp_path)
    with mock.patch("utils.updater._open_github_url", return_value=TransferResponse(payload)):
        stage_dir = download_and_stage_delta(release, app_dir=app, stage_root=tmp_path / "ota")
    assert (stage_dir / "utils.cp311-win_amd64.pyd").read_bytes() == b"candidate module"
    assert (app / "utils.cp311-win_amd64.pyd").read_bytes() == b"installed module"
    assert not (stage_dir.parent / "download.zip").exists()
    assert len(json.loads((stage_dir.parent / "plan.json").read_text())["files"]) == 4


def test_download_and_stage_delta_rejects_bad_archive_sha256(tmp_path):
    app, release, payload = _synthetic_release(tmp_path)
    with mock.patch("utils.updater._open_github_url", return_value=TransferResponse(payload + b"bad")):
        with pytest.raises(ValueError, match="archive SHA-256"):
            download_and_stage_delta(release, app_dir=app, stage_root=tmp_path / "ota")
    assert not list((tmp_path / "ota").iterdir())


def test_download_requires_trusted_hash_before_network(tmp_path):
    from dataclasses import replace
    app, release, _ = _synthetic_release(tmp_path)
    with mock.patch("utils.updater._open_github_url") as opener:
        with pytest.raises(ValueError, match="expected archive SHA-256"):
            download_and_stage_delta(replace(release, delta_zip_sha256=None), app, tmp_path / "ota")
    opener.assert_not_called()


@pytest.mark.parametrize(("change", "error"), [
    (lambda doc: doc.update(version="0.1.5"), "Manifest version"),
    (lambda doc: doc.update(runtime_id="a"*64), "different Windows runtime"),
    (lambda doc: doc["files"][0].update(sha256="0"*64), "file SHA-256 mismatch"),
])
def test_bad_manifest_or_file_does_not_leave_staging(tmp_path, change, error):
    app, release, payload = _synthetic_release(tmp_path, change_manifest=change)
    with mock.patch("utils.updater._open_github_url", return_value=TransferResponse(payload)):
        with pytest.raises(ValueError, match=error):
            download_and_stage_delta(release, app, tmp_path / "ota")
    assert not list((tmp_path / "ota").iterdir())


def test_runtime_fingerprint_changes_with_actual_dependency_bytes(tmp_path):
    app = tmp_path / "app"
    _fake_runtime(app)
    orig = runtime_id(app)
    (app / "utils.cp311-win_amd64.pyd").write_bytes(b"next release")
    (app / "bin").mkdir()
    (app / "bin" / "optional.exe").write_bytes(b"optional engine")
    assert runtime_id(app) == orig
    (app / "python311.dll").write_bytes(b"other Python")
    assert runtime_id(app) != orig


def test_confirmed_byte_ranges_are_bounded_and_reassembled(tmp_path):
    import re
    content = b"abc123" * 2048
    calls = []

    def opened(_url, *, accept, timeout, headers):
        calls.append(headers)
        low, high = map(int, re.fullmatch(r"bytes=(\d+)-(\d+)", headers["Range"]).groups())
        return TransferResponse(content[low:high+1], 206, {
            "Content-Range": f"bytes {low}-{high}/{len(content)}", "ETag": '"revision"',
        })

    dest = tmp_path / "update.zip"
    download_archive(opened, "unused", dest, hashlib.sha256(content).hexdigest(), len(content))
    assert dest.read_bytes() == content
    assert len(calls) == 9
    assert all(c["If-Range"] == '"revision"' for c in calls[1:])
    assert list(tmp_path.iterdir()) == [dest]


def test_weak_validator_falls_back_to_whole_response(tmp_path):
    content = b"whole response"
    opened = mock.Mock(side_effect=[
        TransferResponse(content[:1], 206, {"Content-Range": f"bytes 0-0/{len(content)}", "ETag": 'W/"weak"'}),
        TransferResponse(content),
    ])
    dest = tmp_path / "update.zip"
    download_archive(opened, "unused", dest, hashlib.sha256(content).hexdigest(), len(content))
    assert dest.read_bytes() == content
    assert "Range" not in opened.call_args.kwargs["headers"]


def test_wrong_range_from_worker_rejects_archive(tmp_path):
    content = b"whole response"
    def opener(_url, *, accept, timeout, headers):
        if "If-Range" not in headers:
            return TransferResponse(content[:1], 206, {"Content-Range": f"bytes 0-0/{len(content)}", "ETag": '"v1"'})
        return TransferResponse(content, 200, {"ETag": '"v2"'})

    with pytest.raises((ValueError, TimeoutError)):
        download_archive(opener, "unused", tmp_path / "update.zip", hashlib.sha256(content).hexdigest(), len(content))
    assert not list(tmp_path.iterdir())


def test_stable_rejects_prerelease_and_cross_repository_assets():
    body = [
        {"tag_name": "v0.2.0-rc.1", "prerelease": True},
        {"tag_name": "v0.1.4", "assets": [{
            "name": "Socksicle-0.1.4-Windows-Delta-x64.zip",
            "browser_download_url": "https://github.com/Socksicle/desktop-dev/releases/download/v0.1.4/Socksicle-0.1.4-Windows-Delta-x64.zip",
        }]},
    ]
    with mock.patch("utils.updater._open_github_url", return_value=_make_fake_resp(json.dumps(body).encode())):
        release = fetch_latest_release()
    assert release.tag_name == "v0.1.4" and release.delta_zip_url is None


def test_update_dialog_renders_markdown_and_screen_about_integration(qapp):
    theme = M3Theme()
    rel = ReleaseInfo(
        tag_name="v99.0.0",
        html_url="https://github.com/Socksicle/desktop/releases/tag/v99.0.0",
        body="## Changelog\n- Added **OTA**\n- Fixed bug",
    )

    with (
        mock.patch("ui.update_dialog.can_apply_windows_delta", return_value=False),
        mock.patch("ui.update_dialog.can_apply_git_update", return_value=False),
    ):
        dlg = UpdateDialog(release=rel, current_version="0.1.3", theme=theme)
        assert "Changelog" in dlg.txt_informative.toPlainText()
        assert "OTA" in dlg.txt_informative.toPlainText()
        with mock.patch("ui.update_dialog.webbrowser.open") as open_mock:
            QTest.mouseClick(dlg._btn_update, Qt.LeftButton)
            open_mock.assert_called_once_with(rel.html_url)

    screen = ScreenAbout(theme=theme, settings={"language": "ru"})
    opened = []
    with mock.patch.object(screen, "_open_update_dialog", side_effect=lambda r: opened.append(r)):
        screen._on_release_check_finished(rel, "")
        assert opened == [rel]
        assert screen._pending_release is rel


def test_update_channel_urls_and_settings_combo(qapp):
    assert normalize_update_channel(None) == "stable"
    assert normalize_update_channel("dev") == "dev"
    assert get_releases_api_url("stable") == "https://api.github.com/repos/Socksicle/desktop/releases/latest"
    assert get_releases_api_url("dev") == "https://api.github.com/repos/Socksicle/desktop-dev/releases?per_page=8"
    assert get_releases_base_url("dev") == "https://github.com/Socksicle/desktop-dev/releases/"

    dev_payload = json.dumps([
        {
            "tag_name": "v0.1.3-dev.2",
            "html_url": "https://github.com/Socksicle/desktop-dev/releases/tag/v0.1.3-dev.2",
            "body": "Dev release",
            "assets": [],
        }
    ]).encode("utf-8")
    with mock.patch("utils.updater._open_github_url", return_value=_make_fake_resp(dev_payload)) as open_mock:
        rel = fetch_latest_release(channel="dev")
    assert open_mock.call_args[0][0] == "https://api.github.com/repos/Socksicle/desktop-dev/releases?per_page=8"
    assert rel.html_url == "https://github.com/Socksicle/desktop-dev/releases/tag/v0.1.3-dev.2"

    theme = M3Theme()
    settings_screen = SettingsScreen({"update_channel": "stable"}, theme)
    settings_screen.open_section("system", "System")
    emitted = []
    settings_screen.settingChanged.connect(lambda k, v: emitted.append((k, v)))
    dev_idx = settings_screen.update_channel_combo.findData("dev")
    stable_idx = settings_screen.update_channel_combo.findData("stable")
    assert dev_idx >= 0 and stable_idx >= 0
    assert settings_screen.update_channel_combo.itemText(stable_idx) == "Stable"
    assert settings_screen.update_channel_combo.itemText(dev_idx) == "Dev"
    settings_screen.update_channel_combo.setCurrentIndex(dev_idx)
    assert ("update_channel", "dev") in emitted


def test_git_update_source_checkout(tmp_path):
    (tmp_path / ".git").mkdir()
    with (
        mock.patch("utils.updater.is_frozen", return_value=False),
        mock.patch("utils.updater.shutil.which", return_value="git"),
    ):
        assert can_apply_git_update(app_dir=tmp_path) is True

    with mock.patch("utils.updater.is_frozen", return_value=True):
        assert can_apply_git_update(app_dir=tmp_path) is False

    ok_proc = mock.MagicMock(returncode=0, stdout="", stderr="")
    with mock.patch("utils.updater.subprocess.run", return_value=ok_proc) as run_mock:
        apply_git_update(channel="dev", app_dir=tmp_path)
    cmd = run_mock.call_args[0][0]
    assert cmd == ["git", "pull", "--ff-only", "https://github.com/Socksicle/desktop-dev.git", "main"]

    err_proc = mock.MagicMock(returncode=1, stdout="", stderr="fatal: Not possible to fast-forward")
    with mock.patch("utils.updater.subprocess.run", return_value=err_proc):
        with pytest.raises(RuntimeError, match="fast-forward"):
            apply_git_update(channel="stable", app_dir=tmp_path)


def test_update_dialog_falls_back_to_official_installer_on_verification_error(qapp):
    release = ReleaseInfo(
        tag_name="v1.2.3",
        html_url="https://github.com/Socksicle/desktop/releases/tag/v1.2.3",
        installer_url="https://github.com/Socksicle/desktop/releases/download/v1.2.3/Socksicle-Setup-1.2.3-x64.exe",
    )
    with mock.patch("ui.update_dialog.can_apply_windows_delta", return_value=True):
        dialog = UpdateDialog(release, "1.2.2", theme=M3Theme())
    with mock.patch("ui.update_dialog.webbrowser.open") as open_url:
        dialog._on_download_failed("Bad package")
        open_url.assert_not_called()
        dialog._on_button_clicked(dialog._btn_update)
        open_url.assert_called_once_with(release.installer_url)


def test_update_dialog_prepares_helper_then_uses_normal_shutdown(main_win, tmp_path):
    release = ReleaseInfo(
        tag_name="v1.2.3",
        html_url="https://github.com/Socksicle/desktop/releases/tag/v1.2.3",
    )
    with mock.patch("ui.update_dialog.can_apply_windows_delta", return_value=True):
        dialog = UpdateDialog(release, "1.2.2", theme=M3Theme(), parent=main_win)
    order = []
    with mock.patch("ui.update_dialog.launch_windows_delta_apply_and_restart",
                    side_effect=lambda **_: order.append("ready")), \
         mock.patch.object(main_win, "quit_app", side_effect=lambda: order.append("shutdown")):
        dialog._on_download_finished(tmp_path / "stage")
    assert order == ["ready", "shutdown"]
