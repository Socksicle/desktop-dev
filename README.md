<div align="center"> <img src="icon.svg" width="88" height="88" alt="Socksicle Logo">
  <h1>Socksicle</h1>
<p>
    <a href="https://github.com/Socksicle/desktop/releases"><img src="https://img.shields.io/github/v/release/Socksicle/desktop?include_prereleases&style=flat-square&label=release&labelColor=1D1B20&color=6750A4" alt="Release"></a>
    <a href="https://github.com/Socksicle/desktop/releases"><img src="https://img.shields.io/badge/platform-Windows%20%7C%20Linux-6750A4?style=flat-square&labelColor=1D1B20" alt="Platform"></a>
    <a href="https://github.com/Socksicle/desktop/actions"><img src="https://img.shields.io/github/actions/workflow/status/Socksicle/desktop/release.yml?style=flat-square&label=build&labelColor=1D1B20" alt="Build"></a>
  <a href="https://github.com/Socksicle/desktop/releases"><img src="https://img.shields.io/badge/status-beta-EAB308?style=flat-square&labelColor=1D1B20" alt="Status: Beta"></a>
    <a href="LICENSE"><img src="https://img.shields.io/github/license/Socksicle/desktop?style=flat-square&labelColor=1D1B20&color=6750A4" alt="License"></a>
    <a href="https://t.me/iwtsddev"><img src="https://img.shields.io/badge/Telegram-%40iwtsddev-26A5E4?style=flat-square&logo=telegram&logoColor=white&labelColor=1D1B20" alt="Telegram"></a>
</p>
 
[English](README.md) · [Русский](README_ru.md) · [简体中文](README_zh.md)

Socksicle is a desktop proxy client for Windows and Linux. It manages the `sing-box` and Xray proxy cores and routes traffic through a local SOCKS5 proxy or a system-wide TUN interface.

<br>

| Main window | Settings | About |
|:---:|:---:|:---:|
| <img src="assets/readme/main.png" width="260" alt="Socksicle main window"> | <img src="assets/readme/settings.png" width="260" alt="Socksicle settings screen"> | <img src="assets/readme/about.png" width="260" alt="Socksicle about screen"> |

 </div>


<br>

## Features

- **Protocols:** Shadowsocks, VLESS, VMess, Hysteria 2, Trojan, and TUIC.
- **Proxy cores:** `sing-box` and Xray, selected automatically or configured for a profile where supported.
- **Connection modes:** local SOCKS5 proxy (default `127.0.0.1:1080`) and system-wide TUN.
- **Subscriptions:** HTTPS links, Base64 link lists, and SIP008 JSON, with subscription updates.
- **Security:** safe subscription fetching with SSRF protection and restricted redirects.
- **Other:** connection latency checks, system-tray controls, and light/dark themes.

Subscription URLs must use HTTPS. The client checks resolved and redirected destinations and limits response size and read time. See [Security](SECURITY.md) for responsible vulnerability reporting and local-data considerations.

## Protocol and core support

| Protocol | Supported core(s) | Notes |
|---|---|---|
| Shadowsocks | `sing-box`, Xray | SIP003 plugin fields are parsed but not passed to the cores. |
| VLESS | `sing-box`, Xray | XHTTP transport requires Xray. |
| VMess | `sing-box`, Xray | Common TCP, WebSocket, and gRPC transports. |
| Hysteria 2 | `sing-box` | `hysteria2://` and `hy2://` links. |
| Trojan | `sing-box` | |
| TUIC | `sing-box` | TUIC v5. |

The importer also recognizes `trojan-go://` and encrypted Socksicle share links (`tws3://`). Actual transport and option support depends on the selected core and its version. Socksicle currently requires `sing-box` 1.14 or newer; Xray is required for Xray-only transports such as VLESS XHTTP.

## Download and install

Get release packages from [GitHub Releases](https://github.com/Socksicle/desktop/releases). Published native packages currently target x86-64.

### Linux

Socksicle can be installed as an AppImage or built directly from source:

- **Prebuilt AppImage:**
  ```bash
  curl -fsSL https://iwtsd.online/socksicle/get | bash
  ```

- **Install from source (Recommended for Linux stability):**
  Installing from source uses your distribution's native Python, Qt, and Wayland libraries, providing optimal integration with system themes and display servers without AppImage or FUSE containerization quirks:
  ```bash
  curl -fsSL https://iwtsd.online/socksicle/get | bash -s -- --source
  ```
  The installer automatically clones the repository to `~/.local/share/socksicle/source`, sets up a dedicated virtual environment, configures the `sing-box` core, and adds desktop integration (`~/.local/bin/socksicle` and `.desktop` entry).

- **Manual installation:**
  Download an AppImage or archive from the releases page:
  ```bash
  chmod +x Socksicle-<version>-x86_64.AppImage
  ./Socksicle-<version>-x86_64.AppImage

  # Or extract the archive:
  tar -xf Socksicle-<version>-Linux-x86_64.tar.xz
  ./Socksicle/socksicle
  ```

Review [`packaging/linux/install.sh`](packaging/linux/install.sh) before running the installer if you want to inspect its behavior. The TUN mode on Linux may request authorization to grant the `sing-box` binary network capabilities. The prompt is mediated through Polkit (`pkexec`); the required tools depend on the distribution.

### Windows

Download and run `Socksicle-Setup-<version>-x64.exe`, or extract a `Windows-Portable` ZIP and run `Socksicle.exe`. Setup packages are available in standard and With-Xray editions; portable packages also include a Coreless edition.

TUN mode on Windows requires administrator authorization and the Wintun driver (`wintun.dll`), which is included in the standard and With-Xray releases.

### Release editions

| Edition | Bundled cores | When to choose it |
|---|---|---|
| Standard | `sing-box` | Default option for protocols supported by `sing-box`. |
| With-Xray | `sing-box` and Xray | Needed for Xray-only transports, including VLESS XHTTP. |
| Coreless | None | Smaller package; provide compatible cores in the app's `bin/` directory or on `PATH`. |

Linux releases include all three editions as AppImage and `.tar.xz`. Windows releases include standard and With-Xray setup installers and standard, With-Xray, and Coreless portable ZIPs.

## Quick start

1. Start Socksicle and add a server by pasting a supported link, or add an HTTPS subscription URL.
2. Select a connection mode:
   - **SOCKS5:** connect compatible applications to `127.0.0.1:1080` (or the configured local port).
   - **TUN:** route system traffic through the selected proxy. This needs platform-specific permissions and may conflict with other VPN or firewall software.
3. Select a server and connect.

## Run from source

Requirements: Python 3.10 or newer. Core binaries are needed to establish a proxy connection. For Linux, install the Qt system libraries required by PySide6 for your distribution; the test workflow lists the Ubuntu packages it uses.

```bash
git clone https://github.com/Socksicle/desktop.git
cd desktop
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python main.py
```

In Windows PowerShell, activate the environment with:

```powershell
.venv\Scripts\Activate.ps1
```

Place core binaries in the application `bin/` directory or on `PATH`. Socksicle also looks for binaries in the per-user configuration directory (for example, `%APPDATA%\socksicle\bin\singbox\` on Windows and `~/.config/socksicle/bin/singbox/` on Linux).

```text
bin/
├── singbox/
│   ├── sing-box       # Linux; sing-box 1.14+
│   ├── sing-box.exe   # Windows; sing-box 1.14+
│   └── wintun.dll     # Windows TUN driver
└── xray/
    ├── xray           # Linux
    └── xray.exe       # Windows
```

Command-line options:

- `--minimized` / `-m`: start minimized to the system tray when available.
- `--debug`: enable full `sing-box` debug logging.

## Configuration and logs

| Platform | Configuration | Logs |
|---|---|---|
| Windows | `%APPDATA%\socksicle\` | `%LOCALAPPDATA%\socksicle\logs\` |
| Linux | `$XDG_CONFIG_HOME/socksicle/` (default `~/.config/socksicle/`) | `logs/` inside the configuration directory |

Settings, server profiles, and subscription data are stored locally. Some credential fields are encrypted at rest with AES-GCM, but the encryption key is bundled with the application; this is not a secure vault and does not protect data from someone who can access the same account or application files. Exported profiles may contain credentials in plaintext. Protect your configuration directory and exports accordingly.

## Known limitations

- TUN behavior depends on OS firewall, routing, and other VPN software. This feature is still evolving; after an interrupted session, inspect your network state before assuming protection is active.
- Xray does not support DNS-over-TLS (`tls://`) in this application; use DNS-over-HTTPS (`https://`) or `sing-box` for DoT.
- macOS is not supported.

## Help and contributing

- [Open an issue](https://github.com/Socksicle/desktop/issues) for bugs and feature requests. Do not post security-sensitive details publicly; follow [SECURITY.md](SECURITY.md).
- See [CONTRIBUTING.md](CONTRIBUTING.md) for development setup, tests, and pull request guidance.
- Community updates: [Telegram @iwtsddev](https://t.me/iwtsddev).

## License

Socksicle is licensed under the [MIT License](LICENSE). Bundled `sing-box`, Xray, and other third-party components are subject to their respective licenses.
