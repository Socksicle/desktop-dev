"""Process-level base-test contract; never start the actual application."""
import os
import subprocess
import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize(("candidate", "result"), [("", 0), ("999.999.999", 1)])
def test_base_test_exit_status_and_no_real_startup(tmp_path, candidate, result):
    appdata = tmp_path / "fake-profile"
    appdata.mkdir()
    marker = tmp_path / "ota-fixture"
    marker.mkdir()
    env = dict(os.environ, APPDATA=str(appdata), XDG_CONFIG_HOME=str(appdata),
               LOCALAPPDATA=str(appdata), QT_QPA_PLATFORM="offscreen",
               SOCKSICLE_BASE_TEST_DIR=str(marker), SOCKSICLE_BASE_TEST_NONCE="a"*32)
    checks = """
import socket
from unittest.mock import patch
from main import main
def forbidden(*args, **kwargs):
    raise AssertionError('normal startup must not happen during base test')
with patch('main.initialize', forbidden), patch('main.find_usable_backend', forbidden), \\
     patch('main.RoundedWindow', forbidden), patch.object(socket.socket, 'connect', forbidden), \\
     patch.object(socket, 'getaddrinfo', forbidden):
    main(__import__('sys').argv[1:])
"""
    args = [sys.executable, "-B", "-c", checks, "--base-test"]
    if candidate:
        args.append(candidate)
    proc = subprocess.run(args, cwd=Path(__file__).resolve().parents[1], env=env,
                          capture_output=True, timeout=20, check=False)
    assert proc.returncode == result, proc.stderr.decode(errors="replace")
    assert not list(appdata.iterdir())
    proof = marker / "base-test.ok"
    assert proof.exists() == (result == 0)
    if result == 0:
        assert proof.read_text().startswith("a"*32 + "/")
