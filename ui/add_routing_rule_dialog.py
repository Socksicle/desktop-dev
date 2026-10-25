"""Modal dialog overlay for adding a Per-App, Domain, or IP routing rule."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QFrame, QRadioButton, QButtonGroup, QScrollArea, QListWidget, QListWidgetItem
)

from utils.i18n import tr
from utils.icon_resolver import (
    get_installed_applications, resolve_process_icon,
    render_squircle_pixmap, SquircleIconWidget
)
from utils.routing_rules import (
    RoutingRule, RULE_TYPE_APP, RULE_TYPE_DOMAIN, RULE_TYPE_IP,
    ACTION_DIRECT, ACTION_PROXY, ACTION_BLOCK, validate_rule_value, clean_rule_value
)


class AddRoutingRuleDialog(QWidget):
    """In-app overlay dialog to create a new routing rule."""

    ruleCreated = Signal(object)  # RoutingRule
    closed = Signal()

    def __init__(self, parent=None, theme=None):
        target_parent = getattr(parent, "container", None) or parent
        super().__init__(target_parent)
        self._target_parent = target_parent
        self.theme = theme

        self._current_type = RULE_TYPE_APP
        self._selected_app = None

        self.setAttribute(Qt.WA_TranslucentBackground, True)
        if self._target_parent:
            self.setGeometry(self._target_parent.rect())
            self._target_parent.installEventFilter(self)

        self._setup_ui()

    def _setup_ui(self):
        root_lay = QVBoxLayout(self)
        root_lay.setContentsMargins(20, 20, 20, 20)
        root_lay.setAlignment(Qt.AlignCenter)

        # Card container
        self.card = QFrame(self)
        self.card.setObjectName("addRuleCard")
        self.card.setFixedWidth(min(460, self.width() - 40 if self.width() > 100 else 460))
        self.card.setStyleSheet(
            "QFrame#addRuleCard { background: #211F26; border: 1px solid rgba(255,255,255,0.12); "
            "border-radius: 18px; }"
        )

        card_lay = QVBoxLayout(self.card)
        card_lay.setContentsMargins(20, 20, 20, 20)
        card_lay.setSpacing(12)

        # Title
        title = QLabel(tr("routing.dlg_add_title"))
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #E6E0E9; background: transparent;")
        card_lay.addWidget(title)

        # Type tabs
        tab_row = QHBoxLayout()
        tab_row.setSpacing(6)
        self._btn_tab_app = self._create_tab_btn(tr("routing.dlg_app_tab"), RULE_TYPE_APP)
        self._btn_tab_domain = self._create_tab_btn(tr("routing.dlg_domain_tab"), RULE_TYPE_DOMAIN)
        self._btn_tab_ip = self._create_tab_btn(tr("routing.dlg_ip_tab"), RULE_TYPE_IP)
        tab_row.addWidget(self._btn_tab_app)
        tab_row.addWidget(self._btn_tab_domain)
        tab_row.addWidget(self._btn_tab_ip)
        card_lay.addLayout(tab_row)

        # --- Stack 1: App view ---
        self.view_app = QWidget(self.card)
        app_lay = QVBoxLayout(self.view_app)
        app_lay.setContentsMargins(0, 0, 0, 0)
        app_lay.setSpacing(8)

        self.search_app_edit = QLineEdit(self.view_app)
        self.search_app_edit.setPlaceholderText(tr("routing.dlg_app_search"))
        self.search_app_edit.setStyleSheet(self._input_style())
        self.search_app_edit.textChanged.connect(self._filter_apps)
        app_lay.addWidget(self.search_app_edit)

        self.apps_list = QListWidget(self.view_app)
        self.apps_list.setFixedHeight(140)
        self.apps_list.setStyleSheet(
            "QListWidget { background: #18161D; border: 1px solid rgba(255,255,255,0.08); "
            "border-radius: 10px; color: #E6E0E9; padding: 4px; } "
            "QListWidget::item { height: 36px; border-radius: 6px; padding: 2px 6px; } "
            "QListWidget::item:selected { background: #4F378B; color: #FFFFFF; }"
        )
        self.apps_list.itemClicked.connect(self._on_app_selected)
        app_lay.addWidget(self.apps_list)

        self.custom_proc_edit = QLineEdit(self.view_app)
        self.custom_proc_edit.setPlaceholderText(tr("routing.dlg_custom_proc"))
        self.custom_proc_edit.setStyleSheet(self._input_style())
        app_lay.addWidget(self.custom_proc_edit)
        card_lay.addWidget(self.view_app)

        # --- Stack 2: Domain view ---
        self.view_domain = QWidget(self.card)
        dom_lay = QVBoxLayout(self.view_domain)
        dom_lay.setContentsMargins(0, 0, 0, 0)
        dom_lay.setSpacing(8)

        self.domain_edit = QLineEdit(self.view_domain)
        self.domain_edit.setPlaceholderText(tr("routing.dlg_domain_input"))
        self.domain_edit.setStyleSheet(self._input_style())
        dom_lay.addWidget(self.domain_edit)
        card_lay.addWidget(self.view_domain)
        self.view_domain.hide()

        # --- Stack 3: IP view ---
        self.view_ip = QWidget(self.card)
        ip_lay = QVBoxLayout(self.view_ip)
        ip_lay.setContentsMargins(0, 0, 0, 0)
        ip_lay.setSpacing(8)

        self.ip_edit = QLineEdit(self.view_ip)
        self.ip_edit.setPlaceholderText(tr("routing.dlg_ip_input"))
        self.ip_edit.setStyleSheet(self._input_style())
        ip_lay.addWidget(self.ip_edit)
        card_lay.addWidget(self.view_ip)
        self.view_ip.hide()

        # Error label
        self.lbl_error = QLabel("")
        self.lbl_error.setStyleSheet("color: #F2B8B5; font-size: 11.5px; background: transparent;")
        self.lbl_error.hide()
        card_lay.addWidget(self.lbl_error)

        # Action Selector
        act_title = QLabel(tr("routing.dlg_action_label"))
        act_title.setStyleSheet("font-size: 12px; font-weight: 600; color: #938F99; background: transparent;")
        card_lay.addWidget(act_title)

        act_row = QHBoxLayout()
        act_row.setSpacing(12)
        self.act_group = QButtonGroup(self.card)

        self.rb_direct = QRadioButton(tr("routing.action_direct"), self.card)
        self.rb_proxy = QRadioButton(tr("routing.action_proxy"), self.card)
        self.rb_block = QRadioButton(tr("routing.action_block"), self.card)
        self.rb_direct.setChecked(True)

        for rb, code in ((self.rb_direct, ACTION_DIRECT), (self.rb_proxy, ACTION_PROXY), (self.rb_block, ACTION_BLOCK)):
            rb.setStyleSheet("QRadioButton { color: #E6E0E9; font-size: 12.5px; }")
            self.act_group.addButton(rb)
            act_row.addWidget(rb)
        card_lay.addLayout(act_row)

        # Bottom buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)
        btn_row.addStretch()

        btn_cancel = QPushButton(tr("routing.dlg_cancel"), self.card)
        btn_cancel.setStyleSheet(
            "QPushButton { background: transparent; color: #938F99; border: none; "
            "padding: 8px 14px; font-size: 13px; font-weight: bold; border-radius: 8px; } "
            "QPushButton:hover { background: rgba(255,255,255,0.06); color: #E6E0E9; }"
        )
        btn_cancel.clicked.connect(self._close_dialog)
        btn_row.addWidget(btn_cancel)

        btn_save = QPushButton(tr("routing.dlg_save"), self.card)
        btn_save.setStyleSheet(
            "QPushButton { background: #D0BCFF; color: #381E72; border: none; "
            "padding: 8px 20px; font-size: 13px; font-weight: bold; border-radius: 10px; } "
            "QPushButton:hover { background: #EADDFF; }"
        )
        btn_save.clicked.connect(self._on_save)
        btn_row.addWidget(btn_save)

        card_lay.addLayout(btn_row)
        root_lay.addWidget(self.card)

        self._populate_installed_apps()
        self._switch_tab(RULE_TYPE_APP)

    def _create_tab_btn(self, title: str, rule_type: str) -> QPushButton:
        btn = QPushButton(title, self.card)
        btn.setCursor(Qt.PointingHandCursor)
        btn.clicked.connect(lambda: self._switch_tab(rule_type))
        return btn

    def _switch_tab(self, rule_type: str):
        self._current_type = rule_type
        self.view_app.setVisible(rule_type == RULE_TYPE_APP)
        self.view_domain.setVisible(rule_type == RULE_TYPE_DOMAIN)
        self.view_ip.setVisible(rule_type == RULE_TYPE_IP)
        self.lbl_error.hide()

        for btn, t in ((self._btn_tab_app, RULE_TYPE_APP),
                       (self._btn_tab_domain, RULE_TYPE_DOMAIN),
                       (self._btn_tab_ip, RULE_TYPE_IP)):
            is_active = (t == rule_type)
            bg = "#4F378B" if is_active else "rgba(255,255,255,0.05)"
            color = "#FFFFFF" if is_active else "#938F99"
            btn.setStyleSheet(
                f"QPushButton {{ background: {bg}; color: {color}; border: none; "
                "padding: 6px 12px; font-size: 12px; font-weight: 600; border-radius: 8px; }"
            )

    def _populate_installed_apps(self):
        apps = get_installed_applications()
        self.apps_list.clear()
        for a in apps[:80]:
            item = QListWidgetItem()
            item.setText(f"{a['name']} ({a['process']})")
            item.setData(Qt.UserRole, a)
            icon = a.get("icon")
            if icon and not icon.isNull():
                sq = render_squircle_pixmap(icon, size=28, radius=7)
                item.setIcon(sq)
            self.apps_list.addItem(item)

    def _filter_apps(self, query: str):
        q = (query or "").lower().strip()
        for i in range(self.apps_list.count()):
            item = self.apps_list.item(i)
            app = item.data(Qt.UserRole)
            matches = (not q) or (q in app["name"].lower()) or (q in app["process"].lower())
            item.setHidden(not matches)

    def _on_app_selected(self, item: QListWidgetItem):
        app = item.data(Qt.UserRole)
        self._selected_app = app
        self.custom_proc_edit.setText(app["process"])

    def _on_save(self):
        t_type = self._current_type
        name = ""
        val = ""

        if t_type == RULE_TYPE_APP:
            val = self.custom_proc_edit.text().strip()
            if self._selected_app and (val == self._selected_app["process"]):
                name = self._selected_app["name"]
            else:
                name = val
        elif t_type == RULE_TYPE_DOMAIN:
            val = self.domain_edit.text().strip()
            name = val
        elif t_type == RULE_TYPE_IP:
            val = self.ip_edit.text().strip()
            name = val

        is_valid, err = validate_rule_value(t_type, val)
        if not is_valid:
            self.lbl_error.setText(err)
            self.lbl_error.show()
            return

        clean_val = clean_rule_value(t_type, val)
        action = ACTION_DIRECT
        if self.rb_proxy.isChecked():
            action = ACTION_PROXY
        elif self.rb_block.isChecked():
            action = ACTION_BLOCK

        rule = RoutingRule(
            id="",
            target_type=t_type,
            value=clean_val,
            name=name or clean_val,
            action=action,
            enabled=True,
        )
        self.ruleCreated.emit(rule)
        self._close_dialog()

    def _close_dialog(self):
        self.closed.emit()
        self.deleteLater()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(0, 0, 0, 150))

    def _input_style(self) -> str:
        return (
            "QLineEdit { background: #18161D; border: 1px solid rgba(255,255,255,0.12); "
            "border-radius: 8px; color: #E6E0E9; padding: 8px 10px; font-size: 13px; } "
            "QLineEdit:focus { border: 1px solid #D0BCFF; }"
        )
