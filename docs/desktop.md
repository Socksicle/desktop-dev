# Socksicle Desktop reference

## Protocol support

This table records the available protocols and the documented test status. A
listed protocol without a recorded test result is not a compatibility guarantee.

| Protocol | Documented test status |
|---|---|
| Shadowsocks (including SIP003 plugins) | Tested |
| VLESS | Tested (including XHTTP, which requires Xray) |
| VMess | Not recorded here |
| Hysteria 2 | Tested |
| Trojan | Not recorded here |
| TUIC | Not recorded here |
| AnyTLS | Not recorded here |
| SOCKS (4/4a/5) | Not recorded here |
| HTTP / HTTPS | Not recorded here |
| SSH | Not recorded here |

Socksicle uses sing-box by default and uses the Xray bridge for profiles that
require it. AmneziaWG is separate; see the [dev beta setup and test notes](../packaging/AmneziaWG.md).

Subscriptions use HTTPS and can contain Base64-encoded links or SIP008 data. The
client checks destinations and redirects and limits response size and read time.

## Installation and source setup

Choose the main **Socksicle** package from [GitHub Releases](https://github.com/Socksicle/desktop/releases)
if you want both engines included. Build formats vary by release. Older releases
call the optional build without bundled proxy engines `Coreless`.

On Linux, review the [installer script](../packaging/linux/install.sh), then run
`bash packaging/linux/install.sh --variant=standard` from the checkout for the
AppImage or use `--source` for a source installation. The source installer uses
system Python and Qt, sets up a virtual environment and adds desktop integration.

For a manual source checkout, follow the [development setup](../CONTRIBUTING.md#development-setup)
for Python 3.10+ and Linux Qt libraries. With the virtual environment active and
the proxy engines available (see below), run `python main.py` from the checkout.

- `--minimized` / `-m`: start in the system tray.
- `--debug`: enable detailed sing-box debug logging.

### Updates on Linux

Open **About** and click the version to look for an official release. The app
does not install updates automatically. A clone you use for development is
never rewritten by the Linux updater. Update that clone with Git yourself.

Install with the current `--source` installer to enable in-app source updates.
The installer can migrate an older clean source installation without checking
out anything over its existing files. Source OTA fetches the exact stable release
tag and keeps the existing installation until the staged source passes its
startup check. If the Python requirements change, rerun the source installer.
The preceding managed slot is retained behind `previous-source`.

An AppImage from this workflow can update to the same edition on the same
channel. With an optional `zsync` or `zsync2` command available, Socksicle tries the
smaller transfer first. It offers the full AppImage and its size separately if
delta is unavailable. The AppImage must be in a user-writable executable folder.
Socksicle verifies the whole result against official release metadata before
running it. A checksum is not an independently signed maintainer attestation.
The previous AppImage is kept in the `.socksicle-ota` folder next to the executable.
A failed restart rolls the application back; it does not revert user data.
Without Xray installations and channel changes require a manual selection.

### Using your own proxy engines

Place compatible binaries in `bin/` next to the app, in the `bin/` subdirectory
of your [configuration directory](#configuration-and-logs), or on `PATH`.

| Component | Requirement |
|---|---|
| sing-box | 1.14 or newer |
| Xray | 26 or newer |
| Wintun | `wintun.dll` for Windows TUN |

When supplying the app's `bin/` directory, use `singbox/sing-box` and
`xray/xray` on Linux, `singbox/sing-box.exe` and `xray/xray.exe` on Windows, and
`singbox/wintun.dll` for Windows TUN.

The local SOCKS5/HTTP proxy defaults to `127.0.0.1:1080`. Windows TUN requires
administrator authorization and Wintun. Linux TUN can ask for Polkit
authorization. Firewalls and other VPN clients can affect system routing.
After an interrupted session, check your network state before assuming that
traffic is protected. See the [security policy](../SECURITY.md#tun-kill-switch)
for Kill Switch requirements and limits. macOS is not supported.

## Configuration and logs

| Platform | Configuration | Main log |
|---|---|---|
| Windows | `%APPDATA%\socksicle\` | `%LOCALAPPDATA%\socksicle\logs\socksicle.log` |
| Linux | `$XDG_CONFIG_HOME/socksicle/` (default: `~/.config/socksicle/`) | `logs/socksicle.log` inside the configuration directory |

Settings, profiles, and subscriptions are stored locally. Redact logs,
configuration files, exports, and subscription URLs before sharing them.
See [local data considerations](../SECURITY.md#local-data-considerations).
