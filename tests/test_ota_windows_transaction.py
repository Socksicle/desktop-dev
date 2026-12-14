"""Benign end-to-end Windows OTA transaction using a tiny synthetic host."""
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

from utils.ota_apply import APPLY_SCRIPT


HOST = """
using System;
using System.IO;
using System.Threading;
public class SyntheticHost {
    public static int Main(string[] args) {
        if (args.Length != 0 && args[0] == "--parent") {
            for (int i = 0; i < 300; i += 1) {
                if (File.Exists("parent-exit")) return 0;
                Thread.Sleep(40);
            }
            return 7;
        }
        var state = File.ReadAllText("data/behavior.txt");
        if (args.Length != 0 && args[0] == "--base-test") {
            var dir = Environment.GetEnvironmentVariable("SOCKSICLE_BASE_TEST_DIR");
            File.WriteAllText(Path.Combine(dir, "candidate-started"), state);
            if (state == "timeout") Thread.Sleep(30000);
            if (state != "healthy") return 2;
            var nonce = Environment.GetEnvironmentVariable("SOCKSICLE_BASE_TEST_NONCE");
            File.WriteAllText(Path.Combine(dir, "base-test.ok"), nonce + "/" + args[1]);
            return 0;
        }
        File.WriteAllText("relaunched.txt", state);
        return 0;
    }
}
"""


def wait_for(predicate, seconds=15):
    until = time.monotonic() + seconds
    while time.monotonic() < until:
        if predicate():
            return True
        time.sleep(0.04)
    return False


@pytest.fixture
def windows_host(tmp_path):
    if sys.platform != "win32":
        pytest.skip("requires native Windows PowerShell")
    ps = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    if not ps.is_file():
        pytest.skip("Windows PowerShell is unavailable")
    exe_src = tmp_path / "Fixture.cs"
    exe_src.write_text(HOST, encoding="utf-8")
    app = tmp_path / "app"
    app.mkdir()
    exe = app / "Socksicle.exe"
    build = subprocess.run(
        [str(ps), "-NoProfile", "-NonInteractive", "-Command",
         "Add-Type -Path './Fixture.cs' -OutputAssembly './app/Socksicle.exe' -OutputType ConsoleApplication"],
        capture_output=True, cwd=tmp_path, timeout=30, check=False,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    if build.returncode:
        pytest.skip(f"Cannot compile isolated Windows fixture: {build.stderr.decode(errors='replace')}")
    return app, exe, ps


@pytest.mark.parametrize(("behavior", "bad_hash", "wait", "outcome"), [
    ("healthy", False, True, "success"),
    ("rejected", False, True, "rolled_back"),
    ("timeout", False, True, "rolled_back_timeout"),
    ("healthy", True, True, "rolled_back"),
    ("healthy", False, False, "shutdown_timeout"),
])
def test_windows_transaction_keeps_or_restores_correct_files(windows_host, tmp_path, behavior, bad_hash, wait, outcome):
    app, exe, ps = windows_host
    job = tmp_path / "ota-fixture"
    stage = job / "stage"
    stage.mkdir(parents=True)
    (app / "data").mkdir()
    (app / "data" / "behavior.txt").write_text("old", encoding="utf-8")
    names = {
        "data/behavior.txt": behavior,
        "pyproject.toml": 'version = "1.2.3"',
        "utils.cp311-win_amd64.pyd": "new module fixture",
        "ui.cp311-win_amd64.pyd": "other module fixture",
    }
    files = []
    for name, value in names.items():
        dest = stage / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(value, encoding="utf-8")
        digest = hashlib.sha256(dest.read_bytes()).hexdigest()
        files.append({"path": name, "sha256": "0"*64 if bad_hash and name.startswith("ui.") else digest})
    (job / "plan.json").write_text(json.dumps({"version": "1.2.3", "files": files}), encoding="utf-8")
    script = job / "apply.ps1"
    fixture_script = APPLY_SCRIPT.replace("WaitForExit(25000)", "WaitForExit(2000)").replace(
        "WaitForExit(60000)", "WaitForExit(2000)" if not wait else "WaitForExit(10000)"
    )
    script.write_text(fixture_script, encoding="utf-8-sig")
    parent = subprocess.Popen([str(exe), "--parent"], cwd=app, creationflags=subprocess.CREATE_NO_WINDOW)
    helper = subprocess.Popen(
        [str(ps), "-NoProfile", "-NonInteractive", "-File", str(script),
         "-Job", str(job), "-App", str(app), "-ParentId", str(parent.pid)],
        cwd=job, stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW,
    )
    try:
        assert wait_for(lambda: (job / "ready").exists() or helper.poll() is not None)
        if not (job / "ready").exists():
            _, err = helper.communicate(timeout=10)
            error = err.decode(errors="replace")
            if "PSSecurityException" in error or "running scripts is disabled" in error:
                pytest.skip("system execution policy did not allow the helper")
            pytest.fail(error)
        assert not (app / "pyproject.toml").exists()
        if wait:
            (app / "parent-exit").touch()
        out, err = helper.communicate(timeout=20)
        assert helper.returncode == 0, (out, err)
        result = json.loads((tmp_path / "last-result.json").read_text())
        assert result["status"] == outcome, (out, err)
        assert (job / "candidate-started").exists() == (wait and not bad_hash)
        actual = (app / "data" / "behavior.txt").read_text()
        assert actual == (behavior if outcome == "success" else "old")
        assert (app / "pyproject.toml").exists() == (outcome == "success")
        if wait:
            assert wait_for(lambda: (app / "relaunched.txt").exists())
            assert (app / "relaunched.txt").read_text() == actual
    finally:
        if parent.poll() is None:
            parent.kill()
        parent.wait(timeout=5)
        if helper.poll() is None:
            helper.kill()
            helper.wait(timeout=5)
