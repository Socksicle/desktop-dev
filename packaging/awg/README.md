# Standalone AmneziaWG engine packages

Run on a Linux x86-64 build host with Python 3.12+ and curl; no root, system installation, tunnel or route changes:

```sh
python3 build_awg.py dist-awg
```

The output contains the Linux amd64 tar.xz (the executable, provenance and licenses) and `awg-engine-manifest.json`. Release the intact Linux archive so redistribution notices travel with the executable. Verify the archive and extracted binary against the trusted digest and size in the manifest; the manifest is descriptive metadata, not a signature or a trust root. The recipe is deliberately pinned to Go 1.25.14, AmneziaWG tag v3.1.20260814 and its exact commit and module checksums. In a disposable source copy it sets `version.go` as the upstream tag-based Makefile would. The only test execution is `--version`; running the recipe does not validate tunnel operation.

For a reproducible offline build use the exact official Go tarball via `--go-archive FILE` and an already-populated Go proxy cache via `--module-proxy-dir PATH/TO/GOMODCACHE/cache/download`. These inputs still pass the pinned toolchain and Go module checksum checks.

Windows x64 is the unchanged official AmneziaWG Windows 3.1.0 MSI, linked in the manifest with the publisher's asset digest and exact byte count. The optional `--windows` flag stages it from the official release for local inspection without running it. Do not mirror/repack the MSI or Wintun, substitute the Go example for the Windows tunnel service, or weaken the app's Authenticode and installed-file checks. Downloading a matching MSI does not verify its Windows runtime behavior.
