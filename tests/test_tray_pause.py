"""Isolated tray pause contract: no network or firewall operations."""
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from utils.connection_manager import CONNECTED, CONNECTING, DISCONNECTED
from utils.server_model import server_identity


@pytest.fixture
def pause_context(main_win, monkeypatch, qapp):
    win = main_win
    manager = win.connection_manager
    active = win._current_servers()[1]
    manager.state = CONNECTED
    monkeypatch.setattr(manager.engine, "current_server", active)
    manager._last_connected_server = active
    win.tray_manager.update_status(True, active.name)
    win.tray_manager.set_disconnect_enabled(True)
    killswitch = Mock(is_active=False)
    monkeypatch.setattr("utils.killswitch.KillSwitchManager.get_instance", lambda: killswitch)
    monkeypatch.setattr(manager.engine, "is_running", lambda: False)

    def fake_disconnect():
        manager.engine.current_server = None
        manager.connectionStateChanged.emit(False)

    disconnect = Mock(side_effect=fake_disconnect)
    monkeypatch.setattr(manager.engine, "disconnect_from_server", disconnect)
    starts = []

    def fake_start(server, connect):
        starts.append((server, connect))
        manager.state = CONNECTING
        return True

    monkeypatch.setattr(manager, "_toggle_locked", fake_start)
    monkeypatch.setattr(win, "_ensure_backend", lambda: True)
    work = []
    monkeypatch.setattr("ui.main_window.QThreadPool.globalInstance", lambda: SimpleNamespace(start=work.append))
    clock = [1_700_000_000.0, 100.0]
    monkeypatch.setattr(win, "_pause_clock", lambda: tuple(clock))

    def run_job():
        work.pop(0).run()
        qapp.processEvents()

    return SimpleNamespace(win=win, manager=manager, killswitch=killswitch, clock=clock,
                           disconnect=disconnect, starts=starts, work=work,
                           run_job=run_job, active=active)


@pytest.mark.parametrize("minutes", [5, 15, 60])
def test_tray_pause_uses_exact_active_server_even_if_other_row_selected(pause_context, minutes):
    ctx = pause_context
    win = ctx.win
    tray = win.tray_manager
    win.server_panel.set_selected_index(0)
    assert server_identity(win._current_servers()[0]) != server_identity(ctx.active)
    win._sync_pause_tray()
    assert tray.pause_menu.isEnabled()
    assert set(tray.pause_duration_actions) == {5, 15, 60}
    tray.pause_duration_actions[minutes].trigger()
    assert ctx.manager.is_connected and not win._pause_timer.isActive()
    ctx.run_job()
    assert not ctx.manager.is_connected and win._pause_timer.isActive()
    assert win._pause.wall_end == ctx.clock[0] + minutes * 60
    assert tray.resume_pause_action.isVisible() and tray.cancel_pause_action.isVisible()
    assert tray._pause_until == win._pause.wall_end
    ctx.killswitch.disable.assert_not_called()
    tray.resume_pause_action.trigger()
    assert not win._pause_timer.isActive()
    ctx.run_job()
    assert ctx.starts == [(ctx.active, True)]
    assert win._pause is None
    assert not tray.resume_pause_action.isVisible()


def test_pause_waits_during_sleep_then_reconnects_once(pause_context):
    ctx = pause_context
    win = ctx.win
    win._request_pause(5)
    ctx.run_job()
    ctx.clock[0] += 200
    win.reconnect_after_resume()
    assert not ctx.work
    assert win._pause_timer.isActive()
    assert not win._wake_reconnect_timer.isActive()
    ctx.clock[0] += 120
    # Monotonic time did not advance; this simulates a clock paused during sleep.
    win.reconnect_after_resume()
    win.reconnect_after_resume()
    assert len(ctx.work) == 1
    ctx.run_job()
    assert ctx.starts == [(ctx.active, True)]


@pytest.mark.parametrize("active", [False, True])
def test_kill_switch_blocks_pause_and_never_touches_rules(pause_context, active):
    ctx = pause_context
    ctx.killswitch.is_active = active
    ctx.manager.kill_switch_enabled = not active
    ctx.win._request_pause(5)
    assert ctx.win._pause is None and not ctx.work
    assert not ctx.win.tray_manager.pause_menu.isEnabled()
    ctx.killswitch.disable.assert_not_called()
    ctx.disconnect.assert_not_called()


def test_kill_switch_rechecked_before_disconnect(pause_context):
    ctx = pause_context
    ctx.win._request_pause(5)
    ctx.killswitch.is_active = True
    ctx.run_job()
    assert ctx.win._pause is None
    assert ctx.manager.state == CONNECTED
    ctx.disconnect.assert_not_called()
    ctx.killswitch.disable.assert_not_called()


def test_cancel_invalidates_queued_disconnect(pause_context):
    ctx = pause_context
    ctx.win._request_pause(5)
    ctx.win.tray_manager.cancel_pause_action.trigger()
    ctx.run_job()
    ctx.disconnect.assert_not_called()
    assert ctx.win._pause is None
    assert not ctx.win._pause_timer.isActive()


def test_manual_selection_invalidates_queued_resume(pause_context):
    ctx = pause_context
    win = ctx.win
    win._request_pause(5)
    ctx.run_job()
    win._resume_paused()
    assert len(ctx.work) == 1
    win._on_server_selected(0)
    ctx.run_job()
    assert not ctx.starts
    assert win._pause is None


@pytest.mark.parametrize("expired", [False, True])
def test_unavailable_target_cancels_pause_without_changing_servers(pause_context, expired):
    ctx = pause_context
    win = ctx.win
    win._request_pause(5)
    ctx.run_job()
    if expired:
        ctx.active.expires_at = 1
    else:
        win.subscription_manager.subscriptions[0]["servers"].remove(ctx.active)
    win._refresh_server_list()
    assert win._pause is None
    assert not win._pause_timer.isActive()
    win._resume_paused()
    assert not ctx.work
    assert not ctx.starts


def test_resume_failure_clears_pause(pause_context, monkeypatch):
    ctx = pause_context
    win = ctx.win
    win._request_pause(5)
    ctx.run_job()
    monkeypatch.setattr(ctx.manager, "resume_paused_connection", lambda *_: False)
    win._resume_paused()
    ctx.run_job()
    assert win._pause is None
    assert not win._pause_timer.isActive()
    assert win.screen_main._status_state["connecting"] is False


def test_pausing_disconnect_does_not_store_a_pause(pause_context):
    ctx = pause_context
    win = ctx.win
    win._request_pause(15)
    ctx.run_job()
    assert not any("pause" in key for key in win.settings)
    win.quit_app()
    assert win._pause is None
    assert not win._pause_timer.isActive()

def test_monotonic_clock_prevents_extending_pause_when_wall_clock_moves_back(pause_context):
    ctx = pause_context
    ctx.win._request_pause(5)
    ctx.run_job()
    ctx.clock[0] -= 700
    ctx.clock[1] += 300
    ctx.win._check_pause_deadline()
    assert len(ctx.work) == 1
    ctx.run_job()
    assert ctx.starts == [(ctx.active, True)]


def test_manual_disconnect_cancels_resume(pause_context):
    ctx = pause_context
    ctx.win._request_pause(5)
    ctx.run_job()
    ctx.win.toggle_connection(False)
    assert ctx.win._pause is None
    assert not ctx.win._pause_timer.isActive()
    ctx.win._check_pause_deadline()
    assert not ctx.starts
