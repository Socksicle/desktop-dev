"""Offscreen Multi-Hop selection, routing entry points and role state."""

from unittest import mock

from PySide6.QtCore import QPoint, QRect, Qt
from PySide6.QtGui import QColor, QContextMenuEvent
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QLabel, QMenu, QScrollArea, QWidget

from ui.multihop_dialog import MultiHopDialog
from ui.ping_reorder import PingReorder
from ui.server_item import ServerItem
from ui.screen_main import ScreenMain
from ui.server_list_panel import ServerListPanel
from utils.connection_manager import CONNECTED
from utils.i18n import tr
from utils.server_model import Server
from utils.theme import M3Theme


def node(index, **kwargs):
    return Server(key=f"node-{index}", name=f"Fake node {index}", host=f"node-{index}.example.invalid", **kwargs)


def item_by_key(panel, key):
    return next(it for it in panel._server_items if it.server.key == key)


def test_alt_click_selects_and_clears_without_touching_live_connection(main_win, qapp, monkeypatch):
    win = main_win
    win._on_setting_value_changed("multihop_enabled", True)
    servers = [node(0), node(1), node(2, transport="xhttp"), node(3)]
    win.server_manager.manual_servers = servers
    win._refresh_server_list()
    win.show()
    qapp.processEvents()
    QTest.mouseClick(item_by_key(win.server_panel, "node-3").radio, Qt.LeftButton)
    QTest.mouseClick(item_by_key(win.server_panel, "node-0").radio, Qt.LeftButton)
    assert win._selected_server_key == "node-0"
    monkeypatch.setattr(win.connection_manager, "state", CONNECTED)
    invalid = mock.Mock()
    monkeypatch.setattr(win, "_multihop_message", invalid)

    with mock.patch.object(win, "toggle_connection") as toggle:
        end = item_by_key(win.server_panel, "node-1")
        QTest.mouseClick(end.radio, Qt.LeftButton, Qt.AltModifier)
        assert not toggle.called
        assert win._selected_server_key == "node-0"
        assert win.connection_manager.state == CONNECTED
        assert win._multihop_pair == ("node-0", "node-1")
        assert item_by_key(win.server_panel, "node-0").radio.multihop_role == "entry"
        assert end.radio.multihop_role == "exit"
        assert win.multihop_reset_action.isVisible()

        invalid_row = item_by_key(win.server_panel, "node-2")
        QTest.mouseClick(invalid_row.radio, Qt.LeftButton, Qt.AltModifier)
        invalid.assert_called_once_with("multihop.invalid_pair")
        assert win._multihop_pair == ("node-0", "node-1")
        assert not invalid_row.radio.multihop_role

        menu_actions = []

        class SpyMenu(QMenu):
            def exec(self, _position):
                menu_actions.extend(action for action in self.actions() if not action.isSeparator())

        monkeypatch.setattr("PySide6.QtWidgets.QMenu", SpyMenu)
        origin = QPoint(8, 8)
        QApplication.sendEvent(end.radio, QContextMenuEvent(
            QContextMenuEvent.Keyboard, origin, end.radio.mapToGlobal(origin)))
        assert win.multihop_config_action in menu_actions
        assert win.multihop_reset_action in menu_actions
        win.multihop_reset_action.trigger()
        assert win._multihop_pair is None
        assert not end.radio.multihop_role
        assert win._selected_server_key == "node-0"
        assert not toggle.called


def test_virtual_row_roles_survive_scrolling_reorder_and_retheme(qapp):
    servers = [node(i) for i in range(100)]
    viewport = QScrollArea()
    viewport.setWidgetResizable(True)
    viewport.resize(420, 270)
    panel = ServerListPanel(M3Theme("lavender"))
    viewport.setWidget(panel)
    viewport.show()
    panel.set_multihop_pair(("node-0", "node-99"))
    panel.refresh(servers)
    qapp.processEvents()
    assert panel._virtual_groups
    assert len(panel._server_items) < 20
    first = item_by_key(panel, "node-0")
    assert first.radio.multihop_role == "entry"

    scroll = viewport.verticalScrollBar()
    scroll.setValue(scroll.maximum())
    qapp.processEvents()
    assert not any(it.server.key == "node-0" for it in panel._server_items)
    assert item_by_key(panel, "node-99").radio.multihop_role == "exit"
    for item in panel._server_items:
        assert item.radio.multihop_role == ("exit" if item.server.key == "node-99" else "")

    scroll.setValue(0)
    qapp.processEvents()
    assert item_by_key(panel, "node-0").radio.multihop_role == "entry"
    new_group = {"key": "__manual__", "title": "Synthetic", "servers": list(reversed(servers))}
    panel.refresh(list(reversed(servers)), groups=[new_group])
    qapp.processEvents()
    assert item_by_key(panel, "node-99").radio.multihop_role == "exit"
    panel.apply_theme(M3Theme("ocean"))
    row = item_by_key(panel, "node-99").radio
    assert row.multihop_role == "exit"
    viewport.close()


def test_alt_on_ping_animation_surface_does_not_dispatch_ordinary_click(qapp):
    host = QWidget()
    host.resize(400, 200)
    item = ServerItem("Synthetic", node(0), M3Theme("lavender"), host)
    item.resize(360, 48)
    item.show()
    host.show()
    motion = PingReorder(host)
    picked = mock.Mock()
    ordinary = mock.Mock()
    item.radio.altActivated.connect(picked)
    item.radio.clicked.connect(ordinary)
    motion.play([(item, 0, 0, 74, 0, QRect(0, 0, 360, 122))], QColor("#202020"))
    QTest.mouseClick(motion, Qt.LeftButton, Qt.AltModifier, QPoint(25, 16))
    picked.assert_called_once_with()
    ordinary.assert_not_called()
    host.close()


def test_keyboard_dialog_can_apply_prefilled_pair_without_connecting(qapp):
    entry, exit_node = node(0), node(1)
    dialog = MultiHopDialog([entry, exit_node], exit_node.key, None, M3Theme("lavender"), entry.key)
    assert dialog.pair() == (entry, exit_node)
    dialog.show()
    assert len(dialog._buttons) == 2  # Cancel plus a single confirm action.
    dialog.confirm_button.setFocus()
    QTest.keyClick(dialog.confirm_button, Qt.Key_Space)
    assert dialog.clickedButton() is dialog.confirm_button
    dialog.close()



def test_conditional_badge_tracks_status_without_empty_space(qapp):
    screen = ScreenMain(M3Theme("lavender"))
    screen.resize(440, 720)
    screen.set_show_traffic_speed(False)
    screen.show()
    qapp.processEvents()
    badge = screen.multihop_badge
    status_wrapper = screen.status_label.parentWidget()
    normal_height = status_wrapper.sizeHint().height()
    assert badge.isHidden()

    screen.set_multihop_pair(("Entry", "Exit"))
    qapp.processEvents()
    assert badge.isVisible() and badge.text() == "Multi-Hop"
    assert status_wrapper.sizeHint().height() > normal_height
    assert badge.mapTo(screen, QPoint()).y() > screen.status_label.mapTo(screen, QPoint()).y()

    screen.set_status(tr("status.connected"), True)
    assert badge.text() == tr("multihop.ready")
    assert tr("multihop.prepared_only") in badge.accessibleDescription()

    screen.set_multihop_state(True)
    assert badge.text() == "Multi-Hop"
    assert tr("multihop.active") in badge.accessibleDescription()
    screen.set_multihop_pair(None)
    assert badge.isVisible()  # a live chain can outlast the saved/prepared pair

    screen.set_status(tr("status.connecting"), False, is_connecting=True)
    assert badge.isHidden()
    screen.set_multihop_state(False)
    screen.set_status(tr("status.disconnected"), False)
    qapp.processEvents()
    assert badge.isHidden() and status_wrapper.sizeHint().height() == normal_height
    screen.close()


def test_single_xray_keeps_its_row_badge_and_no_multihop_status(qapp):
    screen = ScreenMain(M3Theme("lavender"))
    srv = node(4, transport="xhttp")
    screen.server_panel.refresh([srv])
    screen.set_status(tr("status.connected"), True)
    assert screen.multihop_badge.isHidden()
    assert item_by_key(screen.server_panel, "node-4").radio.badge_text == "xray"
    screen.close()


def test_configure_shortcut_is_gone_and_status_badge_is_not_an_action(main_win, qapp, monkeypatch):
    win = main_win
    win._on_setting_value_changed("multihop_enabled", True)
    win.server_manager.manual_servers = [node(0), node(1)]
    win._refresh_server_list()
    win.show()
    win.activateWindow()
    qapp.processEvents()
    assert win.screen_main.multihop_badge.isHidden()
    dialog = mock.Mock()
    monkeypatch.setattr("ui.multihop_dialog.MultiHopDialog", lambda *args: dialog)
    QTest.keyClick(win, Qt.Key_M, Qt.ControlModifier | Qt.ShiftModifier)
    dialog.exec.assert_not_called()
    assert win.multihop_config_action.shortcut().isEmpty()
    assert win.multihop_config_action not in win.actions()
    assert isinstance(win.screen_main.multihop_badge, QLabel)
    assert not win.screen_main.multihop_badge.actions()


def test_draft_dialog_does_not_offer_live_connection_swap(qapp):
    entry, exit_node = node(0), node(1)
    dialog = MultiHopDialog([entry, exit_node], exit_node.key, None, M3Theme(), entry.key, False)
    assert dialog.confirm_button.isEnabled()
    assert dialog.confirm_button.text() == tr("multihop.apply")
    assert len(dialog._buttons) == 2
    dialog.close()



def test_stacked_dialog_fits_compact_window_with_long_server_names(main_win, qapp):
    main_win.resize(440, 720)
    main_win.show()
    entry, exit_node = node(0), node(1)
    entry.name = exit_node.name = "Long subscription profile name for the compact window" * 2
    dialog = MultiHopDialog([entry, exit_node], exit_node.key, main_win, main_win.theme, entry.key)
    dialog.show()
    qapp.processEvents()
    assert dialog._is_overlay
    assert dialog.card.width() <= main_win.width() - 32
    assert dialog.confirm_button.width() >= dialog.confirm_button.fontMetrics().horizontalAdvance(
        dialog.confirm_button.text())
    for picker in (dialog.entry, dialog.exit):
        assert picker.width() <= dialog.card.width()
        label = next(lab for lab in dialog.findChildren(QLabel) if lab.buddy() is picker)
        assert label.geometry().bottom() < picker.geometry().top()
        assert label.height() >= label.fontMetrics().height()
    dialog.close()



def test_prepared_pair_never_becomes_a_single_hop_on_main_connect(main_win, monkeypatch):
    win = main_win
    win._on_setting_value_changed("multihop_enabled", True)
    servers = [node(0), node(1)]
    win.server_manager.manual_servers = servers
    win._refresh_server_list()
    win._save_selected_server_key("node-0")
    win.server_panel.set_selected_index(win.server_panel.index_for_identity("node-0"))
    assert win._prepare_multihop_pair("node-0", "node-1")
    explain = mock.Mock()
    backend = mock.Mock(return_value=True)
    monkeypatch.setattr(win, "_multihop_message", explain)
    monkeypatch.setattr(win, "_ensure_backend", backend)
    with mock.patch("ui.main_window.QThreadPool") as pool:
        win.on_vpn_switch_clicked()
        job = pool.globalInstance.return_value.start.call_args.args[0]
    with mock.patch.object(win.connection_manager, "toggle") as toggle:
        job.run()
    toggle.assert_called_once_with(servers[1], True, entry_server=servers[0])
    explain.assert_not_called()
    backend.assert_called_once()
    backend.reset_mock()
    assert win._multihop_pair == ("node-0", "node-1")

    with mock.patch("ui.main_window.QThreadPool") as pool:
        win._clear_multihop_selection()
        win.on_vpn_switch_clicked()
        job = pool.globalInstance.return_value.start.call_args.args[0]
    with mock.patch.object(win.connection_manager, "toggle") as toggle:
        job.run()
    toggle.assert_called_once_with(servers[0], True)
    backend.assert_called_once_with()


def test_experiments_controls_multihop(main_win):
    win = main_win
    settings = win.screen_settings
    assert not win.multihop_config_action.isVisible()
    assert win.connection_manager.multihop_unavailable_reason() == "multihop.disabled"
    settings.hub_row_experiments.clicked.emit()
    switch = settings.sw_multihop
    assert not switch.isChecked()
    QTest.mouseClick(switch, Qt.LeftButton)
    assert win.multihop_config_action.isVisible()
    assert win.server_manager.load_settings()["multihop_enabled"] is True
    assert not win.connection_manager.multihop_unavailable_reason()
    win.server_manager.manual_servers = [node(0), node(1)]
    win._refresh_server_list()
    assert win._prepare_multihop_pair("node-0", "node-1")
    QTest.mouseClick(switch, Qt.LeftButton)
    assert win._multihop_pair is None
    assert not win.multihop_reset_action.isVisible()
    assert not win.multihop_config_action.isVisible()
    assert win.connection_manager.multihop_unavailable_reason() == "multihop.disabled"


def test_alt_x_clears_prepared_pair(main_win, qapp):
    win = main_win
    win._on_setting_value_changed("multihop_enabled", True)
    win.server_manager.manual_servers = [node(0), node(1)]
    win._refresh_server_list()
    win.show()
    win.activateWindow()
    qapp.processEvents()
    assert win._prepare_multihop_pair("node-0", "node-1")
    QTest.keyClick(win, Qt.Key_X, Qt.AltModifier)
    assert win._multihop_pair is None
    assert not win.multihop_reset_action.isVisible()
    assert not item_by_key(win.server_panel, "node-0").radio.multihop_role
    assert not item_by_key(win.server_panel, "node-1").radio.multihop_role


def test_xray_bridge_rejected_in_either_role(main_win, monkeypatch):
    win = main_win
    win._on_setting_value_changed("multihop_enabled", True)
    native, bridge = node(0), node(1, header_type="http")
    win.server_manager.manual_servers = [native, bridge]
    win._refresh_server_list()
    message = mock.Mock()
    monkeypatch.setattr(win, "_multihop_message", message)
    for entry, exit_node in ((bridge, native), (native, bridge)):
        win._save_selected_server_key(entry.key)
        win._on_multihop_exit_selected(exit_node)
        message.assert_called_once_with("multihop.invalid_pair")
        assert win._multihop_pair is None
        message.reset_mock()


def test_connect_rechecks_both_hops_for_xray_bridge(main_win, monkeypatch):
    win = main_win
    win._on_setting_value_changed("multihop_enabled", True)
    servers = [node(0), node(1)]
    win.server_manager.manual_servers = servers
    win._refresh_server_list()
    assert win._prepare_multihop_pair("node-0", "node-1")
    monkeypatch.setattr(win, "_ensure_backend", lambda engine: True)
    with (mock.patch.object(win, "_multihop_message") as message,
          mock.patch("ui.main_window.QThreadPool") as pool):
        for server in servers:
            server.transport = "xhttp"
            win.on_vpn_switch_clicked()
            message.assert_called_once_with("multihop.invalid_pair")
            pool.globalInstance.return_value.start.assert_not_called()
            message.reset_mock()
            server.transport = "tcp"
