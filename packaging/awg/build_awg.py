#!/usr/bin/env python3
"""Build a Linux AWG artifact and optionally stage the exact vendor Windows MSI."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import tarfile
import tempfile

MODULE = "github.com/amnezia-vpn/amneziawg-go/v3"
TAG = "v3.1.20260814"
COMMIT = "1b86b2ae0e493e7ea93f8c1a0f0cb6735b1551f1"
GOSUM = "h1:l2AhBD+sFycU8Im81n/bZORMxW7fWtlZJEuJ4Hh0+z0="
GO = "go1.25.14"
GO_SHA256 = "a21ae5633a269bcd7e90cf767e48225633795e99d831742cbf3397064fee7712"
DEPS = {
    "golang.org/x/crypto": ("v0.42.0", "h1:chiH31gIWm57EkTXpwnqf8qeuMUi0yekh6mT2AvFlqI="),
    "golang.org/x/net": ("v0.44.0", "h1:evd8IRDyfNBMBTTY5XRF1vaZlD+EmWx6x8PkhR04H/I="),
    "golang.org/x/sys": ("v0.36.0", "h1:KVRy2GtZBrk1cBYA7MKu5bEZFxQk4NIDV6RLVcC8o0k="),
}
MODULE_GOMOD_SUMS = {
    MODULE: "h1:YoPc6qcOZqD7TXZ1xpedD8Sx3aSKsxN05ZqEFmXDNHk=",
    "golang.org/x/crypto": "h1:4+rDnOTJhQCx2q7/j6rAN5XDw8kPjeaXEUR2eL94ix8=",
    "golang.org/x/net": "h1:ECOoLqd5U3Lhyeyo/QDCEVQ4sNgYsqvCZ722XogGieY=",
    "golang.org/x/sys": "h1:OgkHotnGiDImocRcuBABYBEXf8A9a87e/uXjp9XT3ks=",
}

WIN_NAME = "amneziawg-amd64-3.1.0.msi"
WIN = {
    "filename": WIN_NAME,
    "type": "vendor-msi",
    "upstream_tag": "3.1.0",
    "upstream_commit": "ca5dd3b983bd19c335ab095ccd21fc2f804ec968",
    "size": 3641344,
    "sha256": "a1b48ea8699cd347832a3691d832004574ef8ad65bcf887611ac8acb99b7de8b",
    "upstream_url": "https://github.com/amnezia-vpn/amneziawg-windows-client/releases/download/3.1.0/" + WIN_NAME,
}


def run(*args, **kw):
    return subprocess.check_output(args, text=True, **kw)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def acquire(url, destination, expected_sha, seed=None, size=None):
    if seed:
        shutil.copyfile(seed, destination)
    else:
        run("curl", "--disable", "--fail", "--silent", "--show-error", "--location",
            "--proto", "=https", "--proto-redir", "=https", "--connect-timeout", "15",
            "--max-time", "180", "--output", str(destination), url)
    if sha(destination) != expected_sha or (size is not None and destination.stat().st_size != size):
        raise SystemExit(f"Unexpected digest or size: {destination.name}")


def pack(output, files):
    # Fixed paths, modes, ordering, ownership and timestamps for reproducibility.
    with tarfile.open(output, "w:xz", format=tarfile.USTAR_FORMAT) as tar:
        for name, data in sorted(files.items()):
            item = tarfile.TarInfo(name)
            item.size = len(data)
            item.mode = 0o755 if name == "amneziawg-go" else 0o644
            tar.addfile(item, io.BytesIO(data))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory for complete build outputs")
    parser.add_argument("--go-archive", type=Path, help="optional offline cache of the official Go archive (SHA pinned)")
    parser.add_argument("--module-proxy-dir", type=Path, help="optional offline file-proxy cache; all linked Go module checksums remain pinned")
    parser.add_argument("--windows", action="store_true", help="stage unchanged vendor MSI; no repackaging or installer execution")
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists():
        parser.error("output must not already exist")
    if (platform.system(), platform.machine()) != ("Linux", "x86_64"):
        parser.error("the pinned toolchain requires a Linux amd64 build host")

    with tempfile.TemporaryDirectory(prefix=".awg-", dir=output.parent) as temp:
        work = Path(temp)
        result = work / "result"
        result.mkdir()
        acquire(f"https://dl.google.com/go/{GO}.linux-amd64.tar.gz", work / "go.tar.gz",
                GO_SHA256, args.go_archive)
        with tarfile.open(work / "go.tar.gz", "r:gz") as archive:
            archive.extractall(work, filter="data")
        goroot = work / "go"
        go = str(goroot / "bin/go")
        # Do not let host Go workspace, flags, experiments or private module settings change this build.
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GO", "CGO"))}
        env.update(GOENV="off", GOWORK="off", GOTOOLCHAIN="local", GOFLAGS="",
                   GOPROXY=args.module_proxy_dir.resolve().as_uri() if args.module_proxy_dir else "https://proxy.golang.org", GOSUMDB="sum.golang.org",
                   GOROOT=str(goroot), GOMODCACHE=str(work / "mod"), GOCACHE=str(work / "cache"),
                   GOOS="linux", GOARCH="amd64", GOAMD64="v1", CGO_ENABLED="0")
        def g(*cmd):
            return run(go, *cmd, cwd=work, env=env)

        locked_modules = {MODULE: (TAG, GOSUM), **DEPS}
        (work / "go.mod").write_text("module awg-release-build\n\ngo 1.25.0\n\nrequire (\n" +
            "".join(f"    {mod} {version}\n" for mod, (version, _) in locked_modules.items()) + ")\n")
        (work / "go.sum").write_text("".join(
            f"{mod} {version} {checksum}\n{mod} {version}/go.mod {MODULE_GOMOD_SUMS[mod]}\n"
            for mod, (version, checksum) in locked_modules.items()))
        package = json.loads(g("mod", "download", "-json", MODULE + "@" + TAG))
        if (package["Sum"], package["Origin"]["Hash"], package["Origin"]["Ref"]) != (GOSUM, COMMIT, "refs/tags/" + TAG):
            raise SystemExit("Unexpected upstream AWG tag identity")
        # Match upstream Makefile's tag-generated version without importing a
        # mutable checkout or writing to the checksum-verified module cache.
        source = work / "source"
        shutil.copytree(package["Dir"], source)
        version = source / "version.go"
        version.chmod(0o644)
        source.chmod(0o755)
        version.write_text(f'package main\n\nconst Version = "{TAG}"\n')
        binary = result / "amneziawg-go-linux-amd64"
        run(go, "build", "-mod=readonly", "-trimpath", "-buildvcs=false",
            "-ldflags=-s -w", "-o", str(binary), ".", cwd=source, env=env)
        build_info = g("version", "-m", str(binary)).splitlines()
        linked = {tuple(line.split()[1:]) for line in build_info[1:] if line.strip().startswith("dep\t")}
        expected = {(name, version, checksum) for name, (version, checksum) in DEPS.items()}
        if linked != expected or f"\tpath\t{MODULE}" not in build_info:
            raise SystemExit(f"Unexpected linked modules: {linked}")
        with binary.open("rb") as f:
            elf = f.read(20)
        if elf[:6] != b"\x7fELF\x02\x01" or int.from_bytes(elf[18:20], "little") != 62:
            raise SystemExit("Expected an x86-64 ELF")
        reported = run(str(binary), "--version", cwd=work, env=env).splitlines()[0]
        if reported != f"amneziawg-go {TAG}":
            raise SystemExit(f"Unexpected AWG CLI version: {reported!r}")


        files = {
            "amneziawg-go": binary.read_bytes(),
            "LICENSE": (Path(package["Dir"]) / "LICENSE").read_bytes(),
            "SOURCE.txt": (f"Socksicle downstream build (not an official vendor binary)\n"
                           f"https://github.com/amnezia-vpn/amneziawg-go/tree/{COMMIT}\n"
                           f"{TAG}\nModule checksum: {GOSUM}\nGo toolchain: {GO}\n").encode(),
            "BUILD-INFO.txt": ("\n".join([f"amneziawg-go: {GO}", *build_info[1:]]) + "\n").encode(),
            "SHA256SUMS": (f"{sha(binary)}  amneziawg-go\n").encode(),
        }
        for name in ("LICENSE", "PATENTS"):
            files[f"licenses/go/{name}"] = (goroot / name).read_bytes()
        for module, (version, checksum) in DEPS.items():
            dep = json.loads(g("mod", "download", "-json", module + "@" + version))
            if dep["Sum"] != checksum:
                raise SystemExit(f"Unexpected module checksum: {module}")
            for name in ("LICENSE", "PATENTS"):
                files[f"licenses/{module}/{name}"] = (Path(dep["Dir"]) / name).read_bytes()
        archive = result / f"amneziawg-go-{TAG}-linux-amd64.tar.xz"
        pack(archive, files)
        # Distribute the archive with notices, not the naked build asset.
        manifest = {"schema": 1, "linux_amd64": {
            "type": "downstream-tar-xz", "filename": archive.name,
            "size": archive.stat().st_size, "sha256": sha(archive),
            "binary_filename": "amneziawg-go", "binary_size": binary.stat().st_size,
            "binary_sha256": sha(binary), "upstream_tag": TAG, "upstream_commit": COMMIT,
            "upstream_url": f"https://github.com/amnezia-vpn/amneziawg-go/tree/{COMMIT}",
            "toolchain": GO,
        }, "windows_amd64": WIN}
        binary.unlink()
        (result / "awg-engine-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        if args.windows:
            acquire(WIN["upstream_url"], result / WIN_NAME, WIN["sha256"], size=WIN["size"])
        result.rename(output)


if __name__ == "__main__":
    main()
