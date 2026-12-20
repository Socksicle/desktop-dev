"""Client for the separately installed Linux AmneziaWG privilege helper."""
from __future__ import annotations

import json
import logging
import os
from pathlib import Path
import select
import subprocess
import threading
import time
from typing import TYPE_CHECKING

from .awg_linux_runtime import (
    AWG_GO_VERSION as AWG_GO_VERSION,
    LINUX_AWG_CLEANUP_FAILED,
    LINUX_AWG_HELPER_ABI,
    LinuxAwgError as LinuxAwgError,
    _system_tool,
    _trusted,
    find_linux_awg_binary as find_linux_awg_binary,
)

if TYPE_CHECKING:
    from utils.awg_profile import AwgProfile

_HELPER = Path("/usr/lib/socksicle/awg-linux-helper")
_LIMIT = 1024
log = logging.getLogger(__name__)


def check_linux_awg_usable() -> Path:
    binary = find_linux_awg_binary()
    if binary is None:
        raise LinuxAwgError(f"Trusted AmneziaWG Go {AWG_GO_VERSION} system package is missing.")
    try:
        _trusted(_HELPER)
    except OSError:
        raise LinuxAwgError("The trusted Linux AWG privilege helper is not installed.") from None
    _system_tool("pkexec")
    return binary


def _reply(output, timeout: int) -> dict:
    deadline = time.monotonic() + timeout
    data = bytearray()
    while b"\n" not in data:
        remaining = deadline - time.monotonic()
        if remaining <= 0 or not select.select([output], [], [], remaining)[0]:
            raise LinuxAwgError("Linux AWG authorization or helper response timed out.")
        chunk = os.read(output.fileno(), _LIMIT)
        if not chunk:
            raise LinuxAwgError("Linux AWG helper exited or authorization was declined.")
        data.extend(chunk)
        if len(data) > _LIMIT:
            raise LinuxAwgError("Linux AWG helper sent an invalid response.")
    try:
        reply = json.loads(data)
    except ValueError:
        raise LinuxAwgError("Linux AWG helper sent an invalid response.") from None
    if not isinstance(reply, dict):
        raise LinuxAwgError("Linux AWG helper sent an invalid response.")
    if reply.get("ok") is not True:
        reason = reply.get("error")
        raise LinuxAwgError(reason if isinstance(reason, str) else "Linux AWG helper failed.")
    return reply


class LinuxAwgTunnel:
    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._helper: subprocess.Popen | None = None
        self._start_requested = False
        self._cleanup_failed = False

    def _request(self, request: dict, timeout: int) -> dict:
        if self._helper is None or self._helper.stdin is None or self._helper.stdout is None:
            raise LinuxAwgError("Linux AWG helper is not running.")
        try:
            self._helper.stdin.write(json.dumps(request).encode() + b"\n")
            self._helper.stdin.flush()
            return _reply(self._helper.stdout, timeout)
        except OSError:
            raise LinuxAwgError("Linux AWG helper connection failed.") from None

    def start(self, profile: AwgProfile) -> None:
        with self._lock:
            self.stop()
            check_linux_awg_usable()
            pkexec = _system_tool("pkexec")
            try:
                self._helper = subprocess.Popen(
                    [str(pkexec), "--disable-internal-agent", str(_HELPER)],
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                    cwd="/",
                )
            except OSError:
                raise LinuxAwgError("Linux AWG could not request desktop authorization.") from None
            try:
                if self._helper.stdout is None:
                    raise LinuxAwgError("Linux AWG privilege helper did not initialize.")
                abi = _reply(self._helper.stdout, 60).get("abi")
                if type(abi) is not int or abi != LINUX_AWG_HELPER_ABI:
                    raise LinuxAwgError("Reinstall the Linux AWG privilege helper for this Socksicle version.")
                config = profile.to_conf()
                self._start_requested = True
                self._request({"start": config}, 45)
            except LinuxAwgError:
                try:
                    self.stop()
                except LinuxAwgError:
                    log.warning("Linux AWG helper did not exit cleanly after startup failure")
                raise

    def status(self) -> tuple[int, int, int]:
        with self._lock:
            values = self._request({"status": True}, 4).get("stats")
            if (
                not isinstance(values, list) or len(values) != 3
                or any(type(value) is not int or value < 0 for value in values)
            ):
                raise LinuxAwgError("Invalid Linux AWG peer statistics.")
            return values[0], values[1], values[2]

    def is_running(self) -> bool:
        with self._lock:
            return self._helper is not None and self._helper.poll() is None

    def stop(self) -> None:
        with self._lock:
            if self._cleanup_failed:
                raise LinuxAwgError("Linux AWG helper reported a cleanup error.")
            if self._helper is None:
                return
            if self._helper.stdin is not None:
                try:
                    self._helper.stdin.close()
                except BrokenPipeError:
                    pass
            try:
                self._helper.wait(timeout=12)
            except subprocess.TimeoutExpired:
                raise LinuxAwgError("Linux AWG helper did not finish cleanup.") from None
            if self._helper.stdout is not None:
                self._helper.stdout.close()
            returncode = self._helper.returncode
            self._helper = None
            self._cleanup_failed = returncode == LINUX_AWG_CLEANUP_FAILED or (
                returncode != 0 and self._start_requested
            )
            self._start_requested = False
            if self._cleanup_failed:
                raise LinuxAwgError("Linux AWG helper reported a cleanup error.")
