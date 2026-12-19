"""Resolve only the physical proxy hop without using the system resolver."""
import http.client
import ipaddress
import json
import re
import socket
import ssl
import sys
import time

_DOH_NAME = "cloudflare-dns.com"
BOOTSTRAP_IP = "1.1.1.1"
_MAX_REPLY = 32768
_LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\Z")


def endpoint_literal(host: str) -> str | None:
    try:
        addr = ipaddress.ip_address(host)
    except ValueError:
        return None
    if (addr.is_unspecified or addr.is_loopback or addr.is_multicast or addr.is_link_local
            or (isinstance(addr, ipaddress.IPv6Address) and (addr.ipv4_mapped or addr.scope_id))
            or str(addr) == "255.255.255.255"):
        raise ValueError("The physical proxy must have a unicast address")
    return str(addr)


def _hostname(host: str) -> str:
    try:
        name = host.removesuffix(".").encode("idna").decode("ascii").lower()
    except UnicodeError as exc:
        raise ValueError("Invalid proxy hostname") from exc
    labels = name.split(".")
    if (len(name) > 253 or len(labels) < 2 or not all(_LABEL.fullmatch(label) for label in labels)
            or name.endswith((".localhost", ".local", ".home.arpa")) or labels[-1].isdigit()):
        raise ValueError("Use a public proxy hostname or an explicit IP address")
    return name


def _query(name: str, rrtype: int, deadline: float) -> dict:
    def remaining() -> float:
        timeout = deadline - time.monotonic()
        if timeout <= 0:
            raise TimeoutError("Proxy bootstrap DNS timed out")
        return timeout

    ctx = ssl.create_default_context()
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as raw:
        raw.settimeout(remaining())
        if sys.platform.startswith("linux"):
            from .killswitch_linux import BOOTSTRAP_MARK
            raw.setsockopt(socket.SOL_SOCKET, socket.SO_MARK, BOOTSTRAP_MARK)
        # Numeric peer (no getaddrinfo), verified TLS name and no ambient proxy/redirects.
        raw.connect((BOOTSTRAP_IP, 443))
        with ctx.wrap_socket(raw, server_hostname=_DOH_NAME) as tls:
            tls.settimeout(remaining())
            request = (f"GET /dns-query?name={name}&type={rrtype} HTTP/1.1\r\n"
                       f"Host: {_DOH_NAME}\r\nAccept: application/dns-json\r\nConnection: close\r\n\r\n")
            tls.sendall(request.encode("ascii"))
            with http.client.HTTPResponse(tls) as response:
                response.begin()
                mime = response.getheader("Content-Type", "").partition(";")[0].strip().lower()
                if response.status != 200 or mime != "application/dns-json":
                    raise ValueError("Proxy bootstrap DNS returned an unexpected response")
                body = response.read(_MAX_REPLY + 1)
    if len(body) > _MAX_REPLY:
        raise ValueError("Proxy bootstrap DNS reply is too large")
    result = json.loads(body)
    if not isinstance(result, dict):
        raise ValueError("Invalid proxy bootstrap DNS reply")
    return result


def _answer(name: str, rrtype: int, data: dict) -> str | None:
    if data.get("Status") != 0 or data.get("TC") is not False:
        raise ValueError("Proxy bootstrap DNS failed")
    questions = data.get("Question")
    if (not isinstance(questions, list) or len(questions) != 1 or not isinstance(questions[0], dict)
            or str(questions[0].get("name")).rstrip(".").lower() != name
            or questions[0].get("type") != rrtype):
        raise ValueError("Proxy bootstrap DNS returned a different question")
    records = data.get("Answer", [])
    if not isinstance(records, list) or len(records) > 128 or not all(isinstance(rr, dict) for rr in records):
        raise ValueError("Invalid proxy bootstrap DNS answer")
    visited: set[str] = set()
    for _ in range(16):
        if name in visited:
            break
        visited.add(name)
        matching = [rr for rr in records if str(rr.get("name")).rstrip(".").lower() == name]
        target = next((rr.get("data") for rr in matching if rr.get("type") == 5), None)
        if isinstance(target, str):
            name = _hostname(target)
            continue
        for record in matching:
            if record.get("type") == rrtype:
                addr = ipaddress.ip_address(str(record.get("data")))
                if (addr.version != (4 if rrtype == 1 else 6) or not addr.is_global
                        or endpoint_literal(str(addr)) is None):
                    raise ValueError("Unsafe DNS answer; enter the intended private IP explicitly")
                return str(addr)
        return None
    raise ValueError("Invalid proxy bootstrap DNS alias chain")


def resolve_endpoint(host: str) -> str:
    name = _hostname(host)
    deadline = time.monotonic() + 8
    for rrtype in (1, 28):
        try:
            result = _answer(name, rrtype, _query(name, rrtype, deadline))
        except (http.client.HTTPException, RecursionError, UnicodeError) as exc:
            raise ValueError("Invalid proxy bootstrap DNS response") from exc
        if result is not None:
            return result
    raise ValueError("No usable IP address for the proxy endpoint")
