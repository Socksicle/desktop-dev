import logging
from contextlib import contextmanager

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QGraphicsOpacityEffect, QButtonGroup, QLabel,
    QSpacerItem, QSizePolicy, QScrollArea,
)
from PySide6.QtCore import Qt, Signal, Slot, QPropertyAnimation, QThreadPool, QPoint, QRect

try:
    import shiboken6
except ImportError:
    shiboken6 = None
from .anim_utils import motion_enabled
from .group_reveal import GroupReveal
from .ping_reorder import PingReorder, row_identity
from .server_item import ServerItem
from .group_header_card import GroupHeaderCard
from .virtual_server_group import VirtualGroup
from .server_list_virtualizer import ServerListVirtualizer, create_or_update_group_card, WidgetPool
from utils.ping import AsyncBatchPingJob, DEFAULT_PING_CONCURRENCY
from utils.server_model import server_identity
from utils.i18n import tr
from utils.icons import set_label_icon
from utils.server_filter import filter_servers, matches_server, parse_search_query

log = logging.getLogger(__name__)


class ServerListPanel(QWidget):
    """Flat group-aware server list (Android RecyclerView equivalent).

    Rendered inside ScreenMain's single scroll area, so the hero above scrolls
    away exactly like the Android AppBarLayout. No action bar and no internal
    search bar: those live in the sticky header (search) and the group cards
    (per-subscription actions).

    """
    serverSelected = Signal(int)
    multiHopExitSelected = Signal(object)
    serverDeleted = Signal(object)
    groupCollapseToggled = Signal(str)
    groupPingRequested = Signal(str)
    groupRefreshRequested = Signal(str)
    groupEditRequested = Signal(str)
    groupPinToggled = Signal(str)
    groupDeleteRequested = Signal(str)
    pingResultReceived = Signal(object, float)
    pingFinished = Signal(str)
    pingApplied = Signal(object)

    def __init__(self, theme, parent=None, ping_display_mode: int = 0):
        super().__init__(parent)
        self.theme = theme
        self._ping_display_mode = int(ping_display_mode)
        self._server_items = []
        self._group_cards = []
        self._group_reveal = None
        self._ping_reorder = None
        self._live_reorder = False
        self._virtualizer = ServerListVirtualizer(self)
        self._selected_index: int = -1
        self._selected_key: str | None = None
        self._multihop_pair: tuple[str, str] | None = None
        self.multihop_actions = ()
        self._fade_out_cb = None
        self._query = ""
        self._last_servers = []
        self._last_groups = None
        self._last_connected_key = None
        self._ping_pending: set = set()
        self._ping_pending_idents: set = set()
        self._id_to_ident: dict = {}
        self._setup_ui()
        self.apply_theme(theme)

    @property
    def _virtual_groups(self):
        return self._virtualizer.virtual_groups

    @_virtual_groups.setter
    def _virtual_groups(self, val):
        self._virtualizer.virtual_groups = val

    @property
    def _item_pool(self):
        return self._virtualizer.item_pool

    @_item_pool.setter
    def _item_pool(self, val):
        self._virtualizer.item_pool = val

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        self._bottom_spacer = QSpacerItem(0, 0, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self._opacity_effect = self._new_opacity_effect()
        self._fade_anim = QPropertyAnimation(self._opacity_effect, b"opacity")
        self._fade_anim.setDuration(200)
        self._fade_anim.finished.connect(self._on_fade_anim_finished)

        self._button_group = QButtonGroup(self)
        self._button_group.setExclusive(True)
        self._button_group.buttonToggled.connect(self._on_button_toggled)
        self.pingResultReceived.connect(self._apply_ping_result)

        self._empty_widget = QWidget(self)
        self._empty_widget.setObjectName("emptyServerList")
        empty_layout = QVBoxLayout(self._empty_widget)
        empty_layout.setContentsMargins(20, 6, 20, 36)
        empty_layout.setSpacing(0)
        empty_layout.setAlignment(Qt.AlignCenter)

        self._empty_icon = QLabel(self._empty_widget)
        self._empty_icon.setAlignment(Qt.AlignCenter)
        self._empty_icon.setFixedSize(48, 48)
        empty_layout.addWidget(self._empty_icon, 0, Qt.AlignCenter)
        empty_layout.addSpacing(20)

        self._empty_title = QLabel(self._empty_widget)
        self._empty_title.setAlignment(Qt.AlignCenter)
        empty_layout.addWidget(self._empty_title, 0, Qt.AlignCenter)
        empty_layout.addSpacing(8)

        self._empty_hint = QLabel(self._empty_widget)
        self._empty_hint.setAlignment(Qt.AlignCenter)
        self._empty_hint.setWordWrap(True)
        empty_layout.addWidget(self._empty_hint, 0, Qt.AlignCenter)

        self._empty_widget.hide()

    def _new_opacity_effect(self):
        eff = QGraphicsOpacityEffect(self)
        eff.setOpacity(1.0)
        return eff

    def _on_fade_anim_finished(self):
        if self._fade_anim.endValue() >= 1.0:
            # Fully opaque again: drop the effect (Qt deletes it) so list
            # repaints go straight to the backing store - a persistent
            # opacity effect leaves ghost rows after a rebuild.
            if self.graphicsEffect() is not None:
                self.setGraphicsEffect(None)
                self._opacity_effect = self._new_opacity_effect()
                self._fade_anim.setTargetObject(self._opacity_effect)
            return
        cb = self._fade_out_cb
        self._fade_out_cb = None
        if cb:
            cb()

    def _on_button_toggled(self, button, checked):
        if checked:
            idx = self._button_group.id(button)
            if idx >= 0:
                self._selected_index = idx
                if 0 <= idx < len(self._last_servers):
                    self._selected_key = server_identity(self._last_servers[idx])
                self.serverSelected.emit(idx)

    @contextmanager
    def animate_group_change(self, key: str, *, expanding: bool):
        card = next((card for card in self._group_cards if card.key == key), None)
        start = float(not expanding)
        if self._group_reveal:
            start = self._group_reveal.interrupt(card, start)
        snapshot = None
        if self.isVisible() and not self._query.strip() and card and motion_enabled(self):
            scroll = self.parentWidget()
            while scroll is not None and not isinstance(scroll, QScrollArea):
                scroll = scroll.parentWidget()
            if scroll is not None:
                viewport = scroll.viewport()
                top = card.mapTo(viewport, QPoint(0, card.height())).y()
                if 0 < top < viewport.height():
                    rect = QRect(0, top, viewport.width(), viewport.height() - top)
                    scroll_value = scroll.verticalScrollBar().value()
                    old_height = self.layout().sizeHint().height()
                    snapshot = viewport.grab(rect)
                    if self._group_reveal is None or self._group_reveal.parentWidget() is not viewport:
                        if self._group_reveal:
                            self._group_reveal.deleteLater()
                        self._group_reveal = GroupReveal(viewport)
                        scroll.verticalScrollBar().valueChanged.connect(self._group_reveal.reset)
        try:
            yield
        finally:
            if snapshot is not None and not snapshot.isNull():
                # Activate the fresh layout before recording its scroll anchor.
                # If the range clamps on collapse, skip the stale snapshot.
                self.layout().activate()
                y = card.mapTo(viewport, QPoint(0, card.height())).y()
                if 0 < y < viewport.height() and scroll.verticalScrollBar().value() == scroll_value:
                    rect.setTop(y)
                    distance = abs(self.layout().sizeHint().height() - old_height)
                    self._group_reveal.play(rect, snapshot, card, start, expanding, distance)

    def _row_locations(self, viewport, rank):
        rows = {}
        for item in self._server_items:
            key = row_identity(item)
            if id(item.server) not in rank or not item.isVisible():
                continue
            rect = QRect(item.mapTo(viewport, QPoint()), item.size())
            if rect.bottom() >= -60 and rect.top() <= viewport.height() + 60:
                rows[key] = (item, rect)
        return rows

    def _sync_offscreen_ranks(self, servers, groups):
        if not self._virtual_groups:
            return False
        sources = {group["key"]: group["servers"] for group in groups}
        if any(
            vg.items and any(item.server is not srv for item, srv in zip(
                vg.items, sources[vg.key][vg.first_idx:vg.last_idx],
            )) for vg in self._virtual_groups
        ):
            return False
        # The scrolling window sees the same rows; update model order and IDs
        # without touching the widget pool, geometry, snapshots, or the timer.
        indices = {id(srv): index for index, srv in enumerate(servers)}
        self._last_servers = servers
        self._last_groups = groups
        self._selected_index = self.index_for_identity(self._selected_key)
        for vg in self._virtual_groups:
            vg.servers = sources[vg.key]
            vg.flat_indices = indices
            for item in vg.items:
                self._button_group.setId(item.radio, indices[id(item.server)])
        return True

    def refresh_ping_order(self, servers, groups, changed_groups):
        """Apply one GUI turn of measurements, animating only visible changed rows."""
        if not self._query.strip() and self._sync_offscreen_ranks(servers, groups):
            return
        scroll = self._virtualizer.get_scroll_area()
        if scroll is None or not self.isVisible() or self._query.strip():
            self.refresh(servers, self._last_connected_key, groups)
            return
        viewport = scroll.viewport()
        old_rank = {
            id(server): (group["key"], i)
            for group in self._last_groups
            if group["key"] in changed_groups and not group.get("collapsed")
            for i, server in enumerate(group["servers"])
        }
        new_rank = {
            id(server): (group["key"], i)
            for group in groups
            if group["key"] in changed_groups and not group.get("collapsed")
            for i, server in enumerate(group["servers"])
        }
        # The top of the list stays pinned to its start. Below the top, use
        # the first stationary visible row, or the top visible identity.
        scroll_bar = scroll.verticalScrollBar()
        scroll_before = scroll_bar.value()
        anchors = self._row_locations(
            viewport, {id(item.server) for item in self._server_items},
        ) if scroll_before else {}
        visible = sorted(
            ((rect.top(), id(item.server)) for item, rect in anchors.values() if rect.top() >= 0),
        )
        anchor = min(visible, default=None, key=lambda a: (
            old_rank.get(a[1]) != new_rank.get(a[1]), a[0],
        ))
        offset = 0
        if anchor and anchor[1] in old_rank and anchor[1] in new_rank:
            offset = (new_rank[anchor[1]][1] - old_rank[anchor[1]][1]) * VirtualGroup.ROW_STEP

        moving = motion_enabled(self) and any(
            old_rank[key] != new_rank.get(key) for key in old_rank
        )
        positions = self._ping_reorder.positions() if self._ping_reorder and moving else {}
        old_rows = self._row_locations(viewport, old_rank) if moving else {}
        previous_focus = next(
            (row_identity(item) for item in self._server_items if item.radio.hasFocus()), None,
        )
        self._live_reorder = True
        try:
            if self._virtual_groups:
                self._last_servers, self._last_groups = servers, groups
                self._selected_index = self.index_for_identity(self._selected_key)
                sources = {group["key"]: group["servers"] for group in groups}
                indices = {id(srv): index for index, srv in enumerate(servers)}
                blocked = self._button_group.blockSignals(True)
                self.setUpdatesEnabled(False)
                try:
                    self._virtualizer.apply_sorted_groups(sources, indices)
                finally:
                    self.setUpdatesEnabled(True)
                    self._button_group.blockSignals(blocked)
            else:
                self.refresh(servers, self._last_connected_key, groups)
            self.layout().activate()
            if offset:
                scroll_bar.setValue(scroll_before + offset)
        finally:
            self._live_reorder = False

        self._restore_row_navigation(previous_focus)
        if not moving:
            if self._ping_reorder:
                self._ping_reorder.cancel()
            return
        actual_offset = scroll_bar.value() - scroll_before
        all_visible = {group["key"] for group in groups if not group.get("collapsed")}
        active_ids = {address for _, address in positions}
        if active_ids:
            # Other groups already in motion retain their trajectories, too.
            for group in groups:
                if (group["key"] in all_visible and group["key"] not in changed_groups
                        and any(id(srv) in active_ids for srv in group["servers"])):
                    for i, srv in enumerate(group["servers"]):
                        new_rank[id(srv)] = old_rank[id(srv)] = (group["key"], i)

        by_group = {}
        for key, (item, rect) in self._row_locations(viewport, new_rank).items():
            group, i = new_rank[id(item.server)]
            x, target = rect.x(), rect.y()
            if key in positions:
                y, v = positions[key]
                y -= actual_offset
            elif key in old_rows:
                y, v = old_rows[key][1].y() - actual_offset, 0.0
            elif id(item.server) in old_rank:
                # The row's old position is outside the materialized window.
                # Enter from its previous direction without an unbounded flight.
                shift = (old_rank[id(item.server)][1] - i) * VirtualGroup.ROW_STEP
                y, v = max(-VirtualGroup.ROW_STEP, min(viewport.height(), target + shift)), 0.0
            else:
                y, v = target, 0.0
            by_group.setdefault(group, []).append((item, x, float(y), float(target), v))

        entries = []
        cards = {card.key: card for card in self._group_cards}
        for key, group_entries in by_group.items():
            if not any(abs(e[2] - e[3]) > 0.1 for e in group_entries):
                continue
            x = min(e[1] for e in group_entries)
            lo = max(0, min(int(e[3]) for e in group_entries) - 6)
            hi = min(viewport.height(), max(int(e[3]) + e[0].height() for e in group_entries) + 6)
            if key in cards:
                card = cards[key]
                lo = max(lo, card.mapTo(viewport, QPoint(0, card.height())).y())
            if hi > lo:
                band = QRect(x, lo, max(e[0].width() for e in group_entries), hi - lo)
                entries.extend((*entry, band) for entry in group_entries)
        if entries:
            if self._group_reveal:
                self._group_reveal.reset()
            if self._ping_reorder is None:
                self._ping_reorder = PingReorder(viewport)
            self._ping_reorder.play(entries, self.theme.surface)
        elif self._ping_reorder:
            self._ping_reorder.cancel()

    def _restore_row_navigation(self, focus):
        for left, right in zip(self._server_items, self._server_items[1:]):
            QWidget.setTabOrder(left.radio, right.radio)
        if focus is not None:
            current = next((item for item in self._server_items if row_identity(item) == focus), None)
            if current is not None:
                current.radio.setFocus(Qt.OtherFocusReason)

    def server_at(self, index):
        return self._last_servers[index] if 0 <= index < len(self._last_servers) else None

    def index_for_identity(self, identity):
        return next((i for i, srv in enumerate(self._last_servers) if server_identity(srv) == identity), -1)

    def refresh(self, servers, connected_server_key=None, groups=None):
        """Rebuild the list, reusing existing rows and cards when possible.

        ``groups`` (optional) is a list of dicts describing subscription group
        cards: key, title, icon, subtitle, is_direct, collapsed, servers.
        The flattened display order must match ``servers`` (index identity is
        what ``serverSelected``/``get_selected_index`` report).

        Rows are matched to the new data by stable server identity and rebound
        in place (ServerItem.update_server): only genuinely new rows are
        created and only vanished ones deleted. A rebuild therefore never
        holds the old list and the new list at once (no ~2x memory peak) and
        avoids re-rendering icons/styles for unchanged rows.
        """
        if self._group_reveal:
            self._group_reveal.reset()
        if self._ping_reorder and not self._live_reorder:
            self._ping_reorder.cancel()
        self._last_servers = list(servers)
        self._last_groups = groups
        if self._selected_key is not None:
            self._selected_index = next(
                (i for i, server in enumerate(servers) if server_identity(server) == self._selected_key), -1,
            )
        self._last_connected_key = connected_server_key

        layout = self.layout()
        self.setUpdatesEnabled(False)
        # Spacer changes can trigger resizeEvent while rows are still detached.
        layout.setEnabled(False)
        self._button_group.blockSignals(True)
        try:
            for b in self._button_group.buttons():
                self._button_group.removeButton(b)
            layout.removeItem(self._bottom_spacer)
            self._virtualizer.clear_spacers()
            # Detach everything first WITHOUT deleting: reusable widgets are
            # re-added below in the new order, so peak memory stays ~1x.
            detached_items: list = []
            detached_cards: list = []
            while layout.count():
                item = layout.takeAt(0)
                w = item.widget()
                if isinstance(w, ServerItem):
                    detached_items.append(w)
                elif isinstance(w, GroupHeaderCard):
                    detached_cards.append(w)
                elif w is self._empty_widget:
                    pass
                elif w is not None:
                    w.deleteLater()
                else:
                    del item

            pool = WidgetPool(detached_items, detached_cards)
            self._server_items = []
            self._group_cards = []

            flat_index = {id(s): i for i, s in enumerate(servers)}
            query = self._query.strip()
            parsed_query = parse_search_query(query)

            visible_groups = []
            ungrouped_visible = []
            if groups:
                for group in groups:
                    expanded = not group.get("collapsed", False) or bool(query)
                    visible = self._filter_group(group.get("servers", []), parsed_query) if expanded else []
                    if not query or visible:
                        visible_groups.append((group, expanded, visible))
                total_visible = sum(len(visible) for _, _, visible in visible_groups)
            else:
                ungrouped_visible = self._filter_group(servers, parsed_query)
                total_visible = len(ungrouped_visible)

            is_virtual = total_visible > 30
            if is_virtual:
                self._ensure_scroll_connected()

            if groups:
                for group, expanded, visible in visible_groups:
                    gkey = group.get("key", "")
                    card = create_or_update_group_card(group, pool.take_card(gkey), self.theme, self)
                    card.set_expanded(expanded)
                    layout.addWidget(card)
                    self._group_cards.append(card)

                    if not expanded:
                        continue

                    if is_virtual:
                        vg = VirtualGroup(gkey, visible, flat_index, is_expanded=expanded)
                        vg.card = card
                        layout.addWidget(vg.top_spacer)
                        layout.addWidget(vg.bottom_spacer)
                        self._virtual_groups.append(vg)
                    else:
                        for srv in visible:
                            self._place_server_item(srv, connected_server_key, flat_index, pool.take_item)
            else:
                visible = ungrouped_visible
                if is_virtual:
                    vg = VirtualGroup("", visible, flat_index, is_expanded=True)
                    layout.addWidget(vg.top_spacer)
                    layout.addWidget(vg.bottom_spacer)
                    self._virtual_groups.append(vg)
                else:
                    for srv in visible:
                        self._place_server_item(srv, connected_server_key, flat_index, pool.take_item)

            if is_virtual:
                self._update_virtual_window_sync(pool.take_item)

            # Deletion is driven by the detached widgets, not by the match
            # pools: a row can be indexed under both its key and its address,
            # so pooling leftovers would delete it twice. Stopping the ping
            # timer keeps it from ticking until deleteLater() takes effect.
            placed_items = {id(it) for it in self._server_items}
            for it in detached_items:
                if id(it) in placed_items:
                    continue
                it.stop_ping_animation()
                it.hide()
                if total_visible > 30 and len(self._item_pool) < 25:
                    self._item_pool.append(it)
                else:
                    it.deleteLater()
            placed_cards = {id(card) for card in self._group_cards}
            for card in detached_cards:
                if id(card) not in placed_cards:
                    card.deleteLater()

            if not self._server_items and not self._group_cards:
                self._update_empty_view()
                layout.addWidget(self._empty_widget)
                self._empty_widget.show()
            else:
                self._empty_widget.hide()

            layout.addItem(self._bottom_spacer)
        finally:
            layout.setEnabled(True)
            layout.activate()
            self._button_group.blockSignals(False)
            self.setUpdatesEnabled(True)

    def _filter_group(self, servers, query):
        if not query:
            return list(servers)
        return filter_servers(servers, query)

    def set_multihop_pair(self, pair: tuple[str, str] | None):
        self._multihop_pair = pair
        for item in self._server_items:
            self._sync_multihop_role(item)

    def _sync_multihop_role(self, item):
        role = ""
        if self._multihop_pair is not None:
            key = server_identity(item.server)
            if key == self._multihop_pair[0]:
                role = "entry"
            elif key == self._multihop_pair[1]:
                role = "exit"
        item.radio.set_multihop_role(role)

    def _new_server_item(self, server):
        item = ServerItem(server.name, server, self.theme, ping_display_mode=self._ping_display_mode)
        item.multihop_actions = self.multihop_actions
        item.radio.altActivated.connect(lambda: self.multiHopExitSelected.emit(item.server))
        return item

    def _place_server_item(self, server, connected_server_key, flat_index, take_fn):
        """Add a row for ``server``, reusing a detached row when available."""
        item = take_fn(server)
        if item is None:
            item = self._new_server_item(server)
        else:
            # A rebound row must not keep the previous row's checked state;
            # the connected marker / selection restore below decide it.
            item.radio.setChecked(False)
            item.update_server(server.name, server)
        self._wire_delete_button(item, server)
        self._sync_multihop_role(item)
        idx = flat_index.get(id(server), -1)
        if idx >= 0:
            self._button_group.addButton(item.radio, idx)
        self.layout().addWidget(item)
        item.show()
        self._server_items.append(item)
        last_ms = getattr(server, "_last_ping", None)
        if last_ms is not None:
            item.set_ping(last_ms)
        elif id(server) in self._ping_pending or server_identity(server) in self._ping_pending_idents:
            item.start_ping_animation()
        is_selected = False
        if connected_server_key and getattr(server, "key", None) == connected_server_key:
            is_selected = True
        elif idx >= 0 and self._selected_index == idx:
            is_selected = True
        elif self._selected_key and server_identity(server) == self._selected_key:
            is_selected = True
        if is_selected:
            item.radio.setChecked(True)

    def _wire_delete_button(self, item, server):
        """Point the row's delete action at ``server`` (reconnect on reuse)."""
        try:
            if item._delete_handler is not None:
                item.delete_button.clicked.disconnect(item._delete_handler)
        except (AttributeError, RuntimeError, TypeError):
            pass
        item._delete_handler = lambda checked=False, srv=server: self._emit_deleted(srv)
        item.delete_button.clicked.connect(item._delete_handler)

    def _ensure_scroll_connected(self):
        self._virtualizer.ensure_scroll_connected(self._on_viewport_scrolled)

    def showEvent(self, event):
        super().showEvent(event)
        self._ensure_scroll_connected()
        self._on_viewport_scrolled()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._on_viewport_scrolled()

    def _update_virtual_window_sync(self, take_fn=None):
        self._virtualizer.update_virtual_window(take_fn)

    def _sync_virtual_group_widgets(self, vg, new_first, new_last, take_fn=None):
        self._virtualizer.sync_group_widgets(vg, new_first, new_last, take_fn)

    def _on_viewport_scrolled(self, _val=None):
        if self._ping_reorder and not self._live_reorder:
            self._ping_reorder.cancel()
        if not self._virtualizer.virtual_groups:
            return
        was_blocked = self._button_group.blockSignals(True)
        try:
            self._virtualizer.update_virtual_window()
        finally:
            self._button_group.blockSignals(was_blocked)

    def _setup_virtual_item(self, item, srv, flat_idx):
        item.radio.setChecked(False)
        item.update_server(srv.name, srv)
        self._wire_delete_button(item, srv)
        self._sync_multihop_role(item)
        if flat_idx >= 0:
            self._button_group.addButton(item.radio, flat_idx)
        last_ms = getattr(srv, "_last_ping", None)
        if last_ms is not None:
            item.set_ping(last_ms)
        elif id(srv) in self._ping_pending or server_identity(srv) in self._ping_pending_idents:
            item.start_ping_animation()
        is_selected = False
        if self._last_connected_key and getattr(srv, "key", None) == self._last_connected_key:
            is_selected = True
        elif flat_idx >= 0 and self._selected_index == flat_idx:
            is_selected = True
        elif self._selected_key and server_identity(srv) == self._selected_key:
            is_selected = True
        if is_selected:
            item.radio.setChecked(True)

    def set_ping_display_mode(self, mode: int):
        self._ping_display_mode = int(mode)
        for item in self._server_items:
            item.set_ping_display_mode(self._ping_display_mode)
        for item in self._item_pool:
            item.set_ping_display_mode(self._ping_display_mode)

    def _emit_deleted(self, server):
        # The row owns its server object: emit it directly instead of a
        # flat-list index. The flat list mixes manual and subscription
        # servers (and depends on filter/collapse state), while deletion
        # targets the manual list - an index cannot identify the row.
        self.serverDeleted.emit(server)

    def set_query(self, text: str):
        """Search from the sticky header; searching implicitly expands groups."""
        text = text or ""
        if text == self._query:
            return
        self._query = text
        self.refresh(self._last_servers, self._last_connected_key, self._last_groups)

    @Slot(object, float)
    def _apply_ping_result(self, server_id: int, ms: float):
        ident = self._id_to_ident.pop(server_id, None)
        self._ping_pending.discard(server_id)
        if ident:
            self._ping_pending_idents.discard(ident)
        val = ms if (ms is not None and ms >= 0) else -1.0

        # 1. Try exact object match in rendered items
        for item in self._server_items:
            if id(item.server) == server_id:
                try:
                    setattr(item.server, "_last_ping", val)
                    item.set_ping(val)
                    if self._ping_reorder:
                        self._ping_reorder.update_item(item)
                    self.pingApplied.emit(item.server)
                except RuntimeError:
                    pass
                return

        # 2. If object was replaced (e.g. subscription reload), match by stable identity
        if ident:
            for item in self._server_items:
                if server_identity(item.server) == ident:
                    try:
                        setattr(item.server, "_last_ping", val)
                        item.set_ping(val)
                        if self._ping_reorder:
                            self._ping_reorder.update_item(item)
                        self.pingApplied.emit(item.server)
                    except RuntimeError:
                        pass
                    return

        # 3. Row not visible (collapsed group or active filter): keep the
        # result on the model so expanding/clearing the filter shows it.
        for srv in self._last_servers:
            if id(srv) == server_id:
                try:
                    setattr(srv, "_last_ping", val)
                    self.pingApplied.emit(srv)
                except (AttributeError, TypeError):
                    pass
                return

        if ident:
            for srv in self._last_servers:
                if server_identity(srv) == ident:
                    try:
                        setattr(srv, "_last_ping", val)
                        self.pingApplied.emit(srv)
                    except (AttributeError, TypeError):
                        pass
                    return

    def ping_all(self, method, socks5_port, servers=None, group_key: str = "",
                 timeout: float | None = None, url: str | None = None,
                 concurrency: int | None = None):
        """Ping ``servers`` in the global thread pool (never blocks the UI).

        Starts the per-row busy animation up front; each result stops its
        row's animation via :meth:`_apply_ping_result`. Emits
        :attr:`pingFinished` with ``group_key`` once every probe reported.
        """
        targets = servers if servers is not None else [item.server for item in self._server_items]
        if not targets:
            return
        target_ids = {id(s) for s in targets}
        target_idents = {server_identity(s) for s in targets}
        self._ping_pending.update(target_ids)
        self._ping_pending_idents.update(target_idents)
        for s in targets:
            self._id_to_ident[id(s)] = server_identity(s)
        for item in self._server_items:
            if id(item.server) in target_ids or server_identity(item.server) in target_idents:
                item.start_ping_animation()
        target_keys = [id(s) for s in targets]
        total = len(target_keys)
        done = [0]

        def _on_result(index, ms, _keys=target_keys):
            if not (0 <= index < len(_keys)):
                return
            key = _keys[index]
            try:
                self.pingResultReceived.emit(key, float(ms if ms is not None else -1.0))
            finally:
                done[0] += 1
                if done[0] >= total:
                    self.pingFinished.emit(group_key or "")

        job = AsyncBatchPingJob(
            targets,
            callback=_on_result,
            method=method,
            socks5_port=socks5_port,
            concurrency=concurrency if concurrency is not None else DEFAULT_PING_CONCURRENCY,
            timeout=timeout,
            url=url,
        )
        QThreadPool.globalInstance().start(job)

    def _is_index_visible(self, idx: int) -> bool:
        if not (0 <= idx < len(self._last_servers)):
            return False
        srv = self._last_servers[idx]
        query = self._query.strip()
        if query and not matches_server(srv, parse_search_query(query)):
            return False
        if self._last_groups:
            for g in self._last_groups:
                expanded = (not bool(g.get("collapsed", False))) or bool(query)
                if any(id(s) == id(srv) for s in g.get("servers", [])):
                    return expanded
        return True

    def get_selected_index(self):
        btn = self._button_group.checkedButton()
        if btn:
            return self._button_group.id(btn)
        if self._selected_index >= 0 and self._is_index_visible(self._selected_index):
            return self._selected_index
        return -1

    def set_selected_index(self, idx: int) -> bool:
        """Check the radio for flat ``idx`` without emitting ``serverSelected``.

        Returns True when a matching visible button was checked. Used to
        restore the selection after :meth:`refresh` rebuilds the rows
        (collapse toggle, subscription update, ...).
        """
        self._selected_index = idx
        if 0 <= idx < len(self._last_servers):
            self._selected_key = server_identity(self._last_servers[idx])
        btn = self._button_group.button(idx)
        if btn is None:
            return 0 <= idx < len(self._last_servers)
        self._button_group.blockSignals(True)
        try:
            btn.setChecked(True)
        finally:
            self._button_group.blockSignals(False)
        return True

    def restore_selected_identity(self, key: str) -> None:
        self._selected_key = key
        idx = self.index_for_identity(key)
        self.set_selected_index(idx)
        if self._button_group.button(idx) is None and (checked := self._button_group.checkedButton()) is not None:
            # The active server may be filtered out or in a collapsed group.
            self._button_group.setExclusive(False)
            checked.setChecked(False)
            self._button_group.setExclusive(True)

    def fade_out(self, on_done=None):
        self._fade_anim.stop()
        if self.graphicsEffect() is not self._opacity_effect:
            self.setGraphicsEffect(self._opacity_effect)
        self._fade_out_cb = on_done
        self._fade_anim.setStartValue(self._opacity_effect.opacity())
        self._fade_anim.setEndValue(0.0)
        self._fade_anim.start()



    def apply_theme(self, theme):
        self.theme = theme
        self._update_empty_view()
        for card in self._group_cards:
            card.apply_theme(theme)
        for item in self._server_items:
            item.apply_theme(theme)
        for item in self._item_pool:
            item.apply_theme(theme)

    def _update_empty_view(self):
        query = self._query.strip()
        if query:
            self._empty_title.setText(tr("servers.search_empty"))
            self._empty_hint.setText(tr("servers.search_empty_hint"))
            icon_name = "search"
            fallback = "🔍"
        else:
            self._empty_title.setText(tr("servers.empty_title"))
            self._empty_hint.setText(tr("servers.empty_hint"))
            icon_name = "tab_servers"
            fallback = "🌐"

        theme = self.theme
        text_hex = getattr(theme, "on_surface", "#E6E0E9")
        muted_hex = getattr(theme, "outline", "#938F99")
        self._empty_title.setStyleSheet(
            f"font-size: 15px; font-weight: bold; color: {text_hex}; background: transparent;"
        )
        self._empty_hint.setStyleSheet(
            f"font-size: 13px; color: {muted_hex}; background: transparent;"
        )
        set_label_icon(self._empty_icon, icon_name, muted_hex, 44, fallback_text=fallback)
