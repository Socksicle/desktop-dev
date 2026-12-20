"""Opt-in Linux traffic test: PYTHONPATH=. python tests/integration/xray_bridge_swap_netns.py."""

import http.client
from contextlib import closing, ExitStack
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import threading
import time
from unittest.mock import patch

UPSTREAM = "127.0.0.2"
DESTINATION = "198.19.11.20"
UUID = "00000000-0000-4000-8000-000000000001"


def ip(*args):
    return subprocess.check_output(["ip", *args], text=True)


class Marker(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_CONNECT(self):
        assert self.path == f"{DESTINATION}:80"
        self.send_response(200, "Connection established")
        self.end_headers()

    def do_GET(self):
        marker = self.server.marker
        self.send_response(200)
        self.send_header("Content-Length", str(len(marker)))
        self.end_headers()
        self.wfile.write(marker)

    def log_message(self, _format, *_args):
        pass


def stop(proc):
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=2)


def upstream(stack, binary, directory, port, marker):
    site = stack.enter_context(ThreadingHTTPServer(("127.0.0.1", 0), Marker))
    site.marker = marker
    threading.Thread(target=site.serve_forever, daemon=True).start()
    stack.callback(site.shutdown)
    cfg = {
        "inbounds": [{"listen": UPSTREAM, "port": port, "protocol": "vless",
                      "settings": {"decryption": "none", "clients": [{"id": UUID}]},
                      "streamSettings": {"network": "xhttp", "xhttpSettings": {"path": "/local-test"}}}],
        "outbounds": [{"protocol": "http", "settings": {
            "servers": [{"address": "127.0.0.1", "port": site.server_port}],
        }}],
    }
    path = directory / f"upstream-{port}.json"
    path.write_text(json.dumps(cfg), encoding="utf-8")
    proc = subprocess.Popen([str(binary), "run", "-c", str(path)], stdout=subprocess.DEVNULL)
    stack.callback(stop, proc)
    deadline = time.monotonic() + 3
    while proc.poll() is None and time.monotonic() < deadline:
        try:
            with socket.create_connection((UPSTREAM, port), timeout=0.1):
                return
        except OSError:
            time.sleep(0.02)
    raise RuntimeError(f"Synthetic upstream {port} did not start")


def expect(marker, connection=None):
    client = connection or http.client.HTTPConnection(DESTINATION, 80, timeout=3)
    try:
        client.request("GET", "/")
        reply = client.getresponse()
        assert reply.status == 200 and reply.read() == marker
    finally:
        if connection is None:
            client.close()


def run_inside(host_ns):
    assert host_ns != os.readlink("/proc/self/ns/net")
    assert [n["ifname"] for n in json.loads(ip("-j", "link"))] == ["lo"]
    assert Path("/dev/net/tun").is_char_device()
    ip("link", "set", "lo", "up")
    ip("link", "add", "bswap-out", "type", "veth", "peer", "name", "bswap-peer")
    ip("addr", "add", "198.18.35.2/24", "dev", "bswap-out")
    for link in ("bswap-out", "bswap-peer"):
        ip("link", "set", link, "up")
    ip("route", "add", "default", "via", "198.18.35.1", "dev", "bswap-out")

    from PySide6.QtCore import QCoreApplication, QThreadPool
    from utils.connection_manager import CONNECTED, ConnectionManager
    from utils.engines.xray_bridge import BridgeSwitchResult
    from utils.killswitch import KillSwitchManager
    from utils.linux_tun import TUN_INTERFACE_NAME
    from utils.server_model import ProxyProtocol, Server

    app = QCoreApplication([])
    xray, singbox = (Path("/usr/bin") / name for name in ("xray", "sing-box"))
    assert xray.is_file() and singbox.is_file()
    with tempfile.TemporaryDirectory(prefix="socksicle-bridge-netns-") as temp, ExitStack() as stack:
        directory = Path(temp)
        os.environ.update(HOME=temp, XDG_CONFIG_HOME=temp, TMPDIR=temp,
                          DBUS_SYSTEM_BUS_ADDRESS=f"unix:path={temp}/no-dbus")
        tempfile.tempdir = temp
        upstream(stack, xray, directory, 18081, b"bridge-A")
        upstream(stack, xray, directory, 18082, b"bridge-B")
        for target, value in (
            ("utils.engines.xray_engine._find_binary", xray),
            ("utils.engines.singbox_engine._find_binary", singbox),
            ("utils.platform_utils.grant_tun_capabilities", True),
            ("utils.platform_utils.get_config_dir", directory),
            ("utils.engines.proc_guard.get_config_dir", directory),
            ("utils.connection_manager.ConnectionManager._update_ping", None),
            ("utils.connection_manager.ConnectionManager._fetch_geo", None),
        ):
            stack.enter_context(patch(target, return_value=value))
        stack.enter_context(patch.object(KillSwitchManager, "_instance", KillSwitchManager(runtime_dir=directory)))
        manager = ConnectionManager({"engine": "sing-box", "tun_mode": True, "bypass_lan": False,
                                     "xray_bridge_switch_enabled": True})
        manager.logUpdated.connect(lambda msg: print(msg, flush=True))
        manager.statusChanged.connect(lambda msg, err: print("status:", msg, err, flush=True))
        engine = manager.engine
        one, two = (Server(key=key, host=UPSTREAM, port=port, uuid=UUID, protocol=ProxyProtocol.VLESS,
                           transport="xhttp", path="/local-test", flag_emoji="🏁")
                    for key, port in (("A", 18081), ("B", 18082)))

        def network_state():
            link = json.loads(ip("-j", "link", "show", "dev", TUN_INTERFACE_NAME))[0]["ifindex"]
            return (engine.process.pid, link, engine.local_port, engine._xray_port,
                    ip("-4", "route", "show", "table", "all"), ip("-4", "rule", "show"))

        def switch_in_worker(target):
            result = []
            job = threading.Thread(target=lambda: result.append(manager.switch_xray_bridge(target)))
            job.start()
            job.join(timeout=10)
            assert not job.is_alive()
            app.processEvents()
            return result[0]

        try:
            assert manager.toggle(one, True)
            deadline = time.monotonic() + 7
            while manager.state != CONNECTED and time.monotonic() < deadline:
                app.processEvents()
                time.sleep(0.02)
            assert manager.state == CONNECTED
            baseline = network_state()
            first_pid = engine._xray_process.pid
            with closing(http.client.HTTPConnection(DESTINATION, 80, timeout=3)) as long_lived:
                expect(b"bridge-A", long_lived)
                assert long_lived.sock is not None
                assert switch_in_worker(two) == BridgeSwitchResult.SWITCHED
                assert engine._xray_process.pid != first_pid and network_state() == baseline
                expect(b"bridge-B")
                try:
                    assert long_lived.sock.recv(1) == b""
                except ConnectionResetError:
                    pass
            assert switch_in_worker(one) == BridgeSwitchResult.SWITCHED
            expect(b"bridge-A")
            assert network_state() == baseline

            launch, original = engine._launch_xray_bridge, engine._xray_config_path

            def kill_candidate(binary, path, port):
                result = launch(binary, path, port)
                if result and path != original:
                    engine._xray_process.kill()
                    engine._xray_process.wait(timeout=2)
                return result

            with patch.object(engine, "_launch_xray_bridge", side_effect=kill_candidate):
                assert switch_in_worker(two) == BridgeSwitchResult.RETAINED
            assert manager.current_server is one and network_state() == baseline
            expect(b"bridge-A")
            print(f"A -> B -> A -> failed B/rollback A; unchanged sing-box PID/TUN/ports {baseline[:4]}; old TCP closed")
        finally:
            manager.disconnect()
            QThreadPool.globalInstance().waitForDone(3000)
        assert TUN_INTERFACE_NAME not in ip("-brief", "link")
        assert not list(directory.glob("xray-sb-bridge-*.json"))


if __name__ == "__main__":
    if len(sys.argv) == 1:
        before = (ip("-brief", "link"), ip("-4", "route"), ip("-4", "rule"))
        subprocess.run(["unshare", "--user", "--map-root-user", "--net", "--mount", "--pid", "--fork", "--mount-proc",
                        sys.executable, __file__, os.readlink("/proc/self/ns/net")], check=True, timeout=45)
        assert before == (ip("-brief", "link"), ip("-4", "route"), ip("-4", "rule"))
        print("Host links, IPv4 routes and rules unchanged")
    else:
        run_inside(sys.argv[1])
