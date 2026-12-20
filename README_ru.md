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

Socksicle — десктопный прокси-клиент для Windows и Linux с интерфейсом в стиле Material 3.

<br>

| Главное окно | Настройки | О программе |
|:---:|:---:|:---:|
| <img src="assets/readme/main.png" width="260" alt="Главное окно Socksicle"> | <img src="assets/readme/settings.png" width="260" alt="Экран настроек Socksicle"> | <img src="assets/readme/about.png" width="260" alt="О программе Socksicle"> |

 </div>

## Быстрый старт

Socksicle — клиент, а не VPN-провайдер. Для подключения нужна своя ссылка на сервер или HTTPS-подписка.

1. На странице [GitHub Releases](https://github.com/Socksicle/desktop/releases) выберите **Socksicle** для x86-64. В сборку входят sing-box и Xray.
   - **Windows:** запустите установщик `.exe` для x64 или распакуйте портативный ZIP и откройте Socksicle.
   - **Linux:** разрешите запуск файла `.AppImage` и откройте его или распакуйте архив `.tar.xz` и запустите Socksicle.
2. Откройте Socksicle и импортируйте ссылку на сервер или HTTPS-подписку.
3. Выберите сервер и нажмите **Подключиться**.

**Прокси или TUN:** режим прокси поднимает локальный SOCKS5/HTTP-прокси для приложений, которые его используют. TUN направляет системный трафик по вашим правилам и может запросить системные разрешения.

Если у вас уже есть свои ядра, можно взять **Socksicle App Only** — сборку без встроенных прокси-ядер. В старых релизах она называется `Coreless`. Для большинства пользователей подойдёт основная сборка Socksicle.

## Возможности

- Автоматический выбор ядра для профилей, например Shadowsocks, VLESS и Hysteria 2. VLESS XHTTP использует Xray.
- Автообновление подписок и профили маршрутизации с правилами по приложениям, доменам и IP/CIDR.
- Общий прокси в локальной сети с необязательной авторизацией и QR-кодами, проверка задержки, управление из трея и светлая и тёмная темы.

**AmneziaWG (бета в dev-версии):** отдельное необязательное ядро только для базового TUN. Правила DNS Socksicle не применяются. Подключение блокируется, если Kill Switch включён или его защита ещё активна. См. [настройку и ограничения AmneziaWG](packaging/AmneziaWG.md).

## Помощь и документация

- [Справка по приложению (на английском)](docs/desktop.md): таблица протоколов, запуск из исходников, настройка ядер, конфигурация и логи.
- [Сообщить об ошибке](https://github.com/Socksicle/desktop/issues) · [Telegram](https://t.me/iwtsddev) · [Участие в разработке](CONTRIBUTING.md).
- [Политика безопасности](SECURITY.md): приватные отчёты об уязвимостях, локальные данные и ограничения Kill Switch.

## Лицензия

Socksicle распространяется под лицензией [MIT](LICENSE). Сторонние компоненты сохраняют свои лицензии.
