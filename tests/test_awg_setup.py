import codecs
import os
from pathlib import Path
import shlex
from unittest.mock import Mock

import pytest
from PySide6.QtCore import QThreadPool
from PySide6.QtWidgets import QApplication, QFileDialog

from ui import screen_settings
from ui.awg_setup_dialog import AwgLinuxSetupDialog
from utils import awg_download, awg_setup
from utils.i18n import tr


@pytest.fixture
def reviewed_checkout(monkeypatch, tmp_path):
    repo = Path(__file__).resolve().parents[1]
    checkout = (tmp_path / "reviewed project's source").resolve()
    (checkout / ".git").mkdir(parents=True)
    for source, _, _, _ in awg_setup._HELPERS:
        target = checkout / source
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((repo / source).read_bytes().replace(b"\r\n", b"\n"))
    monkeypatch.setattr(awg_setup, "get_app_dir", lambda: checkout)
    monkeypatch.setattr(awg_setup, "is_frozen", lambda: False)
    return checkout


def test_shell_block_preserves_paths_and_checks_files_before_sudo(reviewed_checkout, tmp_path):
    archive = tmp_path / "An apostrophe ' and a newline\n$(literal) name.tar.xz"
    commands = awg_setup.linux_setup_commands(archive)
    assert commands is not None
    quoted = next(line.strip()[len("archive="):] for line in commands.splitlines() if "  archive=" in line)
    assert quoted.startswith("$'") and quoted.endswith("'") and "\\012" in quoted and "\\047" in quoted
    assert codecs.escape_decode(quoted[2:-1].encode("ascii"))[0] == os.fsencode(archive)
    source_copy = next(line.strip() for line in commands.splitlines() if "cp -- " in line and "awg_linux_helper" in line)
    assert shlex.split(source_copy) == ["/usr/bin/cp", "--",
                                      str(reviewed_checkout / "utils/engines/awg_linux_helper"), "awg-linux-helper"]
    first_sudo = commands.index("/usr/bin/sudo")
    assert commands.index(awg_download._LINUX_X64.sha256) < commands.index("/usr/bin/tar") < first_sudo
    for source, dest, mode, digest in awg_setup._HELPERS:
        assert commands.index(digest) < first_sudo
        assert f"put {mode} {Path(dest).name} " in commands
    assert commands.index(awg_setup._AWG_RELEASE[1]) < first_sudo
    assert "install -T -o root -g root" in commands


def test_modified_helper_and_packaged_app_never_offer_root_commands(reviewed_checkout, tmp_path, monkeypatch):
    archive = tmp_path / "engine.tar.xz"
    (reviewed_checkout / "utils/awg_share.py").write_text("different helper", encoding="utf-8")
    assert awg_setup.linux_setup_commands(archive) is None

    source_lookup = Mock(side_effect=AssertionError("packaged app must not infer source paths"))
    monkeypatch.setattr(awg_setup, "get_app_dir", source_lookup)
    monkeypatch.setattr(awg_setup, "is_frozen", lambda: True)
    assert awg_setup.linux_setup_commands(archive) is None
    source_lookup.assert_not_called()


def test_successful_linux_save_shows_and_reopens_copy_only_setup(
    main_win, qapp, tmp_path, monkeypatch, reviewed_checkout,
):
    archive = tmp_path / "My Downloads" / "Socksicle's AWG archive.tar.xz"
    monkeypatch.setattr(screen_settings, "current_awg_package", lambda: awg_download._LINUX_X64)
    monkeypatch.setattr(QFileDialog, "getSaveFileName", Mock(return_value=(str(archive), "")))
    saver = Mock()
    monkeypatch.setattr(screen_settings, "save_awg_package", saver)

    screen = main_win.screen_settings
    screen.open_section("experiments", tr("set.hub_experiments"), animated=False)
    assert screen.btn_awg_setup.isHidden()
    screen.btn_awg_download.click()
    assert QThreadPool.globalInstance().waitForDone(3000)
    qapp.processEvents()
    saver.assert_called_once_with(awg_download._LINUX_X64, archive)
    assert not archive.exists()  # The save is mocked; setup never opens or executes it.
    dialog = screen.findChild(AwgLinuxSetupDialog)
    assert dialog.isVisible() and str(archive) in dialog.archive_label.text()
    assert not screen.btn_awg_setup.isHidden() and dialog.instructions.isReadOnly()
    assert not screen.sw_awg_beta.isChecked()
    dialog.copy_button.click()
    assert QApplication.clipboard().text() == awg_setup.linux_setup_commands(archive)
    QApplication.clipboard().clear()
    dialog.reject()
    screen.btn_awg_setup.click()
    reopened = [window for window in screen.findChildren(AwgLinuxSetupDialog) if window.isVisible()]
    assert len(reopened) == 1 and str(archive) in reopened[0].archive_label.text()
    reopened[0].reject()


def test_packaged_setup_shows_modes_without_install_commands(main_win, qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(awg_setup, "is_frozen", lambda: True)
    archive = tmp_path / "engine <no html>.tar.xz"
    dialog = AwgLinuxSetupDialog(archive, main_win, main_win.theme)
    assert str(archive) in dialog.archive_label.text()
    assert dialog.copy_button is None
    summary = dialog.instructions.toPlainText()
    assert "amneziawg-go" in summary and "(0755)" in summary and "(0644)" in summary
    assert "sudo" not in summary
    dialog.close()
