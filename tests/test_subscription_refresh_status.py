"""Subscription refresh status is safe to show and never discards last good nodes."""
from datetime import datetime

import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest

from ui.group_header_card import GroupHeaderCard
from utils import subscription_manager as sm
from utils.i18n import get_language, set_language, tr
from utils.locale import subscription_refresh_status
from utils.server_model import Server


@pytest.fixture
def refresh(monkeypatch, qapp):
    kept = Server(key="keep", name="Old Name", host="example.org")
    gone = Server(key="gone", name="Gone", host="example.org")
    added = Server(key="new", name="New", host="example.org")
    renamed = Server(key="keep", name="New Name", host="example.org")
    sub = {
        "name": "Example",
        "url": "https://example.org/sub?token=test-secret",
        "servers": [kept.to_dict(), gone.to_dict()],
        "last_updated": 1000,
        "is_pinned": True,
    }
    monkeypatch.setattr(sm, "load_subscriptions", lambda: [sub])
    saved = []
    monkeypatch.setattr(sm, "save_subscriptions", saved.append)
    manager = sm.SubscriptionManager({"auto_update_interval": 2})
    monkeypatch.setattr(sm.Server, "from_link", {"keep": renamed, "new": added}.get)
    return manager, manager.subscriptions[0], saved


def test_refresh_counts_identity_deltas_and_keeps_old_config_compatible(refresh, monkeypatch):
    manager, sub, saved = refresh
    assert subscription_refresh_status(sub) == ("", "", "")
    monkeypatch.setattr(sm.time, "time", lambda: 2000)
    monkeypatch.setattr(sm, "parse_subscription", lambda *_: (["new", "keep", "new", "invalid"], {}))
    manager._update_worker(sub)
    assert [(s.key, s.name) for s in sub["servers"]] == [("new", "New"), ("keep", "New Name")]
    assert sub["refresh_added"] == sub["refresh_removed"] == 1
    assert sub["last_successful_update"] == sub["last_updated"] == 2000
    assert saved[-1][0]["is_pinned"]
    line, details, tone = subscription_refresh_status(sub)
    assert tone == "success"
    assert "+1 / −1" in line
    assert line == details


@pytest.mark.parametrize("result, expected", [
    ((["invalid"], {}), "no_nodes"),
    (([], {}), "no_nodes"),
    (([], {"error": "Provider error with https://example.org/sub?token=test-secret"}), "fetch_failed"),
])
def test_bad_refresh_keeps_last_success_and_defers_next_retry(refresh, monkeypatch, result, expected):
    manager, sub, saved = refresh
    sub["last_successful_update"] = 1000
    retry_at = 8000
    monkeypatch.setattr(sm.time, "time", lambda: retry_at)
    monkeypatch.setattr(sm, "parse_subscription", lambda *_: result)
    manager._update_worker(sub)
    assert [s.key for s in sub["servers"]] == ["keep", "gone"]
    assert sub["last_successful_update"] == 1000
    assert saved[-1][0]["last_updated"] == 8000
    assert sub["refresh_error"] == expected
    line, details, tone = subscription_refresh_status(sub)
    assert tone == "error"
    assert line == tr("group.update_failed")
    for fragment in ("test-secret", "example.org", "Provider error"):
        assert fragment not in details
    assert tr("group.refresh_kept") in details

    due = []
    monkeypatch.setattr(manager, "_start_updates", due.extend)
    retry_at += 7199
    manager._check_auto_update()
    assert due == []
    retry_at += 1
    manager._check_auto_update()
    assert due == [sub]

    monkeypatch.setattr(sm, "parse_subscription", lambda *_: (["keep"], {}))
    manager._update_worker(sub)
    assert "refresh_error" not in sub
    assert sub["last_successful_update"] == retry_at
    assert sub["refresh_added"] == 0
    assert sub["refresh_removed"] == 1


@pytest.mark.parametrize("lang", ["en", "ru", "zh"])
def test_failed_status_elides_and_is_keyboard_accessible(qapp, monkeypatch, lang):
    previous_language = get_language()
    try:
        set_language(lang)
        now = datetime.now().timestamp()
        status = {"last_updated": now, "last_successful_update": now - 60,
                  "refresh_error": "no_nodes", "servers": ["synthetic"]}
        line, details, tone = subscription_refresh_status(status)
        assert all(tr(key).startswith("group.") is False for key in
                   ("group.update_failed", "group.refresh_no_nodes", "group.refresh_no_success"))
        assert tr("group.refresh_no_nodes") in details
        card = GroupHeaderCard("example", "Example", "sub_public")
        card.resize(400, 68)
        card.set_refresh_status(line, details, tone)
        card.show()
        qapp.processEvents()
        assert card.sub_label.text() == line
        assert card.sub_label.toolTip() == details
        assert card.sub_label.focusPolicy() == Qt.StrongFocus
        dialogs = []
        monkeypatch.setattr("ui.group_header_card.MessageBox.information",
                            lambda parent, title, text: dialogs.append((title, text)))
        QTest.keyClick(card.sub_label, Qt.Key_Space)
        QTest.mouseClick(card.sub_label, Qt.LeftButton)
        assert dialogs == [(tr("group.refresh_details"), details)] * 2
        card.set_refreshing(True)
        assert card.sub_label.focusPolicy() == Qt.NoFocus
        card.set_refreshing(False)
        assert card.sub_label.text() == line
        card.close()
    finally:
        set_language(previous_language)
