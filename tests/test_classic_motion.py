"""Offscreen behavior of the compact desktop controls."""
import pytest
from PySide6.QtCore import QAbstractAnimation, QPoint, Qt
from PySide6.QtTest import QTest

from ui.hero_power_button import HeroPowerButton
from ui.taskbar_view import TaskbarView
from ui.toggle_switch import AnimatedToggleSwitch


@pytest.fixture
def motion_on(qapp, monkeypatch):
    for module in ("hero_power_button", "toggle_switch", "taskbar_view", "taskbar_capsule"):
        monkeypatch.setattr(f"ui.{module}.motion_enabled", lambda _: True)


def test_power_cancel_and_hide(motion_on):
    button = HeroPowerButton()
    button.show()
    button.set_connecting(True)
    assert button._spin_timer.isActive()
    button._anim.setCurrentTime(button._anim.duration())
    assert button.progress == 0.4
    button.set_connecting(False)
    button.set_connected(False)
    button._anim.setCurrentTime(button._anim.duration())
    assert button.progress == 0.0
    button.set_connecting(True)
    button.hide()
    assert not button._spin_timer.isActive()
    assert button._anim.state() == QAbstractAnimation.Stopped
    button.show()
    assert button._spin_timer.isActive()
    button.set_connected(True)
    button.hide()
    assert button.progress == 1.0


def test_switch_interrupt_from_current_position(motion_on):
    switch = AnimatedToggleSwitch()
    switch.show()
    changes = []
    switch.toggled.connect(changes.append)
    QTest.mouseClick(switch, Qt.LeftButton)
    switch._animation.setCurrentTime(48)
    middle = switch.thumbPosition
    assert 8.0 < middle < 24.0
    QTest.mouseClick(switch, Qt.LeftButton)
    assert switch.thumbPosition == pytest.approx(middle)
    switch.hide()
    assert switch.thumbPosition == 8.0
    assert changes == [True, False]
    assert switch._animation.state() == QAbstractAnimation.Stopped


def test_quick_nav_reversal_and_hide(motion_on):
    bar = TaskbarView()
    bar.show()
    capsule = bar.capsule
    QTest.mouseClick(capsule, Qt.LeftButton, pos=QPoint(92, 32))
    QTest.mouseClick(capsule, Qt.LeftButton, pos=QPoint(36, 32))
    assert bar._buttons_anim.state() == QAbstractAnimation.Stopped
    assert bar.width() == 324
    bar.select_tab(2)
    capsule._indicator_anim.setCurrentTime(80)
    position = capsule.indicator_x
    bar.select_tab(1)
    assert capsule.indicator_x == pytest.approx(position)
    bar.hide()
    assert capsule.indicator_x == capsule._calc_indicator_x_for_screen(1)
    assert bar.width() == 184
    assert capsule._indicator_anim.state() == QAbstractAnimation.Stopped


def test_reduced_motion_classic_controls(qapp, monkeypatch):
    monkeypatch.setenv("SOCKSICLE_REDUCE_MOTION", "1")
    button = HeroPowerButton()
    switch = AnimatedToggleSwitch()
    bar = TaskbarView()
    for control in (button, switch, bar):
        control.show()
    button.set_connecting(True)
    assert button.progress == 0.4 and not button._spin_timer.isActive()
    button.set_connected(False)
    assert button.progress == 0.0
    switch.toggle(True)
    assert switch.thumbPosition == 24.0
    bar.select_tab(1)
    assert bar.width() == 184
    assert bar.capsule.indicator_x == bar.capsule._calc_indicator_x_for_screen(1)
    bar.set_search_open(True)
    assert bar.capsule.search_progress == 1.0
    for control in (button, switch, bar):
        control.hide()


@pytest.mark.parametrize("reduced", [False, True])
def test_real_classic_page_and_group_transitions(main_win, qapp, monkeypatch, reduced):
    from ui.anim_utils import motion_enabled

    if reduced:
        monkeypatch.setenv("SOCKSICLE_REDUCE_MOTION", "1")
    else:
        monkeypatch.setattr("ui.expressive_stack.motion_enabled", lambda _: True)
        monkeypatch.setattr("ui.server_list_panel.motion_enabled", lambda _: True)

    win = main_win
    win.resize(440, 720)
    win.show()
    qapp.processEvents()
    if reduced:
        assert not motion_enabled(win)

    capsule = win.taskbar.capsule
    QTest.mouseClick(capsule, Qt.LeftButton, pos=QPoint(92, 32))
    assert win.screen_stack.currentWidget() is win.screen_settings
    assert (win.screen_stack._outgoing.pixmap is None) is reduced

    QTest.mouseClick(capsule, Qt.LeftButton, pos=QPoint(36, 32))
    assert win.screen_stack.currentWidget() is win.screen_main
    area = win.screen_main.scroll
    panel = win.server_panel
    card = next(card for card in panel._group_cards if card.key == "__manual__")
    calls = []
    original = panel.refresh

    def track(*args, **kwargs):
        calls.append(True)
        return original(*args, **kwargs)

    monkeypatch.setattr(panel, "refresh", track)
    before = area.verticalScrollBar().value()
    card.collapseToggled.emit(card.key)
    assert len(calls) == 1
    assert area.verticalScrollBar().value() == before
    assert not card._expanded
    assert (panel._group_reveal is None) is reduced
    if not reduced:
        reveal = panel._group_reveal
        assert reveal._old is not None
        assert reveal.testAttribute(Qt.WA_TransparentForMouseEvents)
        assert reveal.height() <= area.viewport().height()
        reveal._motion.setCurrentTime(100)
        assert len(calls) == 1
        reveal.reset()

    card.collapseToggled.emit(card.key)
    assert len(calls) == 2
    assert card._expanded
    if not reduced:
        assert reveal._old is not None
        win.hide()
        assert reveal._old is None
        assert win.screen_stack._outgoing.pixmap is None


def test_classic_power_click_reaches_connection_handler(main_win, qapp, monkeypatch):
    from unittest.mock import Mock

    handler = Mock()
    monkeypatch.setattr(main_win, "toggle_connection", handler)
    main_win.show()
    qapp.processEvents()
    QTest.mouseClick(main_win.screen_main.hero_btn, Qt.LeftButton)
    handler.assert_called_once_with()



def test_connecting_keeps_the_circular_body_and_rapid_cancel(motion_on):
    button = HeroPowerButton()
    button.show()
    clicks = []

    def next_state():
        active = not button.is_connecting()
        clicks.append(active)
        button.set_connecting(active)
        if not active:
            button.set_connected(False)

    button.clicked.connect(next_state)
    QTest.mouseClick(button, Qt.LeftButton)
    button._anim.setCurrentTime(button._anim.duration())
    assert button.is_connecting()
    fill = button._blend_color(button._color_accent, button._color_container, button.progress)
    image = button.grab().toImage()
    # These four points are still in the circle at full connecting feedback.
    for x, y in ((128, 75), (22, 75), (75, 128), (75, 22)):
        assert image.pixelColor(x, y).name() == fill.name()
    QTest.mouseClick(button, Qt.LeftButton)
    assert clicks == [True, False]
    assert not button._spin_timer.isActive()
    button._anim.setCurrentTime(button._anim.duration())
    assert button.progress == 0.0
    button.close()
