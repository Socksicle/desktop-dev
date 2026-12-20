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

Socksicle 是一款适用于 Windows 和 Linux 的 Material 3 设计风格桌面代理客户端。

<br>

| 主界面 | 设置 | 关于 |
|:---:|:---:|:---:|
| <img src="assets/readme/main.png" width="260" alt="Socksicle 主界面"> | <img src="assets/readme/settings.png" width="260" alt="Socksicle 设置界面"> | <img src="assets/readme/about.png" width="260" alt="Socksicle 关于界面"> |

 </div>

## 快速开始

Socksicle 是客户端，不提供 VPN 服务。请准备自己的服务器链接或 HTTPS 订阅。

1. 打开 [GitHub Releases](https://github.com/Socksicle/desktop/releases)，选择 x86-64 的 **Socksicle**。它内置 sing-box 和 Xray。
   - **Windows：**运行 x64 的 `.exe` 安装程序，或解压便携版 ZIP 后打开 Socksicle。
   - **Linux：**赋予 `.AppImage` 文件执行权限并运行，或解压 `.tar.xz` 后启动 Socksicle。
2. 打开 Socksicle，导入服务器链接或 HTTPS 订阅。
3. 选择服务器，点击**连接**。

**代理与 TUN：**代理模式为使用代理的应用提供本地 SOCKS5/HTTP 代理。TUN 按你的规则路由系统流量，可能需要系统授权。

如果你已有自己的内核，可以选择不含代理内核的 **Socksicle App Only** 版本。旧版发布中称为 `Coreless`。大多数用户选择主版本 Socksicle 即可。

## 功能特性

- 为 Shadowsocks、VLESS、Hysteria 2 等配置自动选择内核。VLESS XHTTP 使用 Xray。
- 自动刷新订阅，支持按应用、域名或 IP/CIDR 设置路由规则并保存为配置方案。
- 局域网代理共享（可选身份验证和二维码）、延迟检测、系统托盘和浅色／深色主题。

**AmneziaWG（开发版测试功能）：**可选的外部运行组件，仅支持基础 TUN。不使用 Socksicle 的 DNS 规则；Kill Switch 已启用或仍在保护时，无法建立连接。请参阅 [AmneziaWG 安装与限制](packaging/AmneziaWG.md)。

## 帮助与文档

- [桌面端参考文档（英文）](docs/desktop.md)：协议支持表、源码运行、内核配置，以及配置和日志位置。
- [反馈问题](https://github.com/Socksicle/desktop/issues) · [Telegram](https://t.me/iwtsddev) · [参与贡献](CONTRIBUTING.md)。
- [安全政策](SECURITY.md)：私下报告漏洞、本地数据说明和 Kill Switch 的限制。

## 开源许可

Socksicle 采用 [MIT](LICENSE) 许可证。第三方组件保留各自的许可证。
