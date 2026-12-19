"""Opt-in application-level traffic check with a local HTTP upstream.

PYTHONPATH=. python tests/integration/killswitch_app_netns.py
Never runs in the caller's network namespace or accesses a real VPN server.
"""
import json
import os
from pathlib import Path
import socket
import socketserver
import ssl
import subprocess
import sys
import tempfile
import threading
import time
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from killswitch_linux_netns import ALT, V4, V6, configure, ip

PORT = 8443
# The app rejects non-global DNS answers. These addresses exist only on the
# disconnected peer namespace: neither namespace has an uplink.
NAME = "socksicle-netns.example"
DNS_ADDRESS = "1.1.1.1"
DNS_ANSWERS = ("1.1.1.10", "1.1.1.11")


class Proxy(socketserver.StreamRequestHandler):
    def handle(self):
        self.connection.settimeout(2)
        line = self.rfile.readline()
        if line.startswith(b"CONNECT "):
            while self.rfile.readline() not in (b"\r\n", b"\n", b""):
                pass
            self.wfile.write(b"HTTP/1.1 200 Connection established\r\n\r\n")
            line = self.rfile.readline()
        if line.startswith(b"GET "):
            body = f"isolated-proxy {self.connection.getsockname()[0]}".encode()
            self.wfile.write(f"HTTP/1.1 200 OK\r\nContent-Length: {len(body)}\r\n\r\n".encode() + body)


class Tcp(socketserver.ThreadingTCPServer):
    daemon_threads = True


class Tcp6(Tcp):
    address_family = socket.AF_INET6


class DoH(socketserver.StreamRequestHandler):
    def handle(self):
        self.connection.settimeout(2)
        line = self.rfile.readline().decode("ascii").split()
        if len(line) != 3 or line[0] != "GET":
            return
        target = urlsplit(line[1])
        fields = parse_qs(target.query)
        if target.path != "/dns-query" or fields != {"name": [NAME], "type": ["1"]}:
            raise RuntimeError(f"Unexpected DNS query: {fields}")
        while self.rfile.readline() not in (b"\r\n", b"\n", b""):
            pass
        address = (self.server.test_dir / "answer").read_text().strip()
        body = json.dumps({
            "Status": 0, "TC": False, "Question": [{"name": NAME, "type": 1}],
            "Answer": [{"name": NAME, "type": 1, "data": address}],
        }).encode()
        self.wfile.write(f"HTTP/1.1 200 OK\r\nContent-Type: application/dns-json\r\n"
                         f"Content-Length: {len(body)}\r\n\r\n".encode() + body)


def peer(test_dir: Path):
    print("namespace", flush=True)
    if sys.stdin.readline().strip() != "start":
        raise RuntimeError("Missing peer setup")
    with (Tcp((V4, PORT), Proxy) as one, Tcp((ALT, PORT), Proxy) as two, Tcp6((V6, PORT), Proxy) as six,
          Tcp((DNS_ANSWERS[0], PORT), Proxy) as resolved_one, Tcp((DNS_ANSWERS[1], PORT), Proxy) as resolved_two,
          Tcp((DNS_ADDRESS, 443), DoH) as doh):
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(test_dir / "certificate", test_dir / "key")
        doh.socket = context.wrap_socket(doh.socket, server_side=True)
        doh.test_dir = test_dir
        for server in (one, two, six, resolved_one, resolved_two, doh):
            threading.Thread(target=server.serve_forever, daemon=True).start()
        print("ready", flush=True)
        sys.stdin.read()


def request(host, port, *, direct=False, mark=0):
    family = socket.AF_INET6 if ":" in host else socket.AF_INET
    with socket.socket(family, socket.SOCK_STREAM) as conn:
        conn.settimeout(1.0)
        if direct:
            conn.setsockopt(socket.SOL_SOCKET, socket.SO_BINDTODEVICE, b"ks-client\0")
        if mark:
            conn.setsockopt(socket.SOL_SOCKET, socket.SO_MARK, mark)
        conn.connect((host, port))
        conn.sendall(b"GET / HTTP/1.1\r\nHost: isolated\r\n\r\n")
        response = b""
        while True:
            data = conn.recv(4096)
            if not data:
                return response
            response += data
            if len(response) > 4096:
                raise RuntimeError("Unexpected peer response")


def blocked():
    for host in (V4, ALT, V6):
        try:
            request(host, PORT, direct=True)
        except (TimeoutError, PermissionError, ConnectionResetError, ConnectionRefusedError):
            continue
        raise AssertionError(f"Traffic escaped the protected interface toward {host}")


def run_app(test_dir: Path):
    with tempfile.TemporaryDirectory(prefix="socksicle-ks-app-") as directory:
        os.environ.update(HOME=directory, XDG_CONFIG_HOME=directory, TMPDIR=directory,
                          QT_QPA_PLATFORM="offscreen",
                          DBUS_SYSTEM_BUS_ADDRESS=f"unix:path={directory}/no-dbus")
        from PySide6.QtCore import QCoreApplication, QThreadPool
        from utils import killswitch_linux as nft
        from utils.connection_manager import ConnectionManager, CONNECTED, DISCONNECTED
        from utils.killswitch import KillSwitchManager
        from utils.server_model import ProxyProtocol, Server

        def wait(predicate, label):
            deadline = time.monotonic() + 8
            while not predicate():
                if time.monotonic() >= deadline:
                    raise RuntimeError(f"Timed out: {label}; state={manager.state!r}")
                app.processEvents()
                time.sleep(0.02)

        def server(host):
            return Server(protocol=ProxyProtocol.HTTP, host=host, port=PORT, flag_emoji="XX")

        ip("route", "add", "default", "via", V4, "dev", "ks-client")
        binary = Path("/usr/bin/sing-box")
        if not binary.is_file():
            raise RuntimeError("Install sing-box at /usr/bin/sing-box for this check")
        app = QCoreApplication([])
        guard = KillSwitchManager(runtime_dir=Path(directory))
        with (patch.object(KillSwitchManager, "_instance", guard),
              patch("utils.engines.singbox_engine._find_binary", return_value=binary),
              patch("utils.platform_utils.grant_tun_capabilities", return_value=True),
              patch("utils.engines.base.cleanup_stale_engines"),
              patch.object(ConnectionManager, "_fetch_geo"),
              patch.object(ConnectionManager, "_update_ping")):
            manager = ConnectionManager({"engine": "sing-box", "tun_mode": True, "kill_switch_enabled": True})
            manager.statusChanged.connect(lambda msg, err: print("status:", msg, err, flush=True))
            manager.logUpdated.connect(lambda msg: print("engine:", msg, flush=True))
            first, second = server(V4), server(ALT)
            try:
                assert b"isolated-proxy" in request(V4, PORT, direct=True)
                assert b"isolated-proxy" in request(V6, PORT, direct=True)
                assert manager.toggle(first, True)
                wait(lambda: manager.state == CONNECTED, "first connect")
                assert manager.engine.process is not None
                original_pid = manager.engine.process.pid
                assert nft.present()
                assert b"isolated-proxy" in request("198.18.0.10", PORT)
                blocked()
                manager.engine.process.kill()
                wait(lambda: manager.state == CONNECTED and manager.engine.process is not None
                     and manager.engine.process.pid != original_pid, "forced crash and automatic reconnect")
                assert nft.present()
                assert b"isolated-proxy" in request("198.18.0.10", PORT)
                assert manager.toggle(second, True)
                wait(lambda: manager.state == CONNECTED, "switch")
                assert nft.present()
                response = request("198.18.0.10", PORT)
                assert f"isolated-proxy {ALT}".encode() in response
                blocked()
                manager.MAX_AUTO_RECONNECTS = 0
                manager.engine.process.kill()
                wait(lambda: manager.state == DISCONNECTED, "crash without retries")
                assert nft.present()
                blocked()
            finally:
                manager.disconnect()
                QThreadPool.globalInstance().waitForDone(3000)
            assert not nft.present()
            assert b"isolated-proxy" in request(V4, PORT, direct=True)
            assert b"isolated-proxy" in request(V6, PORT, direct=True)
            try:
                unsupported = Server(host=V4, protocol=ProxyProtocol.VLESS, transport="xhttp", flag_emoji="XX")
                assert manager.toggle(unsupported, True) is False
                assert manager.state == DISCONNECTED and manager.engine.process is None
                assert nft.present()
                blocked()
            finally:
                manager.disconnect()
            assert not nft.present()
            named_proxy = server(NAME)
            original_getaddrinfo = socket.getaddrinfo

            def no_system_proxy_dns(host, *args, **kwargs):
                if host == NAME:
                    raise AssertionError("Called the system resolver for the protected proxy")
                return original_getaddrinfo(host, *args, **kwargs)

            def assert_resolved_egress(address):
                actual = request("198.18.0.10", PORT)
                body = f"isolated-proxy {address}".encode()
                assert body in actual
                assert body in request(address, PORT, direct=True, mark=nft.KILL_MARK)
                retired = next(candidate for candidate in DNS_ANSWERS if candidate != address)
                try:
                    request(retired, PORT, direct=True, mark=nft.KILL_MARK)
                except (TimeoutError, PermissionError, ConnectionResetError, ConnectionRefusedError):
                    pass
                else:
                    raise AssertionError("A previous DNS answer was still allowed")
                blocked()

            try:
                manager.MAX_AUTO_RECONNECTS = 3
                with (patch.dict(os.environ, SSL_CERT_FILE=str(test_dir / "certificate")),
                      patch.object(socket, "getaddrinfo", no_system_proxy_dns)):
                    assert manager.toggle(named_proxy, True)
                    wait(lambda: manager.state == CONNECTED, "hostname bootstrap")
                    assert_resolved_egress(DNS_ANSWERS[0])
                    engine = manager.engine.process
                    assert engine is not None
                    (test_dir / "answer").write_text(DNS_ANSWERS[1])
                    engine.kill()
                    wait(lambda: manager.state == CONNECTED and manager.engine.process is not None
                         and manager.engine.process.pid != engine.pid, "hostname address rotation")
                    assert_resolved_egress(DNS_ANSWERS[1])
            finally:
                manager.disconnect()
            try:
                # The namespace responder's ephemeral CA is no longer trusted.
                with patch.object(socket, "getaddrinfo", no_system_proxy_dns):
                    assert manager.toggle(named_proxy, True) is False
                assert manager.state == DISCONNECTED and manager.engine.process is None
                assert nft.present()
                blocked()
            finally:
                manager.disconnect()
            assert not nft.present()
            print("PASS: actual ConnectionManager and sing-box in isolated network namespaces; TLS bootstrap, rotation, trust failure")


def client(source_ns):
    if os.readlink("/proc/self/ns/net") == source_ns:
        raise RuntimeError("Refusing to run in the caller namespace")
    with tempfile.TemporaryDirectory(prefix="socksicle-test-ca-") as directory:
        test_dir = Path(directory)
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
                        "-subj", "/CN=cloudflare-dns.com", "-addext", "subjectAltName=DNS:cloudflare-dns.com",
                        "-keyout", str(test_dir / "key"), "-out", str(test_dir / "certificate")],
                       check=True, capture_output=True, timeout=15)
        (test_dir / "answer").write_text(DNS_ANSWERS[0])
        with subprocess.Popen(["unshare", "--net", "--", sys.executable, __file__, "--peer", directory],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as process:
            try:
                assert process.stdout is not None and process.stdin is not None
                assert process.stdout.readline().strip() == "namespace"
                configure(source_ns, process)
                peer_prefix = ("nsenter", "--net", f"--target={process.pid}")
                for address in (DNS_ADDRESS, *DNS_ANSWERS):
                    ip("addr", "add", f"{address}/32", "dev", "ks-peer", prefix=peer_prefix)
                process.stdin.write("start\n")
                process.stdin.flush()
                assert process.stdout.readline().strip() == "ready"
                run_app(test_dir)
            finally:
                process.kill()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without Python optimization")
    if len(sys.argv) == 3 and sys.argv[1] == "--peer":
        peer(Path(sys.argv[2]))
    elif len(sys.argv) == 3 and sys.argv[1] == "--client":
        client(sys.argv[2])
    elif len(sys.argv) == 1:
        os.execvp("unshare", ["unshare", "-Urn", "--", sys.executable, __file__, "--client",
                              os.readlink("/proc/self/ns/net")])
    else:
        raise SystemExit("Unexpected arguments")
