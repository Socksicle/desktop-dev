"""Linux OTA runs on disposable installations; it never touches the real profile."""

from __future__ import annotations

import hashlib
import io
import json
import os
import random
import shutil
import subprocess
import sys
import threading
import time
import venv
from http.client import IncompleteRead
from pathlib import Path
from unittest.mock import patch

import pytest

from utils import linux_ota as ota
from utils import linux_zsync as zsync
from utils import updater

pytestmark = pytest.mark.skipif(sys.platform != "linux", reason="Linux OTA")

_RELEASE = updater.ReleaseInfo("v1.1.0", "https://github.com/Socksicle/desktop/releases/tag/v1.1.0")
_DOWNLOAD = "https://github.com/Socksicle/desktop/releases/download/v1.1.0/"
_CHECKED_SOURCE = """
import os
import sys
from pathlib import Path
if sys.argv[1] == "--base-test":
    assert sys.argv[2] == "1.1.0"
    assert Path(os.environ["XDG_CONFIG_HOME"]).name == "test-config"
    Path(os.environ["SOCKSICLE_BASE_TEST_DIR"], "base-test.ok").write_text(
        f'{os.environ["SOCKSICLE_BASE_TEST_NONCE"]}/1.1.0'
    )
elif sys.argv[1] == "--linux-ota-ready":
    os.write(int(sys.argv[2]), b"1")
"""


def _git(path: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", "-c", "user.name=OTA fixtures", "-c", "user.email=fixture@example.invalid", *args],
        cwd=path, stderr=subprocess.PIPE, text=True, timeout=15,
    ).strip()


@pytest.fixture
def git_release(tmp_path, monkeypatch):
    if shutil.which("git") is None:
        pytest.skip("Git missing")
    remote = tmp_path / "official"
    remote.mkdir()
    _git(remote, "init", "-b", "main")
    project = remote / "pyproject.toml"
    original = '[project]\nname = "socksicle"\nversion = "1.0.0"\ndependencies = []\n'
    project.write_text(original)
    (remote / "main.py").write_text("# original")
    _git(remote, "add", ".")
    _git(remote, "commit", "-m", "original")
    _git(remote, "tag", "v1.0.0")
    project.write_text(original.replace("1.0.0", "1.1.0"))
    (remote / "main.py").write_text(_CHECKED_SOURCE)
    _git(remote, "commit", "-am", "release")
    _git(remote, "tag", "-am", "release", "v1.1.0")
    new_commit = _git(remote, "rev-parse", "HEAD")
    (remote / "main.py").write_text("raise RuntimeError('unreleased')")
    _git(remote, "commit", "-am", "newer but untagged")

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("SOCKSICLE_MANAGED_SOURCE", "1")
    monkeypatch.setattr(ota, "is_frozen", lambda: False)
    monkeypatch.setattr(ota, "is_admin", lambda: False)
    monkeypatch.setattr(ota, "get_real_app_version", lambda: "1.0.0")
    data = ota._data_dir()
    data.mkdir(parents=True)
    (data / "variant").write_text("source\n")
    _git(data, "clone", "--no-checkout", str(remote), "source")
    anchor = data / "source"
    _git(anchor, "remote", "set-url", "origin", "https://github.com/Socksicle/desktop.git")
    old = data / "ota-source/ota-original"
    old.mkdir(parents=True)
    _git(anchor, "worktree", "add", "--detach", str(old / "source"), "v1.0.0")
    venv.EnvBuilder(with_pip=False).create(old / "venv")
    (data / "active-source").symlink_to(old)
    monkeypatch.setattr(ota, "get_app_dir", lambda: old / "source")

    local_git = ota._git

    def map_test_remote(directory, *args, **kwargs):
        return local_git(directory, *(
            str(remote) if item == "https://github.com/Socksicle/desktop.git" else item for item in args
        ), **kwargs)

    monkeypatch.setattr(ota, "_git", map_test_remote)
    target = ota.linux_target()
    assert target is not None
    return data, old, target, new_commit


def test_source_stages_exact_tag_and_switches_only_after_success(git_release):
    data, old, target, new_commit = git_release
    job = ota.stage_linux_update(target, _RELEASE)
    assert (data / "active-source").resolve() == old
    assert _git(job / "source", "rev-parse", "HEAD") == new_commit
    assert (job / "base-test.ok").read_text().endswith("/1.1.0")
    reader, writer = os.pipe()
    result = []
    worker = threading.Thread(target=lambda: result.append(ota.apply_linux_update(job, reader)), daemon=True)
    worker.start()
    try:
        until = time.monotonic() + 5.0
        while not (job / "ready").exists() and worker.is_alive() and time.monotonic() < until:
            time.sleep(0.01)
        assert (job / "ready").exists()
        os.write(writer, b"1")
        # A ready marker does not activate anything while the original is alive.
        worker.join(timeout=0.1)
        assert worker.is_alive()
        assert (data / "active-source").resolve() == old
    finally:
        os.close(writer)
        worker.join(timeout=10)
    assert result == [0]
    assert (data / "active-source").resolve() == job
    assert (data / "previous-source").resolve() == old
    assert (old / "source/main.py").read_text() == "# original"
    assert (job / "venv/bin/python").is_file()


def test_source_dirty_diverged_or_unmanaged_are_not_changed(git_release, monkeypatch):
    data, old, target, _ = git_release
    local = old / "source/notes.txt"
    local.write_text("my edits")
    with pytest.raises(ValueError, match="local changes"):
        ota.stage_linux_update(target, _RELEASE)
    assert local.read_text() == "my edits"
    _git(old / "source", "add", "notes.txt")
    _git(old / "source", "commit", "-m", "private work")
    before = _git(old / "source", "rev-parse", "HEAD")
    with pytest.raises(ValueError, match="diverged"):
        ota.stage_linux_update(target, _RELEASE)
    assert _git(old / "source", "rev-parse", "HEAD") == before
    assert (data / "active-source").resolve() == old
    monkeypatch.delenv("SOCKSICLE_MANAGED_SOURCE")
    assert ota.linux_target() is None


def test_source_abort_rolls_back_without_resetting_worktree(git_release):
    data, old, target, _ = git_release
    job = ota.stage_linux_update(target, _RELEASE)
    with patch.object(ota, "_await_gui", return_value=False), patch.object(ota, "_relaunch_after_rollback") as restart:
        assert ota._activate_source(target, job, "1.1.0") == 1
        restart.assert_called_once_with(target, "1.1.0")
    assert (data / "active-source").resolve() == old
    assert _git(old / "source", "status", "--porcelain") == ""
    assert not job.exists()


def _image_bytes(body: bytes) -> bytes:
    return b"\x7fELF\x02\x01\0\0AI\x02" + b"\0" * 7 + b"\x3e\0" + body


@pytest.mark.parametrize("edition,suffix,sidecar_name", [
    ("standard", "", "Socksicle-x86_64.AppImage.zsync"),
    ("app-only", "-App-Only", "Socksicle-App-Only-x86_64.AppImage.zsync"),
])
def test_appimage_selection_verified_full_and_rollback(tmp_path, monkeypatch, edition, suffix, sidecar_name):
    name = f"Socksicle-1.1.0{suffix}-x86_64.AppImage"
    old_bytes, fresh = _image_bytes(b"old"), _image_bytes(b"new")
    asset = updater.ReleaseAsset(name, _DOWNLOAD + name, len(fresh), hashlib.sha256(fresh).hexdigest())
    sidecar = updater.ReleaseAsset(sidecar_name, _DOWNLOAD + sidecar_name, 123, "a" * 64)
    rel = updater.ReleaseInfo(_RELEASE.tag_name, _RELEASE.html_url, linux_assets=(asset, sidecar))
    assert ota.appimage_assets(rel, edition) == (asset, sidecar)
    original = tmp_path / "renamed.AppImage"
    original.write_bytes(old_bytes)
    original.chmod(0o755)
    target = ota.LinuxTarget("image", original, edition)
    monkeypatch.setattr(ota, "get_real_app_version", lambda: "1.0.0")
    monkeypatch.setattr(ota, "linux_target", lambda: target)
    monkeypatch.setattr(ota.shutil, "which", lambda _: None)
    with patch.object(ota, "download_archive") as full:
        with pytest.raises(ota.NoDelta):
            ota.stage_linux_update(target, rel)
        full.assert_not_called()

    def full_download(open_response, url, path, digest, limit, progress):
        assert (url, digest, limit) == (asset.url, asset.sha256, asset.size)
        path.write_bytes(fresh)

    with (
        patch.object(ota, "download_archive", side_effect=full_download),
        patch.object(ota, "_base_test") as smoke,
        patch.object(ota, "_await_gui", return_value=False),
        patch.object(ota, "_relaunch_after_rollback"),
    ):
        job = ota.stage_linux_update(target, rel, full=True)
        smoke.assert_called_once()
        assert original.read_bytes() == old_bytes
        assert ota._activate_image(target, job, "1.1.0") == 1
        assert original.read_bytes() == old_bytes
    with (
        patch.object(ota, "download_archive", side_effect=full_download),
        patch.object(ota, "_base_test"),
        patch.object(ota, "_await_gui", return_value=True),
    ):
        job = ota.stage_linux_update(target, rel, full=True)
        assert ota._activate_image(target, job, "1.1.0") == 0
        assert original.read_bytes() == fresh
        assert (ota._job_root(target) / "renamed.AppImage.previous").read_bytes() == old_bytes


def test_wrong_digest_prevents_candidate_execution(tmp_path, monkeypatch):
    original = tmp_path / "socksicle.AppImage"
    original.write_bytes(_image_bytes(b"old"))
    fresh = _image_bytes(b"new")
    name = "Socksicle-1.1.0-x86_64.AppImage"
    asset = updater.ReleaseAsset(name, _DOWNLOAD + name, len(fresh), "a" * 64)
    release = updater.ReleaseInfo(_RELEASE.tag_name, _RELEASE.html_url, linux_assets=(asset,))
    target = ota.LinuxTarget("image", original)
    monkeypatch.setattr(ota, "get_real_app_version", lambda: "1.0.0")
    monkeypatch.setattr(ota, "linux_target", lambda: target)
    with (
        patch.object(ota, "download_archive", side_effect=lambda *args: args[2].write_bytes(fresh)),
        patch.object(ota, "_base_test") as smoke,
        pytest.raises(ValueError, match="does not match"),
    ):
        ota.stage_linux_update(target, release, full=True)
    smoke.assert_not_called()
    assert list(ota._job_root(target).iterdir()) == []


@pytest.mark.parametrize("honor_range,full_request", [(True, False), (False, False), (True, True)])
def test_zsync_requires_range_and_caps_transfer(tmp_path, monkeypatch, honor_range, full_request):
    # A fixture client exercises the real localhost Range transporter, not the
    # upstream zsync2 block matcher. That is a separate packaged end-to-end test.
    seed, candidate = tmp_path / "old", tmp_path / "new"
    seed.write_bytes(b"a" * 8192)
    fresh = b"a" * 6144 + b"b" * 2048
    name = "Socksicle-1.1.0-x86_64.AppImage"
    asset = updater.ReleaseAsset(name, _DOWNLOAD + name, len(fresh), None)
    sidecar = updater.ReleaseAsset("test.zsync", _DOWNLOAD + "test.zsync", None, None)
    control = f"zsync: 0.6.2\nFilename: {name}\nLength: {len(fresh)}\nURL: {name}\n\n".encode() + b"fixture table"
    fixture = tmp_path / "zsync2"
    stop = "bytes=0-8191" if full_request else "bytes=6144-8191"
    fixture.write_text(f"""#!{sys.executable}
import sys, urllib.request
from pathlib import Path
table = Path(sys.argv[-1]).read_bytes()
url = next(line[5:].decode() for line in table.splitlines() if line.startswith(b"URL: "))
assert url.encode() in table and b'https://' not in table
tail = urllib.request.urlopen(urllib.request.Request(url, headers={{"Range": "{stop}"}})).read()
Path(sys.argv[5]).write_bytes(Path(sys.argv[3]).read_bytes()[:6144] + tail)
""")
    fixture.chmod(0o755)
    monkeypatch.setattr(zsync.shutil, "which", lambda _: str(fixture))
    monkeypatch.setattr(zsync, "_read_bounded_bytes", lambda *args, **kw: control)

    class Body(io.BytesIO):
        headers = {"Content-Length": "2048", "Content-Range": "bytes 6144-8191/8192"}

        def getcode(self):
            return 206 if honor_range else 200

    with patch.object(zsync, "_open_github_url", side_effect=lambda *args, **kw: Body(fresh[6144:])) as fetch:
        if honor_range and not full_request:
            zsync.reconstruct_appimage(seed, candidate, asset, sidecar, hashlib.sha256(control).hexdigest())
            assert candidate.read_bytes() == fresh
            assert fetch.call_args.kwargs["headers"]["Range"] == "bytes=6144-8191"
        else:
            with pytest.raises(ota.NoDelta):
                zsync.reconstruct_appimage(seed, candidate, asset, sidecar, hashlib.sha256(control).hexdigest())
            assert not candidate.exists()
            assert bool(fetch.called) is not full_request


def test_failed_stable_probe_retries_the_exact_api_and_still_filters_versions():
    data = json.dumps([
        {"tag_name": "awg-engine-3.1.20260814-socksicle", "prerelease": True},
        {"tag_name": "v1.2.0-rc.1", "prerelease": True},
        {"tag_name": "v1.1.0"},
    ]).encode()
    with (
        patch.object(updater, "_stable_release_from_redirect", side_effect=IncompleteRead(b"")),
        patch.object(updater, "_read_release_metadata", side_effect=[IncompleteRead(b""), data]) as calls,
    ):
        release = updater.fetch_latest_release(current_version="1.0.0")
    assert release.tag_name == "v1.1.0"
    assert [call.args[0] for call in calls.call_args_list] == [updater.get_releases_api_url()] * 2


def test_release_sha256_fallback_preserves_published_uppercase_name():
    name = "Socksicle-1.1.0-Windows-Delta-x64.zip"
    rel = updater.ReleaseInfo(
        _RELEASE.tag_name, _RELEASE.html_url, delta_zip_url=_DOWNLOAD + name,
        delta_zip_name=name, sha256sums_url=_DOWNLOAD + "SHA256SUMS",
    )
    digest = "d" * 64
    with patch.object(updater, "_read_bounded_bytes", return_value=f"{digest}  {name}\n".encode()):
        assert updater._trusted_archive_digest(rel) == digest


def test_upstream_zsync_with_real_block_table(tmp_path, monkeypatch):
    zsyncmake = shutil.which("zsyncmake")
    if not zsyncmake or not zsync.zsync_helper():
        pytest.skip("Optional zsync and zsyncmake binaries are not available")
    seed = tmp_path / "old.AppImage"
    initial = _image_bytes(random.Random(87).randbytes(256 * 1024))
    changed = bytearray(initial)
    changed[32 * 1024:33 * 1024] = b"x" * 1024
    changed[96 * 1024:98 * 1024] = b"y" * 2048
    seed.write_bytes(initial)
    name = "Socksicle-1.1.0-x86_64.AppImage"
    image_file = tmp_path / name
    image_file.write_bytes(changed)
    control = tmp_path / "test.upstream.zsync"
    subprocess.run(
        [zsyncmake, "-u", name, "-o", str(control), name],
        cwd=tmp_path, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=6,
    )
    raw = control.read_bytes()
    asset = updater.ReleaseAsset(name, _DOWNLOAD + name, len(changed), hashlib.sha256(changed).hexdigest())
    sidecar = updater.ReleaseAsset("test.zsync", _DOWNLOAD + "test.zsync", len(raw), hashlib.sha256(raw).hexdigest())
    monkeypatch.setattr(zsync, "_read_bounded_bytes", lambda *args, **kw: raw)
    count = []

    class Response(io.BytesIO):
        def getcode(self):
            return 206

    def ranged_asset(url, accept, *, timeout, headers):
        assert url == asset.url
        start, end = map(int, headers["Range"].split("=")[1].split("-"))
        body = bytes(changed[start:end + 1])
        count.append(len(body))
        response = Response(body)
        response.headers = {"Content-Length": str(len(body)), "Content-Range": f"bytes {start}-{end}/{len(changed)}"}
        return response

    monkeypatch.setattr(zsync, "_open_github_url", ranged_asset)
    output = tmp_path / "new.AppImage"
    zsync.reconstruct_appimage(seed, output, asset, sidecar, hashlib.sha256(raw).hexdigest())
    assert output.read_bytes() == changed
    assert len(count) >= 2
    assert sum(count) + len(raw) < len(changed) // 10


def test_linux_plain_clone_opens_release_not_windows_installer(qapp, tmp_path, monkeypatch):
    from ui import update_dialog as ui
    from utils.i18n import tr
    from utils.theme import M3Theme

    (tmp_path / ".git").mkdir()
    monkeypatch.setattr(ui, "linux_target", lambda: None)
    monkeypatch.setattr(ui, "get_app_dir", lambda: tmp_path)
    monkeypatch.setattr(ui, "is_frozen", lambda: False)
    release = updater.ReleaseInfo(
        _RELEASE.tag_name, _RELEASE.html_url, installer_url=_DOWNLOAD + "Socksicle-Setup-1.1.0-x64.exe",
    )
    dialog = ui.UpdateDialog(release, "1.0.0", theme=M3Theme())
    assert dialog.lbl_status.text() == tr("update.linux_manual_clone")
    with patch.object(ui.webbrowser, "open") as opener:
        dialog._on_button_clicked(dialog._btn_update)
        opener.assert_called_once_with(release.html_url)


def test_full_image_download_decline_does_not_start_worker(qapp, tmp_path, monkeypatch):
    from ui import update_dialog as ui
    from utils.theme import M3Theme

    name = "Socksicle-1.1.0-x86_64.AppImage"
    image = updater.ReleaseAsset(name, _DOWNLOAD + name, 104_000_000, "a" * 64)
    release = updater.ReleaseInfo(_RELEASE.tag_name, _RELEASE.html_url, linux_assets=(image,))
    monkeypatch.setattr(ui, "linux_target", lambda: ota.LinuxTarget("image", tmp_path / "old.AppImage"))
    dialog = ui.UpdateDialog(release, "1.0.0", theme=M3Theme())
    assert "104.0 MB" in dialog._btn_update.text()
    with patch.object(ui.MessageBox, "question", return_value=ui.StandardButton.No) as question:
        dialog._on_button_clicked(dialog._btn_update)
        assert "104.0 MB" in question.call_args.args[2]
        assert not dialog._downloading
