"""Verify translation lookup, catalog completeness and live language switching."""

import pathlib
import re
import string

import pytest

from utils import i18n, i18n_en, i18n_ru, i18n_zh
from utils.i18n import get_language, set_language, tr, trn


@pytest.fixture(autouse=True)
def _restore_language():
    previous = get_language()
    yield
    set_language(previous)


def test_lookup_fallbacks_and_plural_rules(monkeypatch):
    assert set_language("unknown-language") == i18n.DEFAULT_LANGUAGE
    assert set_language(" EN ") == "en"
    assert tr("test.missing") == "test.missing"

    monkeypatch.setitem(i18n_en.STRINGS, "test.fallback", "en")
    monkeypatch.setitem(i18n_ru.STRINGS, "test.fallback", "ru")
    set_language("zh")
    assert tr("test.fallback") == "en"
    monkeypatch.delitem(i18n_en.STRINGS, "test.fallback")
    assert tr("test.fallback") == "ru"

    monkeypatch.setitem(i18n_ru.STRINGS, "test.plural", {"one": "one", "few": "few", "many": "many"})
    set_language("ru")
    assert [trn("test.plural", n) for n in (1, 3, 5, 11, 21)] == ["one", "few", "many", "many", "one"]


def _used_tr_keys():
    root = pathlib.Path(__file__).resolve().parents[1]
    return {
        key
        for directory in ("utils", "ui")
        for path in (root / directory).rglob("*.py")
        if not path.name.startswith("i18n_")
        for key in re.findall(r"\btrn?\(\s*[\"']([^\"']+)[\"']", path.read_text(encoding="utf-8"))
    }


def _format_signature(value):
    if isinstance(value, dict):
        return {form: _format_signature(text) for form, text in value.items()}
    assert isinstance(value, str) and value.strip()
    return sorted(key for _, key, _, _ in string.Formatter().parse(value) if key)


def test_i18n_catalogs_integrity():
    catalogs = (i18n_ru.STRINGS, i18n_en.STRINGS, i18n_zh.STRINGS)
    used = _used_tr_keys()
    assert used
    required = used.union(*catalogs)
    for catalog in catalogs:
        assert not required.difference(catalog)
    for key in required:
        # Some languages legitimately use different plural-form names.
        signatures = [_format_signature(catalog[key]) for catalog in catalogs]
        if isinstance(signatures[0], dict):
            assert all(isinstance(sig, dict) and sig for sig in signatures), key
            assert len({tuple(fields) for sig in signatures for fields in sig.values()}) == 1, key
        else:
            assert signatures[0] == signatures[1] == signatures[2], key


def test_live_language_switch_retranslates_open_settings_and_navigation(main_win):
    win = main_win
    set_language("ru")
    win.settings["language"] = "ru"
    win.retranslate_ui()
    screen = win.screen_settings
    screen.open_section("appearance", tr("set.hub_appearance"), animated=False)
    previous_title = screen.title_label.text()
    previous_tabs = tuple(win.taskbar.tabs)

    screen.lang_combo.setCurrentIndex(screen.lang_combo.findData("en"))

    assert get_language() == win.settings["language"] == "en"
    assert screen.title_label.text() == tr("set.hub_appearance") != previous_title
    assert tuple(win.taskbar.tabs) != previous_tabs
    assert win.screen_main.status_label.text() == tr("status.disconnected")
