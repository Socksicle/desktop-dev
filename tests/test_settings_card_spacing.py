"""Regression tests for settings-card height at the actual viewport width."""
import pytest


def _last_content_y(card):
    layout = card.layout()
    return max(
        widget.geometry().bottom()
        for index in range(layout.count())
        if (widget := layout.itemAt(index).widget()) is not None
        and widget.isVisibleTo(card)
    )


@pytest.mark.parametrize("section", ["notifications", "system", "tunnel"])
def test_settings_card_ends_after_its_content(main_win, qapp, section):
    win = main_win
    win.resize(440, 720)
    win.show()
    win.taskbar.select_tab(1, animated=False)
    screen = win.screen_settings
    screen.open_section(section, section.capitalize(), animated=False)
    qapp.processEvents()

    card = getattr(screen, f"card_{section}")
    bottom_padding = card.height() - 1 - _last_content_y(card)
    assert 13 <= bottom_padding <= 20
    assert screen.deck.height() == card.height()


def test_long_settings_card_still_scrolls_clear_of_the_fixed_toolbar(main_win, qapp):
    win = main_win
    win.resize(380, 520)
    win.show()
    win.taskbar.select_tab(1, animated=False)
    screen = win.screen_settings
    screen.open_section("notifications", "Notifications", animated=False)
    qapp.processEvents()
    scrollbar = screen.scroll_area.verticalScrollBar()
    assert scrollbar.maximum() > 0
    nav_top = win.taskbar.mapToGlobal(win.taskbar.rect().topLeft()).y()
    scrollbar.setValue(scrollbar.maximum())
    qapp.processEvents()

    card = screen.card_notifications
    last_visible_y = card.mapToGlobal(card.rect().topLeft()).y() + _last_content_y(card)
    assert last_visible_y < nav_top
    assert win.taskbar.mapToGlobal(win.taskbar.rect().topLeft()).y() == nav_top
