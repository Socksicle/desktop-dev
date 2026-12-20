"""Offline contract checks for endpoint RTT and the independent active path check."""
import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest
from PySide6.QtCore import QThreadPool

from ui.main_window import RoundedWindow
from ui.server_list_panel import ServerListPanel
from utils import ping
from utils.server_model import Server
from utils.theme import M3Theme


@pytest.mark.parametrize("profile", [
    {"protocol": "hysteria2"}, {"protocol": "tuic"}, {"protocol": "amneziawg"},
    {"protocol": "vless", "transport": "quic"}, {"protocol": "vmess", "transport": "kcp"},
    {"protocol": "trojan", "transport": "xhttp", "alpn": ("h3",)},
    {"protocol": "shadowsocks", "plugin": "custom"},
])
def test_unmeasured_transport_never_opens_tcp(monkeypatch, profile):
    connect = AsyncMock(side_effect=AssertionError("unexpected TCP probe"))
    monkeypatch.setattr(asyncio, "open_connection", connect)
    node = {"host": "127.0.0.1", "port": 1234, **profile}
    result = asyncio.run(ping.async_ping_all([node], detailed=True))
    assert result == {0: ping.EndpointPing(ping.PING_UNSUPPORTED_SENTINEL)}
    connect.assert_not_awaited()


def test_thp_keeps_partial_data_at_deadline_and_does_not_read_url(monkeypatch):
    writer = MagicMock()
    writer.wait_closed = AsyncMock()
    calls = []
    elapsed = [0.0]
    monkeypatch.setattr("utils.thp.time", SimpleNamespace(perf_counter=lambda: elapsed[0]))

    async def open_connection(host, port):
        calls.append((host, port))
        if len(calls) == 1:
            elapsed[0] += 0.005
            return object(), writer
        elapsed[0] += 0.08
        raise asyncio.TimeoutError

    monkeypatch.setattr(asyncio, "open_connection", open_connection)
    _, result = asyncio.run(ping.async_ping_server_job(
        0, "127.0.0.1", 1234, method="thp", timeout=0.05, url="https://",
        detailed=True, protocol="vless",
    ))
    assert result.ms >= 1
    assert (result.successful, result.attempts) == (1, 3)
    assert calls == [("127.0.0.1", 1234)] * 2
    writer.write.assert_not_called()


def test_superseded_batch_stops_its_running_probe(monkeypatch):
    async def exercise():
        first_started, first_cancelled = asyncio.Event(), asyncio.Event()
        current = [True]

        async def open_connection(*args):
            first_started.set()
            try:
                await asyncio.Event().wait()
            finally:
                first_cancelled.set()

        monkeypatch.setattr(asyncio, "open_connection", open_connection)
        callbacks = []
        task = asyncio.create_task(ping.async_ping_all(
            [{"host": "127.0.0.1", "port": 1234}],
            lambda index, ms: callbacks.append((index, ms)),
            timeout=10, target_is_current=lambda _i: current[0],
        ))
        await asyncio.wait_for(first_started.wait(), 1)
        current[0] = False
        await asyncio.wait_for(task, 1)
        assert first_cancelled.is_set()
        assert callbacks == [(0, ping.PING_ERROR_SENTINEL)]

    asyncio.run(exercise())


def test_overlapping_group_and_startup_keeps_the_newer_result(qapp, monkeypatch):
    panel = ServerListPanel(M3Theme("dark"))
    server = Server(protocol="vless", host="127.0.0.1")
    rows = [server]
    panel.refresh(rows)
    window = SimpleNamespace(
        server_panel=panel, settings={"ping_method": "thp"}, _pinging_keys=set(),
        _current_servers=lambda: rows, _group_servers=lambda _key: rows,
        _set_card_pinging=lambda *_: None,
    )
    jobs = []
    monkeypatch.setattr(QThreadPool.globalInstance(), "start", jobs.append)
    RoundedWindow._ping_all_on_startup(window)
    RoundedWindow._on_ping_group(window, "test")
    assert len(jobs) == 2
    assert not jobs[0].target_is_current(0)
    jobs[1].callback(0, ping.EndpointPing(12, 1, 3))
    jobs[0].callback(0, ping.EndpointPing(870, 3, 3))
    assert server._last_ping == 12
    assert "~12ms" == panel._server_items[0].ping_label.text()
    assert not panel._ping_pending


def test_active_path_requires_https_without_fallback_and_no_reported_rtt(monkeypatch):
    async def exercise():
        probe = AsyncMock(return_value=4.5)
        monkeypatch.setattr(ping, "async_http_ping_via_socks5_once", probe)
        assert await ping.check_proxy_path(1080, 0.3, "https://example.test/checked") is True
        probe.assert_awaited_once_with("", 1080, timeout=0.3, method="HEAD",
                                       url="https://example.test/checked", require_https_204=True)
        assert ping._http_probe_succeeded(b"HTTP/1.1 204 No Content\r\n\r\n", expected_status=204) is True
        assert ping._http_probe_succeeded(b"HTTP/1.1 200 OK\r\n\r\n", expected_status=204) is False
        assert ping._http_probe_succeeded(b"HTTP/1.1 302 Found\r\n\r\n", expected_status=204) is False

    asyncio.run(exercise())


def test_explicit_proxy_mode_cannot_turn_thp_into_http(monkeypatch):
    proxy = AsyncMock(side_effect=AssertionError("unexpected SOCKS access"))
    monkeypatch.setattr(ping, "async_http_ping_via_socks5_once", proxy)
    monkeypatch.setattr(ping, "async_socks5_proxy_ready", proxy)
    res = asyncio.run(ping.async_ping_all(
        [{"host": "127.0.0.1", "port": 1234}], method="thp", socks5_port=1080, direct=False,
    ))
    assert res == {0: ping.PING_UNSUPPORTED_SENTINEL}
    proxy.assert_not_awaited()


def test_older_active_check_is_not_published(qapp, monkeypatch):
    from utils.connection_manager import CONNECTED, ConnectionManager
    manager = ConnectionManager({"ping_timeout": 0.5})
    manager.state = CONNECTED
    jobs, results = [], []
    manager.pingResultReady.connect(results.append)
    monkeypatch.setattr(QThreadPool.globalInstance(), "start", jobs.append)
    manager._update_ping()
    manager._update_ping()
    jobs[1].callback(True)
    jobs[0].callback(False)
    assert results == [True]
