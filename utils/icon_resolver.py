"""Asynchronous icon extraction for programs and websites with squircle rendering.

All program and site icons are rendered as rounded squares (squircles) with
antialiased clipping, smooth scaling, and theme-adaptive backgrounds.
Favicons are fetched asynchronously in the background and cached on disk.
"""

import hashlib
import logging
import os
import sys
import urllib.request
from pathlib import Path
from typing import Callable

from PySide6.QtCore import QObject, Qt, QThreadPool, QRunnable, Signal, QRectF, Slot
from PySide6.QtGui import (
    QPainter, QPixmap, QIcon, QPainterPath, QColor, QFont, QPen, QBrush
)
from PySide6.QtWidgets import QWidget, QFileIconProvider

from utils.platform_utils import get_config_dir

log = logging.getLogger(__name__)

_FAVICON_CACHE_DIR = get_config_dir() / "favicons"
_MEMORY_ICON_CACHE: dict[str, QPixmap] = {}
_INSTALLED_APPS_CACHE: list[dict] | None = None


def render_squircle_pixmap(
    source: QPixmap | QIcon | None = None,
    size: int = 40,
    radius: int | None = None,
    bg_color: str | QColor | None = None,
    border_color: str | QColor | None = None,
    fallback_text: str | None = None,
    padding: int = 5,
) -> QPixmap:
    """Render an icon or text inside a smooth rounded square (squircle)."""
    if radius is None:
        radius = max(4, size // 4)

    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing, True)
    painter.setRenderHint(QPainter.SmoothPixmapTransform, True)

    rect = QRectF(0.0, 0.0, float(size), float(size))
    path = QPainterPath()
    path.addRoundedRect(rect, float(radius), float(radius))

    # 1. Background fill
    bg = QColor(bg_color) if bg_color else QColor(36, 34, 40)
    painter.fillPath(path, QBrush(bg))

    # 2. Icon or text clipping
    painter.save()
    painter.setClipPath(path)

    drawn = False
    source_pixmap = None
    if isinstance(source, QPixmap) and not source.isNull():
        source_pixmap = source
    elif isinstance(source, QIcon) and not source.isNull():
        source_pixmap = source.pixmap(size, size)

    if source_pixmap and not source_pixmap.isNull():
        content_size = max(10, size - 2 * padding)
        scaled = source_pixmap.scaled(
            content_size,
            content_size,
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation,
        )
        x = (size - scaled.width()) / 2.0
        y = (size - scaled.height()) / 2.0
        painter.drawPixmap(round(x), round(y), scaled)
        drawn = True

    if not drawn and fallback_text:
        font = painter.font()
        font.setPixelSize(int(size * 0.42))
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QColor(230, 224, 233))
        painter.drawText(rect, Qt.AlignCenter, fallback_text[:2].upper())

    painter.restore()

    # 3. Outer border only if explicitly provided
    if border_color:
        pen = QPen(QColor(border_color), 1.0)
        pen.setCosmetic(True)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawPath(path)

    painter.end()
    return pixmap


class SquircleIconWidget(QWidget):
    def __init__(self, size: int = 40, radius: int | None = None, parent=None):
        super().__init__(parent)
        self._size = size
        self._radius = radius or max(4, size // 4)
        self._pixmap: QPixmap | None = None
        self.setFixedSize(self._size, self._size)

    def set_pixmap(self, pixmap: QPixmap):
        self._pixmap = pixmap
        self.update()

    def set_icon(self, source=None, fallback_text=None, bg_color=None, border_color=None):
        self._pixmap = render_squircle_pixmap(source, self._size, self._radius, bg_color, border_color, fallback_text)
        self.update()

    def paintEvent(self, event):
        if self._pixmap:
            painter = QPainter(self)
            painter.setRenderHint(QPainter.Antialiasing, True)
            painter.drawPixmap(0, 0, self._pixmap)


class _FaviconFetchWorker(QRunnable):
    def __init__(self, domain: str, cache_file: Path, on_success: Callable[[str, bytes], None]):
        super().__init__()
        self.domain = domain
        self.cache_file = cache_file
        self.on_success = on_success

    def run(self):
        urls = [
            f"https://www.google.com/s2/favicons?domain={self.domain}&sz=64",
            f"https://{self.domain}/favicon.ico",
        ]
        headers = {"User-Agent": "Mozilla/5.0 Socksicle/1.0"}
        for url in urls:
            try:
                req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req, timeout=2.5) as resp:
                    if resp.status == 200:
                        data = resp.read()
                        if len(data) >= 64:
                            self.cache_file.parent.mkdir(parents=True, exist_ok=True)
                            self.cache_file.write_bytes(data)
                            self.on_success(self.domain, data)
                            return
            except Exception as e:
                log.debug("Favicon fetch failed for %s from %s: %s", self.domain, url, e)


class FaviconResolver(QObject):
    """Asynchronous favicon manager with disk and memory cache."""

    faviconReady = Signal(str, QPixmap)

    _instance = None

    @classmethod
    def instance(cls) -> "FaviconResolver":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def __init__(self):
        super().__init__()
        self._pending: set[str] = set()

    def get_favicon(self, domain: str, size: int = 40, bg_color=None, border_color=None) -> QPixmap:
        """Return squircle favicon immediately (cached or fallback) and fetch async if needed."""
        clean = domain.strip().lower()
        if clean.startswith("*."):
            clean = clean[2:]
        if "://" in clean:
            clean = clean.split("://", 1)[1]
        clean = clean.split("/", 1)[0].split(":", 1)[0].strip()

        mem_key = f"favicon:{clean}:{size}:{bg_color}"
        if mem_key in _MEMORY_ICON_CACHE:
            return _MEMORY_ICON_CACHE[mem_key]

        # Check disk cache
        h = hashlib.md5(clean.encode("utf-8")).hexdigest()[:12]
        cache_file = _FAVICON_CACHE_DIR / f"{clean}_{h}.png"

        if cache_file.exists():
            pm = QPixmap(str(cache_file))
            if not pm.isNull():
                sq = render_squircle_pixmap(pm, size=size, bg_color=bg_color, border_color=border_color)
                _MEMORY_ICON_CACHE[mem_key] = sq
                return sq

        # Generate fallback squircle with initial letter
        fallback_letter = clean[0].upper() if clean else "🌐"
        fallback_pixmap = render_squircle_pixmap(
            source=None,
            size=size,
            bg_color=bg_color,
            border_color=border_color,
            fallback_text=fallback_letter,
        )

        # Trigger async fetch if not already in progress
        if clean and clean not in self._pending:
            self._pending.add(clean)

            def _on_fetched(dom: str, data: bytes):
                self._pending.discard(dom)
                pm = QPixmap()
                if pm.loadFromData(data):
                    sq = render_squircle_pixmap(pm, size=size, bg_color=bg_color, border_color=border_color)
                    _MEMORY_ICON_CACHE[mem_key] = sq
                    self.faviconReady.emit(dom, sq)

            worker = _FaviconFetchWorker(clean, cache_file, _on_fetched)
            QThreadPool.globalInstance().start(worker)

        return fallback_pixmap


def get_installed_applications() -> list[dict]:
    """Scan and return installed desktop applications with their executable names and icons."""
    global _INSTALLED_APPS_CACHE
    if _INSTALLED_APPS_CACHE is not None:
        return _INSTALLED_APPS_CACHE

    apps: list[dict] = []
    seen_procs: set[str] = set()

    if sys.platform.startswith("linux"):
        desktop_dirs = [
            Path("/usr/share/applications"),
            Path("/usr/local/share/applications"),
            Path.home() / ".local/share/applications",
        ]
        for d in desktop_dirs:
            if not d.exists():
                continue
            for f in d.glob("*.desktop"):
                try:
                    name, exec_name, icon_name = _parse_desktop_file(f)
                    if not name or not exec_name:
                        continue
                    proc_key = exec_name.lower()
                    if proc_key in seen_procs:
                        continue
                    seen_procs.add(proc_key)

                    qicon = _resolve_linux_icon(icon_name)
                    apps.append({
                        "name": name,
                        "process": exec_name,
                        "icon": qicon,
                        "icon_name": icon_name,
                        "desktop_file": str(f),
                    })
                except Exception as e:
                    log.debug("Skipping invalid desktop file %s: %s", f, e)

    elif sys.platform.startswith("win"):
        # Scan Start Menu
        provider = QFileIconProvider()
        start_dirs = [
            Path(os.environ.get("APPDATA", "")) / "Microsoft/Windows/Start Menu/Programs",
            Path(os.environ.get("PROGRAMDATA", "")) / "Microsoft/Windows/Start Menu/Programs",
        ]
        for d in start_dirs:
            if not d.exists():
                continue
            for lnk in d.rglob("*.lnk"):
                try:
                    name = lnk.stem
                    proc_name = f"{name}.exe"
                    proc_key = proc_name.lower()
                    if proc_key in seen_procs:
                        continue
                    seen_procs.add(proc_key)
                    icon = provider.icon(QFileIconProvider.File)
                    apps.append({
                        "name": name,
                        "process": proc_name,
                        "icon": icon,
                        "icon_name": "",
                        "desktop_file": str(lnk),
                    })
                except Exception as e:
                    log.debug("Error scanning shortcut %s: %s", lnk, e)

    # Sort alphabetically by application name
    apps.sort(key=lambda a: a["name"].lower())
    _INSTALLED_APPS_CACHE = apps
    return apps


def _parse_desktop_file(path: Path) -> tuple[str, str, str]:
    name, exec_cmd, icon = "", "", ""
    is_app, no_display, in_entry = False, False, False
    try:
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return "", "", ""

    for line in lines:
        line = line.strip()
        if line == "[Desktop Entry]":
            in_entry = True
            continue
        elif line.startswith("[") and in_entry:
            break
        if not in_entry or "=" not in line:
            continue

        k, v = [x.strip() for x in line.split("=", 1)]
        if k == "Type" and v == "Application":
            is_app = True
        elif k == "NoDisplay" and v.lower() == "true":
            no_display = True
        elif k == "Name" and not name:
            name = v
        elif k == "Exec" and not exec_cmd:
            cmd = v.split()[0] if v.split() else ""
            exec_cmd = Path(cmd).name
        elif k == "Icon" and not icon:
            icon = v

    return (name, exec_cmd, icon) if (is_app and not no_display) else ("", "", "")


def _resolve_linux_icon(icon_name: str) -> QIcon | None:
    if not icon_name:
        return None
    if os.path.isabs(icon_name) and os.path.exists(icon_name):
        return QIcon(icon_name)

    theme_icon = QIcon.fromTheme(icon_name)
    if not theme_icon.isNull():
        return theme_icon

    for ext in (".png", ".svg", ".xpm"):
        candidate = Path("/usr/share/pixmaps") / f"{icon_name}{ext}"
        if candidate.exists():
            return QIcon(str(candidate))
    return None


def resolve_process_icon(process_name: str, size: int = 40, bg_color=None, border_color=None) -> QPixmap:
    """Return a squircle icon for a given process or app name."""
    clean_proc = (process_name or "").strip().lower()
    if clean_proc.endswith(".exe"):
        clean_proc = clean_proc[:-4]

    mem_key = f"app:{clean_proc}:{size}:{bg_color}"
    if mem_key in _MEMORY_ICON_CACHE:
        return _MEMORY_ICON_CACHE[mem_key]

    # Look up in installed apps
    apps = get_installed_applications()
    matched_icon = None
    matched_name = clean_proc

    for a in apps:
        app_proc = a["process"].lower()
        if app_proc.endswith(".exe"):
            app_proc = app_proc[:-4]
        if clean_proc == app_proc or clean_proc == a["name"].lower():
            matched_icon = a.get("icon")
            matched_name = a["name"]
            break

    if matched_icon and not matched_icon.isNull():
        sq = render_squircle_pixmap(matched_icon, size=size, bg_color=bg_color, border_color=border_color)
    else:
        # Fallback to letter
        letter = matched_name[0].upper() if matched_name else "📦"
        sq = render_squircle_pixmap(None, size=size, bg_color=bg_color, border_color=border_color, fallback_text=letter)

    _MEMORY_ICON_CACHE[mem_key] = sq
    return sq
