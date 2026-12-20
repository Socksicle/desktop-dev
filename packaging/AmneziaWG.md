# AmneziaWG Beta distribution

AmneziaWG is an optional system dependency. The Socksicle installer, Linux
AppImage and Windows modular updater neither install nor replace its native
runtime. Do not copy a native executable into the user profile, a Socksicle
core directory, or next to a downloaded AppImage to satisfy the requirement.
There is no WireGuard fallback.

## First use

1. On Linux x64 and Windows x64, **Settings → Experiments → Save AmneziaWG package**
   downloads and verifies the platform's pinned package. It does not extract,
   install or launch the package. Install the system prerequisites for your
   platform below, then enable **AmneziaWG (Beta)** in Experiments. It's off by default.
2. Use **Add server** to open a local `.conf` file or paste a config or an
   Amnezia connect-only `vpn://` key. Importing doesn't connect. Select the
   profile and connect in TUN mode.

The Beta supports basic full-tunnel routing and profile DNS and MTU. It doesn't
use Socksicle DNS policy rules or support system proxy, advanced routing,
split tunneling, or multihop. Socksicle refuses an AWG connection when its Kill
Switch is enabled or still active: it won't bypass the guard or remove active
rules to connect.

## Profile compatibility and test evidence

Protocol/profile versions aren't application or utility build tags. For example,
the [official Windows client 2.0.2](https://github.com/amnezia-vpn/amneziawg-windows-client/blob/2.0.2/go.mod)
uses amneziawg-go `v0.2.18`; the
[tools releases](https://github.com/amnezia-vpn/amneziawg-tools/releases) use
separate date-based tags, including `v3.0.20260730` and `v3.1.20260812`.
The Beta uses only the native runtime builds pinned below; older builds are
references, not alternative engines to install.

| Profile family | Evidence and limits |
|---|---|
| 1.x | The [official Windows client 1.0.0 manifest](https://github.com/amnezia-vpn/amneziawg-windows-client/blob/1.0.0/go.mod) pins the original Go core at `v0.2.8`. This is a reference for early profiles, not an interoperability result for every 1.x or 1.5 profile. |
| 2.0 | The [official Windows client 2.0.2 manifest](https://github.com/amnezia-vpn/amneziawg-windows-client/blob/2.0.2/go.mod) pins `v0.2.18`. The current Go core exchanged IPv4 payloads in both directions with `v0.2.18` and `v0.2.19` in isolated in-memory tests on a legacy-compatible profile. This doesn't verify every 2.0 field or desktop routing. |
| 3.0 | AmneziaVPN 5.0.0.5 pins [Go `v3.0.1`](https://github.com/amnezia-vpn/amnezia-client/blob/5.0.0.5/recipes/awg-go/conanfile.py) and [Windows service `v3.0.2`](https://github.com/amnezia-vpn/amnezia-client/blob/5.0.0.5/recipes/awg-windows/conanfile.py). The [3.0 tools release](https://github.com/amnezia-vpn/amneziawg-tools/releases/tag/v3.0.20260730) names the protocol generation. No representative cross-version packet test yet. |
| 3.1 | Two pinned current cores exchanged IPv4 payloads in memory on a basic AWG profile. In a separate fixture the cores accepted the config but the first payload did not arrive within four seconds; handshake state wasn't measured. This Beta therefore rejects combining a header protection key, nonzero content padding and enabled random trailers, rather than dropping fields or claiming [full 3.1 compatibility](https://github.com/amnezia-vpn/amneziawg-tools/releases/tag/v3.1.20260812). It also rejects `DisableCookies = on`, including default official 3.1 exports that use it. |

The profile compatibility tests above are separate from the Linux runtime
test below. The published Linux engine passed the basic profile's real
TUN/HTTP checks in a disposable network. Desktop Polkit, systemd-resolved,
Windows connectivity, and leak protection outside the tested scenarios have
not been verified.

## Linux

The [Socksicle Linux x64 archive](https://github.com/Socksicle/desktop-dev/releases/download/awg-engine-3.1.20260814-socksicle/amneziawg-go-v3.1.20260814-linux-amd64_socksicle.tar.xz)
is a 1,182,972-byte Socksicle build of the pinned upstream engine with its license
files. Its SHA-256 is
`124dce1b5a61bc1a0d89572542759a4d4a2133832262831b5ef245df71fbd8ba`.
After saving on Linux, Socksicle shows the selected path and opens manual setup.
You can reopen it from Experiments in the same session. A source checkout with
the exact reviewed helper files shows a copyable Bash block. Run it in your own
terminal as a regular user. It stages private copies, rechecks the archive,
engine and helper digests before using sudo, and extracts only the engine as your
normal user. The block asks sudo only to install those files under
`/usr/lib/socksicle`; it does not run them. Keep the original archive with its
license files.

The helper is not included in the archive. A packaged app without matching
reviewed sources shows expected locations, not privileged commands. Use the
same reviewed Socksicle checkout and the table below, or wait for a system
package containing the helper. Do not stage a helper from a different release,
an unverified copy, or an OTA overlay.

Alternatively, build the official [amneziawg-go v3.1.20260814 module](https://github.com/amnezia-vpn/amneziawg-go/blob/v3.1.20260814/go.mod)
from verified upstream source using Go 1.25 or newer. To retain the exact
module version in the executable's Go build information, build as an
unprivileged user with:

```sh
GOBIN="$PWD/awg-build" go install github.com/amnezia-vpn/amneziawg-go/v3@v3.1.20260814
go version -m "$PWD/awg-build/amneziawg-go"
```

For this alternative build the main module must identify
`github.com/amnezia-vpn/amneziawg-go/v3` at `v3.1.20260814` with its pinned
module checksum. The published Socksicle build uses `go build`, so its main
module says `(devel)`. In that case the app accepts only the 3,403,960-byte
engine with SHA-256 `904f6b360ea18be05a91ffa7a7e361595537199c174757f5e301e1a90fb78d4f`.
Neither check trusts the CLI banner. Install the verified engine into
`/usr/lib/socksicle/amneziawg-go` (0755).
From the same reviewed Socksicle revision as the app, have the system
administrator stage:

| Source file | Destination under `/usr/lib/socksicle` | Mode |
|---|---|---|
| `utils/engines/awg_linux_helper` | `awg-linux-helper` | 0755 |
| `utils/engines/awg_linux_runtime.py` | `awg_linux_runtime.py` | 0644 |
| `utils/awg_profile.py` | `awg_config/awg_profile.py` | 0644 |
| `utils/awg_share.py` | `awg_config/awg_share.py` | 0644 |

Use root-owned directories and files. Directories under `/usr/lib/socksicle`
must be real directories, mode 0755; neither the helper nor its parent
directories may be writable by group or other users. The desktop app uses
[Polkit](https://polkit.pages.freedesktop.org/polkit/pkexec.1.html) to launch the
installed helper on connection, not when downloading or reading setup. Run
the GUI normally, not under `sudo`. The app checks the engine and trusted
helper path before asking for authorization; use the desktop Polkit dialog,
never a password field in Socksicle. The app disables the textual fallback,
so a running session authentication agent is needed. No sudoers policy or
capability changes are required. Linux also needs `pkexec`, system Python
3.10+, PID file descriptor support, and `ip`. Profile DNS needs
systemd-resolved and `resolvectl`.

## Windows

Install the official [AmneziaWG for Windows 3.1.0 MSI](https://github.com/amnezia-vpn/amneziawg-windows-client/releases/tag/3.1.0)
for x64 (`amneziawg-amd64-3.1.0.msi`) in the administrator-owned default
location (`%ProgramFiles%\AmneziaWG`). Only the x64 MSI's native file set is
pinned in this Beta; x86 and ARM64 installations are not accepted.
Verify the MSI signature and
[release SHA-256](https://github.com/amnezia-vpn/amneziawg-windows-client/releases/expanded_assets/3.1.0)
before running it. The official MSI supplies `amneziawg.exe` (tunnel service),
`awg.exe` (diagnostics), and `wintun.dll`; the
`amneziawg-windows` library tag alone is not an installer. The
[client's dependency manifest](https://github.com/amnezia-vpn/amneziawg-windows-client/blob/3.1.0/go.mod)
pins both the Windows service library and amneziawg-go to `v3.1.20260814`.

In the official Socksicle full installer, select **Install for all users** and
keep the default `%ProgramFiles%\Socksicle` location. AWG Beta requires an
existing administrator session and a protected installation. It will not
request elevation or start from an ordinary per-user session, a source
checkout, or an OTA overlay.

If Socksicle exits unexpectedly, its demand-start service can remain active.
From an administrator PowerShell window first inspect
`sc.exe qc 'AmneziaWGTunnel$SocksicleAwgBeta'`. Continue only if
`BINARY_PATH_NAME` points to the pinned `%ProgramFiles%\AmneziaWG\amneziawg.exe`
with `/tunnelservice` and a `%ProgramFiles%\SocksicleAwg-*\SocksicleAwgBeta.conf`
path belonging to that Socksicle session. Stop that service with
`sc.exe stop 'AmneziaWGTunnel$SocksicleAwgBeta'`, verify it shows `STOPPED` with
`sc.exe query 'AmneziaWGTunnel$SocksicleAwgBeta'`, then remove it with
`sc.exe delete 'AmneziaWGTunnel$SocksicleAwgBeta'`. Leave any unrecognized
service untouched. Live Windows connectivity and leak checks are not yet
verified.

## Upgrades and verification

The Socksicle app and the native runtime update separately. An app update does
not make a missing or different version of the native runtime compatible. Keep
the native version pinned across an app update unless the updated app documents
a new tested pin. When updating a Linux helper, use the reviewed files from the
app's new revision and update all helper modules together if the app reports an
incompatible helper. Never elevate or stage them from an OTA overlay.
Protocol/profile format versions and build tags are separate. A current binary
does not imply support for all historical profiles.

A future bundling change needs protected installation paths, reviewer-verified
artifact provenance for each architecture, a signed upgrade/uninstall design
for the native runtime, and a review of third-party distribution terms. The
[Linux upstream license](https://github.com/amnezia-vpn/amneziawg-go/blob/v3.1.20260814/LICENSE)
requires redistribution notices. Treat the Windows client, its dependencies
and Wintun as separate license inputs. No binaries are redistributed here.

## Optional isolated Linux test

With the verified native binary available locally, run this from the checkout
as a regular user (no sudo):

```sh
python3 tests/integration/awg_linux_netns.py /path/to/amneziawg-go --sha256 VERIFIED_BINARY_SHA256
```

This opt-in lab needs unprivileged user, mount and network namespaces, a usable
`/dev/net/tun`, OpenSSL and iproute2. It creates local peers and throwaway keys;
it does not install a runtime or contact external peers. It tests the native
Linux runtime, not desktop Polkit, systemd-resolved, or Windows.

For the offscreen desktop HTTP stability test, use the project's Python
environment (with PySide6) as a regular user:

~~~sh
python3 tests/integration/awg_http_app_netns.py --preflight
python3 tests/integration/awg_http_app_netns.py --artifact /path/to/verified-socksicle-archive.tar.xz
~~~

The second command accepts only the pinned archive or its exact executable.
Add `--soak` for 180 consecutive small requests at roughly one per second.
It starts the actual Socksicle window and Linux AWG runtime in throwaway
namespaces. A test-only authorization bridge replaces desktop Polkit; no
system helper is installed. The HTTP peer listens only on its tunnel
interface. The test checks the exact page before, during and after a connection,
IPv4/IPv6 paths, traffic counters, engine restart, and network cleanup.
It makes no internet requests and does not exercise systemd-resolved or Windows.

Both Linux runs completed three connect/disconnect cycles. The short run
verified 126 responses, including 120 consecutive probes in 18.13 seconds.
The soak verified 186 responses, including 180 consecutive probes in 180.20
seconds; the peer handshake renewed during it. IPv4-only and dual-stack
profiles passed. The direct IPv6 control probe was blocked while connected
and worked after disconnect. After each test-engine kill, Socksicle restored
HTTP in 0.80 and 0.84 seconds, respectively. It removed the old interfaces and
routes, but the killed engines left UAPI socket files until the private mount
namespaces exited. The host's links, routes and rules were unchanged.
