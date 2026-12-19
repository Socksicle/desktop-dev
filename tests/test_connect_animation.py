"""Connection-state display and asynchronous kill switch regressions."""
import threading
import time
from types import SimpleNamespace

import pytest

from ui.main_window import RoundedWindow
from utils.connection_manager import ConnectionManager, CONNECTED, CONNECTING, DISCONNECTED
import utils.twinsock as tw


@pytest.fixture(autouse=True)
def _qapp_available(qapp):
    return qapp


@pytest.fixture
def main_win(qapp, monkeypatch, tmp_path):
    monkeypatch.setattr("utils.server_manager.get_config_dir", lambda: tmp_path)
    monkeypatch.setattr("utils.subscription_store.get_config_dir", lambda: tmp_path)
    monkeypatch.setattr("utils.platform_utils.get_config_dir", lambda: tmp_path)
    tw._reset()
    return RoundedWindow()


class _StartOkEngine:
    def __init__(self):
        self.started = 0

    def start(self, server):
        self.started += 1
        return True

    def teardown(self):
        pass

    def disconnect_from_server(self):
        pass

    def is_running(self):
        return False


def test_connect_disconnect_updates_the_ui(main_win):
    from utils.i18n import tr

    win = main_win

    # 1. Stale disconnect keeps connecting UI
    win.screen_main.set_status(tr("status.connecting"), False, is_connecting=True)
    assert win.screen_main.hero_btn.is_connecting() is True
    win.connection_manager.is_connecting = True
    win.on_status_changed(tr("engine.disconnected"), False)
    assert win.screen_main.hero_btn.is_connecting() is True
    assert tr("status.connecting").rstrip(".") in win.screen_main.status_label.text()

    # 2. User disconnect shows offline
    win.connection_manager.is_connecting = False
    win.on_status_changed(tr("engine.disconnected"), False)
    assert win.screen_main.hero_btn.is_connecting() is False
    assert win.screen_main.status_label.text() == tr("status.disconnected")

    # 3. Toggle rearms connecting status
    mgr = ConnectionManager({"tun_mode": False})
    mgr._engine = _StartOkEngine()
    server = SimpleNamespace(protocol=SimpleNamespace(value="shadowsocks"))
    msgs = []
    mgr.statusChanged.connect(lambda m, e: msgs.append((m, e)))
    try:
        assert mgr.toggle(server, True) is True
        assert any((not err) and ("Подключение" in m) for m, err in msgs)
    finally:
        mgr.probe_timer.stop()
        mgr.ping_timer.stop()


def test_killswitch_probe_verifies_off_gui_thread(qapp, monkeypatch):
    from PySide6.QtCore import QThreadPool
    from utils.connection_manager import _AsyncProbeJob

    main_thread = threading.get_ident()
    verified = threading.Event()
    threads = []

    class FakeGuard:
        def set_tunnel(self, available):
            assert available is True
            threads.append(threading.get_ident())
            verified.set()

    monkeypatch.setattr('utils.killswitch.KillSwitchManager.get_instance', FakeGuard)
    monkeypatch.setattr('utils.connection_manager.socks5_proxy_ready', lambda *_args, **_kwargs: True)
    manager = ConnectionManager({'kill_switch_enabled': True, 'tun_mode': True})
    manager.state = CONNECTING
    manager._generation = 7
    pool = QThreadPool()
    pool.start(_AsyncProbeJob(manager, 7, 1080))
    assert verified.wait(3.0)
    assert pool.waitForDone(3000)
    assert len(threads) == 1 and threads[0] != main_thread


def test_delayed_disconnect_cannot_release_new_generations_guard(qapp, monkeypatch):
    from unittest.mock import Mock

    guard = Mock(is_active=True)
    monkeypatch.setattr('utils.killswitch.KillSwitchManager.get_instance', lambda: guard)
    manager = ConnectionManager({'kill_switch_enabled': True, 'tun_mode': True})
    old_generation = manager._generation
    manager._rotate_cancel_token()
    manager._disconnect_generation(old_generation, False, None, None)
    guard.disable.assert_not_called()
    assert guard.is_active
