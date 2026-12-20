"""Drive the stock AmneziaWG 3.1.0 MSI's Wintun tunnel service."""
from __future__ import annotations

import ctypes
import hashlib
import ipaddress
import os
import stat
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from utils.awg_profile import AwgProfile

_TUNNEL = "SocksicleAwgBeta"
_SERVICE = f"AmneziaWGTunnel${_TUNNEL}"
# Extracted without running amneziawg-amd64-3.1.0.msi; upstream release SHA-256:
# a1b48ea8699cd347832a3691d832004574ef8ad65bcf887611ac8acb99b7de8b
_PINNED_MSI_FILES = (
    "ba446f6e1a4093e43a65d6ff45f4b8c7b6485dc419327eedaa1a218549740e3a",
    "272badace73caeb26dc42656f318b3eb7f10028c2f76faad1f52d6fe1e0ced12",
    "e5da8447dc2c320edc0fc52fa01885c103de8c118481f683643cacc3220dafce",
)
_ADMIN_SID = "S-1-5-32-544"
_SYSTEM_SID = "S-1-5-18"
_TRUSTED_INSTALLER_SID = "S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464"


def _program_files() -> Path:
    if sys.platform != "win32":
        raise OSError("The native AWG tunnel service requires Windows")
    folder = ctypes.create_unicode_buffer(260)
    if ctypes.windll.shell32.SHGetFolderPathW(None, 0x26, None, 0, folder) != 0:
        raise OSError("Unable to find Windows Program Files")
    return Path(folder.value)


def _system_directory() -> Path:
    if sys.platform != "win32":
        raise OSError("The native AWG tunnel service requires Windows")
    folder = ctypes.create_unicode_buffer(260)
    count = ctypes.windll.kernel32.GetSystemDirectoryW(folder, len(folder))
    if not 0 < count < len(folder):
        raise OSError("Unable to find the Windows system directory")
    return Path(folder.value)


def _run(executable: Path, args: list[str], *, env: dict[str, str] | None = None,
         timeout: float = 10) -> subprocess.CompletedProcess[bytes]:
    if sys.platform != "win32":
        raise OSError("The native AWG tunnel service requires Windows")
    system = _system_directory()
    child_env = os.environ.copy()
    child_env["PATH"] = str(system)
    child_env["PSModulePath"] = str(system / "WindowsPowerShell" / "v1.0" / "Modules")
    if env:
        child_env.update(env)
    try:
        return subprocess.run(
            [str(executable), *args], cwd=system, env=child_env, capture_output=True,
            creationflags=subprocess.CREATE_NO_WINDOW, timeout=timeout, check=False,
        )
    except subprocess.TimeoutExpired:
        raise OSError(f"{executable.name} timed out") from None


def _powershell(script: str, **values: str) -> subprocess.CompletedProcess[bytes]:
    executable = _system_directory() / "WindowsPowerShell" / "v1.0" / "powershell.exe"
    return _run(executable, ["-NoLogo", "-NoProfile", "-NonInteractive", "-Command",
                             "$ErrorActionPreference = 'Stop'; " + script],
                env={f"SOCKSICLE_AWG_{key}": value for key, value in values.items()}, timeout=20)


def _check_path_security(path: Path, *, config_folder: bool = False, tree: bool = False) -> None:
    result = _powershell(
        """
        $paths = [System.Collections.Generic.Queue[string]]::new()
        $paths.Enqueue($env:SOCKSICLE_AWG_PATH)
        $sidType = [System.Security.Principal.SecurityIdentifier]
        $trusted = $env:SOCKSICLE_AWG_TRUSTED.Split(',')
        $seen = 0
        while ($paths.Count -gt 0) {
            if (++$seen -gt 4096) { exit 1 }
            $entry = Get-Item -LiteralPath ($paths.Dequeue()) -Force
            if ($entry.Attributes -band [System.IO.FileAttributes]::ReparsePoint) { exit 1 }
            $acl = Get-Acl -LiteralPath $entry.FullName
            if ($acl.GetOwner($sidType).Value -notin $trusted) { exit 1 }
            if ($env:SOCKSICLE_AWG_PRIVATE -eq '1' -and !$acl.AreAccessRulesProtected) { exit 1 }
            $allowed = @()
            foreach ($rule in $acl.GetAccessRules($true, $true, $sidType)) {
                if ($rule.AccessControlType -ne 'Allow') { continue }
                if ($rule.PropagationFlags -band [System.Security.AccessControl.PropagationFlags]::InheritOnly) { continue }
                $sid = $rule.IdentityReference.Value
                if ($sid -notin $trusted) {
                    if ($env:SOCKSICLE_AWG_PRIVATE -eq '1' -or ([int]$rule.FileSystemRights -band 0xD0156)) { exit 1 }
                } elseif (($rule.FileSystemRights -band [System.Security.AccessControl.FileSystemRights]::FullControl)
                            -eq [System.Security.AccessControl.FileSystemRights]::FullControl) {
                    $allowed += $sid
                }
            }
            if ($env:SOCKSICLE_AWG_PRIVATE -eq '1' -and
                ($trusted[0] -notin $allowed -or $trusted[1] -notin $allowed)) { exit 1 }
            if ($env:SOCKSICLE_AWG_TREE -eq '1' -and $entry.PSIsContainer) {
                foreach ($child in (Get-ChildItem -LiteralPath $entry.FullName -Force)) {
                    $paths.Enqueue($child.FullName)
                }
            }
        }
        """,
        PATH=str(path), TREE="1" if tree else "0",
        PRIVATE="1" if config_folder else "0",
        TRUSTED=",".join((_SYSTEM_SID, _ADMIN_SID) if config_folder
                         else (_SYSTEM_SID, _ADMIN_SID, _TRUSTED_INSTALLER_SID)),
    )
    if result.returncode:
        raise PermissionError("The Windows AmneziaWG or Socksicle installation ACL is not trusted")


def check_host_installation() -> None:
    """Never elevate or run a service from a per-user or source checkout."""
    if sys.platform != "win32":
        raise RuntimeError("The native AWG tunnel service requires Windows")
    executable = Path(sys.executable)
    if executable != _program_files() / "Socksicle" / "Socksicle.exe":
        raise RuntimeError("AmneziaWG Beta requires an all-users Socksicle installation under Program Files")
    _check_path_security(executable.parent, tree=True)
    if not ctypes.windll.shell32.IsUserAnAdmin():
        raise PermissionError("Windows AmneziaWG Beta requires an administrator session")


def find_binary() -> Path | None:
    if sys.platform != "win32":
        return None
    candidate = _program_files() / "AmneziaWG" / "amneziawg.exe"
    return candidate if candidate.is_file() else None


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def check_usable(binary: Path) -> None:
    if binary != _program_files() / "AmneziaWG" / "amneziawg.exe":
        raise RuntimeError("Install AmneziaWG for Windows 3.1.0 in the default Program Files directory")
    files = (binary, binary.with_name("awg.exe"), binary.with_name("wintun.dll"))
    for path in (binary.parent.parent, binary.parent, *files):
        if getattr(path.lstat(), "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise RuntimeError("AmneziaWG must not be installed under a Windows reparse point")
    for path in (binary.parent, *files):
        _check_path_security(path)
    if tuple(_file_sha256(path) for path in files) != _PINNED_MSI_FILES:
        raise RuntimeError("The installed AmneziaWG files do not match the official x64 3.1.0 MSI")


def _set_admin_owner(path: Path) -> None:
    result = _run(_system_directory() / "icacls.exe", [
        str(path), "/setowner", f"*{_ADMIN_SID}",
    ])
    if result.returncode:
        raise OSError("Could not assign Administrators ownership to the tunnel configuration")


def _make_config_dir() -> Path:
    directory = Path(tempfile.mkdtemp(prefix="SocksicleAwg-", dir=_program_files()))
    try:
        _set_admin_owner(directory)
        result = _run(_system_directory() / "icacls.exe", [
            str(directory), "/inheritance:r", "/grant:r",
            f"*{_ADMIN_SID}:(OI)(CI)F", f"*{_SYSTEM_SID}:(OI)(CI)F",
        ])
        if result.returncode:
            raise OSError("Could not restrict the tunnel configuration directory")
        _check_path_security(directory, config_folder=True)
    except OSError:
        directory.rmdir()
        raise
    return directory


def _sc(command: str, *args: str) -> int:
    return _run(_system_directory() / "sc.exe", [command, _SERVICE, *args]).returncode


def _registered_image() -> str | None:
    if sys.platform != "win32":
        raise OSError("The native AWG tunnel service requires Windows")
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, rf"SYSTEM\CurrentControlSet\Services\{_SERVICE}") as key:
            image, _kind = winreg.QueryValueEx(key, "ImagePath")
    except FileNotFoundError:
        return None
    if not isinstance(image, str):
        raise OSError("Unexpected AmneziaWG service image format")
    return image


def _wait_state(state: str) -> None:
    result = _powershell(
        """
        $svc = [System.ServiceProcess.ServiceController]::new($env:SOCKSICLE_AWG_SERVICE)
        $svc.WaitForStatus($env:SOCKSICLE_AWG_STATE, [TimeSpan]::FromSeconds(10))
        """,
        SERVICE=_SERVICE, STATE=state,
    )
    if result.returncode:
        raise RuntimeError(f"AmneziaWG tunnel service did not reach {state}")


def _running() -> bool:
    if sys.platform != "win32":
        raise OSError("The native AWG tunnel service requires Windows")
    from ctypes import wintypes

    scm = ctypes.WinDLL(str(_system_directory() / "advapi32.dll"), use_last_error=True)
    scm.OpenSCManagerW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD]
    scm.OpenSCManagerW.restype = wintypes.HANDLE
    scm.OpenServiceW.argtypes = [wintypes.HANDLE, wintypes.LPCWSTR, wintypes.DWORD]
    scm.OpenServiceW.restype = wintypes.HANDLE
    scm.CloseServiceHandle.argtypes = [wintypes.HANDLE]
    scm.CloseServiceHandle.restype = wintypes.BOOL
    status_words = wintypes.DWORD * 7
    scm.QueryServiceStatus.argtypes = [wintypes.HANDLE, ctypes.POINTER(status_words)]
    scm.QueryServiceStatus.restype = wintypes.BOOL
    manager = scm.OpenSCManagerW(None, None, 1)  # SC_MANAGER_CONNECT
    if not manager:
        return False
    try:
        service = scm.OpenServiceW(manager, _SERVICE, 4)  # SERVICE_QUERY_STATUS
        if not service:
            return False
        try:
            status = status_words()
            return bool(scm.QueryServiceStatus(service, ctypes.byref(status))) and status[1] == 4  # SERVICE_RUNNING
        finally:
            scm.CloseServiceHandle(service)
    finally:
        scm.CloseServiceHandle(manager)


def _stats(awg: Path, query: str, fields: int) -> tuple[int, ...]:
    output = _run(awg, ["show", _TUNNEL, query], timeout=3)
    if output.returncode or len(output.stdout) > 1024:
        raise RuntimeError("Cannot read AmneziaWG tunnel counters")
    parts = output.stdout.split()
    if (len(parts) != fields + 1 or len(parts[0]) != 44
            or any(not part.isdigit() or len(part) > 20 for part in parts[1:])):
        raise RuntimeError("Unexpected AmneziaWG tunnel counters")
    values = tuple(int(part) for part in parts[1:])
    if any(value > 2**64 - 1 for value in values):
        raise RuntimeError("Unexpected AmneziaWG tunnel counters")
    return values


def _windows_full_tunnel(profile: AwgProfile) -> bool:
    routes = {str(ipaddress.ip_network(value)) for value in profile.allowed_ips}
    families = {ipaddress.ip_interface(value).version for value in profile.addresses}
    dns_families = {ipaddress.ip_address(value).version for value in profile.dns}
    if not dns_families.issubset(families):
        return False
    # The pinned service enables both families' WFP blocks for a single peer with a /0.
    if families == {4}:
        return routes in ({"0.0.0.0/0"}, {"0.0.0.0/0", "::/0"})
    return families == {4, 6} and routes == {"0.0.0.0/0", "::/0"}


class WindowsAwgTunnel:
    def __init__(self) -> None:
        self._binary: Path | None = None
        self._config: Path | None = None
        self._image: str | None = None

    def start(self, profile: AwgProfile) -> None:
        if not _windows_full_tunnel(profile):
            raise ValueError("AmneziaWG Beta on Windows requires a full IPv4 or dual-stack profile with matching DNS")
        binary = find_binary()
        if binary is None:
            raise RuntimeError("Install the official AmneziaWG for Windows 3.1.0 MSI")
        check_host_installation()
        check_usable(binary)
        if self._config is not None or _registered_image() is not None:
            raise RuntimeError("The Socksicle AmneziaWG Beta service already exists; it must be removed before reconnecting")

        self._binary = binary
        self._config = _make_config_dir() / f"{_TUNNEL}.conf"
        try:
            self._config.touch(exist_ok=False)
            _set_admin_owner(self._config)
            _check_path_security(self._config)
            with self._config.open("w", encoding="utf-8", newline="\n") as config:
                config.write(profile.to_conf())
            image = f'"{binary}" /tunnelservice "{self._config}"'
            self._image = image
            if _sc("create", "binPath=", image, "type=", "own", "start=", "demand",
                   "DisplayName=", "Socksicle AmneziaWG Beta"):
                if _registered_image() != image:
                    self._image = None
                raise RuntimeError("Cannot create the AmneziaWG service")
            if _sc("start"):
                raise RuntimeError("Cannot start the AmneziaWG tunnel service")
            _wait_state("Running")
            self.status()
            # The demand-start service already loaded the profile into memory.
            self._config.unlink()
        except (OSError, ValueError, RuntimeError):
            try:
                self.stop()
            except (OSError, RuntimeError):
                raise RuntimeError("AmneziaWG startup failed and the service could not be cleaned up") from None
            raise

    def stop(self) -> None:
        if self._image is not None:
            registered = _registered_image()
            if registered is not None and registered != self._image:
                raise RuntimeError("Refusing to remove an unrecognized AmneziaWG service")
            if registered is not None:
                if _sc("stop") not in (0, 1062):
                    raise RuntimeError("Cannot stop the AmneziaWG tunnel service")
                _wait_state("Stopped")
                if _sc("delete"):
                    raise RuntimeError("Cannot remove the AmneziaWG tunnel service")
            self._image = None
        if self._config is not None:
            self._config.unlink(missing_ok=True)
            self._config.parent.rmdir()
            self._config = None
        self._binary = None

    def is_running(self) -> bool:
        return self._image is not None and _registered_image() == self._image and _running()

    def status(self) -> tuple[int, int, int]:
        if self._image is None or self._binary is None or _registered_image() != self._image:
            raise RuntimeError("AmneziaWG tunnel service is not running")
        awg = self._binary.with_name("awg.exe")
        handshake, = _stats(awg, "latest-handshakes", 1)
        received, sent = _stats(awg, "transfer", 2)
        return handshake, received, sent
