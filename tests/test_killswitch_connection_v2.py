"""Exercise guarded startup through the same toggle() used by the UI worker."""
from unittest.mock import Mock

import pytest
from PySide6.QtCore import QObject, Signal, Qt

from utils.connection_manager import CONNECTED, CONNECTING, DISCONNECTED, ConnectionManager
from utils.i18n import tr
from utils.engines.base import EngineType
from utils.server_model import ProxyProtocol, Server


class FakeEngine(QObject):
    statusChanged = Signal(str, bool)
    connectionStateChanged = Signal(bool)
    logUpdated = Signal(str)
    engine_type = EngineType.SINGBOX
    local_port = 1080
    tun_mode = False
    bypass_lan = True
    bypass_torrents = False
    kill_switch_endpoint = None
    last_exit_code = 9

    def __init__(self, events):
        super().__init__()
        self.events = events
        self.running = False
        self.start_ok = True

    def is_running(self):
        return self.running

    def find_binary(self):
        return '/mock/sing-box'

    def start(self, server, *, entry_server=None):
        if entry_server is not None:
            self.events.append(('chain', entry_server.host, server.host))
        self.events.append(('start', self.kill_switch_endpoint))
        self.running = self.start_ok
        return self.start_ok

    def teardown(self):
        self.events.append('stop')
        self.running = False

    disconnect_from_server = teardown

    def can_switch_server(self, server):
        raise AssertionError('guarded sessions must never hot-switch')


@pytest.fixture
def protected(qapp, monkeypatch):
    events = []
    engine = FakeEngine(events)
    guard = Mock(is_active=False)

    def arm():
        events.append('arm')
        guard.is_active = True

    def prepare(server, path):
        assert path == '/mock/sing-box'
        events.append(('prepare', server.host))
        return (server.host, server.port, 'tcp')

    def disable():
        assert not engine.running
        events.append('disable')
        guard.is_active = False

    guard.arm.side_effect = arm
    guard.prepare.side_effect = prepare
    guard.disable.side_effect = disable
    guard.set_tunnel.side_effect = lambda value: events.append(('tunnel', value))
    monkeypatch.setattr('utils.connection_manager.get_current_engine', lambda _settings: engine)
    monkeypatch.setattr('utils.killswitch.KillSwitchManager.get_instance', lambda: guard)
    manager = ConnectionManager({'kill_switch_enabled': True, 'tun_mode': True})
    return manager, guard, engine, events


def node(host='203.0.113.1'):
    return Server(protocol=ProxyProtocol.VLESS, name=host, host=host, port=443)


@pytest.mark.parametrize('which', ['arm', 'prepare'])
def test_guard_install_failure_prevents_process_start(protected, which):
    manager, guard, engine, events = protected
    getattr(guard, which).side_effect = RuntimeError('test firewall error')
    assert not manager.toggle(node(), True)
    assert manager.state == DISCONNECTED
    assert not any(isinstance(event, tuple) and event[0] == 'start' for event in events)
    guard.disable.assert_not_called()
    assert not engine.running


def test_start_failure_leaves_guard_until_explicit_disconnect(protected):
    manager, guard, engine, events = protected
    engine.start_ok = False
    assert not manager.toggle(node(), True)
    assert events[:3] == ['arm', ('prepare', '203.0.113.1'), ('start', ('203.0.113.1', 443, 'tcp'))]
    assert manager.state == DISCONNECTED and guard.is_active
    manager.toggle(None, False)
    assert events[-2:] == ['stop', 'disable']
    assert not guard.is_active


def test_verify_failure_never_unblocks_and_stale_probe_cannot_apply(protected):
    manager, guard, engine, events = protected
    assert manager.toggle(node(), True)
    generation = manager._generation
    assert not manager._verify_kill_switch(generation - 1)
    guard.set_tunnel.assert_not_called()
    guard.set_tunnel.side_effect = RuntimeError('cannot verify TUN')
    assert not manager._verify_kill_switch(generation)
    assert manager.state == DISCONNECTED and not engine.running and guard.is_active
    guard.disable.assert_not_called()


def test_switch_and_crash_leave_guard_installed(protected, monkeypatch):
    manager, guard, engine, events = protected
    monkeypatch.setattr(manager, '_schedule_retry', Mock())
    monkeypatch.setattr(manager, '_queue_guard_failure', lambda *_args: False)
    assert manager.toggle(node(), True)
    assert manager._verify_kill_switch(manager._generation)
    manager.state = CONNECTED
    target = node('2001:db8::1')
    assert manager.toggle(target, True)
    assert events[-4:] == ['arm', 'stop', ('prepare', '2001:db8::1'), ('start', ('2001:db8::1', 443, 'tcp'))]
    manager.state = CONNECTED
    engine.running = False
    manager._handle_process_stopped()
    manager._schedule_retry.assert_called_once_with(target, 150)
    assert guard.is_active
    manager.state = CONNECTED
    manager._auto_reconnect_attempts = manager.MAX_AUTO_RECONNECTS
    manager._handle_process_stopped()
    assert manager.state == DISCONNECTED and guard.is_active
    guard.disable.assert_not_called()


def test_recovered_guard_rejects_non_tun_unprotected_start(protected):
    manager, guard, engine, _ = protected
    manager.apply_settings({'kill_switch_enabled': False, 'tun_mode': False})
    guard.is_active = True
    assert not manager.toggle(node(), True)
    guard.arm.assert_not_called()
    assert not engine.running


def test_multihop_only_allows_physical_entry(protected):
    manager, guard, engine, events = protected
    manager.apply_settings({'multihop_enabled': True})
    entry, target = node(), node('exit.example.invalid')
    assert manager.toggle(target, True, entry_server=entry)
    guard.prepare.assert_called_once_with(entry, '/mock/sing-box')
    assert ('chain', entry.host, target.host) in events
    assert engine.kill_switch_endpoint == (entry.host, entry.port, 'tcp')


def test_direct_split_rule_rejected_after_arming(protected):
    manager, guard, engine, events = protected
    manager.apply_settings({'routing_rules': [{'target_type': 'domain', 'value': 'example.org', 'action': 'direct'}]})
    assert not manager.toggle(node(), True)
    assert events[0] == 'arm'
    assert guard.is_active and not engine.running
    guard.prepare.assert_not_called()
    guard.disable.assert_not_called()


def test_queued_error_from_previous_process_does_not_stop_replacement(protected, qapp):
    manager, guard, engine, events = protected
    assert manager.toggle(node(), True)
    old_generation = manager._generation
    old_status = tr('conn.lost')
    # Hold the queued signal until a new connection starts on the same core object.
    engine.statusChanged.disconnect(manager._on_status_changed)
    engine.statusChanged.connect(manager._on_status_changed, Qt.ConnectionType.QueuedConnection)
    engine.statusChanged.emit(old_status, True)
    engine.statusChanged.emit('stale startup failure', True)
    assert manager.toggle(node('203.0.113.2'), True)
    stops = events.count('stop')
    assert manager._generation != old_generation
    qapp.processEvents()
    assert manager.state == CONNECTING and engine.running
    assert events.count('stop') == stops and guard.is_active


def test_stale_monitor_waits_only_for_its_process(qapp, monkeypatch):
    from utils.engines.singbox_engine import SingBoxEngine

    engine = SingBoxEngine()
    stopped = Mock()
    monkeypatch.setattr('utils.engines.base.stop_linux_death_guard', stopped)
    old = Mock()
    new = Mock()
    death_guard = object()
    engine.process = new
    engine._death_guard = death_guard
    engine._monitor(old)
    old.wait.assert_called_once_with()
    new.wait.assert_not_called()
    stopped.assert_not_called()
    assert engine.process is new and engine._death_guard is death_guard


def test_queued_stop_from_failed_connection_does_not_stop_replacement_probe(protected, monkeypatch):
    from threading import Thread

    manager, _, engine, _ = protected
    assert manager.toggle(node(), True)
    manager.state = CONNECTED
    manager._auto_reconnect_attempts = manager.MAX_AUTO_RECONNECTS
    engine.running = False
    pending = []
    monkeypatch.setattr('utils.connection_manager.QTimer.singleShot', lambda ms, owner, callback: pending.append(callback))
    stopped = Thread(target=manager._handle_process_stopped)
    stopped.start()
    stopped.join(3)
    assert not stopped.is_alive() and manager.state == DISCONNECTED
    assert len(pending) == 2  # stale timer stop and user-visible exit status
    assert manager.toggle(node('203.0.113.2'), True)
    assert manager.probe_timer.isActive()
    for callback in pending:
        callback()
    assert manager.state == CONNECTING and manager.probe_timer.isActive()
