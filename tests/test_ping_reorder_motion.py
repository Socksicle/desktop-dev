"""Exercise the real GUI measurement callback; no ping process is started."""
from PySide6.QtCore import QPoint, QPointF, Qt
from PySide6.QtTest import QTest

from utils.server_model import Server, server_identity


def prepare(win, count):
    win.settings["server_sort"] = "ping"
    win.resize(440, 720)
    servers = [
        Server(key=f"node-{i}", name=f"Node {i:04d}", host="192.0.2.1", port=443, flag_emoji="—")
        for i in range(count)
    ]
    win.server_manager.manual_servers = servers
    win.subscription_manager.subscriptions = []
    win._selected_server_key = server_identity(servers[2])
    win._refresh_server_list()
    win.show()
    return servers


def respond(win, server, ms):
    win.server_panel.pingResultReceived.emit(id(server), float(ms))
    win._ping_sort_timer.stop()
    win._apply_live_ping_sort()


def test_actually_reorders_and_click_tracks_painted_row(main_win, qapp, monkeypatch):
    monkeypatch.setattr("ui.server_list_panel.motion_enabled", lambda _: True)
    nodes = prepare(main_win, 8)
    qapp.processEvents()
    panel = main_win.server_panel
    # Fresh startup with synthetic response, then retarget while still moving.
    respond(main_win, nodes[6], 43)
    assert panel.server_at(0) is nodes[6]
    assert panel.server_at(panel.get_selected_index()) is nodes[2]
    transition = panel._ping_reorder
    assert transition and transition._rows
    token = next(key for key in transition._rows if key[0] == nodes[2].key)
    old_y = transition._rows[token].y
    respond(main_win, nodes[7], 27)
    assert panel.server_at(0) is nodes[7]
    assert transition._rows[token].y == old_y
    row = next(sprite for sprite in transition._rows.values() if
               sprite.band.top() <= sprite.y and
               transition.row_at(QPointF(sprite.x+12, sprite.y+12)) is sprite.item)
    point = QPoint(int(row.x+12), int(row.y+12))
    target = row.item.server
    QTest.mousePress(transition, Qt.LeftButton, pos=point)

    class AdvanceClock:
        def restart(self):
            return 64

    transition._clock = AdvanceClock()
    for _ in range(16):
        transition._step()
    assert transition._rows and transition._pressed
    QTest.mouseRelease(transition, Qt.LeftButton, pos=point)
    assert main_win._selected_server_key == server_identity(target)
    assert not transition._rows


def test_reduced_motion_and_non_ping_sort(main_win, qapp, monkeypatch):
    monkeypatch.setenv("SOCKSICLE_REDUCE_MOTION", "1")
    nodes = prepare(main_win, 8)
    qapp.processEvents()
    respond(main_win, nodes[-1], 29)
    panel = main_win.server_panel
    assert panel.server_at(0) is nodes[-1]
    assert panel._ping_reorder is None
    main_win.settings["server_sort"] = "name"
    main_win._refresh_server_list()
    respond(main_win, nodes[6], 20)
    assert panel.server_at(0) is nodes[0]
    assert nodes[6]._last_ping == 20


def test_virtualized_scroll_and_filter_interrupt(main_win, qapp, monkeypatch):
    monkeypatch.setattr("ui.server_list_panel.motion_enabled", lambda _: True)
    nodes = prepare(main_win, 1200)
    qapp.processEvents()
    panel = main_win.server_panel
    bar = main_win.screen_main.scroll.verticalScrollBar()
    bar.setValue(1700)
    qapp.processEvents()
    assert len(panel._server_items) < 32
    starting_window = len(panel._server_items)
    before = bar.value()
    respond(main_win, nodes[-1], 10)
    assert panel.server_at(0) is nodes[-1]
    assert abs(bar.value()-before) <= 54
    assert len(panel._server_items) <= starting_window+2
    if panel._ping_reorder:
        bar.setValue(bar.value()+25)
        assert not panel._ping_reorder._rows
    bar.setValue(0)
    respond(main_win, nodes[2], 9)
    if panel._ping_reorder:
        panel.set_query("nameexample")
        assert not panel._ping_reorder._rows


def test_keyboard_and_results_pending_choose_current_row(main_win, qapp, monkeypatch):
    from unittest.mock import Mock

    monkeypatch.setattr("ui.server_list_panel.motion_enabled", lambda _: True)
    nodes = prepare(main_win, 8)
    qapp.processEvents()
    panel = main_win.server_panel
    connect = Mock()
    monkeypatch.setattr(main_win, "toggle_connection", connect)
    # A reply is displayed immediately, but the index still names the row
    # currently on screen until the pending zero-timeout layout commit.
    main_win.server_panel.pingResultReceived.emit(id(nodes[6]), 33.0)
    assert panel.server_at(0) is nodes[0]
    panel._server_items[0].radio.click()
    assert main_win._selected_server_key == nodes[0].key
    main_win._ping_sort_timer.stop()
    main_win._apply_live_ping_sort()
    assert panel.server_at(0) is nodes[6]
    assert panel.server_at(panel.get_selected_index()) is nodes[0]
    assert panel._ping_reorder._rows
    QTest.keyClick(panel._server_items[0].radio, Qt.Key_Space)
    assert not panel._ping_reorder._rows
    assert main_win._selected_server_key == nodes[6].key
    connect.assert_not_called()


def test_offscreen_reorder_keeps_active_widgets(main_win, qapp):
    nodes = prepare(main_win, 1200)
    for i, server in enumerate(nodes):
        server._last_ping = 20 + i
    main_win._refresh_server_list()
    qapp.processEvents()
    panel = main_win.server_panel
    original = panel._server_items.copy()
    spacers = [(g.top_spacer,g.bottom_spacer) for g in panel._virtual_groups]
    respond(main_win, nodes[600], 1000)
    assert panel.server_at(600) is nodes[601]
    assert panel._server_items == original
    assert [(g.top_spacer,g.bottom_spacer) for g in panel._virtual_groups] == spacers
    assert panel._ping_reorder is None
