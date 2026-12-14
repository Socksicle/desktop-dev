# Windows modular OTA

The publisher runs `python -m utils.ota_bundle` with the staging directory and
the **same** standalone runtime it packages in the installer. It publishes the
delta ZIP, a copy of the metadata and `SHA256SUMS`. The client accepts the archive
digest reported by the selected official GitHub release or the checksum asset
attached to that release. These are publisher-trust and integrity checks, not
an independent code-signing scheme. The archive's verified SHA-256 also binds the
embedded manifest, its version and its individual payload digests.

The runtime ID is SHA-256 over lexically sorted relative, case-folded file names
and their individual hashes, framed with a NUL and a newline. It covers the host
EXE, bundled DLLs, immutable extensions and Qt configuration; it excludes the
three replaceable app modules, managed resources and optional VPN engines. A
runtime rebuild can legitimately change the fingerprint. The existing installation
must match exactly; use the full official installer if it differs, if metadata is
missing, if Windows policy blocks the helper, or if the app runs elevated.

The helper waits for the current host to close, verifies staged files again, and
backs up only files it replaces. The candidate runs with `--base-test VERSION`
without normal startup or access to the actual profile. The helper requires
exit code 0 **and** fresh proof for that exact version. It restores previous files
on installation or test failure; if they cannot be restored safely, it keeps the
backup and does not start a partly updated application.

Routine validation runs the same transaction with a synthetic Windows host;
this is not a substitute for testing the packaged Nuitka installer and upgrade
paths before publishing a release. Use the full official installer for recovery
if the computer lost power or the helper was forcibly stopped mid-transaction.
