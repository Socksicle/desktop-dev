"""Opt-in native AmneziaWG lab. Run with an independently verified upstream binary."""
import argparse
import base64
import hashlib
import importlib.util
import errno
import ipaddress
import json
import os
from pathlib import Path
import re
import select
import socket
import subprocess
import sys
import time

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from utils.awg_profile import parse_awg_profile  # noqa: E402

runtime_spec = importlib.util.spec_from_file_location(
    "awg_linux_runtime", REPO / "utils" / "engines" / "awg_linux_runtime.py",
)
assert runtime_spec is not None and runtime_spec.loader is not None
lab = importlib.util.module_from_spec(runtime_spec)
runtime_spec.loader.exec_module(lab)

IP = "/usr/bin/ip"
PYTHON = sys.executable
AWG = Path("/run/lab-amneziawg-go")
CONFIG = Path("/run/lab-peer.json")
OUTER = "192.0.2.1"
PHYSICAL_V6 = "2001:db8:40::1"
PEER_TUN_V4 = "10.19.0.1"
PEER_TUN_V6 = "fd00:ac::1"
PORT = 51239
ECHO = 43828
AWG_HEADERS = (("h1", "5041"), ("h2", "5042"), ("h3", "5043"), ("h4", "5044"))
LAB_TOOLS = frozenset({Path(IP), Path("/usr/bin/python3"), AWG, Path("/var/run"),
                       Path("/run"), Path("/run/amneziawg")})


def call(*args, text=True, **kwargs):
    return subprocess.check_output(args, text=text, timeout=6, **kwargs)


def ip(*args):
    return call(IP, *args)


def namespace_identity():
    return tuple(os.readlink(f"/proc/self/ns/{kind}") for kind in ("user", "mnt", "net"))


def require_inherited_isolation(host_ids):
    uid_map = Path("/proc/self/uid_map").read_text().split()
    if len(uid_map) != 3 or uid_map[0] != "0" or uid_map[1] == "0" or uid_map[2] != "1":
        raise RuntimeError("The test expects namespace root mapped from one unprivileged user.")
    if os.geteuid() != 0 or any(
        current == outside for current, outside in zip(namespace_identity(), host_ids, strict=True)
    ):
        raise RuntimeError("The test requires disposable user, mount and network namespaces.")
    if {item["ifname"] for item in json.loads(ip("-j", "link", "show"))} != {"lo"}:
        raise RuntimeError("The test requires a fresh loopback-only network namespace.")


def require_private_run():
    mounts = Path("/proc/self/mountinfo").read_text().splitlines()
    if not any(
        fields[4] == "/run" and fields[fields.index("-") + 1] == "tmpfs"
        and fields[2] != os.environ.get("AWG_TEST_HOST_RUN_DEV")
        for fields in (line.split() for line in mounts)
    ):
        raise RuntimeError("The test requires an isolated /run tmpfs.")


def check_binary(path, expected):
    if path.is_symlink() or not path.is_file() or not re.fullmatch(r"[a-fA-F0-9]{64}", expected):
        raise RuntimeError("Supply the binary file and its independently verified SHA-256.")
    if path.stat().st_size > 32 * 1024 * 1024:
        raise RuntimeError("Unexpected AmneziaWG test binary size.")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
    if digest.hexdigest() != expected.lower():
        raise RuntimeError("Test binary SHA-256 did not match.")


def keypair():
    private = call("/usr/bin/openssl", "genpkey", "-algorithm", "X25519", "-outform", "DER", text=False)
    public = call("/usr/bin/openssl", "pkey", "-inform", "DER", "-pubout", "-outform", "DER",
                  text=False, input=private)
    assert private[:16] == bytes.fromhex("302e020100300506032b656e04220420")
    assert public[:12] == bytes.fromhex("302a300506032b656e032100")
    return private[-32:], public[-32:]


def b64(value):
    return base64.b64encode(value).decode()


def trust_vetted_namespace_paths(path, *, executable=True):
    assert path in LAB_TOOLS, path
    resolved = path.resolve(strict=True)
    if executable and (not resolved.is_file() or resolved.stat().st_mode & 0o022):
        raise OSError("Untrusted lab executable")
    return resolved


def wait_socket(name, process):
    path = Path("/run/amneziawg") / f"{name}.sock"
    for _ in range(120):
        if path.is_socket():
            return path
        assert process.poll() is None, "peer daemon exited early"
        time.sleep(0.025)
    raise RuntimeError("peer daemon did not open UAPI")


def peer():
    host_ids = json.loads(os.environ["AWG_TEST_HOST_NAMESPACES"])
    require_inherited_isolation(host_ids)
    require_private_run()
    if namespace_identity()[2] == os.environ.get("AWG_TEST_OUTER_NET"):
        raise RuntimeError("Peer network namespace was not created.")
    print("peer namespace created", flush=True)
    assert sys.stdin.readline() == "link in place\n"
    ip("link", "set", "lo", "up")
    ip("addr", "add", f"{OUTER}/30", "dev", "awgtestp")
    ip("-6", "addr", "add", f"{PHYSICAL_V6}/64", "dev", "awgtestp", "nodad")
    ip("link", "set", "awgtestp", "up")
    daemon = subprocess.Popen([str(AWG), "--foreground", "peerawg"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        private, client_public = json.loads(CONFIG.read_text())
        lines = [
            "set=1", f"private_key={private}", f"listen_port={PORT}",
            *[f"{key}={value}" for key, value in AWG_HEADERS],
            "replace_peers=true", f"public_key={client_public}", "replace_allowed_ips=true",
            "allowed_ip=10.19.0.2/32", "allowed_ip=fd00:ac::2/128",
        ]
        lab._uapi(wait_socket("peerawg", daemon), daemon.pid, ("\n".join(lines) + "\n\n").encode())
        ip("-4", "addr", "add", f"{PEER_TUN_V4}/32", "dev", "peerawg", "noprefixroute")
        ip("-6", "addr", "add", f"{PEER_TUN_V6}/128", "dev", "peerawg", "nodad", "noprefixroute")
        ip("link", "set", "peerawg", "up")
        ip("route", "add", "10.19.0.2/32", "dev", "peerawg")
        ip("-6", "route", "add", "fd00:ac::2/128", "dev", "peerawg")
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as via_v4, socket.socket(
            socket.AF_INET6, socket.SOCK_DGRAM
        ) as via_v6, socket.socket(socket.AF_INET6, socket.SOCK_DGRAM) as physical_v6:
            via_v4.bind((PEER_TUN_V4, ECHO))
            via_v6.bind((PEER_TUN_V6, ECHO))
            physical_v6.bind((PHYSICAL_V6, ECHO))
            print("peer ready", flush=True)
            while True:
                ready = select.select([sys.stdin, via_v4, via_v6, physical_v6], [], [], 12)[0]
                if not ready or sys.stdin in ready:
                    break
                for udp in ready:
                    data, sender = udp.recvfrom(1024)
                    udp.sendto(data, sender)
    finally:
        if daemon.poll() is None:
            daemon.terminate()
            daemon.wait(timeout=4)


def receive_echo(addr, *, echo=True):
    version = ipaddress.ip_address(addr).version
    with socket.socket(socket.AF_INET if version == 4 else socket.AF_INET6, socket.SOCK_DGRAM) as udp:
        udp.settimeout(1.5 if echo else 0.3)
        token = os.urandom(96)
        try:
            udp.sendto(token, (addr, ECHO))
        except OSError as error:
            if echo or error.errno not in (errno.ENETUNREACH, errno.EHOSTUNREACH, errno.EADDRNOTAVAIL):
                raise
            return
        try:
            result = udp.recv(128)
        except TimeoutError:
            if echo:
                raise
            return
        assert echo and result == token, "unexpected physical response or invalid tunnel traffic"


def start(bootstrap, expected):
    host_ids = json.loads(os.environ["AWG_TEST_HOST_NAMESPACES"])
    require_inherited_isolation(host_ids)
    call("/usr/bin/mount", "--make-rprivate", "/")
    call("/usr/bin/mount", "-t", "tmpfs", "-o", "mode=0755,nosuid,nodev", "tmpfs", "/run")
    require_private_run()
    os.environ["AWG_TEST_OUTER_NET"] = namespace_identity()[2]
    import shutil
    shutil.copyfile(bootstrap, AWG)
    check_binary(AWG, expected)
    AWG.chmod(0o700)
    lab._AWG_BINARY = AWG
    lab._trusted = trust_vetted_namespace_paths
    if lab.find_linux_awg_binary() != AWG:
        raise RuntimeError("The binary does not match the pinned official Go module.")
    CONFIG.touch(mode=0o600, exist_ok=False)
    client_private, client_public = keypair()
    peer_private, peer_public = keypair()
    CONFIG.write_text(json.dumps((peer_private.hex(), client_public.hex())))
    ip("link", "set", "lo", "up")
    peer_proc = subprocess.Popen(
        ["/usr/bin/unshare", "--net", PYTHON, "-B", __file__, "--peer"],
        text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
    )
    try:
        assert peer_proc.stdout.readline().strip() == "peer namespace created"
        ip("link", "add", "awgtestc", "type", "veth", "peer", "name", "awgtestp")
        ip("link", "set", "awgtestp", "netns", str(peer_proc.pid))
        ip("addr", "add", "192.0.2.2/30", "dev", "awgtestc")
        ip("-6", "addr", "add", "2001:db8:40::2/64", "dev", "awgtestc", "nodad")
        ip("link", "set", "awgtestc", "up")
        ip("route", "add", "default", "via", OUTER)
        peer_proc.stdin.write("link in place\n")
        peer_proc.stdin.flush()
        assert peer_proc.stdout.readline().strip() == "peer ready"
        receive_echo(PHYSICAL_V6)
        baseline = {family: ip("-j", family, "rule", "show") for family in ("-4", "-6")}
        interfaces = set()
        runtime = lab.PrivilegedLinuxAwgTunnel()
        for dual in (False, True):
            profile = parse_awg_profile("\n".join((
                "[Interface]", f"PrivateKey={b64(client_private)}",
                "Address=10.19.0.2/32" + (", fd00:ac::2/128" if dual else ""),
                "MTU=1380", *[f"{key.upper()}={value}" for key, value in AWG_HEADERS],
                "[Peer]", f"PublicKey={b64(peer_public)}", f"Endpoint={OUTER}:{PORT}",
                "AllowedIPs=0.0.0.0/0" + (", ::/0" if dual else ""),
                *(() if dual else ("PersistentKeepalive=1",)), "",
            )))
            runtime.start(profile)
            try:
                assert runtime.is_running()
                name = runtime._interface
                assert name not in interfaces
                interfaces.add(name)
                for version, addr in (("-4", "203.0.113.1"), ("-6", PHYSICAL_V6)):
                    assert json.loads(ip("-j", version, "route", "get", "fibmatch", addr))[0]["dev"] == name
                prior_handshake = runtime.status()[0] != 0
                receive_echo(PEER_TUN_V4)
                receive_echo(PHYSICAL_V6, echo=False)
                if dual:
                    receive_echo(PEER_TUN_V6)
                last, rx, tx = runtime.status()
                assert abs(time.time() - last) < 10 and rx > 0 and tx > 0
                print(f"{'dual-stack reconnect' if dual else 'IPv4-only'}: authenticated handshake, "
                      f"echo and counters rx={rx} tx={tx}; physical IPv6 echo blocked; "
                      f"keepalive={'off' if dual else '1s'}, handshake before app payload={prior_handshake}",
                      flush=True)
            finally:
                runtime.stop()
            assert not runtime.is_running()
            assert not Path("/sys/class/net", name).exists() or name not in {
                item["ifname"] for item in json.loads(ip("-j", "link", "show"))
            }
            assert baseline == {family: ip("-j", family, "rule", "show") for family in ("-4", "-6")}
            receive_echo(PHYSICAL_V6)
        print("cleanup: both initial policy tables restored and physical IPv6 echo works after disconnect",
              flush=True)
    finally:
        if peer_proc.stdin is not None:
            peer_proc.stdin.close()
        if peer_proc.poll() is None:
            peer_proc.wait(timeout=8)


def main():
    if not __debug__:
        raise RuntimeError("Run this lab without Python optimization.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path, help="Prebuilt official pinned amneziawg-go binary")
    parser.add_argument("--sha256", required=True, help="Independently verified SHA-256 of the binary")
    if sys.argv[1:2] == ["--peer"]:
        peer()
        return 0
    if sys.argv[1:2] == ["--namespace"]:
        args = parser.parse_args(sys.argv[2:])
        start(args.binary, args.sha256)
        return 0
    args = parser.parse_args()
    if os.geteuid() == 0:
        parser.error("run this lab unprivileged; it maps root only inside a user namespace")
    args.binary = args.binary.absolute()
    check_binary(args.binary, args.sha256)
    host = Path("/run").stat().st_dev
    environment = dict(
        os.environ, AWG_TEST_HOST_NAMESPACES=json.dumps(namespace_identity()),
        AWG_TEST_HOST_RUN_DEV=f"{os.major(host)}:{os.minor(host)}",
    )
    command = [
        "/usr/bin/unshare", "--user", "--map-root-user", "--mount", "--net", "--fork",
        "--kill-child", "--", PYTHON, "-B", __file__, "--namespace",
        str(args.binary), "--sha256", args.sha256,
    ]
    completed = subprocess.run(command, env=environment, timeout=50, check=False)
    return completed.returncode


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        # Keep configurations and test key material out of diagnostics.
        raise SystemExit(f"AWG lab could not complete: {type(error).__name__}: {error}") from None
