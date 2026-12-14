"""Exercise the About button with isolated GitHub release responses."""

from http.client import IncompleteRead, RemoteDisconnected
from io import BytesIO
from unittest import mock
from urllib.error import HTTPError

import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest

from ui.screen_about import ScreenAbout
from utils.i18n import tr
from utils.theme import M3Theme
from utils.updater import get_releases_api_url


def _release_response(response):
    if isinstance(response, (RemoteDisconnected, IncompleteRead, HTTPError)):
        return response

    payload, announced_size = response if isinstance(response, tuple) else (response, len(response))
    stream = mock.MagicMock()
    stream.__enter__.return_value = stream
    stream.headers = {"Content-Length": str(announced_size)}
    if payload is None:
        stream.read.side_effect = FileNotFoundError(2, "No such file or directory")
    else:
        stream.read.side_effect = BytesIO(payload).read
    return stream


@pytest.mark.parametrize(
    ("channel", "responses", "status"),
    [
        ("dev", [b"[]"], "about.no_releases"),
        ("stable", [b'{"tag_name": "v0.1.3"}'], "about.up_to_date"),
        ("stable", [b"{}"], "about.update_error"),
        ("dev", [RemoteDisconnected(), RemoteDisconnected()], "about.update_error"),
        ("stable", [IncompleteRead(b"{}"), b'{"tag_name": "v0.1.3"}'], "about.up_to_date"),
        ("stable", [(b"{}", 100), b'{"tag_name": "v0.1.3"}'], "about.up_to_date"),
        ("stable", [(None, 100), b'{"tag_name": "v0.1.3"}'], "about.up_to_date"),
        ("stable", [HTTPError(None, 403, "rate limited", {}, None)], "about.update_error"),
    ],
)
def test_about_button_checks_selected_channel(qapp, monkeypatch, channel, responses, status):
    screen = ScreenAbout(M3Theme(), settings={"update_channel": channel, "hwid_value": "test"})
    screen._app_version = "0.1.3"
    monkeypatch.delenv("PYTEST_CURRENT_TEST")
    with (
        mock.patch("ui.screen_about.QThreadPool") as pool,
        mock.patch("utils.updater._open_github_url", side_effect=[
            _release_response(response) for response in responses
        ]) as open_url,
        mock.patch.object(screen, "_open_update_dialog") as open_dialog,
    ):
        pool.globalInstance.return_value.start.side_effect = lambda job: job.run()
        QTest.mouseClick(screen.version_btn, Qt.LeftButton)
        qapp.processEvents()

        assert not screen.version_btn._loading
        assert not open_dialog.called
        assert tr(status) == screen.version_btn.text()
        assert [call.args[0] for call in open_url.call_args_list] == [get_releases_api_url(channel)] * len(responses)
    screen.close()
