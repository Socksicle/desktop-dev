"""Opt-in real traffic check: PYTHONPATH=. python tests/integration/killswitch_linux_netns.py

Uses two empty disposable network namespaces with only an isolated veth pair.
Requires Linux user namespaces, iproute2, nftables and /dev/net/tun.
"""
import errno
import fcntl
import json
import os
import selectors
import socket
import struct
import subprocess
import signal
import tempfile
import time
import sys
from pathlib import Path

from utils import killswitch_linux as ks

V4 = "192.0.2.2"
ALT = "192.0.2.3"
V6 = "2001:db8:23::2"
SO_MARK = 36


def ip(*args: str, prefix: tuple[str, ...] = ()):
    return subprocess.check_output([*prefix, "ip", *args], text=True, timeout=5)


def peer():
    print("namespace", flush=True)
    if sys.stdin.readline().strip() != "start":
        raise RuntimeError("Missing peer setup")
    with selectors.DefaultSelector() as selector:
        selector.register(sys.stdin, selectors.EVENT_READ)
        for host, port in [(V4, 8443), (ALT, 8443), (V4, 53), (V6, 53), (V6, 8443)]:
            family = socket.AF_INET6 if ":" in host else socket.AF_INET
            listener = socket.socket(family, socket.SOCK_DGRAM)
            listener.bind((host, port))
            selector.register(listener, selectors.EVENT_READ)
        print("ready", flush=True)
        while True:
            for key, _ in selector.select():
                if key.fileobj is sys.stdin:
                    return
                sock = key.fileobj
                data, address = sock.recvfrom(1024)
                sock.sendto(data, address)


def udp_socket(host: str, port: int, mark: int = 0):
    family = socket.AF_INET6 if ":" in host else socket.AF_INET
    conn = socket.socket(family, socket.SOCK_DGRAM)
    conn.settimeout(0.5)
    if mark:
        conn.setsockopt(socket.SOL_SOCKET, SO_MARK, mark)
    conn.connect((host, port))
    return conn


def assert_echo(conn: socket.socket, allowed: bool):
    try:
        conn.send(b"ks-traffic-check")
        actual = conn.recv(1024)
    except OSError as exc:
        if allowed or not isinstance(exc, TimeoutError) and exc.errno not in (errno.EPERM, errno.EACCES):
            raise
    else:
        assert allowed and actual == b"ks-traffic-check", "Unexpected direct network response"


def configure(source_ns: str, peer_process):
    # Never move a host link or operate in the caller's network namespace.
    local_net = os.readlink("/proc/self/ns/net")
    if (local_net == source_ns or [row["ifname"] for row in json.loads(ip("-j", "link", "show"))] != ["lo"]
            or json.loads(ip("-j", "route", "show")) or json.loads(ip("-6", "-j", "route", "show"))):
        raise RuntimeError("Client network namespace is not empty and isolated")
    peer_net = os.readlink(f"/proc/{peer_process.pid}/ns/net")
    peer_prefix = ("nsenter", "--net", f"--target={peer_process.pid}")
    if (peer_net in (source_ns, local_net)
            or [row["ifname"] for row in json.loads(ip("-j", "link", "show", prefix=peer_prefix))] != ["lo"]):
        raise RuntimeError("Peer network namespace is not empty and isolated")
    ip("link", "set", "lo", "up")
    ip("link", "add", "ks-client", "type", "veth", "peer", "name", "ks-peer")
    ip("link", "set", "ks-peer", "netns", str(peer_process.pid))
    ip("link", "set", "ks-client", "up")
    ip("addr", "add", "192.0.2.1/24", "dev", "ks-client")
    ip("-6", "addr", "add", "2001:db8:23::1/64", "dev", "ks-client", "nodad")
    ip("link", "set", "ks-peer", "up", prefix=peer_prefix)
    for address in (V4, ALT):
        ip("addr", "add", f"{address}/24", "dev", "ks-peer", prefix=peer_prefix)
    ip("-6", "addr", "add", f"{V6}/64", "dev", "ks-peer", "nodad", prefix=peer_prefix)


def assert_tunnel_process_loss():
    tun = ks.TUN_INTERFACE_NAME
    fd = os.open("/dev/net/tun", os.O_RDWR | os.O_CLOEXEC)
    try:
        fcntl.ioctl(fd, 0x400454CA, struct.pack("16sH22x", tun.encode(), 0x1001))
        ip("link", "set", tun, "up")
        ip("route", "add", f"{V4}/32", "dev", tun)
        ks.apply((ALT, 8443, "udp"), tunnel=True)
        with udp_socket(V4, 8443) as conn:
            conn.send(b"tunnel-only")
            with selectors.DefaultSelector() as selector:
                selector.register(fd, selectors.EVENT_READ)
                deadline = time.monotonic() + 1
                while selector.select(max(0, deadline - time.monotonic())):
                    if os.read(fd, 2048).endswith(b"tunnel-only"):
                        break
                    if time.monotonic() >= deadline:
                        raise AssertionError("Traffic did not reach the protected TUN")
                else:
                    raise AssertionError("Traffic did not reach the protected TUN")
    finally:
        os.close(fd)
    assert ks.present()
    with udp_socket(V4, 8443) as conn:
        assert_echo(conn, False)


def assert_traffic():
    with (udp_socket(V4, 8443) as ordinary, udp_socket(V4, 8443, ks.KILL_MARK) as endpoint,
          udp_socket(ALT, 8443, ks.KILL_MARK) as alternate, udp_socket(V6, 8443, ks.KILL_MARK) as v6_endpoint,
          udp_socket(V4, 53, ks.KILL_MARK) as dns4, udp_socket(V6, 53) as dns6):
        for conn in (ordinary, alternate, v6_endpoint, dns4, dns6):
            assert_echo(conn, True)
        ks.apply((V4, 8443, "udp"))
        assert_echo(endpoint, True)
        for conn in (ordinary, alternate, v6_endpoint, dns4, dns6):
            assert_echo(conn, False)
        ks.apply((ALT, 8443, "udp"))
        assert_echo(endpoint, False)
        assert_echo(alternate, True)
        ks.apply((V6, 8443, "udp"))
        assert_echo(alternate, False)
        assert_echo(v6_endpoint, True)
        assert_echo(dns6, False)
        assert_tunnel_process_loss()
        ks.remove()
        ks.remove()
        assert_echo(ordinary, True)
        assert_echo(dns6, True)
    print("PASS: verified IPv4/IPv6 endpoint scope, DNS, already-open flows, changes, TUN loss, cleanup")


def assert_application_crash():
    from utils.killswitch import KillSwitchManager

    with tempfile.TemporaryDirectory(prefix="socksicle-crash-") as runtime_dir:
        child = subprocess.run(
            [sys.executable, "-c",
             "import os, signal, sys; from pathlib import Path; "
             "from utils.killswitch import KillSwitchManager; "
             "g=KillSwitchManager(runtime_dir=Path(sys.argv[1])); g.arm(); "
             "os.kill(os.getpid(), signal.SIGKILL)", runtime_dir],
            timeout=10, check=False,
        )
        assert child.returncode == -signal.SIGKILL and ks.present()
        manager = KillSwitchManager(runtime_dir=Path(runtime_dir))
        manager.discover()
        assert manager.is_active
        with udp_socket(V4, 53) as dns4, udp_socket(V6, 53) as dns6:
            assert_echo(dns4, False)
            assert_echo(dns6, False)
            manager.recover()
            assert ks.present()
            assert_echo(dns4, False)
            assert_echo(dns6, False)
            manager.disable()
            assert not ks.present()
            assert_echo(dns4, True)
            assert_echo(dns6, True)
    print("PASS: abrupt application SIGKILL, OS guard persists, closed recovery, explicit release")


def run_client(source_ns: str):
    script = str(Path(__file__).resolve())
    with subprocess.Popen(["unshare", "--net", "--", sys.executable, script, "--peer"],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as process:
        try:
            assert process.stdout is not None and process.stdin is not None
            assert process.stdout.readline().strip() == "namespace"
            configure(source_ns, process)
            process.stdin.write("start\n")
            process.stdin.flush()
            assert process.stdout.readline().strip() == "ready"
            assert_traffic()
            assert_application_crash()
        finally:
            process.kill()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without Python optimization")
    if sys.argv[1:] == ["--peer"]:
        peer()
    elif len(sys.argv) == 3 and sys.argv[1] == "--client":
        run_client(sys.argv[2])
    elif len(sys.argv) == 1:
        subprocess.run(["unshare", "--user", "--map-root-user", "--net", "--",
                        sys.executable, __file__, "--client", os.readlink("/proc/self/ns/net")],
                       check=True, timeout=30)
    else:
        raise SystemExit("Run the script without arguments")
