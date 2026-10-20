# Socksicle

Socksicle is a desktop client for managing proxy servers and subscriptions on Windows and Linux. It does not implement proxy protocols itself: it builds a config, runs sing-box or Xray, and exposes the result as a local SOCKS5 proxy or a TUN interface.

It imports links and HTTPS subscriptions, tests latency, and connects through SOCKS5 or TUN. A kill switch can block traffic that would leave the tunnel.

Version 0.1 is a release candidate. Expect bugs and breaking changes.

| Main | Settings | About |
|:---:|:---:|:---:|
| <img src="assets/readme/main.png" width="260" alt="Main window with the connect button and the server list"> | <img src="assets/readme/settings.png" width="260" alt="Settings screen with grouped options"> | <img src="assets/readme/about.png" width="260" alt="About screen with version and device information"> |

## Install

Builds are on [GitHub Releases](https://github.com/Socksicle/desktop/releases). Bugs and questions go to [Issues](https://github.com/Socksicle/desktop/issues), updates are posted on [Telegram](https://t.me/iwtsddev).

- Windows: installer `Socksicle-Setup-<version>-x64.exe`, or portable `Socksicle-<version>-Windows-Portable-x64.zip`.
- Linux: AppImage.

```bash
chmod +x Socksicle-<version>-x86_64.AppImage
./Socksicle-<version>-x86_64.AppImage
```

macOS is not supported.

## First run

1. Add a server from a link (`vless://`, `ss://`, `hysteria2://`, and more below) or add a subscription URL.
2. Leave the engine on Auto, or pick sing-box or Xray yourself.
3. Connect. The default is a local SOCKS5 proxy; enable TUN to send all system traffic through the tunnel.

Prebuilt builds include sing-box but not Xray. To use Xray, put the binary in `bin/xray/` or in `PATH`. When running from source, you supply the cores yourself. TUN mode needs administrator rights on Windows or Polkit on Linux, and on Windows `wintun.dll` must sit next to `sing-box.exe`.

## Protocol support

| Protocol | Engine |
|---|---|
| Shadowsocks, VLESS, VMess | sing-box, Xray |
| Hysteria 2, Trojan, TUIC | sing-box |

sing-box 1.14 or newer is expected, older versions get a warning at startup; Xray has no version check. VLESS over XHTTP requires Xray. Shadowsocks and Hysteria 2 are the best tested, the other protocols have had less real-world use. SIP003 plugin parameters in `ss://` links are stored but not passed to the engine, so servers that need a plugin will not connect.

Subscriptions must use HTTPS and can be a plain link list, Base64, or SIP008 JSON. Accepted link schemes:

```text
ss://  vless://  vmess://  hysteria2://  hy2://  trojan://  trojan-go://  tuic://  tws3://
```

## Run from source

```bash
git clone https://github.com/Socksicle/desktop.git
cd desktop
python -m venv .venv
source .venv/bin/activate      # .venv\Scripts\Activate.ps1 on Windows
pip install -e ".[dev]"
python main.py
```

Needs Python 3.10 or newer. Engine binaries are not in the repository; place them in `bin/` or in `PATH`:

```text
bin/
  singbox/
    sing-box        # Linux
    sing-box.exe    # Windows
    wintun.dll      # Windows, TUN mode
  xray/
    xray
    xray.exe
```

`--minimized` starts in the tray, `--debug` enables verbose sing-box logs. On Windows, `main.pyw` runs without a console window.

## Files and logs

| OS | Settings | Logs |
|---|---|---|
| Windows | `%APPDATA%\socksicle\` | `%LOCALAPPDATA%\socksicle\logs\` |
| Linux | `~/.config/socksicle/` | `~/.config/socksicle/logs/` |

The settings folder holds `servers.json`, `subscriptions.json`, `settings.json`, `engine_state/`, and cached avatars. To reset the app, close it and delete the folder.

## Limitations

- TUN mode and the kill switch are beta. TUN routes can survive a crash until the app is started again; kill switch rules (Windows Firewall or Linux nftables) can keep blocking traffic until they are reset or the machine reboots. The kill switch needs administrator or root rights, and on Windows it cannot be combined with TUN.
- Xray does not support DoT (`tls://`) nameservers. Use DoH (`https://`) with Xray, or use sing-box.
- Hysteria 2 obfs needs both a type and a password.
- Only one instance of the app can run at a time.

## Privacy

- TLS certificates are verified by default; insecure TLS is opt-in per server or for Hysteria 2.
- Subscription fetches reject private, loopback, link-local, and multicast addresses and stop after 2 MB or 5000 nodes.
- Passwords, keys, and UUIDs in `servers.json` are encrypted with AES-256-GCM, but the key ships with the app: that protects against casual reading of the file, not malware or disk forensics.
- There is no telemetry SDK. When connected, the IP card requests `http://ip-api.com/json` through the active proxy, and the About screen loads avatars from `avatars.githubusercontent.com`.

## Development

```bash
python -m pytest tests -q
```

Coding rules and test requirements are in [AGENTS.md](AGENTS.md).

## License

[MIT](LICENSE). sing-box and Xray-core are separate projects under their own licenses.
