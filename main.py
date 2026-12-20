#!/usr/bin/env python3
"""Application entry point for Socksicle (Windows and Linux).

The shared startup flow lives here; platform-specific behaviour is delegated
to :mod:`utils.startup_utils`, which no-ops on every platform where a
Windows-only feature does not apply.
"""
import argparse
import logging
import os
import sys

from utils.startup_utils import (  # noqa: E402
    acquire_single_instance_lock,
    apply_high_dpi_policy,
    apply_language_from_settings,
    configure_pixmap_cache,
    desktop_file_name,
    find_usable_backend,
    initialize,
    install_native_handlers,
    notify_running_instance,
    setup_single_instance_server,
    show_already_running,
    show_backend_missing,
)
from PySide6.QtCore import QThreadPool, QTimer
from PySide6.QtWidgets import QApplication, QSystemTrayIcon
from PySide6.QtGui import QIcon

from ui.main_window import RoundedWindow
from utils.platform_utils import elevate_restart, get_app_dir, is_admin, is_linux, is_windows


def _apply_platform_style(app):
    """Pin Fusion + M3 dark palette on non-Windows; style QToolTip globally."""
    try:
        from utils.theme import M3Theme

        theme = M3Theme()
        app.setStyleSheet(theme.get_tooltip_style())

        if sys.platform == "win32":
            return

        from PySide6.QtGui import QColor, QPalette

        palette = QPalette()
        roles = {
            QPalette.ColorRole.Window: theme.surface,
            QPalette.ColorRole.WindowText: theme.on_surface,
            QPalette.ColorRole.Base: theme.surface_container_highest,
            QPalette.ColorRole.AlternateBase: theme.surface_container,
            QPalette.ColorRole.ToolTipBase: theme.surface_container_highest,
            QPalette.ColorRole.ToolTipText: theme.on_surface,
            QPalette.ColorRole.Text: theme.on_surface,
            QPalette.ColorRole.Button: theme.surface_container_high,
            QPalette.ColorRole.ButtonText: theme.on_surface,
            QPalette.ColorRole.BrightText: theme.error,
            QPalette.ColorRole.Highlight: theme.primary,
            QPalette.ColorRole.HighlightedText: theme.on_primary,
            QPalette.ColorRole.Link: theme.primary,
            QPalette.ColorRole.PlaceholderText: theme.on_surface_variant,
        }
        for group in (QPalette.ColorGroup.Active, QPalette.ColorGroup.Inactive,
                      QPalette.ColorGroup.Disabled):
            for role, color in roles.items():
                palette.setColor(group, role, QColor(color))
        app.setStyle("Fusion")
        app.setPalette(palette)
    except (AttributeError, TypeError, RuntimeError, ValueError) as e:
        logging.getLogger(__name__).debug("Platform style fallback skipped: %s", e)


def parse_args(argv=None):
    """Parse command line arguments for Socksicle."""
    parser = argparse.ArgumentParser(description="Socksicle Proxy Client")
    parser.add_argument(
        "-m", "--minimized",
        action="store_true",
        help="Start application minimized to system tray",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Run with debug logging and bypass single-instance/core cleanup checks",
    )
    parser.add_argument(
        "--restarted",
        action="store_true",
        help="Internal flag indicating application was restarted with elevation",
    )
    parser.add_argument(
        "--base-test", nargs="?", const="", default=None, metavar="VERSION",
        help="Test candidate modules and offscreen UI without opening the real profile or network",
    )
    if is_linux():
        parser.add_argument("--apply-linux-ota", nargs=2, help=argparse.SUPPRESS)
        parser.add_argument("--linux-ota-ready", type=int, help=argparse.SUPPRESS)
    args, _ = parser.parse_known_args(argv if argv is not None else sys.argv[1:])
    return args


def run_base_test(expected_version: str = "") -> int:
    """Minimal installed-app health test. Never perform normal startup here."""
    from pathlib import Path
    from PySide6.QtGui import QColor
    from ui.screen_main import ScreenMain
    from utils.ota_manifest import exact_version
    from utils.platform_utils import get_real_app_version
    from utils.theme import M3Theme

    try:
        actual = exact_version(get_real_app_version())
        if expected_version and actual != exact_version(expected_version):
            return 1
        os.environ["QT_QPA_PLATFORM"] = "offscreen"
        app = QApplication.instance() or QApplication(["socksicle-base-test", "-platform", "offscreen"])
        screen = ScreenMain(M3Theme(preset_key="custom", seed=QColor("#6054A4")))
        screen.resize(440, 640)
        screen.show()
        app.processEvents()
        if screen.grab().isNull() or screen.hero_btn.is_connected():
            return 1
        screen.close()
        nonce = os.environ.get("SOCKSICLE_BASE_TEST_NONCE")
        directory = os.environ.get("SOCKSICLE_BASE_TEST_DIR")
        if nonce or directory:
            import re
            if (not nonce or not re.fullmatch(r"[a-f0-9]{32}", nonce) or not directory
                    or not re.fullmatch(r"ota-[a-zA-Z0-9_]+", Path(directory).name)):
                return 1
            with (Path(directory) / "base-test.ok").open("x", encoding="utf-8") as marker:
                marker.write(f"{nonce}/{actual}")
        return 0
    except (OSError, RuntimeError, TypeError, ValueError):
        logging.getLogger("startup").exception("OTA base test failed")
        return 1


def _show_update_result(window, result, *, linux=False):
    from ui.message_box import MessageBox
    from utils.i18n import tr

    status, version = result
    key = f"update.result_{status}"
    show = MessageBox.information if status == "success" else MessageBox.warning
    title = "update.linux_result_title" if linux else "update.result_title"
    show(window, tr(title), tr(key).format(version=version), theme=window.theme)


def main(argv=None):
    if sys.stdout is None:
        try:
            sys.stdout = open(os.devnull, "w", encoding="utf-8")
        except OSError:
            pass
    if sys.stderr is None:
        try:
            sys.stderr = open(os.devnull, "w", encoding="utf-8")
        except OSError:
            pass
    args = parse_args(argv)
    if args.base_test is not None:
        sys.exit(run_base_test(args.base_test))
    if is_linux() and args.apply_linux_ota:
        from pathlib import Path
        from utils.linux_ota import apply_linux_update

        job, fd = args.apply_linux_ota
        sys.exit(apply_linux_update(Path(job), int(fd)))
    if args.debug:
        from utils.engines import singbox_config
        singbox_config.set_debug_logs(True)
    initialize()
    apply_high_dpi_policy()

    if is_windows() and not args.restarted and not is_admin():
        try:
            from utils.startup_utils import _read_settings_file
            if bool(_read_settings_file().get("run_as_admin", False)):
                elevate_restart()
        except (OSError, ValueError) as e:
            logging.getLogger("startup").debug("Run-as-admin check skipped: %s", e)

    # Single-instance guard: refuse a second instance before it can race on
    # local port binds, PID markers, or settings.json writes.
    # Bypassed in --debug mode so UI changes can be tested alongside a live VPN.
    if args.debug:
        instance_lock = None
    else:
        lock_timeout_ms = 2000 if getattr(args, "restarted", False) else 0
        instance_lock = acquire_single_instance_lock(timeout_ms=lock_timeout_ms)

    app = QApplication(sys.argv)
    app.setApplicationName("Socksicle")
    app.setDesktopFileName(desktop_file_name())

    if args.debug:
        single_instance_server = None
    else:
        if instance_lock is None:
            if not args.minimized and notify_running_instance():
                logging.getLogger("startup").info("Existing instance notified to activate; exiting.")
                sys.exit(0)
            if args.minimized:
                sys.exit(0)
            apply_language_from_settings()
            show_already_running()
            sys.exit(0)
        app._instance_lock = instance_lock  # holds the lock until process exit
        single_instance_server = setup_single_instance_server(app)

    configure_pixmap_cache()
    _apply_platform_style(app)
    from utils.font_utils import apply_app_font_smoothing
    apply_app_font_smoothing(app)

    icon_path = get_app_dir() / "icon.svg"
    if icon_path.exists():
        try:
            from utils.icons import app_icon
            from utils.theme import M3Theme
            ic = app_icon(M3Theme(), icon_path=icon_path)
            app.setWindowIcon(ic if (ic is not None and not getattr(ic, "isNull", lambda: False)()) else QIcon(str(icon_path)))
        except (ImportError, OSError, RuntimeError, ValueError, TypeError) as e:
            logging.getLogger("startup").debug("Failed to apply themed app icon, falling back: %s", e)
            app.setWindowIcon(QIcon(str(icon_path)))

    from utils.killswitch import KillSwitchManager
    guard = KillSwitchManager.get_instance()
    guard.discover(read_only=args.debug)
    if guard.is_active and not args.debug:
        def recover_guard():
            try:
                guard.recover()
            except (OSError, RuntimeError, ValueError) as error:
                logging.getLogger("startup").warning("Kill Switch recovery requires attention: %s", error)
        QThreadPool.globalInstance().start(recover_guard)
    # A missing engine must not lock the user out of explicit firewall recovery.
    if find_usable_backend() is None and not guard.is_active and not guard.legacy_warning:
        show_backend_missing()
        sys.exit(1)

    if not args.debug:
        from utils.engines.engine_manager import cleanup_stale_core_processes
        cleanup_stale_core_processes()

    window = RoundedWindow()
    install_native_handlers(app, window)
    if is_windows():
        from utils.updater import take_windows_update_result
        update_result = take_windows_update_result()
        if update_result is not None:
            QTimer.singleShot(0, lambda: _show_update_result(window, update_result))
    elif is_linux():
        from utils.linux_ota import mark_linux_gui_ready, take_linux_update_result

        update_result = take_linux_update_result()
        if update_result is not None:
            QTimer.singleShot(0, lambda: _show_update_result(window, update_result, linux=True))
        if args.linux_ota_ready is not None:
            QTimer.singleShot(0, lambda: mark_linux_gui_ready(args.linux_ota_ready))

    if single_instance_server is not None:
        try:
            single_instance_server.activated.connect(window.show_and_activate)
            if single_instance_server.activation_requested:
                window.show_and_activate()
        except Exception as e:
            logging.getLogger("startup").debug("Failed to connect single-instance activation: %s", e)

    if args.minimized:
        if QSystemTrayIcon.isSystemTrayAvailable():
            logging.getLogger("startup").info("Starting minimized to system tray (--minimized)")
        else:
            logging.getLogger("startup").info(
                "System tray is not available; showing main window instead of starting minimized."
            )
            window.show()
    else:
        window.show()

    try:
        sys.exit(app.exec())
    except KeyboardInterrupt:
        logging.getLogger("startup").info("Received KeyboardInterrupt, shutting down...")
        if hasattr(window, "quit_app") and callable(window.quit_app):
            window.quit_app()
        sys.exit(0)


if __name__ == "__main__":
    main()