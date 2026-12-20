"""Linux-only updates for installer-managed source and portable AppImage installs.

GitHub HTTPS metadata is the release authority here, not a maintainer signature.
An update can be staged without changing the running installation.
"""

from __future__ import annotations

import errno
import json
import logging
import os
import re
import select
import signal
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from utils.ota_manifest import SHA256, exact_version, sha256_file
from utils.ota_transfer import download_archive
from utils.platform_utils import get_app_dir, get_config_dir, get_real_app_version, is_admin, is_frozen, is_linux
from utils.updater import (
    ReleaseAsset,
    ReleaseInfo,
    _is_official_asset,
    _open_github_url,
    get_releases_base_url,
    is_newer_version,
    release_checksum,
)

log = logging.getLogger(__name__)
_JOB = re.compile(r"ota-[a-zA-Z0-9_]+")
_SOURCE_CHANNEL = "stable"
_IMAGE_LIMIT = 512 * 1024 * 1024
Progress = Callable[[int, int], None]


class NoDelta(RuntimeError):
    """The small transfer is unavailable; a full download needs its own click."""


@dataclass(frozen=True)
class LinuxTarget:
    kind: str
    path: Path
    edition: str = "standard"
    channel: str = "stable"


def _data_dir() -> Path:
    base = Path(os.environ.get("XDG_DATA_HOME", ""))
    return (base if base.is_absolute() else Path.home() / ".local/share") / "socksicle"


def _source_slot(data: Path) -> Path:
    pointer = data / "active-source"
    if not pointer.is_symlink():
        raise ValueError("This source install must be migrated with the official installer")
    slot = pointer.resolve(strict=True)
    if slot.parent != (data / "ota-source").resolve() or not _JOB.fullmatch(slot.name):
        raise ValueError("Invalid managed source location")
    return slot


def _image_header(path: Path) -> bool:
    with path.open("rb") as file:
        header = file.read(20)
    return (header[:6] == b"\x7fELF\x02\x01" and header[8:11] == b"AI\x02"
            and header[18:20] == b"\x3e\x00")


def _image_target(app_dir: Path) -> LinuxTarget | None:
    raw = os.environ.get("APPIMAGE")
    if not raw or not Path(raw).is_absolute():
        return None
    image = Path(raw).resolve(strict=True)
    inode = image.stat()
    if not stat.S_ISREG(inode.st_mode) or inode.st_uid != os.geteuid() or not _image_header(image):
        return None
    # AppRun supplies this file for new images. Old images identify their edition
    # from their own packaged engines, not the user-selected filename or PATH.
    marker = app_dir / "socksicle-appimage.json"
    if marker.is_file():
        if marker.stat().st_size > 1024:
            return None
        info = json.loads(marker.read_text(encoding="utf-8"))
        if not isinstance(info, dict):
            return None
        edition, channel = info.get("edition"), info.get("channel")
        if edition not in ("standard", "app-only") or channel not in ("stable", "dev"):
            return None
    else:
        engines = app_dir / "bin"
        sb = (engines / "singbox/sing-box").is_file()
        xr = (engines / "xray/xray").is_file()
        if sb != xr:  # Older Without Xray requires an explicit edition choice.
            return None
        edition, channel = ("standard" if sb else "app-only"), "stable"
    return LinuxTarget("image", image, edition, channel)


def linux_target(app_dir: Path | None = None) -> LinuxTarget | None:
    if not is_linux() or is_admin():
        return None
    directory = (app_dir or get_app_dir()).resolve()
    try:
        if is_frozen():
            return _image_target(directory)
        data = _data_dir().resolve()
        if os.environ.get("SOCKSICLE_MANAGED_SOURCE") == "1" and (data / "variant").read_text(
            encoding="utf-8"
        ).strip() == "source":
            slot = _source_slot(data)
            if directory == slot / "source" and (data / "source/.git").is_dir():
                return LinuxTarget("source", directory, channel=_SOURCE_CHANNEL)
    except (OSError, ValueError):
        return None
    return None


def appimage_assets(release: ReleaseInfo, edition: str) -> tuple[ReleaseAsset | None, ReleaseAsset | None]:
    version = exact_version(release.tag_name)
    names: tuple[str, ...]
    if edition == "standard":
        names = (f"Socksicle-{version}-x86_64.AppImage",)
        sidecar_name = "Socksicle-x86_64.AppImage.zsync"
    elif edition == "app-only":
        names = (f"Socksicle-{version}-App-Only-x86_64.AppImage", f"Socksicle-{version}-Coreless-x86_64.AppImage")
        sidecar_name = "Socksicle-App-Only-x86_64.AppImage.zsync"
    else:
        return None, None
    files = {
        a.name: a for a in release.linux_assets
        if _is_official_asset(release.channel, release.tag_name, a.name, a.url)
    }
    image = next((files[name] for name in names if name in files), None)
    if image is None:
        return None, None
    return image, files.get(sidecar_name) or files.get(f"{image.name}.zsync")


def _digest(release: ReleaseInfo, asset: ReleaseAsset) -> str:
    if asset.sha256 and SHA256.fullmatch(asset.sha256):
        return asset.sha256
    return release_checksum(release, asset.name)


def _check_selection(target: LinuxTarget, release: ReleaseInfo) -> str:
    version = exact_version(release.tag_name)
    if release.channel != target.channel:
        raise ValueError("Switch update channels manually; this installation stays on its original channel")
    if not is_newer_version(exact_version(get_real_app_version()), version):
        raise ValueError("Linux OTA only applies a newer version")
    return version


def _child_env() -> dict[str, str]:
    env = os.environ.copy()
    mount = env.get("APPDIR")
    if mount:
        for key in ("PATH", "LD_LIBRARY_PATH", "QT_PLUGIN_PATH", "QT_QPA_PLATFORM_PLUGIN_PATH", "PYTHONPATH"):
            if key in env:
                env[key] = os.pathsep.join(
                    p for p in env[key].split(os.pathsep) if p != mount and not p.startswith(mount + "/")
                )
    for key in ("APPIMAGE", "APPDIR", "ARGV0", "OWD"):
        env.pop(key, None)
    return env


def _private_directory(path: Path) -> None:
    path.mkdir(mode=0o700, exist_ok=True)
    info = path.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.geteuid() or info.st_mode & 0o022:
        raise ValueError("Update directory must be owned and writable only by this account")


def _job_root(target: LinuxTarget) -> Path:
    if target.kind == "image":
        return target.path.parent / ".socksicle-ota"
    return _data_dir().resolve() / "ota-source"


def _file_id(path: Path) -> list[int]:
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode):
        raise ValueError("AppImage target is not a regular file")
    return [info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns]


def _save_plan(job: Path, version: str, **fields: object) -> Path:
    (job / "plan.json").write_text(json.dumps({"version": version, **fields}), encoding="utf-8")
    return job


def _base_test(command: list[str], job: Path, version: str) -> None:
    env = _child_env()
    # Candidate must not read the user's profile, even if a future startup hook
    # starts using get_config_dir before parsing --base-test.
    nonce = os.urandom(16).hex()
    env.update(
        XDG_CONFIG_HOME=str(job / "test-config"), XDG_DATA_HOME=str(job / "test-data"),
        XDG_CACHE_HOME=str(job / "test-cache"), QT_QPA_PLATFORM="offscreen",
        SOCKSICLE_BASE_TEST_DIR=str(job), SOCKSICLE_BASE_TEST_NONCE=nonce,
        PYTHONDONTWRITEBYTECODE="1",
    )
    status = subprocess.run(
        [*command, "--base-test", version], cwd=job, env=env, stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=40, check=False,
    )
    marker = job / "base-test.ok"
    if status.returncode or not marker.is_file() or marker.read_text(encoding="utf-8") != f"{nonce}/{version}":
        raise RuntimeError("The new version failed its startup check; the current version was not changed")


def _image_stage(target: LinuxTarget, release: ReleaseInfo, *, full: bool, progress: Progress | None) -> Path:
    from utils.linux_zsync import reconstruct_appimage, zsync_helper

    version = _check_selection(target, release)
    image, sidecar = appimage_assets(release, target.edition)
    if image is None or image.size is None or not 0 < image.size <= _IMAGE_LIMIT:
        raise ValueError("No matching verified Linux AppImage with a known size")
    if not full and (sidecar is None or zsync_helper() is None):
        raise NoDelta("There is no compatible delta or zsync is not installed")
    mount_flags = os.statvfs(target.path.parent).f_flag
    if mount_flags & (os.ST_RDONLY | os.ST_NOEXEC) or not os.access(target.path.parent, os.W_OK):
        raise ValueError("Move the AppImage to a writable executable folder before updating")
    # The full downloader may use temporary range pieces, in addition to the result.
    if shutil.disk_usage(target.path.parent).free < image.size * 2:
        raise ValueError("Not enough disk space next to the AppImage")
    original = _file_id(target.path)
    root = _job_root(target)
    _private_directory(root)
    job = Path(tempfile.mkdtemp(prefix="ota-", dir=root))
    try:
        candidate = job / "candidate.AppImage"
        digest = _digest(release, image)
        if full:
            download_archive(_open_github_url, image.url, candidate, digest, image.size, progress)
        else:
            assert sidecar is not None
            reconstruct_appimage(
                target.path, candidate, image, sidecar, _digest(release, sidecar), progress,
            )
        if candidate.stat().st_size != image.size or not _image_header(candidate) or sha256_file(candidate) != digest:
            raise ValueError("AppImage does not match the official release")
        candidate.chmod(0o700)
        _base_test([str(candidate)], job, version)
        with candidate.open("rb") as file:
            os.fsync(file.fileno())
        return _save_plan(job, version, kind="image", original=original, sha256=digest)
    except BaseException:
        # Only this private temporary job, never the active application.
        shutil.rmtree(job, ignore_errors=True)
        raise


def _git(directory: Path, *args: str, timeout: int = 12) -> str:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT="0")
    result = subprocess.run(
        ["git", "-c", f"core.hooksPath={os.devnull}", "-c", "maintenance.auto=false", "-C", str(directory), *args],
        cwd=directory, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL, text=True, timeout=timeout, check=False,
    )
    if result.returncode:
        raise RuntimeError(f"Git {args[0]} failed; the installed source was not changed")
    return result.stdout.strip()


def _clean_source(directory: Path) -> str:
    if _git(directory, "status", "--porcelain=v1", "--untracked-files=all"):
        raise ValueError("This source installation has local changes. Update it manually; those files were not touched")
    return _git(directory, "rev-parse", "--verify", "HEAD^{commit}")


def _source_project(source: Path) -> tuple[str, str]:
    text = (source / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r"""(?m)^version\s*=\s*["']([^"']+)["']\s*$""", text)
    if match is None:
        raise ValueError("Missing version in the source release")
    return exact_version(match[1]), text[:match.start()] + text[match.end():]


def _stage_venv(old: Path, new: Path, old_source: Path) -> None:
    # Copy the known-working dependency environment. No network, upgrades or
    # in-place installs on this path. Build input changes go to the installer.
    shutil.copytree(old, new, symlinks=True)
    for file in new.glob("lib/python*/site-packages/*.pth"):
        contents = file.read_text(encoding="utf-8")
        if old_source.as_posix() in contents:
            # Hatchling's editable install usually adds one absolute path.
            if contents.strip() != old_source.as_posix():
                raise ValueError("Source environment contains a custom editable package; reinstall manually")
            file.unlink()


def _forget_source_job(anchor: Path, job: Path) -> None:
    if (job / "source").exists():
        try:
            _git(anchor, "worktree", "remove", str(job / "source"))
        except (OSError, RuntimeError, subprocess.SubprocessError):
            log.warning("Staged source still exists at %s; it was not force-removed", job)
            return
    shutil.rmtree(job, ignore_errors=True)


def _source_stage(target: LinuxTarget, release: ReleaseInfo) -> Path:
    version = _check_selection(target, release)
    data = _data_dir().resolve()
    anchor = data / "source"
    old = target.path
    original = _clean_source(old)
    if (old / "bin").is_dir():
        raise ValueError("This source install has app-local engines. Use the config bin directory or update manually")
    _, requirements = _source_project(old)
    repo_url = get_releases_base_url(release.channel).removesuffix("/releases/") + ".git"
    if _git(anchor, "remote", "get-url", "origin").rstrip("/") not in (repo_url, repo_url.removesuffix(".git")):
        raise ValueError("Wrong remote for this managed source installation")
    root = _job_root(target)
    _private_directory(root)
    job = Path(tempfile.mkdtemp(prefix="ota-", dir=root))
    pending_ref = f"refs/socksicle-ota/{job.name}"
    try:
        _git(anchor, "fetch", "--no-tags", "--no-recurse-submodules", "--no-write-fetch-head",
             repo_url, f"refs/tags/{release.tag_name}:{pending_ref}", timeout=90)
        commit = _git(anchor, "rev-parse", "--verify", f"{pending_ref}^{{commit}}")
        if original == commit:
            raise ValueError("That release commit is already installed")
        try:
            _git(anchor, "merge-base", "--is-ancestor", original, commit)
        except RuntimeError as error:
            raise ValueError("Release history diverged. Keep this checkout and update manually") from error
        source = job / "source"
        _git(anchor, "worktree", "add", "--detach", str(source), commit, timeout=45)
        candidate_version, new_requirements = _source_project(source)
        if candidate_version != version:
            raise ValueError("Source tag and packaged version differ; use the official release package")
        if new_requirements != requirements:
            raise ValueError("Python requirements changed; use the source installer to prepare a new environment")
        _stage_venv(old.parent / "venv", job / "venv", old)
        (job / "version").write_text(release.tag_name + "\n", encoding="utf-8")
        _base_test([str(job / "venv/bin/python"), str(source / "main.py")], job, version)
        return _save_plan(job, version, kind="source", original=original, commit=commit)
    except BaseException:
        _forget_source_job(anchor, job)
        raise
    finally:
        try:
            _git(anchor, "update-ref", "-d", pending_ref)
        except (OSError, RuntimeError, subprocess.SubprocessError):
            log.warning("Could not remove the temporary source update ref")


def stage_linux_update(target: LinuxTarget, release: ReleaseInfo, *, full: bool = False,
                       progress: Progress | None = None) -> Path:
    if linux_target() != target:
        raise ValueError("This is not the current managed Linux installation")
    if target.kind == "source":
        return _source_stage(target, release)
    return _image_stage(target, release, full=full, progress=progress)


def _running_command(target: LinuxTarget) -> list[str]:
    if target.kind == "image":
        return [str(target.path)]
    return [str(target.path.parent / "venv/bin/python"), str(target.path / "main.py")]


def _plan(target: LinuxTarget, job: Path) -> dict:
    if job.parent != _job_root(target).resolve() or not _JOB.fullmatch(job.name) or job.is_symlink():
        raise ValueError("Invalid Linux update job")
    plan_file = job / "plan.json"
    if plan_file.stat().st_size > 2048:
        raise ValueError("Invalid Linux update plan")
    record = json.loads(plan_file.read_text(encoding="utf-8"))
    version = exact_version(record["version"])
    if record["kind"] != target.kind or not is_newer_version(exact_version(get_real_app_version()), version):
        raise ValueError("Linux update target or version has changed")
    if target.kind == "image":
        candidate = job / "candidate.AppImage"
        if (_file_id(target.path) != record["original"] or not SHA256.fullmatch(record["sha256"])
                or not _image_header(candidate) or sha256_file(candidate) != record["sha256"]):
            raise ValueError("AppImage changed during staging")
    else:
        if _source_slot(_data_dir().resolve()) / "source" != target.path:
            raise ValueError("The active source installation changed during staging")
        if _clean_source(target.path) != record["original"] or _clean_source(job / "source") != record["commit"]:
            raise ValueError("Source changed during staging")
    return record


def launch_linux_apply(target: LinuxTarget, job: Path) -> Callable[[bool], bool]:
    """Start independent helper; callback marks an orderly QApplication shutdown."""
    read_fd, write_fd = os.pipe()
    try:
        child = subprocess.Popen(
            [*_running_command(target), "--apply-linux-ota", str(job), str(read_fd)],
            env=_child_env(), cwd=job, pass_fds=(read_fd,), start_new_session=True,
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        deadline = time.monotonic() + 10
        while not (job / "ready").is_file():
            if child.poll() is not None or time.monotonic() > deadline:
                if child.poll() is None:
                    child.terminate()
                child.wait(timeout=3)
                raise RuntimeError("The Linux update helper could not start; the current version was not changed")
            time.sleep(0.05)
    except BaseException:
        os.close(write_fd)
        raise
    finally:
        os.close(read_fd)

    def allowing_shutdown(ok: bool) -> bool:
        if not ok:
            os.close(write_fd)
            return False
        # Keep the writer open after this signal. The helper waits for EOF
        # (process exit) before starting a new normal instance.
        try:
            os.write(write_fd, b"1")
        except BrokenPipeError:
            os.close(write_fd)
            return False
        return True

    return allowing_shutdown


def _sync_directory(path: Path) -> None:
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _set_link(link: Path, slot: Path, job: Path) -> None:
    temp = job / "pointer.tmp"
    temp.symlink_to(slot)
    try:
        os.replace(temp, link)
    finally:
        temp.unlink(missing_ok=True)
    _sync_directory(link.parent)


def _await_gui(command: list[str], cwd: Path) -> bool:
    read_fd, write_fd = os.pipe()
    child = None
    ready = False
    try:
        try:
            child = subprocess.Popen(
                [*command, "--linux-ota-ready", str(write_fd)], cwd=cwd, env=_child_env(),
                pass_fds=(write_fd,), stdin=subprocess.DEVNULL, start_new_session=True,
            )
        finally:
            os.close(write_fd)
        ready = bool(select.select([read_fd], [], [], 45)[0] and os.read(read_fd, 1) == b"1")
        return ready
    finally:
        os.close(read_fd)
        if child is not None and not ready:
            try:
                os.killpg(child.pid, signal.SIGTERM)
                child.wait(timeout=4)
            except ProcessLookupError:
                child.wait()
            except subprocess.TimeoutExpired:
                os.killpg(child.pid, signal.SIGKILL)
                child.wait()


def mark_linux_gui_ready(fd: int) -> None:
    if fd > 2:
        try:
            if stat.S_ISFIFO(os.fstat(fd).st_mode):
                os.write(fd, b"1")
        except OSError:
            pass
        finally:
            # The arg points at the pipe set up by our parent; the UI has no
            # further use for it.
            try:
                os.close(fd)
            except OSError:
                pass


def _update_result(status: str, version: str) -> None:
    marker = get_config_dir() / "linux-ota-result.json"
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=marker.parent, delete=False) as file:
        json.dump({"status": status, "version": version}, file)
        tmp = Path(file.name)
    try:
        os.replace(tmp, marker)
    finally:
        tmp.unlink(missing_ok=True)


def take_linux_update_result() -> tuple[str, str] | None:
    marker = get_config_dir() / "linux-ota-result.json"
    try:
        if 0 < marker.stat().st_size <= 1024:
            result = json.loads(marker.read_text(encoding="utf-8"))
            version = exact_version(result["version"])
            marker.unlink()
            if result["status"] in ("rolled_back", "recovery_needed"):
                return result["status"], version
    except (OSError, KeyError, TypeError, ValueError):
        pass
    return None


def apply_linux_update(job: Path, wait_fd: int) -> int:
    """Helper mode called before normal startup. Never runs as root."""
    target = linux_target()
    if target is None or wait_fd < 3:
        return 1
    try:
        record = _plan(target, job)
        if not stat.S_ISFIFO(os.fstat(wait_fd).st_mode):
            return 1
        (job / "ready").touch(exist_ok=False)
        if not select.select([wait_fd], [], [], 60)[0] or os.read(wait_fd, 1) != b"1":
            return 1
        if not select.select([wait_fd], [], [], 60)[0] or os.read(wait_fd, 1) != b"":
            return 1
        record = _plan(target, job)
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, subprocess.SubprocessError):
        return 1
    finally:
        os.close(wait_fd)

    version = record["version"]
    if target.kind == "image":
        return _activate_image(target, job, version)
    return _activate_source(target, job, version)


def _activate_image(target: LinuxTarget, job: Path, version: str) -> int:
    image = target.path
    candidate = job / "candidate.AppImage"
    backup = job / "previous.AppImage"
    switched = False
    try:
        try:
            os.link(image, backup)
        except OSError as error:
            if error.errno not in (errno.EPERM, errno.EOPNOTSUPP, errno.EXDEV):
                raise
            shutil.copy2(image, backup)
        candidate.chmod(stat.S_IMODE(image.stat().st_mode) & 0o777)
        os.replace(candidate, image)
        switched = True
        _sync_directory(image.parent)
        if not _await_gui([str(image)], image.parent):
            raise RuntimeError("Updated AppImage did not start")
    except (OSError, RuntimeError, subprocess.SubprocessError):
        if switched:
            try:
                os.replace(backup, image)
                _sync_directory(image.parent)
            except OSError:
                _update_result("recovery_needed", version)
                return 1
        _relaunch_after_rollback(target, version)
        return 1
    try:
        os.replace(backup, job.parent / f"{image.name}.previous")
        # Preserve the command-line installer's version display for its known path.
        data = _data_dir()
        marker = data / "version"
        if image == (Path.home() / ".local/bin/socksicle").resolve() and marker.is_file():
            marker.write_text(f"v{version}\n", encoding="utf-8")
    except OSError:
        # The new application has started successfully. Keep the usable backup
        # in the job if the normal previous-version path cannot be replaced.
        return 0
    shutil.rmtree(job, ignore_errors=True)
    return 0


def _activate_source(target: LinuxTarget, job: Path, version: str) -> int:
    data = _data_dir().resolve()
    link, previous = data / "active-source", data / "previous-source"
    old = target.path.parent
    obsolete = previous.resolve() if previous.is_symlink() else None
    switched = False
    try:
        _set_link(previous, old, job)
        _set_link(link, job, job)
        switched = True
        command = [str(job / "venv/bin/python"), str(job / "source/main.py")]
        if not _await_gui(command, job):
            raise RuntimeError("Updated source application did not start")
    except (OSError, RuntimeError, subprocess.SubprocessError):
        if switched or link.resolve() == job:
            try:
                _set_link(link, old, job)
            except OSError:
                _update_result("recovery_needed", version)
                return 1
        _relaunch_after_rollback(target, version)
        _forget_source_job(data / "source", job)
        return 1
    if obsolete and obsolete not in (old, job) and obsolete.parent == job.parent and _JOB.fullmatch(obsolete.name):
        _forget_source_job(data / "source", obsolete)
    return 0


def _relaunch_after_rollback(target: LinuxTarget, version: str) -> None:
    _update_result("rolled_back", version)
    subprocess.Popen(
        _running_command(target), cwd=target.path.parent if target.kind == "image" else target.path, env=_child_env(),
        stdin=subprocess.DEVNULL, start_new_session=True,
    )
