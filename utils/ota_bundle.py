"""Build a Windows OTA bundle and publishable checksums from compiled artifacts."""
import argparse
import json
import zipfile
from pathlib import Path

from utils.ota_manifest import exact_version, parse_manifest, runtime_id, safe_child, sha256_file


def build_bundle(stage: Path, runtime: Path, version: str, archive: Path,
                 manifest: Path, checksums: Path) -> None:
    specs = []
    for path in sorted(stage.rglob("*")):
        if path.is_file():
            rel = path.relative_to(stage)
            source = safe_child(stage, rel)
            specs.append({"path": rel.as_posix(), "size": source.stat().st_size,
                          "sha256": sha256_file(source)})
    raw = json.dumps({
        "schema": 1, "version": exact_version(version), "runtime_id": runtime_id(runtime),
        "files": specs,
    }, ensure_ascii=True, indent=2).encode("utf-8")
    parse_manifest(raw, version)
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("delta-manifest.json", raw)
        for entry in specs:
            zf.write(stage / entry["path"], entry["path"])
    manifest.write_bytes(raw)
    checksums.write_text(
        f"{sha256_file(archive)}  {archive.name}\n{sha256_file(manifest)}  {manifest.name}\n",
        encoding="utf-8",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, required=True)
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, default=Path("delta-manifest.json"))
    parser.add_argument("--checksums", type=Path, default=Path("SHA256SUMS"))
    build_bundle(**vars(parser.parse_args()))


if __name__ == "__main__":
    main()
