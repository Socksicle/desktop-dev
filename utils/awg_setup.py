"""Render manual Linux setup for the pinned package and matching reviewed sources."""

import hashlib
import os
from pathlib import Path
import shlex
import stat

from .awg_download import _LINUX_X64
from .engines.awg_linux_runtime import _AWG_BINARY, _AWG_RELEASE
from .platform_utils import get_app_dir, is_frozen

LINUX_INSTALL_DIR = _AWG_BINARY.parent
LINUX_PACKAGE_NOTES = _LINUX_X64.url.split("/download/", 1)[0] + "/tag/" + _LINUX_X64.url.split("/")[-2]

# Keep these in sync when a reviewed privileged helper or its modules change.
_HELPERS = (
    ("utils/engines/awg_linux_helper", "awg-linux-helper", "0755",
     "d8abbebd389293267ee26dff00b72be9944330642dede35d55d78db543008361"),
    ("utils/engines/awg_linux_runtime.py", "awg_linux_runtime.py", "0644",
     "3f35b915e4b829a0cf34bbf83d722372087476d23e846d0a52ab2a2720c1b3b1"),
    ("utils/awg_profile.py", "awg_config/awg_profile.py", "0644",
     "883516deb972c259658760c6bcebc82ea89d316773cbd3a0429bb5a0a191822d"),
    ("utils/awg_share.py", "awg_config/awg_share.py", "0644",
     "4734ad428e584c010ed82a78b37444ac63dbd74146b5b4b3d4fed8cddc6706cd"),
)


def _bash_path(path: Path) -> str:
    raw = os.fsencode(path)
    if all(32 <= byte < 127 for byte in raw):
        return shlex.quote(os.fsdecode(raw))
    # Keep control characters out of copied terminal text, but retain the exact bytes.
    return "$'" + "".join(chr(byte) if 32 <= byte < 127 and byte not in (39, 92)
                         else f"\\{byte:03o}" for byte in raw) + "'"


def _reviewed_sources(root: Path) -> bool:
    if not (root / ".git").exists():
        return False
    try:
        for source, _, _, expected in _HELPERS:
            path = root / source
            if path.resolve(strict=True) != path or not stat.S_ISREG(path.stat().st_mode):
                return False
            with path.open("rb") as stream:
                data = stream.read(65537)
            if len(data) > 65536 or hashlib.sha256(data).hexdigest() != expected:
                return False
    except (OSError, RuntimeError):
        return False
    return True


def linux_setup_files() -> str:
    return "\n".join(f"{LINUX_INSTALL_DIR / name}  ({mode})" for name, mode in (
        (_AWG_BINARY.name, "0755"), *((dest, mode) for _, dest, mode, _ in _HELPERS),
    ))


def linux_setup_commands(archive: Path) -> str | None:
    """Return copy-only Bash instructions for verified sources, never execute anything."""
    if is_frozen():
        return None
    root = get_app_dir()
    if not _reviewed_sources(root):
        return None

    install = _bash_path(LINUX_INSTALL_DIR)
    config_dir = _bash_path(LINUX_INSTALL_DIR / "awg_config")
    lines = [
        "(",
        "  set -eu",
        '  [[ "$EUID" -ne 0 ]] || { echo "Run this as a regular user." >&2; exit 1; }',
        "  umask 077",
        f"  archive={_bash_path(archive.absolute())}",
        '  [[ -f "$archive" && ! -L "$archive" && '
        f'$(/usr/bin/stat -c %s -- "$archive") == {_LINUX_X64.size} ]] || '
        '{ echo "Save the verified archive again." >&2; exit 1; }',
        "  stage=$(/usr/bin/mktemp -d -- /tmp/socksicle-awg.XXXXXXXX)",
        """  trap '/usr/bin/rm -rf -- "$stage"' EXIT""",
        '  cd -- "$stage"',
        '  /usr/bin/cp -- "$archive" archive.tar.xz',
    ]
    for source, dest, _, _ in _HELPERS:
        lines.append(f"  /usr/bin/cp -- {_bash_path(root / source)} {Path(dest).name}")
    lines.extend((
        "  /usr/bin/sha256sum --strict --check <<'SOCKSICLE_AWG_HASHES'",
        f"{_LINUX_X64.sha256}  archive.tar.xz",
        *(f"{expected}  {Path(dest).name}" for _, dest, _, expected in _HELPERS),
        "SOCKSICLE_AWG_HASHES",
        "  /usr/bin/tar -xJOf archive.tar.xz -- amneziawg-go > amneziawg-go",
        "  /usr/bin/sha256sum --strict --check <<'SOCKSICLE_AWG_BINARY'",
        f"{_AWG_RELEASE[1]}  amneziawg-go",
        "SOCKSICLE_AWG_BINARY",
        f"  for dir in {install} {config_dir}; do",
        '    if [[ -e "$dir" || -L "$dir" ]]; then',
        """      [[ $(LC_ALL=C /usr/bin/stat -c '%F:%u:%g:%a' -- "$dir") == directory:0:0:755 ]] ||""",
        """        { printf 'Untrusted install directory: %s\\n' "$dir" >&2; exit 1; }""",
        "    fi",
        "  done",
        f"  /usr/bin/sudo -- /usr/bin/install -d -o root -g root -m 0755 -- {install} {config_dir}",
        """  put() { /usr/bin/sudo -- /usr/bin/install -T -o root -g root -m "$1" -- "$2" "$3"; }""",
        f"  put 0755 amneziawg-go {_bash_path(_AWG_BINARY)}",
        *(f"  put {mode} {Path(dest).name} {_bash_path(LINUX_INSTALL_DIR / dest)}"
          for _, dest, mode, _ in _HELPERS),
        ")",
    ))
    return "\n".join(lines)
