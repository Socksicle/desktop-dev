"""Opt-in disposable Windows Hyper-V guest / isolated peer test; never a pytest."""
import concurrent.futures
import json
import os
from queue import Queue
from pathlib import Path
import socket
import subprocess
import sys
import threading
import uuid

HOSTS = ("192.0.2.20", "fd53:4f43:4b53::20")
GUESTS = ("192.0.2.10", "fd53:4f43:4b53::10")
ECHO = 5050
ACK = b"OK"


def sock(host, mode):
    s = socket.socket(socket.AF_INET6 if ":" in host else socket.AF_INET, mode)
    s.settimeout(1.0)
    return s


def peer():
    """Run on a disposable peer attached only to the same private switch."""
    seen = set()
    lock = threading.Lock()

    def record(data):
        with lock:
            if data.startswith(b"SEEN "):
                return b"1" if data[5:] in seen else b"0"
            seen.add(data)
        return ACK

    def udp(s):
        with s:
            while True:
                data, address = s.recvfrom(1024)
                s.sendto(record(data), address)

    def tcp(s):
        def connection(c):
            with c, c.makefile("rb") as stream:
                for line in stream:
                    c.sendall(record(line.rstrip(b"\n")))

        with s:
            s.listen()
            while True:
                c, _ = s.accept()
                threading.Thread(target=connection, args=(c,), daemon=True).start()

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        futures = []
        for host in HOSTS:
            for mode, port, handler in ((socket.SOCK_DGRAM, ECHO, udp),
                                        (socket.SOCK_DGRAM, 53, udp),
                                        (socket.SOCK_STREAM, ECHO, tcp)):
                s = sock(host, mode)
                s.settimeout(None)
                s.bind((host, port))
                futures.append(pool.submit(handler, s))
        print("Isolated peer ready", flush=True)
        for f in concurrent.futures.as_completed(futures):
            f.result()


def checked_powershell(code):
    exe = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    return subprocess.run([str(exe), "-NoProfile", "-NonInteractive", "-Command", code],
                          check=True, capture_output=True, timeout=15).stdout


def guard():
    if sys.platform != "win32" or os.environ.get("COMPUTERNAME") != "SOCKSICLE-WFP":
        raise RuntimeError("Run only inside the disposable SOCKSICLE-WFP Windows guest.")
    marker = Path(os.environ["SystemDrive"] + "\\") / "Socksicle-WFP-Disposable-Lab.txt"
    if marker.read_text(encoding="utf-8-sig").strip() != "HYPER-V-PRIVATE-SOCKSICLE-WFP-V1":
        raise RuntimeError("Missing or invalid explicit private-lab attestation.")
    details = json.loads(checked_powershell(r"""
$ErrorActionPreference = 'Stop'
$sys = Get-CimInstance Win32_ComputerSystem
$nics = @(Get-NetAdapter -IncludeHidden | Where-Object Status -eq Up)
$r = @(Get-NetRoute -PolicyStore ActiveStore | Where-Object DestinationPrefix -in '0.0.0.0/0','::/0')
$adapters = @($nics | ForEach-Object InterfaceIndex)
$addresses = @(Get-NetIPAddress | Where-Object InterfaceIndex -in $adapters)
$ipv6 = @(Get-NetIPInterface -AddressFamily IPv6 | Where-Object InterfaceIndex -in $adapters)
@{ HyperV = ($sys.Manufacturer -eq 'Microsoft Corporation' -and $sys.Model -eq 'Virtual Machine')
   NicCount = $nics.Count; Defaults = $r.Count
   V4 = @($addresses | Where-Object { $_.PrefixLength -eq 24 -and $_.PrefixOrigin -eq 'Manual' } | ForEach-Object IPAddress)
   V6 = @($addresses | Where-Object { $_.PrefixLength -eq 64 -and $_.PrefixOrigin -eq 'Manual' } | ForEach-Object IPAddress)
   DiscoveryDisabled = ($ipv6.Count -eq 1 -and $ipv6[0].RouterDiscovery -eq 'Disabled')
   Admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
} | ConvertTo-Json -Compress
"""))
    if (not details["HyperV"] or not details["Admin"] or not details["DiscoveryDisabled"] or
            details["NicCount"] != 1 or details["Defaults"] or
            details["V4"] != [GUESTS[0]] or details["V6"] != [GUESTS[1]]):
        raise RuntimeError(f"Refusing non-isolated or misconfigured VM: {details!r}")


def udp(host, port, data, existing=None):
    if existing is not None:
        existing.send(data)
        return existing.recv(64)
    with sock(host, socket.SOCK_DGRAM) as s:
        s.connect((host, port))
        s.send(data)
        return s.recv(64)


def wrong_exe(data):
    code = (
        "$ErrorActionPreference = 'Stop';"
        "$s = [Net.Sockets.UdpClient]::new(); $s.Client.ReceiveTimeout = 1000;"
        f"$s.Connect('{HOSTS[0]}', {ECHO});"
        f"$d = [Text.Encoding]::ASCII.GetBytes('{data.decode('ascii')}');"
        "try { $null = $s.Send($d, $d.Length);"
        "$remote = [Net.IPEndPoint]::new([Net.IPAddress]::Any, 0);"
        "$r = $s.Receive([ref]$remote); [Console]::Write([Text.Encoding]::ASCII.GetString($r)); }"
        "catch [Net.Sockets.SocketException] { [Console]::Write('BLOCKED') } finally { $s.Dispose() }"
    )
    return checked_powershell(code)


def dns_query():
    label = uuid.uuid4().hex.encode("ascii")
    return b"\x01\x02\x01\x00\x00\x01\x00\x00\x00\x00\x00\x00" + bytes([len(label)]) + label + b"\x04test\x00\x00\x01\x00\x01"


def token():
    return uuid.uuid4().hex.encode("ascii")


def expect_blocked(send):
    try:
        send()
    except OSError:
        return
    raise AssertionError("A forbidden flow received a peer response.")


def guest():
    guard()
    root = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(root))
    from utils import killswitch_windows as wfp
    if wfp.present():
        raise RuntimeError("The test will not alter existing WFP state.")

    existing_udp = sock(HOSTS[1], socket.SOCK_DGRAM)
    existing_tcp = sock(HOSTS[0], socket.SOCK_STREAM)
    child = None
    owns_policy = False
    try:
        existing_udp.connect((HOSTS[1], ECHO))
        existing_tcp.connect((HOSTS[0], ECHO))
        existing_tcp.sendall(token() + b"\n")
        assert existing_tcp.recv(64) == ACK
        assert udp(HOSTS[1], ECHO, token(), existing_udp) == ACK
        assert all(udp(host, 53, dns_query()) == ACK for host in HOSTS)
        assert wrong_exe(token()) == ACK
        child = subprocess.Popen(
            [sys.executable, "-c",
             "import sys; from utils.killswitch_windows import apply; "
             "apply((sys.argv[1], 5050, 'udp'), engine_path=sys.executable); print('ARMED', flush=True); input()",
             HOSTS[0]],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, cwd=root,
        )
        owns_policy = True
        ready = Queue()
        threading.Thread(target=lambda: ready.put(child.stdout.readline()), daemon=True).start()
        assert ready.get(timeout=15).strip() == b"ARMED"
        child.kill()
        child.communicate(timeout=5)
        assert child.returncode != 0 and wfp.present()
        for phase in ("after forced child termination", "after rejected replacement"):
            assert udp(HOSTS[0], ECHO, token()) == ACK
            bad = [token() for _ in range(3)] + [dns_query(), dns_query()]
            assert wrong_exe(bad[0]) == b"BLOCKED"
            expect_blocked(lambda: udp(HOSTS[1], ECHO, bad[1], existing_udp))

            def old_tcp():
                existing_tcp.sendall(bad[2] + b"\n")
                if not existing_tcp.recv(64):
                    raise ConnectionResetError('The pre-existing socket was closed')

            expect_blocked(old_tcp)
            for host, query in zip(HOSTS, bad[3:]):
                expect_blocked(lambda: udp(host, 53, query))
            assert all(udp(HOSTS[0], ECHO, b"SEEN " + data) == b"0" for data in bad), phase
            try:
                wfp.apply((HOSTS[1], ECHO, "udp"), engine_path=sys.executable, tunnel=True)
            except OSError:  # no TUN adapter exists in this isolated guest
                pass
            else:
                raise AssertionError("Unexpected TUN interface in the test guest.")
    finally:
        if child is not None and child.poll() is None:
            child.kill()
            child.wait(timeout=5)
        existing_tcp.close()
        existing_udp.close()
        if owns_policy:
            wfp.remove()
    assert not wfp.present()
    assert wrong_exe(token()) == ACK
    assert all(udp(host, 53, dns_query()) == ACK for host in HOSTS)
    print("PASS: IPv4/IPv6 baseline, DNS wire queries, existing streams, app scoping, persistence and recovery")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.flags.optimize:
        raise SystemExit("Use unoptimized Python with exactly: guest-private-hyperv or peer-private-hyperv")
    if sys.argv[1] == "guest-private-hyperv":
        guest()
    elif sys.argv[1] == "peer-private-hyperv":
        peer()
    else:
        raise SystemExit("Unknown mode")
