# Roadmap

### Completed:

- [x] Automatic proxy core selection (sing-box + transparent xray-bridge)
- [x] SOCKS5 and system-wide TUN modes (with Bypass LAN support)
- [x] Routing rules (Per-App, domain, IP/CIDR) and routing profiles (JSON import/export)
- [x] Clash API integration for live server hot-switching
- [x] Certificate pinning (`pinSHA256` / `pcs`, `verify_peer_cert_by_name` / `pcn`)
- [x] Subscription import (HTTPS, Base64, SIP008) with auto-updates and group pinning
- [x] Hardened subscription fetcher with SSRF protection and read deadlines
- [x] MUX (multiplexing) and TLS fragmentation tunnel settings
- [x] Real-time TCP handshake and HTTP latency checks
- [x] Smart server filters (by protocol, country, ping, offline) and sorting
- [x] Material 3 interface with dynamic Material You wallpaper accent extraction
- [x] Modernized system tray menu with status indicator and mode switch
- [x] Power-user keyboard shortcuts for quick actions
- [x] Single-instance lock and window restoration on secondary launch
- [x] Linux Polkit capability escalation and AppImage binary sync
- [x] Linux one-line installer with AppImage and source build options
- [x] Multi-edition packages (Standard, With-Xray, Coreless for Windows and Linux)
- [x] Automated test suite (500+ unit and integration tests)

#### Protocols:
- [x] Shadowsocks
- [x] VLESS (including XHTTP and Reality)
- [x] Hysteria 2
- [ ] 🚧 VMess
- [ ] 🚧 Trojan
- [ ] 🚧 TUIC

### Planned:

- [ ] Kill Switch 2.0
- [ ] Complete automatic in-app updates
- [ ] Delta updates
- [ ] IPv6 support
- [ ] URLTest and automatic server selection
- [ ] Automatic failover
- [ ] Traffic statistics
- [ ] Proxy sharing
