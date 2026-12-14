"""Shared manifest and runtime checks for published Windows modular updates."""

import hashlib
import json
import re
import stat
from pathlib import Path

SHA256 = re.compile(r"[0-9a-f]{64}")
VERSION = re.compile(r"[vV]?(\d+\.\d+\.\d+(?:-[0-9A-Za-z]+(?:[.-][0-9A-Za-z]+)*)?)")
MODULE = re.compile(r"^(socksicle_core|ui|utils)\.[a-z0-9_-]+\.pyd$", re.IGNORECASE)
MODULES = {"socksicle_core", "ui", "utils"}
MAX_EXPANDED_BYTES = 512 * 1024 * 1024
MAX_FILES = 4000

_COMPONENT = re.compile(r"[A-Za-z0-9_. @+!-]{1,120}")
_DEVICE = re.compile(r"^(?:con|prn|aux|nul|com[0-9]|lpt[0-9])(?:\.|$)", re.IGNORECASE)


def exact_version(value):
    match = VERSION.fullmatch(value) if isinstance(value, str) else None
    if not match:
        raise ValueError("Invalid OTA version")
    return match.group(1)


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_delta_relpath(value):
    if not isinstance(value, str):
        raise ValueError("Invalid relative OTA path")
    path = value.replace("\\", "/")
    parts = path.split("/")
    if any(not _COMPONENT.fullmatch(part) or _DEVICE.match(part)
           or part.endswith((".", " ")) for part in parts) or len(path) > 220:
        raise ValueError(f"Unsafe delta path: {value!r}")
    if len(parts) == 1:
        if path != "pyproject.toml" and not MODULE.fullmatch(path):
            raise ValueError(f"Disallowed root file in delta update: {value!r}")
    elif parts[0] not in ("assets", "data"):
        raise ValueError(f"Disallowed directory in delta update: {value!r}")
    return Path(*parts)


def safe_child(root, relative):
    child = root
    for part in relative.parts:
        child = child / part
        try:
            meta = child.lstat()
        except FileNotFoundError:
            continue
        attributes = getattr(meta, "st_file_attributes", 0)
        if stat.S_ISLNK(meta.st_mode) or attributes & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0):
            raise ValueError(f"Links are not accepted in OTA paths: {relative}")
    return child


def module_files(directory):
    found = {}
    for path in directory.iterdir():
        match = MODULE.fullmatch(path.name)
        if match:
            name = match.group(1).lower()
            if name in found or not safe_child(directory, Path(path.name)).is_file():
                raise ValueError("Ambiguous installed OTA modules")
            found[name] = path.name
    if set(found) != MODULES:
        raise ValueError("Installed runtime is not a supported modular build")
    return found


def runtime_id(root):
    """Fingerprint host and immutable dependencies; exclude app modules and cores.

    Including hashes rather than build labels makes mismatched Python/Qt/Nuitka
    runtimes fail closed. Optional sing-box/xray directories are not dependencies
    of the launcher. New runtime builds can require a full installer.
    """
    required = ("Socksicle.exe",)
    if any(not safe_child(root, Path(name)).is_file() for name in required):
        raise ValueError("Missing Socksicle runtime executable")
    files = []
    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if rel.parts[0].lower() in {"bin", "assets", "data"}:
            continue
        if MODULE.fullmatch(path.name) and len(rel.parts) == 1:
            continue
        if path.suffix.lower() not in {".dll", ".pyd", ".exe"} and path.name.lower() != "qt.conf":
            continue
        if path.is_file():
            files.append((rel.as_posix().casefold(), safe_child(root, rel)))
    if not any(re.fullmatch(r"python\d+\.dll", name) for name, _ in files):
        raise ValueError("Missing bundled Python runtime")
    hash_input = hashlib.sha256()
    seen = set()
    for name, path in sorted(files, key=lambda entry: entry[0]):
        if name in seen:
            raise ValueError("Duplicate runtime paths")
        seen.add(name)
        hash_input.update(f"{name}\0{sha256_file(path)}\n".encode("utf-8"))
    return hash_input.hexdigest()


def parse_manifest(raw, release_tag):
    doc = json.loads(raw.decode("utf-8-sig"))
    if not isinstance(doc, dict) or type(doc.get("schema")) is not int or doc["schema"] != 1:
        raise ValueError("Unsupported OTA manifest")
    version = exact_version(doc.get("version"))
    if version != exact_version(release_tag):
        raise ValueError("Manifest version does not match the announced update")
    runtime = doc.get("runtime_id")
    if not isinstance(runtime, str) or not SHA256.fullmatch(runtime):
        raise ValueError("Missing or invalid OTA runtime fingerprint")
    files = doc.get("files")
    if not isinstance(files, list) or not 1 <= len(files) <= MAX_FILES:
        raise ValueError("Missing or oversized OTA manifest")
    entries = {}
    modules = {}
    seen = set()
    size = 0
    for entry in files:
        if not isinstance(entry, dict):
            raise ValueError("Invalid OTA file entry")
        rel = validate_delta_relpath(entry.get("path"))
        key = rel.as_posix().casefold()
        length = entry.get("size")
        digest = entry.get("sha256")
        if key in seen or type(length) is not int or length < 0:
            raise ValueError("Duplicate path or invalid file size in OTA manifest")
        if not isinstance(digest, str) or not SHA256.fullmatch(digest):
            raise ValueError("Missing or invalid OTA file hash")
        size += length
        if size > MAX_EXPANDED_BYTES:
            raise ValueError("Expanded OTA payload exceeds size limit")
        seen.add(key)
        entries[rel] = (length, digest)
        if len(rel.parts) == 1:
            match = MODULE.fullmatch(rel.name)
            if match:
                name = match.group(1).lower()
                if name in modules:
                    raise ValueError("Duplicate OTA module")
                modules[name] = rel.name
    if set(modules) != MODULES or Path("pyproject.toml") not in entries:
        raise ValueError("Manifest does not describe the complete modular app")
    return version, runtime, modules, entries
