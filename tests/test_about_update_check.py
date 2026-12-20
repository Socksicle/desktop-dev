"""Exercise the About button with isolated GitHub release responses."""

import gzip
import logging
import socket
from email.message import Message
from http.client import IncompleteRead, RemoteDisconnected
from io import BytesIO
from unittest import mock
from urllib import request, response
from urllib.error import HTTPError, URLError

import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest

from ui.screen_about import ScreenAbout
from utils import updater
from utils.i18n import tr
from utils.theme import M3Theme
from utils.updater import get_releases_api_url

_HEAD_URL = "https://github.com/Socksicle/desktop/releases/latest"
_TAG_URL = "https://github.com/Socksicle/desktop/releases/tag/"


def _release_response(response):
    if isinstance(response, (RemoteDisconnected, IncompleteRead, HTTPError)):
        return response

    payload, announced_size = response if isinstance(response, tuple) else (response, len(response))
    stream = mock.MagicMock()
    stream.__enter__.return_value = stream
    stream.status = 200
    stream.headers = {"Content-Length": str(announced_size)}
    if payload is None:
        stream.read1.side_effect = FileNotFoundError(2, "No such file or directory")
    else:
        stream.read1.side_effect = BytesIO(payload).read1
    return stream


def _redirect(*locations, status=302):
    head = _release_response(b"")
    head.status = status
    head.headers = Message()
    for location in locations:
        head.headers["Location"] = location
    head.headers["Content-Length"] = "104000000"
    return head


def _gzip_response(payload, *, wire=None, expected=None):
    if wire is None:
        wire = gzip.compress(payload, mtime=0)
    body = _release_response((wire, len(wire) if expected is None else expected))
    body.headers["Content-Encoding"] = "gzip"
    return body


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
        mock.patch("utils.updater._open_github_url", side_effect=(
            [RemoteDisconnected()] if channel == "stable" else []
        ) + [_release_response(body) for body in responses]) as open_url,
        mock.patch.object(screen, "_open_update_dialog") as open_dialog,
    ):
        pool.globalInstance.return_value.start.side_effect = lambda job: job.run()
        QTest.mouseClick(screen.version_btn, Qt.LeftButton)
        qapp.processEvents()

        assert not screen.version_btn._loading
        assert not open_dialog.called
        assert tr(status) == screen.version_btn.text()
        expected = ([_HEAD_URL] if channel == "stable" else []) + [get_releases_api_url(channel)] * len(responses)
        assert [call.args[0] for call in open_url.call_args_list] == expected
    screen.close()


def _click_with_responses(screen, qapp, responses, *, update_offered=False):
    with (
        mock.patch("ui.screen_about.QThreadPool") as pool,
        mock.patch("utils.updater._open_github_url", side_effect=responses) as requests,
        mock.patch.object(screen, "_open_update_dialog") as dialog,
        mock.patch("utils.updater.download_archive") as download,
    ):
        pool.globalInstance.return_value.start.side_effect = lambda job: job.run()
        QTest.mouseClick(screen.version_btn, Qt.LeftButton)
        qapp.processEvents()
        if update_offered:
            dialog.assert_called_once()
        else:
            dialog.assert_not_called()
        download.assert_not_called()
        return requests.call_args_list


def _check_logs(caplog):
    return [record.getMessage() for record in caplog.records if record.getMessage().startswith("OTA check:")]


def test_about_logs_broken_head_and_truncated_body_before_gzip_success(qapp, monkeypatch, caplog):
    screen = ScreenAbout(M3Theme(), settings={"update_channel": "stable", "hwid_value": "test"})
    screen._app_version = "0.1.4"
    monkeypatch.delenv("PYTEST_CURRENT_TEST")
    caplog.set_level(logging.INFO)

    partial = _gzip_response(b"", wire=b"private-body", expected=100)
    partial.headers["Set-Cookie"] = "private-response-cookie"
    payload = b'{"tag_name": "v0.1.3"}'
    body = _gzip_response(payload)
    wire_size = body.headers["Content-Length"]
    calls = _click_with_responses(screen, qapp, [
        RemoteDisconnected("secret-exception-string"), partial, body,
    ])
    assert len(calls) == 3 and calls[0].kwargs["method"] == "HEAD"
    assert all(call.args[0] == get_releases_api_url("stable")
               and call.kwargs["headers"] == {"Accept-Encoding": "gzip"} for call in calls[1:])
    assert tr("about.up_to_date") == screen.version_btn.text()

    logs = _check_logs(caplog)
    assert logs[0] == "OTA check: started channel=stable local=0.1.4 scope=release_metadata"
    assert any("endpoint=github-web-stable-latest method=HEAD attempt=1 phase=probe result=failed "
               "reason=remote_disconnected" in line for line in logs)
    assert any("endpoint=github-api-stable-latest method=GET attempt=2 phase=fallback result=failed "
               "reason=incomplete_read http_status=200 received_bytes=12 expected_bytes=100 encoding=gzip" in line
               for line in logs)
    assert any("attempt=3 phase=retry result=ok" in line and
               f"received_bytes={wire_size} expected_bytes={wire_size} encoding=gzip decoded_bytes={len(payload)}" in line
               for line in logs)
    assert "outcome=no_update channel=stable local=0.1.4 remote=v0.1.3 comparison=local_newer " \
           "asset_download_started=no" in logs[-1]
    for private in ("private-body", "private-response-cookie", "secret-exception-string", "https://"):
        assert private not in "\n".join(logs)
    screen.close()


@pytest.mark.parametrize(("current", "location", "compare"), [
    ("0.1.3", _TAG_URL + "v0.1.3", "equal"),
    ("0.1.4", "/Socksicle/desktop/releases/tag/v0.1.3", "local_newer"),
])
def test_about_stable_only_reads_redirect_headers_when_current(qapp, monkeypatch, caplog, current, location, compare):
    screen = ScreenAbout(M3Theme(), settings={"update_channel": "stable", "hwid_value": "test"})
    screen._app_version = current
    monkeypatch.delenv("PYTEST_CURRENT_TEST")
    caplog.set_level(logging.INFO)
    head = _redirect(location)

    calls = _click_with_responses(screen, qapp, [head])
    assert len(calls) == 1
    assert calls[0].args[0] == _HEAD_URL
    assert calls[0].kwargs["method"] == "HEAD" and calls[0].kwargs["follow_redirects"] is False
    head.read.assert_not_called()
    head.read1.assert_not_called()
    assert tr("about.up_to_date") == screen.version_btn.text()
    logs = _check_logs(caplog)
    assert any("path=header_only remote=v0.1.3 metadata_requested=no" in line for line in logs)
    assert any(f"comparison={compare} asset_download_started=no" in line for line in logs)
    assert "104000000" not in "\n".join(logs)
    screen.close()


def test_about_newer_head_requires_full_metadata_before_offering_update(qapp, monkeypatch):
    screen = ScreenAbout(M3Theme(), settings={"update_channel": "stable", "hwid_value": "test"})
    screen._app_version = "0.1.4"
    monkeypatch.delenv("PYTEST_CURRENT_TEST")
    release = b'{"tag_name": "v0.1.5", "body": "Release notes"}'
    calls = _click_with_responses(screen, qapp, [_redirect(_TAG_URL + "v0.1.5"), _gzip_response(release)],
                                  update_offered=True)
    assert len(calls) == 2 and calls[1].kwargs["headers"] == {"Accept-Encoding": "gzip"}
    assert screen._pending_release.tag_name == "v0.1.5"
    assert screen._pending_release.body == "Release notes"
    screen.close()


def test_about_newer_head_with_stale_metadata_is_not_up_to_date(qapp, monkeypatch):
    screen = ScreenAbout(M3Theme(), settings={"update_channel": "stable", "hwid_value": "test"})
    screen._app_version = "0.1.4"
    monkeypatch.delenv("PYTEST_CURRENT_TEST")
    calls = _click_with_responses(screen, qapp, [
        _redirect(_TAG_URL + "v0.1.5"), _gzip_response(b'{"tag_name": "v0.1.3"}'),
    ])
    assert len(calls) == 2
    assert tr("about.update_error") == screen.version_btn.text()
    screen.close()


@pytest.mark.parametrize(("error", "kind", "status", "attempts"), [
    (HTTPError("https://someone:private-pass@example.invalid/?token=private-token", 403,
               "private-error-text /home/private-path", {"Authorization": "private-header"}, None),
     "http_error", "403", 1),
    (URLError(socket.gaierror(socket.EAI_AGAIN, "private-error-text /home/private-path")), "dns_error", "-", 2),
    (URLError(socket.gaierror(socket.EAI_NONAME, "private-error-text /home/private-path")), "dns_error", "-", 1),
])
def test_about_console_errors_are_classified_without_leaking_inputs(
    qapp, monkeypatch, caplog, error, kind, status, attempts,
):
    screen = ScreenAbout(M3Theme(), settings={"update_channel": "dev", "hwid_value": "test"})
    screen._app_version = "0.1.4/private-version-path"
    monkeypatch.delenv("PYTEST_CURRENT_TEST")
    caplog.set_level(logging.INFO)

    calls = _click_with_responses(screen, qapp, [error] * attempts)
    assert len(calls) == attempts
    assert tr("about.update_error") == screen.version_btn.text()
    logs = _check_logs(caplog)
    assert any("channel=dev endpoint=github-api-dev-list" in line and f"reason={kind} http_status={status}" in line
               for line in logs)
    assert any("outcome=check_failed channel=dev local=- remote=- comparison=- asset_download_started=no" in line
               for line in logs)
    for private in ("private-pass", "private-token", "private-error-text", "private-path", "private-header",
                    "private-version-path", "https://", "?token"):
        assert private not in "\n".join(logs)
    assert any(record.levelno == logging.WARNING for record in caplog.records
               if f"reason={kind}" in record.getMessage())
    screen.close()


@pytest.mark.parametrize(("status", "locations"), [
    (200, (_TAG_URL + "v0.1.3",)),
    (302, ()),
    (302, (_TAG_URL + "v0.1.3", _TAG_URL + "v0.1.4")),
    (302, (_TAG_URL.replace("https:", "http:") + "v0.1.3",)),
    (302, (_TAG_URL.replace("github.com", "elsewhere.example") + "v0.1.3",)),
    (302, (_TAG_URL.replace("github.com", "user:pass@github.com") + "v0.1.3",)),
    (302, (_TAG_URL.replace("/desktop/", "/desktop-dev/") + "v0.1.3",)),
    (302, (_TAG_URL + "v0.1.3?private-token",)),
    (302, (_TAG_URL + "v0.1.3%2fother",)),
    (302, (_TAG_URL + "v0.1.3-rc.1",)),
    (302, (_TAG_URL + "awg-engine-3.1.20260814-socksicle",)),
])
def test_bad_stable_redirect_falls_back_to_gzip_without_following(status, locations):
    head = _redirect(*locations, status=status)
    with mock.patch.object(updater, "_open_github_url",
                           side_effect=[head, _gzip_response(b'{"tag_name": "v0.1.3", "body":"api"}')]) as opener:
        result = updater.fetch_latest_release(current_version="0.1.4")
    assert result.body == "api"
    assert [call.args[0] for call in opener.call_args_list] == [_HEAD_URL, get_releases_api_url("stable")]
    assert opener.call_args_list[0].kwargs["follow_redirects"] is False
    head.read.assert_not_called()
    head.read1.assert_not_called()


def test_native_urllib_does_not_follow_latest_head_redirect():
    seen = []

    class LocalHttpsFixture(request.HTTPSHandler):
        def https_open(self, req):
            seen.append((req.full_url, req.get_method()))
            headers = Message()
            headers["Location"] = _TAG_URL + "v0.1.3"
            stream = response.addinfourl(BytesIO(b""), headers, req.full_url, code=302)
            stream.msg = "Found"
            return stream

    build_opener = request.build_opener
    with mock.patch.object(updater.urllib.request, "build_opener",
                           side_effect=lambda *handlers: build_opener(*handlers, LocalHttpsFixture())):
        rel = updater.fetch_latest_release(current_version="0.1.4")
    assert rel.tag_name == "v0.1.3"
    assert seen == [(_HEAD_URL, "HEAD")]


def test_short_gzip_without_declared_length_retries_once(caplog):
    good = gzip.compress(b'{"tag_name": "v0.1.3"}', mtime=0)
    short = _gzip_response(b"", wire=good[:-4])
    short.headers.pop("Content-Length")
    short.headers["Transfer-Encoding"] = "chunked"
    caplog.set_level(logging.INFO)
    with mock.patch.object(updater, "_open_github_url", side_effect=[short, _gzip_response(b"", wire=good)]) as opener:
        assert updater.fetch_latest_release().tag_name == "v0.1.3"
    assert opener.call_count == 2
    assert any("reason=incomplete_gzip" in line for line in _check_logs(caplog))


@pytest.mark.parametrize("kind", ["crc", "trailing", "expanded-limit", "announced-limit", "wire-limit", "length-mismatch"])
def test_malformed_and_oversized_gzip_are_rejected_without_retry(kind, monkeypatch):
    wire = gzip.compress(b'{"tag_name": "v0.1.3"}', mtime=0)
    if kind == "crc":
        corrupt = bytearray(wire)
        corrupt[-8] ^= 0x80
        body = _gzip_response(b"", wire=bytes(corrupt))
    elif kind == "trailing":
        body = _gzip_response(b"", wire=wire + b"extra")
    elif kind == "expanded-limit":
        monkeypatch.setattr(updater, "_MAX_API_BYTES", 64)
        body = _gzip_response(b"X" * 4096)
    elif kind == "announced-limit":
        body = _gzip_response(b"", wire=b"", expected=updater._MAX_API_GZIP_BYTES + 1)
    elif kind == "wire-limit":
        monkeypatch.setattr(updater, "_MAX_API_GZIP_BYTES", 16)
        body = _gzip_response(b"", wire=wire)
        body.headers.pop("Content-Length")
    else:
        body = _gzip_response(b"", wire=wire, expected=len(wire) - 1)
    with mock.patch.object(updater, "_open_github_url", return_value=body) as opener, pytest.raises(ValueError):
        updater.fetch_latest_release()
    assert opener.call_count == 1
    if kind == "announced-limit":
        body.read1.assert_not_called()


def test_dev_gzip_engine_only_release_never_uses_header_shortcut():
    payload = b'[{"tag_name": "awg-engine-3.1.20260814-socksicle", "prerelease": true}]'
    with mock.patch.object(updater, "_open_github_url", return_value=_gzip_response(payload)) as opener:
        assert updater.fetch_latest_release(channel="dev", current_version="0.1.4").tag_name == ""
    opener.assert_called_once_with(
        get_releases_api_url("dev"), accept="application/vnd.github+json", timeout=8.0,
        headers={"Accept-Encoding": "gzip"},
    )


def test_repeated_truncated_metadata_never_downloads_a_stable_list():
    raw = gzip.compress(b'{"tag_name": "v0.1.3"}', mtime=0)
    with (
        mock.patch.object(updater, "_open_github_url", side_effect=[
            _redirect("https://example.invalid/releases/tag/v0.1.3"),
            _gzip_response(b"", wire=raw[:-3], expected=len(raw)),
            _gzip_response(b"", wire=raw[:-3], expected=len(raw)),
        ]) as opener,
        pytest.raises(IncompleteRead),
    ):
        updater.fetch_latest_release(current_version="0.1.4")
    assert [call.args[0] for call in opener.call_args_list] == [
        _HEAD_URL, get_releases_api_url("stable"), get_releases_api_url("stable"),
    ]
