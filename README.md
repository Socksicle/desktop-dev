<div align="center"> <img src="icon.svg" width="88" height="88" alt="Socksicle Logo">
  <h1>Socksicle</h1>
<p>
    <a href="https://github.com/Socksicle/desktop/releases"><img src="https://img.shields.io/github/v/release/Socksicle/desktop?include_prereleases&style=flat-square&label=release&labelColor=1D1B20&color=6750A4" alt="Release"></a>
    <a href="https://github.com/Socksicle/desktop/releases"><img src="https://img.shields.io/badge/platform-Windows%20%7C%20Linux-6750A4?style=flat-square&labelColor=1D1B20" alt="Platform"></a>
    <a href="https://github.com/Socksicle/desktop/actions/workflows/test.yml"><img src="https://img.shields.io/github/actions/workflow/status/Socksicle/desktop/test.yml?branch=main&style=flat-square&label=tests&labelColor=1D1B20" alt="Tests"></a>
  <a href="https://github.com/Socksicle/desktop/releases"><img src="https://img.shields.io/badge/status-beta-EAB308?style=flat-square&labelColor=1D1B20" alt="Status: Beta"></a>
    <a href="LICENSE"><img src="https://img.shields.io/github/license/Socksicle/desktop?style=flat-square&labelColor=1D1B20&color=6750A4" alt="License"></a>
    <a href="https://t.me/iwtsddev"><img src="https://img.shields.io/badge/Telegram-%40iwtsddev-26A5E4?style=flat-square&logo=telegram&logoColor=white&labelColor=1D1B20" alt="Telegram"></a>
</p>
 
[English](README.md) · [Русский](README_ru.md) · [简体中文](README_zh.md)

Socksicle is a desktop proxy client for Windows and Linux with a Material 3 interface.

<br>

| Main window | Settings | About |
|:---:|:---:|:---:|
| <img src="assets/readme/main.png" width="260" alt="Socksicle main window"> | <img src="assets/readme/settings.png" width="260" alt="Socksicle settings screen"> | <img src="assets/readme/about.png" width="260" alt="Socksicle about screen"> |

 </div>

## Get started

Socksicle is a client, not a VPN provider. Bring your own server link or HTTPS subscription.

1. Open [GitHub Releases](https://github.com/Socksicle/desktop/releases) and choose **Socksicle** for x86-64. It includes sing-box and Xray.
   - **Windows:** run the x64 setup `.exe`, or extract the portable ZIP and open Socksicle.
   - **Linux:** make the `.AppImage` executable and run it, or extract the `.tar.xz` and launch Socksicle.
2. Open Socksicle and import your server link or HTTPS subscription.
3. Pick a server and click **Connect**.

**Proxy vs TUN:** Proxy mode provides a local SOCKS5/HTTP proxy for apps that use it. TUN routes system traffic according to your rules and may require OS authorization.

Already have your own engines? **Socksicle App Only** is the optional build without bundled proxy engines; older releases label it `Coreless`. Most users should choose the main Socksicle build.

## Features

- Automatic engine selection for profiles such as Shadowsocks, VLESS, and Hysteria 2. VLESS XHTTP uses Xray.
- Subscription auto-refresh and routing profiles with rules by app, domain, or IP/CIDR.
- LAN proxy sharing with optional authentication and QR codes, latency checks, tray controls, and light and dark themes.

**AmneziaWG (dev beta):** An optional external runtime for basic TUN only. Socksicle DNS rules do not apply, and a connection is blocked while the Kill Switch is enabled or active. See the [AmneziaWG setup and limits](packaging/AmneziaWG.md).

## Help and documentation

- [Desktop reference (English)](docs/desktop.md): protocol matrix, source and engine setup, configuration and logs.
- [Report an issue](https://github.com/Socksicle/desktop/issues) · [Telegram](https://t.me/iwtsddev) · [Contributing](CONTRIBUTING.md).
- [Security policy](SECURITY.md): private vulnerability reports, local data, and Kill Switch limits.

## License

Socksicle is licensed under [MIT](LICENSE). Third-party components retain their respective licenses.
