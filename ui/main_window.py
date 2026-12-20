import logging
import math
import sys
import time
from dataclasses import dataclass, field
from threading import Event
from typing import Callable

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame, QDialog,
    QApplication, QLineEdit, QTextEdit, QPlainTextEdit,
)
from .message_box import MessageBox
from PySide6.QtCore import (
    Qt, QTimer, Slot, Signal, QRunnable, QThreadPool,
)
from PySide6.QtGui import QAction, QKeySequence, QShortcut, QRegion, QPainterPath, QColor
from urllib.parse import urlparse

from .header_bar import HeaderBar
from .tray_manager import TrayManager
from .notification import NotificationManager, NotificationType
from .add_server_dialog import AddServerDialog
from .connection_log_dialog import ConnectionLogDialog
from .taskbar_view import TaskbarView
from .screen_main import ScreenMain
from .screen_settings import SettingsScreen
from .screen_about import ScreenAbout
from .edit_subscription_dialog import EditSubscriptionDialog
from .expressive_stack import EXPERIMENTAL_UI_AVAILABLE, ExpressiveStack
from .bottom_fade_overlay import BottomFadeOverlay

from utils import twinsock
from utils.connection_manager import ConnectionManager
from utils.i18n import set_language, tr, trn
from utils.server_manager import ServerManager
from utils.server_model import ProxyProtocol, server_identity
from utils.server_filter import sort_servers
from utils.subscription_manager import SubscriptionManager
from utils.subscription_store import get_last_fetch_error
from utils.ping import DEFAULT_PING_METHOD, DEFAULT_PING_TIMEOUT, DEFAULT_PING_CONCURRENCY
from utils.theme import M3Theme, normalize_dynamic_primary
from utils.platform_utils import get_app_dir
from utils.window_utils import (
    configure_main_window,
    cursor_for_edge,
    get_default_window_size,
    get_resize_edge,
    restore_window_geometry,
    save_window_geometry,
    start_window_move,
    start_window_resize,
)
from utils.engines.engine_manager import get_engine, get_current_engine, EngineType
from utils.engines.xray_bridge import BridgeSwitchResult
from utils.startup_utils import show_backend_missing, show_singbox_outdated
from .anim_utils import motion_enabled
from .theme_transition import (
    ThemePaletteJob,
    ThemeSnapshotFade,
    apply_theme_tokens,
    theme_tokens,
)

log = logging.getLogger("main_window")


class _ToggleJob(QRunnable):
    """Run one ConnectionManager.toggle() off the GUI thread."""

    def __init__(self, manager, server, connect, *, entry_server=None, bridge_switch=False, finished=None):
        super().__init__()
        self._manager = manager
        self._server = server
        self._connect = connect
        self._entry_server = entry_server
        self._bridge_switch = bridge_switch
        self._finished = finished

    def run(self):
        result = BridgeSwitchResult.UNSUPPORTED
        try:
            if self._bridge_switch:
                result = self._manager.switch_xray_bridge(self._server)
            elif self._entry_server is None:
                self._manager.toggle(self._server, self._connect)
            else:
                self._manager.toggle(self._server, self._connect, entry_server=self._entry_server)
        except Exception:
            log.exception("Toggle job failed")
        finally:
            if self._finished is not None:
                if self._bridge_switch:
                    self._finished.emit(result)
                else:
                    self._finished.emit()


@dataclass
class _PauseRequest:
    server_key: str
    seconds: int
    cancelled: Event = field(default_factory=Event)
    wall_end: float = 0.0
    mono_end: float = 0.0
    resuming: bool = False


class _PauseJob(QRunnable):
    def __init__(self, request, apply, done, *, resume=False):
        super().__init__()
        self._request = request
        self._apply = apply
        self._done = done
        self._resume = resume

    def run(self):
        try:
            ok = self._apply(self._request.server_key, self._request.cancelled)
        except Exception:
            log.exception("Pause transition failed")
            ok = False
        self._done.emit(self._request, self._resume, ok)


class _ShutdownJob(QRunnable):
    """Stop the tunnel without releasing persistent Kill Switch protection."""

    def __init__(self, window):
        super().__init__()
        self._window = window

    def run(self):
        try:
            ok = self._window.connection_manager.disconnect(preserve_kill_switch=True) is not False
        except Exception as e:
            log.debug("Connection disconnect error on quit: %s", e)
            ok = False
        self._window._shutdownFinished.emit(ok)


class RoundedWindow(QWidget):

    _shutdownFinished = Signal(bool)
    _connectJobFinished = Signal()
    _bridgeSwitchJobFinished = Signal(object)
    _wakeDisconnectFinished = Signal(object, bool)
    _pauseFinished = Signal(object, bool, bool)
    _themePaletteReady = Signal(int, object)

    def __init__(self):
        super().__init__()
        self._quitting = False
        self._ota_shutdown: Callable[[bool], bool] | None = None
        self._kill_switch_pending = False
        self._connect_jobs_pending = 0
        self._bridge_switch_pending = False
        self._connectJobFinished.connect(self._on_connect_job_finished, Qt.QueuedConnection)
        self._bridgeSwitchJobFinished.connect(self._on_bridge_switch_job_finished, Qt.QueuedConnection)
        self._shutdownFinished.connect(self._on_shutdown_finished, Qt.QueuedConnection)
        self.server_manager = ServerManager()
        self.manual_servers = self.server_manager.manual_servers
        self.settings = self.server_manager.settings
        set_language(self.settings.get("language", "ru"))
        theme_preset = self.settings.get("theme_preset", "dynamic")
        self._initial_theme_pending = sys.platform.startswith("linux") and theme_preset == "dynamic"
        self.theme = M3Theme(
            preset_key=theme_preset,
            seed=self._custom_theme_seed(),
            spec=self.settings.get("theme_spec", "2021"),
            defer_dynamic=self._initial_theme_pending,
            cached_primary=self.settings.get("theme_dynamic_color") if self._initial_theme_pending else None,
        )
        self.theme.experimental_ui = EXPERIMENTAL_UI_AVAILABLE and bool(
            self.settings.get("experimental_ui", False)
        )
        self._filter_mode = 0
        self._selected_server_key = self.settings.get("selected_server_key", None)
        self._multihop_pair: tuple[str, str] | None = None

        self.setWindowTitle("Socksicle")
        if not restore_window_geometry(self, self.settings):
            def_w, def_h = get_default_window_size()
            configure_main_window(self, def_w, def_h)

        self._geometry_save_timer = QTimer(self)
        self._geometry_save_timer.setSingleShot(True)
        self._geometry_save_timer.setInterval(400)
        self._geometry_save_timer.timeout.connect(self._persist_window_geometry)

        icon_file = get_app_dir() / "icon.svg"
        self.icon_path = str(icon_file) if icon_file.exists() else "icon.svg"

        self.tray_manager = TrayManager(self.theme, self.icon_path)
        self._update_app_icon()
        self.notification_manager = NotificationManager(self.tray_manager, self.settings)
        self.tray_manager.showHideRequested.connect(self._toggle_visibility)
        self.tray_manager.quitRequested.connect(self.quit_app)
        self.tray_manager.connectRequested.connect(self._on_connect_from_tray)
        self.tray_manager.connectToggleRequested.connect(lambda: self.toggle_connection(True))
        self.tray_manager.disconnectRequested.connect(self._on_disconnect_from_tray)
        self.tray_manager.tunModeRequested.connect(self._on_tun_toggled)
        self.tray_manager.set_tun_mode(self.settings.get("tun_mode", False))
        if self._selected_server_key:
            self.tray_manager.set_selected_server(self._selected_server_key)
        self.tray_manager.update_status(is_connected=False)

        self.subscription_manager = SubscriptionManager(self.settings)
        self.connection_manager = ConnectionManager(self.settings)
        self.connection_manager.apply_settings(self.settings)
        self._pause = None
        self._pause_timer = QTimer(self)
        self._pause_timer.setSingleShot(True)
        self._pause_timer.timeout.connect(self._check_pause_deadline)
        self._pauseFinished.connect(self._on_pause_job_finished, Qt.QueuedConnection)
        self._wake_reconnect_key = None
        self._wake_entry_key = None
        self._wake_disconnect_cancel = None
        self._wakeDisconnectFinished.connect(self._on_wake_disconnect_finished, Qt.QueuedConnection)
        self._wake_reconnect_timer = QTimer(self)
        self._wake_reconnect_timer.setSingleShot(True)
        self._wake_reconnect_timer.timeout.connect(self._reconnect_after_wake)
        self.tray_manager.pauseRequested.connect(self._request_pause)
        self.tray_manager.resumePauseRequested.connect(self._resume_paused)
        self.tray_manager.cancelPauseRequested.connect(self._cancel_pause)
        self.tray_manager.tray_menu.aboutToShow.connect(self._sync_pause_tray)

        if self.settings.get("update_subs_on_startup", True):
            QTimer.singleShot(3000, self.subscription_manager.update_all)
        if self.settings.get("ping_on_startup", False):
            QTimer.singleShot(1500, self._ping_all_on_startup)

        self.connection_manager.statusChanged.connect(self.on_status_changed)
        self.connection_manager.connectionStateChanged.connect(self.on_connection_state_changed)
        self.connection_manager.pingResultReady.connect(self._on_active_path_check)
        self.connection_manager.pathCheckReset.connect(self._reset_active_path_check)
        self.connection_manager.logUpdated.connect(self.add_log)
        self.connection_manager.geoInfoReady.connect(self._on_geo_info_ready)
        self.connection_manager.killSwitchFailed.connect(self._on_killswitch_failed)
        self.connection_manager.killSwitchDisabled.connect(self._on_kill_switch_disabled)
        self.connection_manager.awgSwitchBlocked.connect(self._on_awg_switch_blocked, Qt.QueuedConnection)
        self.subscription_manager.updated.connect(self._on_sub_updated)
        self.subscription_manager.updateFailed.connect(self._on_sub_update_failed)

        self.log_dialog = ConnectionLogDialog(self, self.theme)
        self._theme_request_generation = 0
        self._theme_pool = QThreadPool(self)
        self._theme_pool.setMaxThreadCount(1)
        self._theme_palette_timer = QTimer(self)
        self._theme_palette_timer.setSingleShot(True)
        self._theme_palette_timer.setInterval(60)
        self._theme_palette_timer.timeout.connect(self._start_theme_palette)
        self._themePaletteReady.connect(self._apply_theme_palette, Qt.QueuedConnection)
        self._theme_dirty_screens = set()
        self._pinging_keys: set = set()
        self._refreshing_key = None
        self._background_sub_refresh_timer = QTimer(self)
        self._background_sub_refresh_timer.setSingleShot(True)
        self._background_sub_refresh_timer.setInterval(75)
        self._background_sub_refresh_timer.timeout.connect(self._refresh_server_list)

        self.main_layout = QVBoxLayout(self)
        margin = 10 if sys.platform == "win32" else 0
        self.main_layout.setContentsMargins(margin, margin, margin, margin)

        self.container = QFrame()
        self.container.setObjectName("rootContainer")
        self.container.setStyleSheet(
            f"QFrame#rootContainer {{ background-color: {self.theme.surface}; border-radius: 32px; border: none; outline: none; }}")
        self.main_layout.addWidget(self.container)
        self._theme_transition = ThemeSnapshotFade(self.container)

        self.inner_layout = QVBoxLayout(self.container)
        self.inner_layout.setContentsMargins(0, 0, 0, 0)
        self.inner_layout.setSpacing(0)

        self.header_bar = HeaderBar(self.theme, self.container)
        self.header_bar.closeRequested.connect(self.close)
        # Power-user shortcuts
        self._shortcut_search = QShortcut(QKeySequence("Ctrl+F"), self)
        self._shortcut_search.activated.connect(self._toggle_search_bar)
        self._shortcut_toggle = QShortcut(QKeySequence("Ctrl+X"), self)
        self._shortcut_toggle.activated.connect(self._on_toggle_connection_shortcut)
        self._shortcut_import = QShortcut(QKeySequence("Ctrl+V"), self)
        self._shortcut_import.activated.connect(self._on_auto_import_shortcut)
        self._shortcut_refresh = QShortcut(QKeySequence("Ctrl+R"), self)
        self._shortcut_refresh.activated.connect(self._on_refresh_subscription_shortcut)
        self.inner_layout.addWidget(self.header_bar)

        self.screen_stack = ExpressiveStack()

        self.screen_main = ScreenMain(
            self.theme,
            invert_scroll=self.settings.get("invert_scroll", False),
            ping_display_mode=self.settings.get("ping_display", 0),
        )
        self.screen_main.connectClicked.connect(self.on_vpn_switch_clicked)
        self.connection_manager.trafficUpdated.connect(self.screen_main.update_traffic_speed)
        self.screen_main.filterChanged.connect(self._on_filter_changed)
        self.header_bar.tunToggled.connect(self._on_tun_toggled)
        self.header_bar.set_tun_mode(self.settings.get("tun_mode", False), animate=False)
        self.screen_main.set_show_traffic_speed(self.settings.get("show_traffic_speed", True))

        self.server_panel = self.screen_main.server_panel
        self.server_panel.probe_settings = self.settings
        self._setup_multihop_actions()
        self.server_panel.serverSelected.connect(self._on_server_selected)
        self.server_panel.multiHopExitSelected.connect(self._on_multihop_exit_selected)
        self.server_panel.serverDeleted.connect(self._on_server_deleted)
        self.server_panel.groupCollapseToggled.connect(self._on_group_collapsed)
        self.server_panel.groupPingRequested.connect(self._on_ping_group)
        self.server_panel.groupRefreshRequested.connect(self._refresh_subscription)
        self.server_panel.groupEditRequested.connect(self._edit_subscription)
        self.server_panel.groupPinToggled.connect(self._toggle_group_pin)
        self.server_panel.groupDeleteRequested.connect(self._delete_subscription)
        self.server_panel.pingFinished.connect(self._on_group_ping_finished)
        self._ping_sort_pending = set()
        self._ping_sort_timer = QTimer(self)
        self._ping_sort_timer.setSingleShot(True)
        self._ping_sort_timer.timeout.connect(self._apply_live_ping_sort)
        self.server_panel.pingApplied.connect(self._schedule_live_ping_sort)

        self.screen_stack.addWidget(self.screen_main)

        self.screen_settings = SettingsScreen(self.settings, self.theme)
        self.screen_settings.themeChanged.connect(self._on_settings_theme_changed)
        self.screen_settings.settingChanged.connect(self._on_setting_value_changed)
        self.screen_settings.killSwitchRequested.connect(self._on_kill_switch_requested)
        self.screen_settings.killSwitchRecoveryRequested.connect(self._recover_kill_switch)
        from utils.killswitch import KillSwitchManager
        if getattr(KillSwitchManager.get_instance(), "legacy_warning", ""):
            self.screen_settings.show_legacy_kill_switch_warning()
        self.screen_settings.showLogsRequested.connect(self.show_log_dialog)
        self.screen_stack.addWidget(self.screen_settings)

        self.screen_about = ScreenAbout(self.theme, settings=self.settings)
        self.screen_about.showLogsRequested.connect(self.show_log_dialog)
        self.screen_stack.addWidget(self.screen_about)

        self.inner_layout.addWidget(self.screen_stack, 1)

        self.bottom_fade = BottomFadeOverlay(self.theme, self.container)

        from ui.theme_qss import set_role
        self.taskbar_container = QWidget(self.container)
        self.taskbar_container.setObjectName("taskbarContainer")
        self.taskbar_container.setAttribute(Qt.WA_TranslucentBackground, True)
        set_role(self.taskbar_container, "transparent-box")
        tc_layout = QHBoxLayout(self.taskbar_container)
        tc_layout.setContentsMargins(0, 0, 0, 0)
        tc_layout.setAlignment(Qt.AlignCenter)
        self.taskbar = TaskbarView(parent=self.taskbar_container, theme=self.theme)
        self.taskbar.tabChanged.connect(self._on_taskbar_tab_changed)
        self.taskbar.addClicked.connect(self.show_add_dialog)
        self._search_timer = QTimer(self)
        self._search_timer.setSingleShot(True)
        self._search_timer.setInterval(100)
        self._search_timer.timeout.connect(self._apply_search_query)
        self._search_text = ""
        self.taskbar.searchTextChanged.connect(self._on_search_text)
        tc_layout.addWidget(self.taskbar)

        self._dragging = False

        self.apply_theme_styles(refresh=False)
        self._refresh_server_list()
        self._layout_overlays()

    def paintEvent(self, event):
        super().paintEvent(event)
        self.schedule_initial_theme()

    def schedule_initial_theme(self) -> None:
        # Let the first paint finish (or the tray event loop start) before
        # reading desktop wallpaper and running the color extractor.
        if self._initial_theme_pending:
            self._initial_theme_pending = False
            QTimer.singleShot(0, self, self._start_initial_theme)

    def _start_initial_theme(self) -> None:
        # A settings change before this callback already queued a newer job.
        if self._theme_request_generation == 0:
            self._start_theme_palette()

    def _layout_overlays(self):
        w = self.container.width()
        h = self.container.height()
        if w <= 0 or h <= 0:
            return

        self._apply_container_mask()
        fade_h = 110
        self.bottom_fade.setGeometry(0, max(0, h - fade_h), w, fade_h)
        self.bottom_fade.raise_()

        self.taskbar_container.adjustSize()
        th = self.taskbar_container.height()
        self.taskbar_container.setGeometry(16, h - th - 22, max(0, w - 32), th)
        self.taskbar_container.raise_()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._layout_overlays()
        if hasattr(self, "_geometry_save_timer"):
            self._geometry_save_timer.start()

    def moveEvent(self, event):
        super().moveEvent(event)
        if hasattr(self, "_geometry_save_timer"):
            self._geometry_save_timer.start()

    def _persist_window_geometry(self):
        save_window_geometry(self, self.settings)
        self.server_manager.save_settings()

    def _apply_container_mask(self):
        """Ensure clean anti-aliased corners without 1-bit raster mask artifacts."""
        self.clearMask()
        self.container.clearMask()

    def _toggle_search_bar(self):
        if self.taskbar.is_search_open():
            focused = QApplication.focusWidget() or self.focusWidget()
            if focused is not self.taskbar.capsule.search_input:
                self.taskbar.capsule.search_input.setFocus()
                self.taskbar.capsule.search_input.selectAll()
                return
        self.taskbar.toggle_search()

    def _on_toggle_connection_shortcut(self):
        focused = QApplication.focusWidget() or self.focusWidget()
        if isinstance(focused, (QLineEdit, QTextEdit, QPlainTextEdit)) and not focused.isReadOnly():
            focused.cut()
            return
        self.toggle_connection()

    def _on_auto_import_shortcut(self):
        focused = QApplication.focusWidget() or self.focusWidget()
        if isinstance(focused, (QLineEdit, QTextEdit, QPlainTextEdit)) and not focused.isReadOnly():
            focused.paste()
            return
        if self.screen_stack.currentIndex() != 0:
            self.taskbar.select_tab(0)
        self.auto_import_from_clipboard()

    def _on_refresh_subscription_shortcut(self):
        focused = QApplication.focusWidget() or self.focusWidget()
        if isinstance(focused, (QLineEdit, QTextEdit, QPlainTextEdit)):
            return
        self.refresh_active_subscription()

    def refresh_active_subscription(self):
        if self._refreshing_key is not None:
            return
        subs = self.subscription_manager.subscriptions
        if not subs:
            self.notification_manager.notify(
                NotificationType.SUB_ERROR,
                tr("dlg.info"),
                tr("sub.no_subscriptions"),
            )
            return

        target_sub = None
        curr_srv = self.connection_manager.current_server
        if curr_srv:
            target_key = getattr(curr_srv, "key", None)
            for s in subs:
                if any(getattr(srv, "key", None) == target_key for srv in s.get("servers", [])):
                    target_sub = s.get("name")
                    break

        if not target_sub and self._selected_server_key:
            for s in subs:
                if any(server_identity(srv) == self._selected_server_key for srv in s.get("servers", [])):
                    target_sub = s.get("name")
                    break

        if not target_sub:
            target_sub = subs[0].get("name")

        if target_sub:
            self._refresh_subscription(target_sub)

    def _on_search_text(self, text: str):
        self._search_text = text or ""
        if self._search_text.strip():
            self._search_timer.start()
        else:
            self._search_timer.stop()
            self._apply_search_query()

    def _apply_search_query(self):
        self.server_panel.set_query(self._search_text)

    def _on_taskbar_tab_changed(self, idx: int):
        self._theme_transition.stop()
        target = self.screen_stack.widget(idx)
        if target in self._theme_dirty_screens:
            target.apply_theme(self.theme)
            self._theme_dirty_screens.discard(target)
        self.screen_stack.setCurrentIndex(idx)
        self.header_bar.tun_bar.setVisible(idx == 0)
        if idx == 0:
            self.header_bar.set_title("Socksicle")
        elif idx == 1:
            self.header_bar.set_title(tr("nav.settings"))
        elif idx == 2:
            self.header_bar.set_title(tr("nav.about"))
            self.screen_about.refresh_data()

    def _on_filter_changed(self, mode: int):
        self._filter_mode = mode
        self._refresh_server_list()

    def _custom_theme_seed(self):
        cand = QColor(str(self.settings.get("theme_custom_color", "")))
        return cand if cand.isValid() else None

    def _on_settings_theme_changed(self, key: str):
        self.settings["theme_preset"] = key
        # Coalesce rapidly picked colors with the existing settings flush
        # instead of doing a durable filesystem write on every click.
        self._geometry_save_timer.start()
        self._theme_request_generation += 1
        self._theme_pool.clear()
        self._theme_palette_timer.start()

    @Slot()
    def _start_theme_palette(self):
        if self._quitting:
            return
        self._theme_pool.start(ThemePaletteJob(
            self._theme_request_generation, self.settings.get("theme_preset", "dynamic"),
            self._custom_theme_seed(), self.settings.get("theme_spec", "2021"), self._themePaletteReady,
            cached_primary=self.settings.get("theme_dynamic_color") if sys.platform.startswith("linux") else None,
        ))

    def _clear_icon_cache(self):
        try:
            from utils import icons as _icons
            _icons.clear_cache()
        except (ImportError, AttributeError, RuntimeError) as e:
            log.debug("Icon cache clear skipped: %s", e)

    @Slot(int, object)
    def _apply_theme_palette(self, generation: int, probe):
        if self._quitting or generation != self._theme_request_generation:
            return

        if (sys.platform.startswith("linux") and probe.preset_key == "dynamic"
                and self.settings.get("theme_preset", "dynamic") == "dynamic" and probe.dynamic_color_resolved):
            primary = normalize_dynamic_primary(probe.primary)
            if primary and primary != normalize_dynamic_primary(self.settings.get("theme_dynamic_color")):
                self.settings["theme_dynamic_color"] = primary
                self._geometry_save_timer.start()

        tokens = theme_tokens(probe)
        changed = tokens != theme_tokens(self.theme)
        preset_changed = (probe.preset_key, probe.is_amoled, probe.spec) != (
            self.theme.preset_key, self.theme.is_amoled, self.theme.spec)
        if not (changed or preset_changed):
            return
        animate = changed and self.container.isVisible() and motion_enabled(self)
        previous = self._theme_transition.capture() if animate else None
        self._theme_transition.stop()
        self.theme.preset_key = probe.preset_key
        self.theme.is_amoled = probe.is_amoled
        self.theme.spec = probe.spec

        apply_theme_tokens(self.theme, tokens)
        self._clear_icon_cache()
        # Existing rows restyle in place; rebuilding the server list loses
        # scroll/selection work and has no bearing on the palette.
        self.apply_theme_styles(refresh=False, visible_only=True)
        if previous is not None:
            self._theme_transition.play(previous)

    def _on_setting_value_changed(self, key: str, val):
        if key == "tun_mode":
            self._on_tun_toggled(bool(val))
            return
        if key == "engine":
            self._cancel_pause()
            self._cancel_wake_reconnect()
        self.settings[key] = val
        self.server_manager.save_settings()
        if key == "xray_bridge_switch_enabled":
            return  # The manager reads the shared setting only when switching a bridge.

        if key == "multihop_enabled":
            self.multihop_config_action.setVisible(val)
            if not val:
                self._multihop_pair = None
                self._sync_multihop_selection()
        elif key == "invert_scroll":
            self.screen_main.scroll.set_invert_scroll(val)
            self.screen_settings.scroll_area.set_invert_scroll(val)
            self.screen_about.scroll_area.set_invert_scroll(val)
        elif key in {"ping_method", "ping_timeout", "ping_url"}:
            if key != "ping_url" or self.settings.get("ping_method", DEFAULT_PING_METHOD) in {"thp", "http_get", "http_head"}:
                self.server_panel.cancel_ping_batches(clear_results=True)
            if key in {"ping_url", "ping_timeout"}:
                self.connection_manager.refresh_path_check()
        elif key == "ping_display":
            self.screen_main.set_ping_display_mode(int(val))
        elif key == "show_traffic_speed":
            self.screen_main.set_show_traffic_speed(bool(val))
        elif key == "language":
            self.retranslate_ui()
        elif key == "server_sort":
            self._refresh_server_list()
        elif key == "engine":
            if not self.settings.get("tun_mode", False):
                self.connection_manager.switch_engine(get_current_engine(self.settings))
        if key in {"amneziawg_beta_enabled", "multihop_enabled", "language"}:
            self._sync_awg_context()

        self.connection_manager.apply_settings(self.settings)

    @staticmethod
    def _is_awg(server):
        return server is not None and server.protocol == ProxyProtocol.AMNEZIAWG

    def _awg_context(self):
        manager = self.connection_manager
        if manager.is_connected or manager.is_connecting or manager.is_reconnecting:
            if self._is_awg(manager.current_server):
                return True
        if self.settings.get("amneziawg_beta_enabled") is not True:
            return False
        return self._is_awg(self._pause_target(self._selected_server_key))

    def _sync_awg_context(self):
        active = self._awg_context()
        tun = active or self.settings.get("tun_mode", False)
        self.header_bar.set_tun_mode(tun, animate=False)
        self.header_bar.tun_bar.setEnabled(not active)
        self.tray_manager.set_tun_mode(tun)
        self.tray_manager.proxy_action.setEnabled(not active)
        self.tray_manager.tun_action.setEnabled(not active)
        self.screen_settings.set_awg_context(active)
        show_multihop = not active and self.settings.get("multihop_enabled") is True
        self.multihop_config_action.setVisible(show_multihop)
        if self._multihop_pair is not None:
            self.multihop_reset_action.setVisible(show_multihop)

    def _awg_selection_allowed(self, server):
        if not self._is_awg(server):
            return True
        issue = self.connection_manager.awg_unavailable_reason()
        if issue:
            MessageBox.warning(self, tr("awg.title"), tr(issue), theme=self.theme)
            return False
        return True

    def _block_awg_server_switch(self, target) -> bool:
        current = self.connection_manager.awg_switch_blocker(target)
        if current is None:
            return False
        key = server_identity(current)
        self.server_panel.restore_selected_identity(key)
        self._save_selected_server_key(key)
        MessageBox.information(
            self, tr("dlg.hotswap_unsupported_title"), tr("dlg.hotswap_awg_text"), theme=self.theme,
        )
        return True

    @Slot(object)
    def _on_awg_switch_blocked(self, target):
        self.on_status_changed("", False)
        self._block_awg_server_switch(target)

    def _apply_tun_mode(self, val):
        if val:
            engine = get_engine(EngineType.SINGBOX)
        else:
            # "auto" and unknown values normalize to sing-box here
            # (EngineType(val) would raise for "auto").
            engine = get_current_engine(self.settings)
        self.connection_manager.switch_engine(engine)

    def _on_tun_toggled(self, on: bool):
        if self._awg_context():
            self._sync_awg_context()
            return
        if not on and self.settings.get("kill_switch_enabled") is True:
            self.settings["tun_mode"] = True
            self.header_bar.set_tun_mode(True, animate=True)
            self.screen_settings.set_tun_mode(True)
            self.tray_manager.set_tun_mode(True)
            MessageBox.warning(self, tr("killswitch.title"), tr("killswitch.tun_disable_first"))
            return
        self._cancel_pause()
        self._cancel_wake_reconnect()
        self.settings["tun_mode"] = bool(on)
        self.server_manager.save_settings()
        self.header_bar.set_tun_mode(bool(on), animate=True)
        self.screen_settings.set_tun_mode(bool(on))
        self._apply_tun_mode(bool(on))
        self.connection_manager.apply_settings(self.settings)
        if hasattr(self, "tray_manager") and self.tray_manager:
            self.tray_manager.set_tun_mode(bool(on))

    def on_vpn_switch_clicked(self):
        self.toggle_connection()

    def _ensure_backend(self, engine=None):
        engine = engine or self.connection_manager.engine
        binary = engine.find_binary()
        if binary is None or not binary.exists():
            show_backend_missing(parent=self)
            return False
        if engine.engine_type == EngineType.SINGBOX:
            try:
                from utils.engines.singbox_engine import (
                    get_singbox_version,
                    is_singbox_version_supported,
                )
                version_str, version = get_singbox_version(binary)
                if not is_singbox_version_supported(version):
                    show_singbox_outdated(parent=self, version_str=version_str)
            except Exception as e:
                log.debug("sing-box version check skipped: %s", e)
        return True

    @Slot(dict)
    def _on_geo_info_ready(self, info):
        if self.connection_manager.is_connected:
            location = f"{info.get('city', '')}, {info.get('country', '')}".strip(" ,")
            flag = info.get("flag", "🌐") if self.settings.get("show_flags", False) else ""
            curr = self.connection_manager.current_server
            srv_name = getattr(curr, "name", "") if curr else ""
            mode = "TUN" if self._is_awg(curr) or self.settings.get("tun_mode", False) else tr("tray.mode_proxy")
            self.notification_manager.notify_connected(
                info.get("ip", ""),
                flag=flag,
                server_name=srv_name,
                location=location,
                mode=mode,
            )

    @Slot(bool)
    def _on_kill_switch_requested(self, enabled: bool):
        self.screen_settings.sync_kill_switch()
        if self._kill_switch_pending:
            return
        if enabled:
            if self._awg_context():
                MessageBox.warning(self, tr("awg.title"), tr("awg.guard_conflict"), theme=self.theme)
                return
            if not self.settings.get("tun_mode"):
                MessageBox.warning(self, tr("killswitch.title"), tr("killswitch.reason_tun"))
                return
            manager = self.connection_manager
            if (self._connect_jobs_pending or manager.is_connected or manager.is_connecting
                    or manager.is_reconnecting
                    or self._wake_reconnect_timer.isActive()):
                MessageBox.warning(self, tr("killswitch.title"), tr("killswitch.disconnect_first"))
                return
            self._cancel_pause()
            self._cancel_wake_reconnect()
            self._on_setting_value_changed("kill_switch_enabled", True)
            self.screen_settings.sync_kill_switch()
            return
        self._request_kill_switch_disable()

    @Slot()
    def _on_connect_job_finished(self):
        self._connect_jobs_pending -= 1

    @Slot(object)
    def _on_bridge_switch_job_finished(self, result):
        self._on_connect_job_finished()
        self._bridge_switch_pending = False
        manager = self.connection_manager
        if self._quitting or not manager.is_connected:
            return
        if current := manager.current_server:
            key = server_identity(current)
            self.server_panel.restore_selected_identity(key)
            self._save_selected_server_key(key)
        if result == BridgeSwitchResult.RETAINED:
            MessageBox.warning(self, tr("dlg.error"), tr("conn.bridge_retained"), theme=self.theme)

    @Slot()
    def _recover_kill_switch(self):
        if self._kill_switch_pending:
            return
        manager = self.connection_manager
        if self._connect_jobs_pending or manager.is_connected or manager.is_connecting or manager.is_reconnecting:
            MessageBox.warning(self, tr("killswitch.title"), tr("killswitch.recovery_disconnect_first"))
            return
        answer = MessageBox.question(
            self, tr("killswitch.title"), tr("killswitch.recovery_confirm"),
            MessageBox.Yes | MessageBox.No, MessageBox.No,
        )
        if answer == MessageBox.Yes:
            self._request_kill_switch_disable()

    def _request_kill_switch_disable(self):
        self._cancel_pause()
        self._cancel_wake_reconnect()
        self._kill_switch_pending = True
        self.screen_settings.sync_kill_switch(pending=True)
        self.connection_manager.disable_kill_switch_async()

    @Slot(bool)
    def _on_kill_switch_disabled(self, ok: bool):
        self._kill_switch_pending = False
        if ok:
            self.settings["kill_switch_enabled"] = False
            self.server_manager.save_settings()
        self.screen_settings.sync_kill_switch(pending=False)
        self._sync_pause_tray()

    @Slot(str)
    def _on_killswitch_failed(self, reason: str):
        self._cancel_pause()
        message = tr("killswitch.failed").format(reason=reason)
        log.warning("Kill Switch failed: %s", reason)
        from utils.killswitch import KillSwitchManager
        if getattr(KillSwitchManager.get_instance(), "legacy_warning", ""):
            self.screen_settings.show_legacy_kill_switch_warning()
        self.notification_manager.notify_killswitch_failed(reason)
        MessageBox.warning(self, tr("killswitch.title"), message)

    def on_status_changed(self, msg, err):
        if err:
            self._cancel_pause()
        is_conn = self.connection_manager.is_connected
        is_connecting = self.connection_manager.is_connecting or self.connection_manager.is_reconnecting or "Reconnecting" in msg
        curr_srv = self.connection_manager.current_server
        self._sync_awg_context()
        entry = self.connection_manager.multihop_entry
        self._set_multihop_active(entry is not None)
        srv_name = curr_srv.name if curr_srv else None
        if entry is not None and curr_srv is not None:
            srv_name = f"{entry.name} \u2192 {curr_srv.name}"
        if hasattr(self, "tray_manager") and self.tray_manager:
            self.tray_manager.set_disconnect_enabled(is_conn or is_connecting or self.connection_manager.is_bridge_unavailable)
            self.tray_manager.update_status(
                is_connected=is_conn,
                server_name=srv_name,
                is_connecting=is_connecting and not is_conn
            )
            if curr_srv:
                self.tray_manager.set_selected_server(curr_srv)
        if err:
            status = msg if self.connection_manager.is_bridge_unavailable else tr("status.error")
            self.screen_main.set_status(status, False, is_error=True)
            self.notification_manager.notify_connection_error(msg)
        elif self.connection_manager.is_connected:
            self.screen_main.set_status(tr("status.connected"), True)
        elif self.connection_manager.is_connecting or self.connection_manager.is_reconnecting or "Reconnecting" in msg:
            # A hot-reconnect emits "Disconnected" internally first: it must
            # never reset the hero button mid-handshake (spin would stop).
            if msg == tr("engine.disconnected"):
                msg = tr("status.connecting")
            self.screen_main.set_status(msg or tr("status.connecting"), False, is_connecting=True)
        else:
            self.screen_main.set_status(tr("status.disconnected"), False)
        self._sync_pause_tray()

    @Slot()
    def _reset_active_path_check(self):
        self._on_active_path_check(None)

    @Slot(object)
    def _on_active_path_check(self, reachable):
        if self.connection_manager.is_connected:
            self.screen_main.set_active_path_check(reachable)

    def on_connection_state_changed(self, conn):
        if conn:
            self.screen_main.set_status(tr("status.connected"), True)
        elif not self.connection_manager.is_connecting and not self.connection_manager.is_reconnecting:
            self.screen_main.set_status(tr("status.disconnected"), False)
        if hasattr(self, "tray_manager") and self.tray_manager:
            curr_srv = self.connection_manager.current_server
            entry = self.connection_manager.multihop_entry
            srv_name = f"{entry.name} \u2192 {curr_srv.name}" if entry and curr_srv else (
                curr_srv.name if curr_srv else None)
            is_connecting = self.connection_manager.is_connecting or self.connection_manager.is_reconnecting
            self._set_multihop_active(entry is not None)
            self.tray_manager.update_status(
                is_connected=bool(conn),
                server_name=srv_name,
                is_connecting=is_connecting and not bool(conn)
            )
            if curr_srv:
                self.tray_manager.set_selected_server(curr_srv)
        self._sync_pause_tray()
        for item in self.server_panel._server_items:
            item.radio.update()

    def _save_selected_server_key(self, key: str | None):
        self._selected_server_key = key
        if self.settings.get("selected_server_key") != key:
            self.settings["selected_server_key"] = key
            self.server_manager.save_settings()
        if hasattr(self, "tray_manager") and self.tray_manager:
            self.tray_manager.set_selected_server(key)

    def _handle_bridge_switch(self, target):
        manager = self.connection_manager
        if not manager.is_xray_bridge_change(target):
            return False
        if current := manager.current_server:
            key = server_identity(current)
            self.server_panel.restore_selected_identity(key)
            self._save_selected_server_key(key)
        if self._bridge_switch_pending or self._quitting or self._kill_switch_pending:
            return True
        if not manager.xray_bridge_switch_enabled or not manager.can_switch_xray_bridge(target):
            MessageBox.information(
                self, tr("dlg.hotswap_unsupported_title"), tr("dlg.hotswap_xhttp_text"), theme=self.theme,
            )
            return True
        self._bridge_switch_pending = True
        self._connect_jobs_pending += 1
        QThreadPool.globalInstance().start(_ToggleJob(
            manager, target, True, bridge_switch=True, finished=self._bridgeSwitchJobFinished,
        ))
        return True

    def _on_server_selected(self, idx):
        selected = self.server_panel.server_at(idx)
        if selected is None:
            return
        if not self._awg_selection_allowed(selected):
            self.server_panel.set_selected_index(self.server_panel.index_for_identity(self._selected_server_key))
            return
        self._cancel_pause()
        self._cancel_wake_reconnect()
        if self.connection_manager.is_connected or self.connection_manager.is_connecting:
            curr = self.connection_manager.current_server
            if selected.is_expired:
                restore_key = server_identity(curr) if curr else self._selected_server_key
                restore_idx = self.server_panel.index_for_identity(restore_key)
                if restore_idx >= 0:
                    self.server_panel.set_selected_index(restore_idx)
                self._warn_expired_server(selected)
                return
            if curr and curr.key == selected.key:
                return
            if self.connection_manager.multihop_entry is not None:
                previous = self.server_panel.index_for_identity(server_identity(curr))
                if previous >= 0:
                    self.server_panel.set_selected_index(previous)
                self._multihop_message("multihop.disconnect_first")
                return
            if self._block_awg_server_switch(selected):
                return
            if self._handle_bridge_switch(selected):
                return

        self._save_selected_server_key(server_identity(selected))
        self._sync_awg_context()
        if self.connection_manager.is_connected or self.connection_manager.is_connecting:
            self.toggle_connection(True)

    def _warn_expired_server(self, server):
        MessageBox.warning(
            self, tr("dlg.server_expired_title"),
            tr("dlg.server_expired_text").format(name=server.name))

    def _setup_multihop_actions(self):
        self.multihop_config_action = QAction(tr("multihop.configure"), self)
        self.multihop_config_action.setVisible(self.settings.get("multihop_enabled") is True)
        self.multihop_config_action.triggered.connect(self._open_multihop_dialog)
        self.multihop_reset_action = QAction(tr("multihop.clear"), self)
        self.multihop_reset_action.setShortcut(QKeySequence("Alt+X"))
        self.addAction(self.multihop_reset_action)
        self.multihop_reset_action.setVisible(False)
        self.multihop_reset_action.triggered.connect(self._clear_multihop_selection)
        self.server_panel.multihop_actions = (self.multihop_config_action, self.multihop_reset_action)

    def _set_multihop_active(self, active: bool):
        self.screen_main.set_multihop_state(active)
        self.multihop_config_action.setEnabled(not active)
        self.multihop_reset_action.setEnabled(not active)

    def _all_connection_servers(self):
        return [*self.manual_servers,
                *(s for sub in self.subscription_manager.subscriptions for s in sub.get("servers", []))]

    def _multihop_message(self, key):
        MessageBox.information(self, "Multi-Hop", tr(key), theme=self.theme)

    def _sync_multihop_selection(self):
        from utils.engines.singbox_multihop import valid_multihop_pair

        names = None
        if self._multihop_pair is not None:
            servers = self._all_connection_servers()
            entry, exit_node = (self._pause_target(key, servers) for key in self._multihop_pair)
            if entry is None or exit_node is None or not valid_multihop_pair(entry, exit_node):
                self._multihop_pair = None
            else:
                names = (entry.name, exit_node.name)
        self.server_panel.set_multihop_pair(self._multihop_pair)
        self.screen_main.set_multihop_pair(names)
        self.multihop_reset_action.setVisible(names is not None and self.multihop_config_action.isVisible())

    @Slot()
    def _clear_multihop_selection(self):
        if self.connection_manager.multihop_entry is not None:
            return
        self._multihop_pair = None
        self._sync_multihop_selection()

    @Slot(object)
    def _on_multihop_exit_selected(self, exit_node):
        if self._quitting or not self.multihop_config_action.isVisible():
            return
        if self.connection_manager.multihop_entry is not None:
            self._multihop_message("multihop.disconnect_first")
            return
        issue = self.connection_manager.multihop_unavailable_reason()
        if issue:
            self._multihop_message(issue)
            return
        self._prepare_multihop_pair(self._selected_server_key, server_identity(exit_node))

    def _prepare_multihop_pair(self, entry_key, exit_key) -> bool:
        from utils.engines.singbox_multihop import valid_multihop_pair

        servers = self._all_connection_servers()
        entry = self._pause_target(entry_key, servers)
        exit_node = self._pause_target(exit_key, servers)
        if entry is None or exit_node is None or not valid_multihop_pair(entry, exit_node):
            self._multihop_message("multihop.invalid_pair")
            return False
        self._multihop_pair = (entry_key, exit_key)
        self._sync_multihop_selection()
        return True

    @Slot()
    def _open_multihop_dialog(self):
        if self._awg_context():
            return
        from collections import Counter

        from .multihop_dialog import MultiHopDialog
        from utils.engines.singbox_multihop import supported_multihop_server
        issue = self.connection_manager.multihop_unavailable_reason()
        if issue:
            self._multihop_message(issue)
            return
        servers = self._all_connection_servers()
        counts = Counter(map(server_identity, servers))
        choices = [s for s in servers if counts[server_identity(s)] == 1 and supported_multihop_server(s)]
        if len(choices) < 2:
            self._multihop_message("multihop.not_enough")
            return
        entry_key, exit_key = self._multihop_pair or (self._selected_server_key, None)
        can_connect = not (self.connection_manager.is_connected or self.connection_manager.is_connecting)
        dialog = MultiHopDialog(choices, exit_key, self, self.theme, entry_key, can_connect)
        dialog.exec()
        if dialog.clickedButton() is dialog.confirm_button:
            entry, exit_node = dialog.pair()
            entry_key, exit_key = server_identity(entry), server_identity(exit_node)
            if self._prepare_multihop_pair(entry_key, exit_key) and can_connect:
                self.toggle_connection(True, target_identity=exit_key, entry_identity=entry_key)

    def toggle_connection(self, connect=None, *, target_identity=None, pause_request=None, entry_identity=None):
        if getattr(self, "_quitting", False) or self._kill_switch_pending:
            return False
        busy = self.connection_manager.is_connected or self.connection_manager.is_connecting
        if connect is None:
            connect = not busy
        candidate = None
        if connect and entry_identity is None:
            servers = self._current_servers()
            if target_identity is not None:
                candidate = self._pause_target(target_identity, servers)
            else:
                candidate = self.server_panel.server_at(self.server_panel.get_selected_index())
                if candidate is None:
                    candidate = self._pause_target(self._selected_server_key, servers)
            if self._is_awg(candidate):
                if candidate.is_expired:
                    self._warn_expired_server(candidate)
                    return False
                if not self._awg_selection_allowed(candidate):
                    return False
                if self.connection_manager.multihop_entry is not None:
                    self._multihop_message("multihop.disconnect_first")
                    return False
                if self._block_awg_server_switch(candidate):
                    return False
                if pause_request is None:
                    self._cancel_pause()
                self._cancel_wake_reconnect()
                return self._queue_awg_connection(candidate, servers, pause_request)
            if candidate is not None and not candidate.is_expired and self._handle_bridge_switch(candidate):
                return self._bridge_switch_pending
        if (connect and not busy and self._multihop_pair is not None
                and target_identity is None and entry_identity is None and pause_request is None):
            entry_identity, target_identity = self._multihop_pair
        if pause_request is None:
            self._cancel_pause()
        self._cancel_wake_reconnect()
        if connect:
            entry_server = None
            backend = self.connection_manager.engine
            retained_native = backend.engine_type == EngineType.AMNEZIAWG
            if retained_native:
                # The last native engine may still own cleanup. It is not the
                # binary that a subsequent proxy/TUN connection will start.
                backend = get_engine(EngineType.SINGBOX) if self.settings.get("tun_mode") else get_current_engine(self.settings)
            if entry_identity is not None:
                issue = self.connection_manager.multihop_unavailable_reason()
                if issue:
                    self._multihop_message(issue)
                    return False
                if self.connection_manager.is_connected or self.connection_manager.is_connecting:
                    self._multihop_message("multihop.disconnect_first")
                    return False
                if not self._ensure_backend(get_engine(EngineType.SINGBOX)):
                    return False
            elif self.connection_manager.multihop_entry is not None:
                self._multihop_message("multihop.disconnect_first")
                return False
            elif candidate is not None and not candidate.is_expired and self._block_awg_server_switch(candidate):
                return False
            elif not (self._ensure_backend(backend) if retained_native else self._ensure_backend()):
                return
            tun_mode = bool(self.settings.get("tun_mode", False))
            if tun_mode:
                from utils.platform_utils import (
                    is_admin, elevate_restart, is_windows, is_linux,
                    grant_tun_capabilities
                )
                protected = self.settings.get("kill_switch_enabled") is True
                if is_linux() and protected and not is_admin():
                    self._on_killswitch_failed(tr("killswitch.reason_admin"))
                    return False
                if is_windows() and not is_admin():
                    reply = MessageBox.question(
                        self, tr("dlg.admin_title"), tr("dlg.admin_text"),
                        MessageBox.Yes | MessageBox.No,
                        MessageBox.Yes)
                    if reply == MessageBox.Yes:
                        elevate_restart()
                    return
                if is_linux() and not protected:
                    # grant_tun_capabilities is a silent no-op when privileges
                    # are already in place; prompts once through Polkit otherwise.
                    binary = backend.find_binary()
                    if binary and not grant_tun_capabilities(binary, parent_window=self):
                        MessageBox.warning(
                            self, tr("dlg.tun_title"),
                            tr("dlg.tun_text").format(binary=binary)
                        )
                        return
            visible_selection = self.server_panel.server_at(self.server_panel.get_selected_index())
            servers = self._current_servers() if entry_identity is None else self._all_connection_servers()
            if entry_identity is not None:
                from utils.engines.singbox_multihop import valid_multihop_pair
                entry_server = self._pause_target(entry_identity, servers)
                exit_node = self._pause_target(target_identity, servers)
                if entry_server is None or exit_node is None or not valid_multihop_pair(entry_server, exit_node):
                    self._multihop_message("multihop.invalid_pair")
                    return False
            idx = next((i for i, srv in enumerate(servers) if srv is visible_selection), -1)
            if target_identity is not None:
                exact_matches = [i for i, s in enumerate(servers) if server_identity(s) == target_identity]
                if len(exact_matches) != 1 or servers[exact_matches[0]].is_expired:
                    return False
                idx = exact_matches[0]
            elif idx < 0 and self._selected_server_key is not None:
                # The chosen row is hidden inside a collapsed group: the radio
                # has no button, but the stored identity still points at it.
                idx = next((i for i, s in enumerate(servers)
                            if server_identity(s) == self._selected_server_key), -1)
            if 0 <= idx < len(servers):
                server = servers[idx]
                if server.is_expired:
                    self._warn_expired_server(server)
                    return
                self.connection_manager.set_available_servers(servers)
                log.info("Connecting to server index %d...", idx)
                self.screen_main.set_status(tr("status.connecting"), False, is_connecting=True)
                self._set_multihop_active(entry_server is not None)
                is_tun = self.settings.get("tun_mode", False)
                name = (f"{entry_server.name} \u2192 {server.name}" if entry_server else server.name)
                self.notification_manager.notify_connecting(name, is_tun=is_tun)

                if pause_request is not None:
                    job = _PauseJob(pause_request, self.connection_manager.resume_paused_connection,
                                    self._pauseFinished, resume=True)
                else:
                    self._connect_jobs_pending += 1
                    job = _ToggleJob(self.connection_manager, server, True, entry_server=entry_server,
                                     finished=self._connectJobFinished)
                QThreadPool.globalInstance().start(job)
                return True
            else:
                MessageBox.warning(self, tr("dlg.error"), tr("dlg.no_server"))
        else:
            log.info("Disconnecting...")
            self.screen_main.set_status(tr("status.disconnected"), False)
            self.notification_manager.notify_disconnected()
            QThreadPool.globalInstance().start(
                _ToggleJob(self.connection_manager, None, False))

    def _queue_awg_connection(self, server, servers, pause_request):
        manager = self.connection_manager
        manager.set_available_servers(servers)
        self.screen_main.set_status(tr("status.connecting"), False, is_connecting=True)
        self._set_multihop_active(False)
        self.notification_manager.notify_connecting(server.name, is_tun=True)
        if pause_request is not None:
            job = _PauseJob(pause_request, manager.resume_paused_connection,
                            self._pauseFinished, resume=True)
        else:
            self._connect_jobs_pending += 1
            job = _ToggleJob(manager, server, True, finished=self._connectJobFinished)
        QThreadPool.globalInstance().start(job)
        return True

    def _build_groups(self):
        """Return group cards in stable order for the server list."""
        mode = self._filter_mode
        collapsed = self.settings.get("collapsed_groups", []) or []
        sort_mode = self.settings.get("server_sort", "default")
        groups = []

        if mode in (0, 2) and self.manual_servers:
            groups.append({
                "key": "__manual__",
                "title": tr("groups.manual"),
                "icon": "sub_bolt",
                "subtitle": "",
                "is_direct": True,
                "collapsed": "__manual__" in collapsed,
                "servers": sort_servers(self.manual_servers, sort_mode),
            })

        if mode in (0, 1):
            subs = list(self.subscription_manager.subscriptions)
            subs.sort(key=lambda s: not bool(s.get("is_pinned", False)))
            for sub in subs:
                name = sub.get("name", "")
                subtitle, details, tone = self._group_refresh_status(sub)
                groups.append({
                    "key": name,
                    "title": name,
                    "icon": sub.get("icon_emoji", "sub_public"),
                    "subtitle": subtitle,
                    "refresh_details": details,
                    "refresh_tone": tone,
                    "is_direct": False,
                    "is_pinned": bool(sub.get("is_pinned", False)),
                    "collapsed": name in collapsed,
                    "servers": sort_servers(sub.get("servers", []), sort_mode),
                })
        return groups

    @staticmethod
    def _group_refresh_status(sub: dict) -> tuple[str, str, str]:
        from utils.locale import subscription_refresh_status
        return subscription_refresh_status(sub)

    def _current_servers(self):
        return [s for g in self._build_groups() for s in g["servers"]]

    def _group_servers(self, key: str):
        for g in self._build_groups():
            if g["key"] == key:
                return g["servers"]
        return []

    @staticmethod
    def _pause_clock():
        # The wall clock advances during sleep; monotonic caps the delay if
        # the wall clock is set backwards while the computer is awake.
        return time.time(), time.monotonic()

    def _pause_target(self, key, servers=None):
        rows = self._current_servers() if servers is None else servers
        matches = [server for server in rows if server_identity(server) == key]
        return matches[0] if len(matches) == 1 and not matches[0].is_expired else None

    def _sync_pause_tray(self):
        request = self._pause
        blocked = self.connection_manager.pause_blocked
        if blocked and request is not None:
            self._cancel_pause()
            return
        pause_reason = ("multihop.pause_blocked" if self.connection_manager.multihop_entry is not None
                        else "tray.pause_blocked")
        self.tray_manager.set_pause_state(
            blocked=blocked, blocked_reason=pause_reason,
            pending=bool(request and not request.wall_end),
            until=(request.wall_end if request and request.wall_end and not request.resuming else None),
        )

    @Slot(int)
    def _request_pause(self, minutes):
        if (minutes not in self.tray_manager.PAUSE_MINUTES or self._pause is not None
                or self._quitting or not self.connection_manager.is_connected
                or self.connection_manager.pause_blocked):
            self._sync_pause_tray()
            return
        active = self.connection_manager.current_server
        key = server_identity(active)
        if active is None or self._pause_target(key) is None:
            return
        self._cancel_wake_reconnect()
        request = _PauseRequest(key, minutes * 60)
        self._pause = request
        self._sync_pause_tray()
        QThreadPool.globalInstance().start(
            _PauseJob(request, self.connection_manager.pause_connection, self._pauseFinished))

    @Slot(object, bool, bool)
    def _on_pause_job_finished(self, request, resume, ok):
        if request is not self._pause:
            return
        if resume or not ok or self.connection_manager.is_connected:
            self._cancel_pause()
            if resume and not ok and self.screen_main._status_state["connecting"]:
                self.screen_main.set_status(tr("status.disconnected"), False)
            return
        wall, mono = self._pause_clock()
        request.wall_end = wall + request.seconds
        request.mono_end = mono + request.seconds
        self.screen_main.set_status(tr("status.disconnected"), False)
        self._sync_pause_tray()
        self._check_pause_deadline()

    @Slot()
    def _check_pause_deadline(self):
        request = self._pause
        if request is None or not request.wall_end or request.resuming:
            return
        target = self._pause_target(request.server_key)
        if target is None or self.connection_manager.pause_blocked:
            self._cancel_pause()
            return
        wall, mono = self._pause_clock()
        remaining = min(request.wall_end - wall, request.mono_end - mono)
        expiry = target.expires_at
        if expiry and 0 < expiry <= wall:
            self._cancel_pause()
        elif remaining <= 0:
            self._resume_paused()
        else:
            if expiry and expiry > 0:
                remaining = min(remaining, expiry - wall)
            self._pause_timer.start(max(1, math.ceil(remaining * 1000)))

    @Slot()
    def _resume_paused(self):
        request = self._pause
        if request is None or not request.wall_end or request.resuming:
            return
        if (self._quitting or self.connection_manager.pause_blocked
                or self.connection_manager.is_connected or self.connection_manager.is_connecting
                or self._pause_target(request.server_key) is None):
            self._cancel_pause()
            return
        request.resuming = True
        self._pause_timer.stop()
        self._sync_pause_tray()
        if not self.toggle_connection(True, target_identity=request.server_key, pause_request=request):
            self._cancel_pause()

    @Slot()
    def _cancel_pause(self):
        if self._pause is not None:
            self._pause.cancelled.set()
            self._pause = None
            self._pause_timer.stop()
            self._sync_pause_tray()

    def _cancel_wake_reconnect(self):
        if self._wake_disconnect_cancel is not None:
            self._wake_disconnect_cancel.set()
            self._wake_disconnect_cancel = None
        self._wake_reconnect_key = None
        self._wake_entry_key = None
        self._wake_reconnect_timer.stop()

    def reconnect_after_resume(self):
        if self._pause is not None:
            self._check_pause_deadline()
            return
        if (self._quitting or self._wake_disconnect_cancel is not None
                or not self.connection_manager.is_connected):
            return
        active = self.connection_manager.current_server
        entry = self.connection_manager.multihop_entry
        key = server_identity(active)
        candidates = None if entry is None else self._all_connection_servers()
        if active is None or self._pause_target(key, candidates) is None:
            return
        if entry is not None and self._pause_target(server_identity(entry), candidates) is None:
            return
        log.info("System resumed or network restored, reconnecting proxy...")
        self._wake_reconnect_key = key
        self._wake_entry_key = server_identity(entry) if entry is not None else None
        if self.connection_manager.kill_switch_enabled:
            cancel_event = Event()
            self._wake_disconnect_cancel = cancel_event
            self.connection_manager.disconnect_async(
                preserve_kill_switch=True, cancel_event=cancel_event, finished=self._wakeDisconnectFinished,
            )
            return
        self.connection_manager.disconnect(preserve_kill_switch=True)
        self.screen_main.set_status(tr("status.disconnected"), False)
        self._wake_reconnect_timer.start(1500)

    @Slot(object, bool)
    def _on_wake_disconnect_finished(self, cancel_event, ok: bool):
        if cancel_event is not self._wake_disconnect_cancel:
            return
        self._wake_disconnect_cancel = None
        if not ok:
            self._cancel_wake_reconnect()
            return
        self.screen_main.set_status(tr("status.disconnected"), False)
        self._wake_reconnect_timer.start(1500)

    def _reconnect_after_wake(self):
        key = self._wake_reconnect_key
        entry = self._wake_entry_key
        self._cancel_wake_reconnect()
        candidates = None if entry is None else self._all_connection_servers()
        if (key and self._pause is None and not self._quitting
                and not self.connection_manager.is_connected
                and not self.connection_manager.is_connecting
                and self._pause_target(key, candidates) is not None):
            if entry is None:
                self.toggle_connection(True, target_identity=key)
            elif self._pause_target(entry, candidates) is not None:
                self.toggle_connection(True, target_identity=key, entry_identity=entry)

    def _refresh_server_list(self):
        self.manual_servers = self.server_manager.manual_servers
        if self._multihop_pair is not None:
            self._sync_multihop_selection()
        groups = self._build_groups()
        servers = [s for g in groups for s in g["servers"]]
        self.connection_manager.set_available_servers(
            self._all_connection_servers() if self.connection_manager.multihop_entry is not None else servers)
        if self._pause is not None and self._pause_target(self._pause.server_key, servers) is None:
            self._cancel_pause()
        connected_key = None
        curr = self.connection_manager.current_server
        if self.connection_manager.is_connected and curr:
            connected_key = curr.key
        self.server_panel.refresh(servers, connected_key, groups=groups)

        if servers:
            target_idx = 0
            if self._selected_server_key is not None:
                for i, s in enumerate(servers):
                    if server_identity(s) == self._selected_server_key:
                        target_idx = i
                        break
                else:
                    self._save_selected_server_key(server_identity(servers[0]))
            else:
                self._save_selected_server_key(server_identity(servers[0]))
            self.server_panel.set_selected_index(target_idx)
        else:
            self._selected_server_key = None

        self.tray_manager.rebuild_menu_if_changed(
            self.manual_servers, self.subscription_manager.subscriptions)
        self._sync_awg_context()

        # Rebuilding reuses or recreates cards/rows, dropping transient busy
        # visuals: restore them for operations still running off-thread.
        if self._refreshing_key is not None:
            self._set_group_refresh_enabled(False)
            self._set_card_refreshing(self._refreshing_key, True)
        for key in self._pinging_keys:
            self._set_card_pinging(key, True)

    def _on_group_collapsed(self, key: str):
        collapsed = list(self.settings.get("collapsed_groups", []) or [])
        if key in collapsed:
            collapsed.remove(key)
        else:
            collapsed.append(key)
        with self.server_panel.animate_group_change(key, expanding=key not in collapsed):
            self.settings["collapsed_groups"] = collapsed
            self.server_manager.save_settings()
            self._refresh_server_list()

    def _ping_all_on_startup(self):
        servers = self._current_servers()
        if not servers:
            return
        method = self.settings.get("ping_method", DEFAULT_PING_METHOD)
        try:
            timeout = float(self.settings.get("ping_timeout", DEFAULT_PING_TIMEOUT))
        except (ValueError, TypeError):
            timeout = DEFAULT_PING_TIMEOUT
        url = self.settings.get("ping_url") or None
        try:
            concurrency = int(self.settings.get("ping_concurrency", DEFAULT_PING_CONCURRENCY))
        except (ValueError, TypeError):
            concurrency = DEFAULT_PING_CONCURRENCY
        self.server_panel.ping_all(
            method, None,
            servers=servers,
            timeout=timeout, url=url,
            concurrency=concurrency)

    def _on_ping_group(self, key: str):
        if key in self._pinging_keys:
            return
        servers = self._group_servers(key)
        if not servers:
            return
        self._pinging_keys.add(key)
        self._set_card_pinging(key, True)
        method = self.settings.get("ping_method", DEFAULT_PING_METHOD)
        try:
            timeout = float(self.settings.get("ping_timeout", DEFAULT_PING_TIMEOUT))
        except (ValueError, TypeError):
            timeout = DEFAULT_PING_TIMEOUT
        url = self.settings.get("ping_url") or None
        try:
            concurrency = int(self.settings.get("ping_concurrency", DEFAULT_PING_CONCURRENCY))
        except (ValueError, TypeError):
            concurrency = DEFAULT_PING_CONCURRENCY
        self.server_panel.ping_all(
            method, None,
            servers=servers, group_key=key,
            timeout=timeout, url=url,
            concurrency=concurrency)

    @Slot(str)
    def _on_group_ping_finished(self, key: str):
        self._pinging_keys.discard(key)
        self._set_card_pinging(key, False)

    def _schedule_live_ping_sort(self, server):
        if self.settings.get("server_sort", "default") != "ping":
            return
        self._ping_sort_pending.add(id(server))
        if not self._ping_sort_timer.isActive():
            # Results already delivered in the same GUI turn share a single
            # layout commit, without waiting for a network batch or a debounce.
            self._ping_sort_timer.start(0)

    def _apply_live_ping_sort(self):
        updated, self._ping_sort_pending = self._ping_sort_pending, set()
        if not updated or self.settings.get("server_sort", "default") != "ping":
            return
        previous = self.server_panel._last_groups
        if not previous:
            return
        groups = [
            dict(group, servers=sort_servers(group["servers"], "ping"))
            if any(id(server) in updated for server in group["servers"])
            else group
            for group in previous
        ]
        changed = {
            new["key"] for old, new in zip(previous, groups)
            if any(a is not b for a, b in zip(old["servers"], new["servers"]))
        }
        if not changed and not self.server_panel._query.strip():
            return
        servers = [server for group in groups for server in group["servers"]]
        self.server_panel.refresh_ping_order(servers, groups, changed)

    def _set_group_refresh_enabled(self, enabled: bool):
        for card in self.server_panel._group_cards:
            card.btn_refresh.setEnabled(enabled)

    def _card_for_key(self, key: str):
        for card in self.server_panel._group_cards:
            if card.key == key:
                return card
        return None

    def _set_card_pinging(self, key: str, busy: bool):
        card = self._card_for_key(key)
        if card is not None:
            card.set_pinging(busy)

    def _set_card_refreshing(self, key: str, refreshing: bool):
        card = self._card_for_key(key)
        if card is not None:
            card.set_refreshing(refreshing)

    def _clear_refresh_state(self):
        key = self._refreshing_key
        self._refreshing_key = None
        self._set_group_refresh_enabled(True)
        if key:
            self._set_card_refreshing(key, False)

    def _confirm_http_subscription(self, host: str) -> bool:
        dialog = MessageBox(self, MessageBox.Icon.Warning, tr("dlg.http_title"),
                            buttons=MessageBox.StandardButton.Cancel, theme=self.theme)
        dialog.lbl_text.setTextFormat(Qt.PlainText)
        dialog.setText(tr("dlg.http_warning").format(host=host))
        proceed = dialog.addButton(tr("dlg.continue_anyway"))
        dialog.setDefaultButton(MessageBox.StandardButton.Cancel)
        dialog.exec()
        return dialog.clickedButton() is proceed

    def _refresh_subscription(self, key: str):
        if self._refreshing_key is not None:
            return
        sub = self.subscription_manager.get(key)
        if not sub:
            return
        url = sub["url"]
        target = urlparse(url)
        if target.scheme == "http" and not self._confirm_http_subscription(target.hostname):
            return
        self._refreshing_key = key
        self._set_group_refresh_enabled(False)
        self._set_card_refreshing(key, True)
        # SubscriptionManager.update() fetches off the GUI thread and
        # reports back via updated/updateFailed, so the UI never blocks.
        if target.scheme == "http":
            self.subscription_manager.update(sub, confirmed_http_url=url)
        else:
            self.subscription_manager.update(sub)

    def _toggle_group_pin(self, key: str):
        sub = self.subscription_manager.get(key)
        if not sub:
            return
        new_pinned = not bool(sub.get("is_pinned", False))
        self.subscription_manager.set_pinned(key, new_pinned)
        self._refresh_server_list()

    def _delete_subscription(self, key: str):
        sub = self.subscription_manager.get(key)
        if not sub:
            return
        reply = MessageBox.question(
            self,
            tr("sub.delete_title"),
            tr("sub.delete_confirm").format(name=sub.get("name", key)),
            MessageBox.Yes | MessageBox.No,
            MessageBox.No,
            theme=self.theme,
        )
        if reply == MessageBox.Yes:
            self.subscription_manager.delete(sub.get("name", key))
            self._refresh_server_list()

    def _edit_subscription(self, key: str):
        sub = self.subscription_manager.get(key)
        if not sub:
            return
        old_url = sub.get("url", "")
        old_name = sub.get("name", "")
        dlg = EditSubscriptionDialog(sub, self.subscription_manager, self.theme, parent=self)
        if dlg.exec() == QDialog.Accepted:
            self._refresh_server_list()
            if not dlg.deleted:
                new_name = dlg.edit_name.text().strip()
                current_sub = self.subscription_manager.get(new_name or old_name)
                if current_sub and current_sub.get("url", "") != old_url:
                    self._refresh_subscription(current_sub.get("name", ""))

    def _on_connect_from_tray(self, server):
        if not self._awg_selection_allowed(server):
            self.tray_manager.set_selected_server(self._selected_server_key)
            return
        if self.connection_manager.multihop_entry is not None:
            self._multihop_message("multihop.disconnect_first")
            return
        self._cancel_pause()
        self._cancel_wake_reconnect()
        # The tray menu and the panel list share the same server objects,
        # but group-local menu positions mean nothing to the flat panel
        # list: resolve by identity. Syncing _selected_server_key first
        # keeps the hidden-row fallback in toggle_connection() on target
        # when the row lives in a collapsed group.
        target = server_identity(server)
        for i, s in enumerate(self._current_servers()):
            if server_identity(s) == target:
                if s.is_expired:
                    self._warn_expired_server(s)
                    return
                if self._block_awg_server_switch(s):
                    return
                if self._handle_bridge_switch(s):
                    return
                self._save_selected_server_key(target)
                self.server_panel.set_selected_index(i)
                self._sync_awg_context()
                self.toggle_connection(True, target_identity=target)
                return

    def _on_disconnect_from_tray(self):
        self.toggle_connection(False)

    def show_log_dialog(self):
        if self.log_dialog:
            self.log_dialog.set_theme(self.theme)
            self.log_dialog.show()
            self.log_dialog.raise_()
            self.log_dialog.activateWindow()

    def add_log(self, msg):
        if self.log_dialog:
            timestamp = time.strftime("%H:%M:%S")
            self.log_dialog.add_log(f"[{timestamp}] {msg}")

    @Slot(str, str, str)
    def _on_sub_update_failed(self, sub_name, url, err_msg):
        is_manual = self._refreshing_key is not None
        self._clear_refresh_state()
        sub = self.subscription_manager.get(sub_name)
        card = self._card_for_key(sub_name)
        if sub is not None and sub.get("url") == url:
            line, details, tone = self._group_refresh_status(sub)
            if card is not None:
                card.set_refresh_status(line, details, tone)
        else:
            details = tr("group.refresh_fetch_error")
        self.notification_manager.notify_sub_error(sub_name, tr("group.refresh_fetch_error"))
        if is_manual:
            MessageBox.warning(
                self, tr("dlg.sub_failed_title"),
                tr("dlg.sub_failed_text").format(sub=sub_name, err=details),
            )

    @Slot(bool, int)
    def _on_sub_updated(self, success, new_count):
        is_manual = self._refreshing_key is not None
        self._clear_refresh_state()
        if success:
            if is_manual:
                self._background_sub_refresh_timer.stop()
                self._refresh_server_list()
            elif not self._background_sub_refresh_timer.isActive():
                self._background_sub_refresh_timer.start()
            self.notification_manager.notify_sub_updated(new_count, is_manual=is_manual)

    def _on_server_deleted(self, server):
        target = server_identity(server)
        for i, s in enumerate(self.server_manager.manual_servers):
            if server_identity(s) == target:
                self.server_manager.delete_manual(i)
                self._refresh_server_list()
                return
        MessageBox.information(
            self, tr("dlg.info"), tr("dlg.delete_sub_info"))

    def auto_import_from_clipboard(self):
        clipboard = QApplication.clipboard()
        text = clipboard.text().strip() if clipboard else ""
        return self.import_from_text(text, is_clipboard=True)

    def import_from_text(self, raw: str, is_clipboard: bool = False) -> bool:
        if not raw:
            MessageBox.warning(
                self, tr("dlg.empty_link_title"), tr("dlg.empty_link_text"),
                theme=self.theme,
            )
            return False
        if raw.lstrip("\ufeff \t\n\r").lower().startswith("vpn://") or any(
            line.strip().lower() == "[interface]" for line in raw.splitlines()
        ):
            return self._import_awg(raw, is_clipboard=is_clipboard)
        link = raw
        metadata = {}
        if isinstance(link, str) and link.startswith(("tws3://", "tws3.")):
            share_key = self.server_manager.get_share_key()
            try:
                link, metadata = twinsock.decrypt_share_payload(share_key, raw)
            except (twinsock.VaultError, ValueError) as e:
                MessageBox.warning(
                    self, "TwinSock",
                    tr("dlg.decrypt_failed").format(e=e),
                    theme=self.theme,
                )
                return False

        lock_export = metadata.get("lock_export", False)
        expires_at = metadata.get("expires_at")
        is_expired = False
        if expires_at is not None and expires_at > 0 and time.time() >= expires_at:
            is_expired = True

        links_to_import = []
        if isinstance(link, list):
            links_to_import = [str(x).strip() for x in link if str(x).strip()]
        elif isinstance(link, str):
            lines = [l.strip() for l in link.splitlines() if l.strip()]
            links_to_import = lines if len(lines) > 1 else [link.strip()]
        else:
            links_to_import = [str(link).strip()]

        imported_servers_count = 0
        imported_subs_count = 0
        last_imported_srv = None
        attempted_urls = []
        cancelled_http = False

        for single_link in links_to_import:
            is_http_sub = (
                (single_link.startswith("http://") or single_link.startswith("https://"))
                and urlparse(single_link).username is None
            )
            if is_http_sub:
                name = urlparse(single_link).hostname or tr("sub.default_name")
                is_http = single_link.startswith("http://")
                if is_http and not self._confirm_http_subscription(name):
                    cancelled_http = True
                    continue
                attempted_urls.append(single_link)
                try:
                    if self.subscription_manager.add(
                            name, single_link, lock_export=lock_export,
                            expires_at=expires_at, use_remote_title=True,
                            confirmed_http_url=single_link if is_http else None):
                        imported_subs_count += 1
                except Exception as e:
                    safe_url = f"{urlparse(single_link).scheme}://{urlparse(single_link).hostname or 'subscription'}"
                    log.error("Failed to add subscription %s: %s", safe_url, e)
            else:
                try:
                    srv = self.server_manager.add_from_link(
                        single_link,
                        lock_export=lock_export,
                        expires_at=expires_at
                    )
                    if srv:
                        last_imported_srv = srv
                        imported_servers_count += 1
                except Exception as e:
                    scheme = single_link.split("://", 1)[0] if "://" in single_link else "server"
                    log.error("Failed to add %s link: %s", scheme, e)

        if imported_subs_count > 0 or imported_servers_count > 0:
            if last_imported_srv:
                self._save_selected_server_key(server_identity(last_imported_srv))
            self._refresh_server_list()
            if is_clipboard:
                if imported_servers_count > 0 and imported_subs_count > 0:
                    msg = f"{trn('tray.nodes_added', imported_servers_count).format(n=imported_servers_count)} {tr('tray.sub_updated')}"
                elif imported_servers_count > 0:
                    msg = trn("tray.nodes_added", imported_servers_count).format(n=imported_servers_count)
                else:
                    msg = tr("tray.sub_updated")
                self.notification_manager.notify(
                    NotificationType.SUB_UPDATED,
                    tr("dlg.success"),
                    msg,
                )

        if imported_servers_count == 0 and imported_subs_count == 0:
            if cancelled_http and not attempted_urls:
                return False
            err = next((get_last_fetch_error(u) for u in attempted_urls if get_last_fetch_error(u)), None)
            if err:
                MessageBox.warning(
                    self, tr("dlg.load_failed_title"),
                    tr("dlg.load_failed_text").format(err=err),
                    theme=self.theme,
                )
            else:
                MessageBox.warning(
                    self, tr("dlg.bad_link_title"),
                    tr("dlg.bad_link_text"),
                    theme=self.theme,
                )
            return False

        if is_expired:
            MessageBox.information(
                self, tr("dlg.expired_title"),
                tr("dlg.expired_text"),
                theme=self.theme,
            )

        return True

    def show_add_dialog(self):
        d = AddServerDialog(self, self.theme)
        if d.exec() != QDialog.Accepted:
            return
        if (awg_input := getattr(d, "awg_input", None)) is not None:
            self._import_awg(*awg_input)
        else:
            self.import_from_text(d.get_server_key(), is_clipboard=False)

    def _import_awg(self, raw: str, name: str = "", *, is_clipboard: bool = False) -> bool:
        from utils.awg_import import server_from_awg
        from utils.awg_profile import AwgProfileError

        if self.settings.get("amneziawg_beta_enabled") is not True:
            MessageBox.warning(self, tr("awg.title"), tr("awg.disabled"), theme=self.theme)
            return False
        try:
            server = server_from_awg(raw, name=name)
        except AwgProfileError as error:
            MessageBox.warning(
                self, tr("awg.title"), f"{tr('awg.import_error')}\n\n{error}", theme=self.theme,
            )
            return False
        if not self.server_manager.add_awg_server(server):
            MessageBox.warning(self, tr("awg.title"), tr("awg.save_error"), theme=self.theme)
            return False
        self._refresh_server_list()
        if is_clipboard:
            self.notification_manager.notify(
                NotificationType.SUB_UPDATED, tr("dlg.success"),
                trn("tray.nodes_added", 1).format(n=1),
            )
        return True


    def _update_app_icon(self):
        try:
            from utils.icons import app_icon
            ic = app_icon(self.theme, icon_path=self.icon_path)
            if ic is not None and not getattr(ic, "isNull", lambda: False)():
                self.setWindowIcon(ic)
                app = QApplication.instance()
                if app:
                    app.setWindowIcon(ic)
                if hasattr(self, "tray_manager") and self.tray_manager:
                    self.tray_manager.set_icon(ic)
        except Exception as e:
            log.debug("Failed to update themed app icon: %s", e)
    def apply_theme_styles(self, refresh: bool = True, *, visible_only: bool = False):
        from ui.theme_qss import build_app_stylesheet
        app = QApplication.instance()
        if isinstance(app, QApplication) and sys.platform.startswith("linux"):
            self.theme.apply_app_palette(app)
        tt_style = self.theme.get_tooltip_style()
        if app and tt_style and app.styleSheet() != tt_style:
            app.setStyleSheet(tt_style)
        self.theme.apply_tooltip_palette()
        self.container.setStyleSheet(build_app_stylesheet(self.theme))
        self.header_bar.apply_theme(self.theme)
        current = self.screen_stack.currentWidget()
        self._theme_dirty_screens.clear()
        for screen in (self.screen_main, self.screen_settings, self.screen_about):
            if visible_only and screen is not current:
                self._theme_dirty_screens.add(screen)
            else:
                screen.apply_theme(self.theme)
        self.taskbar.apply_theme(self.theme)
        if hasattr(self, "tray_manager") and self.tray_manager:
            self.tray_manager.apply_theme(self.theme)
        self._update_app_icon()
        if hasattr(self, "bottom_fade") and self.bottom_fade:
            self.bottom_fade.theme = self.theme
            self.bottom_fade.update()
        if self.log_dialog:
            self.log_dialog.set_theme(self.theme)
        if refresh:
            self._refresh_server_list()

    def retranslate_ui(self):
        """Re-apply translated strings across UI components after a live language change."""
        if hasattr(self, "header_bar") and self.header_bar:
            self.header_bar.retranslate_ui()
        if hasattr(self, "screen_main") and self.screen_main:
            self.screen_main.retranslate_ui()
            self.multihop_config_action.setText(tr("multihop.configure"))
            self.multihop_reset_action.setText(tr("multihop.clear"))
        if hasattr(self, "screen_settings") and self.screen_settings:
            self.screen_settings.retranslate_ui()
        if hasattr(self, "screen_about") and self.screen_about:
            self.screen_about.retranslate_ui()
        if hasattr(self, "taskbar") and self.taskbar:
            self.taskbar.retranslate_ui()
        if hasattr(self, "tray_manager") and self.tray_manager:
            self.tray_manager.retranslate_ui()
        self._refresh_server_list()

    def quit_app(self, *, ota_shutdown: Callable[[bool], bool] | None = None):
        if getattr(self, "_quitting", False):
            return
        self._quitting = True
        self._ota_shutdown = ota_shutdown
        self._cancel_pause()
        self._cancel_wake_reconnect()
        if hasattr(self, "_geometry_save_timer"):
            self._geometry_save_timer.stop()
        self._persist_window_geometry()
        if getattr(self, "log_dialog", None):
            self.log_dialog.hide()
        self.hide()
        self.tray_manager.hide()
        QThreadPool.globalInstance().start(_ShutdownJob(self))

    def _on_shutdown_finished(self, ok: bool):
        ota_shutdown, self._ota_shutdown = self._ota_shutdown, None
        if ota_shutdown is not None and not ota_shutdown(ok):
            self._quitting = False
            self.show()
            self.tray_manager.show()
            return
        QApplication.quit()

    def closeEvent(self, event):
        self.server_panel.cancel_ping_batches()
        self._persist_window_geometry()
        if self.settings.get("minimize_to_tray", True) and self.tray_manager.tray_available:
            event.ignore()
            self.hide()
            self.notification_manager.notify_tray_minimized()
        else:
            event.ignore()
            self.quit_app()

    def show_and_activate(self):
        """Restore from tray/taskbar and bring the window to the foreground."""
        if self.isMinimized():
            self.setWindowState(
                self.windowState() & ~Qt.WindowState.WindowMinimized | Qt.WindowState.WindowActive
            )
            self.showNormal()
        if not self.isVisible():
            self.show()
        self.raise_()
        self.activateWindow()
        if sys.platform == "win32":
            try:
                import ctypes
                hwnd = int(self.winId())
                ctypes.windll.user32.SetForegroundWindow(hwnd)
            except Exception as e:
                log.debug("SetForegroundWindow failed: %s", e)
        active_modal = QApplication.activeModalWidget()
        if active_modal:
            try:
                active_modal.raise_()
                active_modal.activateWindow()
            except Exception as e:
                log.debug("Failed to activate modal widget: %s", e)

    def _toggle_visibility(self):
        if self.isVisible():
            self.hide()
        else:
            self.show()
            self.activateWindow()

    def mousePressEvent(self, e):
        edge = get_resize_edge(e.position().toPoint(), self.width(), self.height())
        if edge and e.button() == Qt.LeftButton:
            if start_window_resize(self, edge):
                return

        if e.button() == Qt.LeftButton and e.position().y() < 60:
            if start_window_move(self):
                return
            self._dragging = True
            self._drag_pos = e.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, e):
        edge = get_resize_edge(e.position().toPoint(), self.width(), self.height())
        if edge:
            self.setCursor(cursor_for_edge(edge))
        else:
            self.unsetCursor()

        if self._dragging:
            self.move(e.globalPosition().toPoint() - self._drag_pos)

    def mouseReleaseEvent(self, e):
        self._dragging = False
