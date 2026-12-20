"""Opt-in local HTTP and reconnect test for Socksicle with pinned Linux AWG."""

import argparse
import hashlib
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import tarfile
import threading
import time

import awg_linux_netns as lab
from utils.awg_download import _LINUX_X64
from utils.engines.awg_linux_runtime import _AWG_RELEASE

HTTP_PORT = 43829
HTTP_PATH = "/socksicle-awg-local"
PEER_IF = "peerawg"
LAB = Path("/run/socksicle-awg-test")
NATIVE = LAB / "amneziawg-go"


def pinned_binary(path: Path) -> bytes:
    if path.is_symlink() or not path.is_file():
        raise RuntimeError("Expected a regular file for the pinned Linux archive or binary.")
    with path.open("rb") as stream:
        content = stream.read(_AWG_RELEASE[0] + 1)
    if len(content) == _LINUX_X64.size and hashlib.sha256(content).hexdigest() == _LINUX_X64.sha256:
        with tarfile.open(fileobj=io.BytesIO(content), mode="r:xz") as archive:
            member = archive.getmember("amneziawg-go")
            if not member.isfile() or member.size != _AWG_RELEASE[0]:
                raise RuntimeError("Unexpected executable member.")
            with archive.extractfile(member) as stream:
                content = stream.read()
    if (len(content), hashlib.sha256(content).hexdigest()) != _AWG_RELEASE:
        raise RuntimeError("File does not match the published Socksicle Linux build.")
    return content


def prepare_namespace():
    lab.require_inherited_isolation(json.loads(os.environ["AWG_TEST_HOST_NAMESPACES"]))
    lab.call("/usr/bin/mount", "--make-rprivate", "/")
    lab.call("/usr/bin/mount", "-t", "tmpfs", "-o", "mode=0755,nosuid,nodev", "tmpfs", "/run")
    lab.require_private_run()
    LAB.mkdir(mode=0o700)
    for variable in ("HOME", "XDG_CONFIG_HOME", "XDG_RUNTIME_DIR", "XDG_CACHE_HOME", "XDG_DATA_HOME", "TMPDIR"):
        path = LAB / variable.lower()
        path.mkdir(mode=0o700)
        os.environ[variable] = str(path)
    os.environ["AWG_TEST_OUTER_NET"] = lab.namespace_identity()[2]


def preflight():
    if not Path("/dev/net/tun").is_char_device():
        raise RuntimeError("No TUN device is available to this namespace.")
    before = snapshot()
    lab.ip("tuntap", "add", "dev", "awgtestpre", "mode", "tun")
    try:
        lab.ip("link", "add", "awgtestc", "type", "veth", "peer", "name", "awgtestp")
        try:
            assert {row["ifname"] for row in json.loads(lab.ip("-j", "link", "show"))} == {
                "lo", "awgtestpre", "awgtestc", "awgtestp",
            }
            assert not json.loads(lab.ip("-4", "-j", "route", "show", "default"))
            assert not json.loads(lab.ip("-6", "-j", "route", "show", "default"))
        finally:
            lab.ip("link", "del", "awgtestc")
    finally:
        lab.ip("link", "del", "awgtestpre")
    assert snapshot() == before
    print("Preflight: private /run, one TUN and one veth pair created and removed, "
          "initial links and routes restored; no AWG traffic tested.", flush=True)


class TunnelHTTP(ThreadingHTTPServer):
    def server_bind(self):
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_BINDTODEVICE, PEER_IF.encode() + b"\0")
        super().server_bind()


class TunnelHTTPv6(TunnelHTTP):
    address_family = socket.AF_INET6


def serve_peer():
    lab.require_inherited_isolation(json.loads(os.environ["AWG_TEST_HOST_NAMESPACES"]))
    lab.require_private_run()
    if lab.namespace_identity()[2] == os.environ["AWG_TEST_OUTER_NET"]:
        raise RuntimeError("The HTTP peer needs a separate network namespace.")
    print("peer namespace created", flush=True)
    assert sys.stdin.readline() == "link in place\n"
    lab.ip("link", "set", "lo", "up")
    lab.ip("addr", "add", f"{lab.OUTER}/30", "dev", "awgtestp")
    lab.ip("-6", "addr", "add", f"{lab.PHYSICAL_V6}/64", "dev", "awgtestp", "nodad")
    lab.ip("link", "set", "awgtestp", "up")
    daemon = subprocess.Popen([str(NATIVE), "--foreground", PEER_IF], stderr=subprocess.DEVNULL,
                              stdout=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
    servers = ()
    try:
        private, client_public, marker = json.loads((LAB / "peer.json").read_text())
        lines = [
            "set=1", f"private_key={private}", f"listen_port={lab.PORT}",
            *(f"{key}={value}" for key, value in lab.AWG_HEADERS),
            "replace_peers=true", f"public_key={client_public}", "replace_allowed_ips=true",
            "allowed_ip=10.19.0.2/32", "allowed_ip=fd00:ac::2/128",
        ]
        lab.lab._uapi(lab.wait_socket(PEER_IF, daemon), daemon.pid, ("\n".join(lines) + "\n\n").encode())
        lab.ip("-4", "addr", "add", f"{lab.PEER_TUN_V4}/32", "dev", PEER_IF, "noprefixroute")
        lab.ip("-6", "addr", "add", f"{lab.PEER_TUN_V6}/128", "dev", PEER_IF, "nodad", "noprefixroute")
        lab.ip("link", "set", PEER_IF, "up")
        lab.ip("-4", "route", "add", "10.19.0.2/32", "dev", PEER_IF)
        lab.ip("-6", "route", "add", "fd00:ac::2/128", "dev", PEER_IF)
        body = marker.encode("ascii")

        class Fixture(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path != HTTP_PATH:
                    self.send_error(404)
                    return
                self.send_response(200)
                self.send_header("Content-Type", "text/plain")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, _format, *_args):
                pass

        servers = (
            TunnelHTTP((lab.PEER_TUN_V4, HTTP_PORT), Fixture),
            TunnelHTTPv6((lab.PEER_TUN_V6, HTTP_PORT), Fixture),
        )
        for server in servers:
            threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.1}, daemon=True).start()
        with socket.socket(socket.AF_INET6, socket.SOCK_DGRAM) as underlay:
            underlay.setsockopt(socket.SOL_SOCKET, socket.SO_BINDTODEVICE, b"awgtestp\0")
            underlay.bind((lab.PHYSICAL_V6, lab.ECHO))
            underlay.settimeout(0.2)
            print("peer ready", flush=True)
            import select
            while daemon.poll() is None and not select.select([sys.stdin], [], [], 0)[0]:
                try:
                    message, addr = underlay.recvfrom(1024)
                except TimeoutError:
                    continue
                underlay.sendto(message, addr)
    finally:
        for server in servers:
            server.shutdown()
            server.server_close()
        if daemon.poll() is None:
            daemon.terminate()
            daemon.wait(timeout=4)


def fetch(host: str) -> tuple[int, bytes] | None:
    connection = http.client.HTTPConnection(host, HTTP_PORT, timeout=0.6)
    try:
        connection.request("GET", HTTP_PATH)
        reply = connection.getresponse()
        return reply.status, reply.read(256)
    except (OSError, http.client.HTTPException):
        return None
    finally:
        connection.close()


def snapshot():
    def rows(*args):
        return json.loads(lab.ip("-j", *args))

    return (
        {record["ifname"] for record in rows("link", "show")},
        *(rows(family, "rule", "show") for family in ("-4", "-6")),
        *(rows(family, "route", "show", "table", "all") for family in ("-4", "-6")),
    )


def checked_lab_path(path, *, executable=True):
    if path not in {NATIVE, Path("/usr/bin/ip"), Path("/usr/bin/python3"), Path("/bin/ip"), Path("/bin/python3"),
                    Path("/var/run"), Path("/run"), Path("/run/amneziawg")}:
        raise OSError("Unrecognized path for the disposable lab.")
    resolved = path.resolve(strict=True)
    if executable and (not resolved.is_file() or resolved.stat().st_mode & 0o022):
        raise OSError("Untrusted disposable lab executable.")
    return resolved


def run_app(client_private, peer_public, marker):
    from PySide6.QtCore import QThreadPool, QTimer
    from PySide6.QtWidgets import QApplication
    import main as entry
    from ui.message_box import MessageBox
    from ui.screen_about import _AvatarFetchJob
    from utils.engines import awg_engine, awg_linux, awg_linux_runtime as real
    from utils.server_model import server_identity

    _AvatarFetchJob.run = lambda _self: None
    real._AWG_BINARY = NATIVE
    real._trusted = checked_lab_path
    # Namespaced root replaces only desktop authorization; the native runtime and UAPI are real.
    awg_linux.check_linux_awg_usable = real._check_privileged
    awg_engine._native_tunnel = real.PrivilegedLinuxAwgTunnel
    assert real.find_linux_awg_binary() == NATIVE
    original_window = entry.RoundedWindow
    app_timing, requests, rates = [], [], []
    expected = (200, marker.encode("ascii"))
    soak = os.environ.get("AWG_TEST_HTTP_SOAK") == "1"

    def pump_until(predicate, seconds, failure):
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            QApplication.processEvents()
            if predicate():
                return
            time.sleep(0.025)
        raise RuntimeError(failure)

    def verified_http(host):
        started = time.monotonic()
        if fetch(host) != expected:
            raise RuntimeError("The tunnel HTTP response was not status 200 with the exact fixture marker.")
        requests.append((time.monotonic() - started) * 1000)

    def exercise(window):
        manager = window.connection_manager
        manager.trafficUpdated.connect(lambda up, down: rates.append((up, down)))
        baseline = snapshot()
        try:
            window._on_setting_value_changed("amneziawg_beta_enabled", True)
            targets = {}
            for dual in (False, True):
                profile = "\n".join((
                    "[Interface]", f"PrivateKey={lab.b64(client_private)}",
                    "Address=10.19.0.2/32" + (", fd00:ac::2/128" if dual else ""),
                    "MTU=1380", *(f"{key.upper()}={value}" for key, value in lab.AWG_HEADERS),
                    "[Peer]", f"PublicKey={lab.b64(peer_public)}", f"Endpoint={lab.OUTER}:{lab.PORT}",
                    "AllowedIPs=0.0.0.0/0" + (", ::/0" if dual else ""), "PersistentKeepalive=1", "",
                ))
                assert window.import_from_text(profile)
                targets[dual] = server_identity(window.server_manager.manual_servers[-1])

            for index, dual in enumerate((False, True, True), 1):
                assert fetch(lab.PEER_TUN_V4) is None and (not dual or fetch(lab.PEER_TUN_V6) is None)
                lab.receive_echo(lab.PHYSICAL_V6)
                started = time.monotonic()
                assert window.toggle_connection(True, target_identity=targets[dual])
                pump_until(lambda: manager.is_connected, 10, "Socksicle did not report a fresh AWG handshake.")
                app_timing.append(time.monotonic() - started)
                runtime = manager.engine._native
                stopped_control = runtime._socket
                assert stopped_control is not None and stopped_control.is_socket()
                handshake, *before = runtime.status()
                assert handshake > 0
                verified_http(lab.PEER_TUN_V4)
                lab.receive_echo(lab.PHYSICAL_V6, echo=False)
                if dual:
                    pump_until(lambda: fetch(lab.PEER_TUN_V6) == expected, 3, "IPv6 HTTP did not reach the tunnel.")
                    verified_http(lab.PEER_TUN_V6)
                if index == 3:
                    held = time.monotonic()
                    count = 180 if soak else 120
                    for _ in range(count):
                        verified_http(lab.PEER_TUN_V4)
                        QApplication.processEvents()
                        time.sleep(1 if soak else 0.15)
                    print(f"{count} sustained HTTP probes: {time.monotonic() - held:.2f}s; "
                          f"handshake advanced={runtime.status()[0] > handshake}", flush=True)
                    assert any(up > 0 and down > 0 for up, down in rates)
                after = runtime.status()[1:]
                assert all(new > old for old, new in zip(before, after, strict=True))
                if index == 3:
                    old_iface, old_control = runtime._interface, runtime._socket
                    old_rules = set(runtime._rules)
                    old_session = manager.engine.session
                    assert runtime._proc is not None
                    crashed_at = time.monotonic()
                    runtime._proc.kill()
                    runtime._proc.wait(timeout=3)
                    assert fetch(lab.PEER_TUN_V4) is None
                    pump_until(lambda: manager.is_connected and manager.engine.session > old_session,
                               12, "Socksicle did not reconnect after the isolated engine exited.")
                    verified_http(lab.PEER_TUN_V4)
                    new = manager.engine._native
                    assert old_iface not in snapshot()[0] and not runtime._rules
                    assert not (old_rules & set(new._rules)) and new.status()[0] > 0
                    assert not old_control.exists() and not old_control.is_symlink(), "SIGKILL left the old UAPI pathname"
                    stopped_control = new._socket
                    assert stopped_control is not None and stopped_control.is_socket()
                    print(f"Engine SIGKILL → fresh app session + HTTP: {time.monotonic() - crashed_at:.2f}s; "
                          f"stale private UAPI socket={old_control.exists()}", flush=True)

                window.toggle_connection(False)
                pump_until(lambda: not manager.is_connected and not manager.engine.is_running(),
                           7, "Socksicle did not stop the native engine.")
                assert QThreadPool.globalInstance().waitForDone(4000)
                assert snapshot() == baseline, "Lab links/routes/rules did not return to baseline"
                assert not stopped_control.exists() and not stopped_control.is_symlink(), "Stop left a UAPI pathname"
                assert fetch(lab.PEER_TUN_V4) is None and (not dual or fetch(lab.PEER_TUN_V6) is None), "HTTP after stop"
                lab.receive_echo(lab.PHYSICAL_V6)
                print(f"Cycle {index}: pre/post HTTP unavailable; 200 + exact marker, byte deltas "
                      f"rx={after[0] - before[0]}/tx={after[1] - before[1]}; "
                      f"IPv6 {'dual-stack works' if dual else 'IPv4-only'}; "
                      "underlay IPv6 blocked only while connected; clean routes/interfaces", flush=True)
            print(f"Total exact HTTP responses={len(requests)}, max={max(requests):.1f}ms; "
                  f"connect seconds={[round(elapsed, 2) for elapsed in app_timing]}; marker={marker}", flush=True)
            QApplication.instance().exit(0)
        except (OSError, RuntimeError, AssertionError, subprocess.SubprocessError) as error:
            print(f"App stability lab failed: {type(error).__name__}: {error}", file=sys.stderr, flush=True)
            QApplication.instance().exit(2)
        finally:
            manager.disconnect(preserve_kill_switch=True)
            window.hide()

    def fail_dialog(_parent, _title, message, *args, **kwargs):
        raise RuntimeError(f"Unexpected dialog in lab: {message}")

    def window_factory():
        window = original_window()
        QTimer.singleShot(0, lambda: exercise(window))
        return window

    MessageBox.warning = staticmethod(fail_dialog)
    entry.RoundedWindow = window_factory
    sys.argv[:] = ["socksicle-awg-http-lab"]
    entry.main(["--debug"])


def namespace_run(path: Path | None):
    prepare_namespace()
    if path is None:
        return preflight()
    NATIVE.write_bytes(pinned_binary(path))
    NATIVE.chmod(0o700)
    client_private, client_public = lab.keypair()
    peer_private, peer_public = lab.keypair()
    marker = "socksicle-awg-local-" + secrets.token_hex(8)
    private = LAB / "peer.json"
    private.touch(mode=0o600, exist_ok=False)
    private.write_text(json.dumps((peer_private.hex(), client_public.hex(), marker)))
    lab.ip("link", "set", "lo", "up")
    peer = subprocess.Popen(["/usr/bin/unshare", "--net", sys.executable, "-B", __file__, "--peer"],
                            text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    try:
        assert peer.stdout.readline().strip() == "peer namespace created"
        lab.ip("link", "add", "awgtestc", "type", "veth", "peer", "name", "awgtestp")
        lab.ip("link", "set", "awgtestp", "netns", str(peer.pid))
        lab.ip("link", "set", "dev", "awgtestc", "addrgenmode", "none")
        lab.ip("addr", "add", "192.0.2.2/30", "dev", "awgtestc")
        lab.ip("-6", "addr", "add", "2001:db8:40::2/64", "dev", "awgtestc", "nodad")
        lab.ip("link", "set", "awgtestc", "up")
        lab.ip("route", "add", "default", "via", lab.OUTER)
        peer.stdin.write("link in place\n")
        peer.stdin.flush()
        assert peer.stdout.readline().strip() == "peer ready"
        run_app(client_private, peer_public, marker)
    finally:
        peer.stdin.close()
        peer.wait(timeout=7)


def main():
    if not __debug__:
        raise RuntimeError("Run this lab without Python optimization.")
    if sys.argv[1:2] == ["--peer"]:
        return serve_peer()
    if sys.argv[1:2] == ["--namespace"]:
        return namespace_run(Path(sys.argv[2]) if len(sys.argv) > 2 else None)
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--preflight", action="store_true", help="Only test isolated TUN and veth creation")
    mode.add_argument("--artifact", type=Path, help="Local published Linux archive or exact extracted binary")
    parser.add_argument("--soak", action="store_true", help="Run 180 consecutive small probes at about 1 Hz")
    args = parser.parse_args()
    if os.geteuid() == 0:
        parser.error("Use a regular user; the lab gets root only inside its fresh user namespace.")
    source = [] if args.preflight else [str(args.artifact.absolute())]
    if source:
        pinned_binary(Path(source[0]))
    run_dev = Path("/run").stat().st_dev
    env = {
        "PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "QT_QPA_PLATFORM": "offscreen",
        "PYTHONDONTWRITEBYTECODE": "1", "AWG_TEST_HOST_NAMESPACES": json.dumps(lab.namespace_identity()),
        "AWG_TEST_HOST_RUN_DEV": f"{os.major(run_dev)}:{os.minor(run_dev)}",
        "AWG_TEST_HTTP_SOAK": "1" if args.soak else "0",
    }
    before = snapshot()
    result = subprocess.run(
        ["/usr/bin/unshare", "--user", "--map-root-user", "--mount", "--net", "--pid",
         "--mount-proc", "--fork", "--kill-child", "--", sys.executable, "-B", __file__,
         "--namespace", *source],
        env=env, timeout=280 if args.soak else 100, check=False,
    )
    if snapshot() != before:
        raise RuntimeError("The host network snapshot changed during the lab; inspect before rerunning.")
    print("Host link/route/rule snapshot unchanged.", flush=True)
    return result.returncode


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, tarfile.TarError, subprocess.SubprocessError) as error:
        raise SystemExit(f"AWG HTTP lab stopped: {type(error).__name__}: {error}") from None
