"""Paralogy Desktop — Tam TR/EN yerelleştirilmiş Sol/Sağ Paneller, Ayarlar, PIN Kilidi ve Yönetim Diyalogları."""

from __future__ import annotations

from datetime import date
from typing import Any

from PyQt5.QtCore import QDate, Qt
from PyQt5.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDateEdit,
    QDialog,
    QDoubleSpinBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from db import ParalogyDB
from icons import ICON_KEYS, PALETTE_COLORS, make_qicon
from theme import (
    CURRENCIES,
    ENGLISH_MONTHS,
    THEMES,
    TURKISH_MONTHS,
    currency_display_name,
    format_money,
    localize_account,
    localize_category,
    tr_str,
)


class PinLockDialog(QDialog):
    """Uygulama açılışında 4 haneli şifre doğrulama ekranı."""

    def __init__(self, expected_pin: str, theme_name: str = "light", lang: str = "tr", parent: QWidget | None = None):
        super().__init__(parent)
        self.expected_pin = expected_pin
        self.lang = lang
        self.entered = ""
        self.setWindowTitle(tr_str("pin_window_title", lang))
        self.setFixedSize(320, 380)
        t = THEMES.get(theme_name, THEMES["light"])

        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 24, 24, 24)
        lay.setSpacing(14)

        title = QLabel(tr_str("pin_enter", lang))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(f"font-size: 16px; font-weight: 700; color: {t['accentGreen']};")
        lay.addWidget(title)

        self.dots_lbl = QLabel("○  ○  ○  ○")
        self.dots_lbl.setAlignment(Qt.AlignCenter)
        self.dots_lbl.setStyleSheet(f"font-size: 22px; font-weight: 700; color: {t['accentGreen']};")
        lay.addWidget(self.dots_lbl)

        self.err_lbl = QLabel("")
        self.err_lbl.setAlignment(Qt.AlignCenter)
        self.err_lbl.setStyleSheet(f"font-size: 12px; color: {t['expenseRed']};")
        lay.addWidget(self.err_lbl)

        cancel_lbl = tr_str("cancel", lang)
        grid = QGridLayout()
        grid.setSpacing(8)
        keys = [
            ("1", 0, 0), ("2", 0, 1), ("3", 0, 2),
            ("4", 1, 0), ("5", 1, 1), ("6", 1, 2),
            ("7", 2, 0), ("8", 2, 1), ("9", 2, 2),
            (cancel_lbl, 3, 0), ("0", 3, 1), ("⌫", 3, 2),
        ]
        for label, r, c in keys:
            b = QPushButton(label)
            b.setCursor(Qt.PointingHandCursor)
            b.setFixedHeight(46)
            b.clicked.connect(lambda _, k=label: self._press(k, cancel_lbl))
            grid.addWidget(b, r, c)
        lay.addLayout(grid)

    def _press(self, key: str, cancel_lbl: str) -> None:
        if key == cancel_lbl:
            self.reject()
            return
        if key == "⌫":
            self.entered = self.entered[:-1]
        elif len(self.entered) < 4 and key.isdigit():
            self.entered += key
        filled = ["●" if i < len(self.entered) else "○" for i in range(4)]
        self.dots_lbl.setText("  ".join(filled))
        if len(self.entered) == 4:
            if self.entered == self.expected_pin:
                self.accept()
            else:
                self.entered = ""
                self.dots_lbl.setText("○  ○  ○  ○")
                self.err_lbl.setText(tr_str("pin_wrong", self.lang))


class CustomDateDialog(QDialog):
    """Sol çekmecedeki '📅 Tarih seçin' — tek gün veya özel tarih aralığı seçimi."""

    def __init__(self, theme_name: str, lang: str = "tr", parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(tr_str("date_range_title", lang))
        self.setFixedWidth(340)
        self.selected_range: tuple[str, str] | None = None
        t = THEMES.get(theme_name, THEMES["light"])

        lay = QVBoxLayout(self)
        lay.setSpacing(10)

        lay.addWidget(QLabel(tr_str("start_date", lang)))
        self.start_edit = QDateEdit(QDate.currentDate())
        self.start_edit.setCalendarPopup(True)
        self.start_edit.setDisplayFormat("dd MMM yyyy")
        lay.addWidget(self.start_edit)

        self.range_chk = QCheckBox(tr_str("use_date_range", lang))
        self.range_chk.setChecked(True)
        lay.addWidget(self.range_chk)

        lay.addWidget(QLabel(tr_str("end_date", lang)))
        self.end_edit = QDateEdit(QDate.currentDate())
        self.end_edit.setCalendarPopup(True)
        self.end_edit.setDisplayFormat("dd MMM yyyy")
        lay.addWidget(self.end_edit)
        self.range_chk.toggled.connect(self.end_edit.setEnabled)

        ok_btn = QPushButton(tr_str("apply", lang))
        ok_btn.setCursor(Qt.PointingHandCursor)
        ok_btn.setFixedHeight(40)
        ok_btn.setStyleSheet(
            f"QPushButton {{ background-color: {t['accentGreen']}; color: #FFFFFF; border: none; border-radius: 6px; font-weight: 600; }}"
        )
        ok_btn.clicked.connect(self._apply)
        lay.addWidget(ok_btn)

    def _apply(self) -> None:
        s = self.start_edit.date().toString("yyyy-MM-dd")
        e = self.end_edit.date().toString("yyyy-MM-dd") if self.range_chk.isChecked() else s
        if e < s:
            s, e = e, s
        self.selected_range = (s, e)
        self.accept()


class LeftFilterDrawerDialog(QDialog):
    """Sol çekmece: Üstte hesap kutusu + çerçeveli dönem kartları + 'Tarih seçin'."""

    def __init__(
        self,
        db: ParalogyDB,
        current_account_id: int | None,
        current_period: str,
        theme_name: str,
        parent: QWidget | None = None,
    ):
        super().__init__(parent)
        self.db = db
        self.theme_name = theme_name
        self.lang = db.get_setting("language", "tr")
        self.currency = db.get_setting("currency", "TRY")
        self.chosen_account_id = current_account_id
        self.chosen_period = current_period
        self.chosen_custom_range: tuple[str, str] | None = None

        self.setWindowTitle(tr_str("drawer_title", self.lang))
        self.setFixedWidth(300)
        t = THEMES.get(theme_name, THEMES["light"])

        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(10)

        self.acc_cb = QComboBox()
        self.acc_cb.setMinimumHeight(46)
        self.acc_cb.setStyleSheet(
            f"QComboBox {{ background-color: {t['bgSurface']}; border: 1.5px solid {t['accentGreen']}; "
            f"border-radius: 6px; padding: 8px 12px; font-size: 13px; font-weight: 600; }}"
        )
        total_bal = db.get_account_balance(None)
        self.acc_cb.addItem(f"{tr_str('all_accounts', self.lang)}  ({format_money(total_bal, self.currency)})", None)
        sel_idx = 0
        for i, acc in enumerate(db.get_accounts(), start=1):
            bal = db.get_account_balance(acc["id"])
            self.acc_cb.addItem(f"{localize_account(acc['name'], self.lang)}  ({format_money(bal, self.currency)})", acc["id"])
            if current_account_id == acc["id"]:
                sel_idx = i
        self.acc_cb.setCurrentIndex(sel_idx)
        self.acc_cb.currentIndexChanged.connect(self._on_acc_changed)
        lay.addWidget(self.acc_cb)

        lay.addSpacing(4)
        months = ENGLISH_MONTHS if self.lang == "en" else TURKISH_MONTHS
        periods = [
            ("day", tr_str("day", self.lang)),
            ("week", tr_str("week", self.lang)),
            ("month", tr_str("month", self.lang)),
            ("year", tr_str("year", self.lang)),
            ("all", tr_str("all", self.lang)),
            ("today_month", months[date.today().month]),
            ("custom", f"📅  {tr_str('pick_date', self.lang)}"),
        ]
        for key, label in periods:
            active = (key == current_period)
            btn = QPushButton(label)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setFixedHeight(44)
            bg = t["pillBg"] if active else t["bgSurface"]
            fw = "700" if active else "500"
            btn.setStyleSheet(
                f"QPushButton {{ background-color: {bg}; color: {t['textPrimary']}; "
                f"border: 1px solid {t['accentGreen']}; border-radius: 4px; font-size: 13px; font-weight: {fw}; }}"
                f"QPushButton:hover {{ background-color: {t['pillBg']}; }}"
            )
            btn.clicked.connect(lambda _, k=key: self._pick_period(k))
            lay.addWidget(btn)

    def _on_acc_changed(self) -> None:
        self.chosen_account_id = self.acc_cb.currentData()
        self.accept()

    def _pick_period(self, key: str) -> None:
        self.chosen_account_id = self.acc_cb.currentData()
        if key == "custom":
            dlg = CustomDateDialog(self.theme_name, self.lang, self)
            if dlg.exec_() == QDialog.Accepted and dlg.selected_range:
                self.chosen_period = "custom"
                self.chosen_custom_range = dlg.selected_range
                self.accept()
            return
        self.chosen_period = "month" if key == "today_month" else key
        self.accept()


class TransferDialog(QDialog):
    """Hesaplar arası transfer diyaloğu."""

    def __init__(self, db: ParalogyDB, theme_name: str, parent: QWidget | None = None):
        super().__init__(parent)
        self.db = db
        self.lang = db.get_setting("language", "tr")
        self.setWindowTitle(tr_str("transfer_title", self.lang))
        self.setFixedWidth(360)
        t = THEMES.get(theme_name, THEMES["light"])

        lay = QVBoxLayout(self)
        lay.setSpacing(10)

        accounts = db.get_accounts()
        if len(accounts) < 2:
            lay.addWidget(QLabel(tr_str("transfer_need_two", self.lang)))
            return

        lay.addWidget(QLabel(tr_str("source_account", self.lang)))
        self.from_cb = QComboBox()
        lay.addWidget(self.from_cb)

        lay.addWidget(QLabel(tr_str("target_account", self.lang)))
        self.to_cb = QComboBox()
        lay.addWidget(self.to_cb)

        for acc in accounts:
            disp = localize_account(acc["name"], self.lang)
            self.from_cb.addItem(disp, acc["id"])
            self.to_cb.addItem(disp, acc["id"])
        self.to_cb.setCurrentIndex(1)

        lay.addWidget(QLabel(tr_str("amount_label", self.lang)))
        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(0.01, 99999999.99)
        self.amount_spin.setDecimals(2)
        lay.addWidget(self.amount_spin)

        lay.addWidget(QLabel(tr_str("date_label", self.lang)))
        self.date_edit = QDateEdit(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDisplayFormat("dd MMM yyyy")
        lay.addWidget(self.date_edit)

        lay.addWidget(QLabel(tr_str("note_label", self.lang)))
        self.note_edit = QLineEdit()
        self.note_edit.setPlaceholderText(tr_str("note_optional", self.lang))
        lay.addWidget(self.note_edit)

        save_btn = QPushButton(tr_str("transfer_save", self.lang))
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.setFixedHeight(42)
        save_btn.setStyleSheet(
            f"QPushButton {{ background-color: {t['accentGreen']}; color: #FFFFFF; border: none; "
            f"border-radius: 6px; font-weight: 600; }}"
        )
        save_btn.clicked.connect(self._save)
        lay.addWidget(save_btn)

    def _save(self) -> None:
        from_id = self.from_cb.currentData()
        to_id = self.to_cb.currentData()
        if from_id == to_id:
            QMessageBox.warning(self, tr_str("warning", self.lang), tr_str("transfer_same_error", self.lang))
            return
        self.db.add_transaction(
            "transfer",
            self.amount_spin.value(),
            from_id,
            self.date_edit.date().toString("yyyy-MM-dd"),
            to_account_id=to_id,
            note=self.note_edit.text(),
        )
        self.accept()


class CategoryEditDialog(QDialog):
    """Tek bir kategori ekleme, düzenleme veya silme diyaloğu."""

    def __init__(
        self,
        db: ParalogyDB,
        theme_name: str,
        cat: dict[str, Any] | None = None,
        default_type: str = "expense",
        parent: QWidget | None = None,
    ):
        super().__init__(parent)
        self.db = db
        self.cat = cat
        self.lang = db.get_setting("language", "tr")
        self.selected_icon = cat["icon"] if cat else ("salary" if default_type == "income" else "food")
        self.selected_color = cat["color_hex"] if cat else PALETTE_COLORS[0]
        self.setWindowTitle(tr_str("cat_edit_title" if cat else "cat_new_title", self.lang))
        self.setFixedWidth(380)
        t = self.t = THEMES.get(theme_name, THEMES["light"])

        lay = QVBoxLayout(self)
        lay.setSpacing(10)

        init_name = localize_category(cat["name"], self.lang) if cat else ""
        self.name_edit = QLineEdit(init_name)
        self.name_edit.setPlaceholderText(tr_str("cat_name_placeholder", self.lang))
        self.name_edit.setAlignment(Qt.AlignCenter)
        self.name_edit.setMinimumHeight(44)
        self.name_edit.setStyleSheet(
            f"QLineEdit {{ background-color: {t['accentGreen']}; color: #FFFFFF; border: none; "
            f"border-radius: 6px; font-size: 17px; font-weight: 600; }}"
        )
        lay.addWidget(self.name_edit)

        self.type_cb = QComboBox()
        self.type_cb.addItem(tr_str("expense", self.lang), "expense")
        self.type_cb.addItem(tr_str("income", self.lang), "income")
        init_type = cat["type"] if cat else default_type
        self.type_cb.setCurrentIndex(0 if init_type == "expense" else 1)
        if cat:
            self.type_cb.setEnabled(False)
        lay.addWidget(self.type_cb)

        lay.addWidget(QLabel(tr_str("color_label", self.lang)))
        color_grid = QGridLayout()
        self._color_btns: list[tuple[str, QPushButton]] = []
        for idx, hx in enumerate(PALETTE_COLORS):
            b = QPushButton()
            b.setFixedSize(32, 32)
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _, c=hx: self._select_color(c))
            self._color_btns.append((hx, b))
            color_grid.addWidget(b, idx // 8, idx % 8)
        lay.addLayout(color_grid)

        lay.addWidget(QLabel(tr_str("icon_label", self.lang)))
        icon_grid = QGridLayout()
        self._icon_btns: list[tuple[str, QPushButton]] = []
        for idx, key in enumerate(ICON_KEYS):
            b = QPushButton()
            b.setFixedSize(56, 48)
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _, k=key: self._select_icon(k))
            self._icon_btns.append((key, b))
            icon_grid.addWidget(b, idx // 5, idx % 5)
        lay.addLayout(icon_grid)

        self._refresh_styles(t)

        btn_row = QHBoxLayout()
        if cat:
            del_btn = QPushButton(f"🗑 {tr_str('delete', self.lang)}")
            del_btn.setCursor(Qt.PointingHandCursor)
            del_btn.setFixedHeight(40)
            del_btn.setStyleSheet(
                f"QPushButton {{ background: transparent; color: {t['expenseRed']}; border: 1px solid {t['expenseRed']}; border-radius: 6px; font-weight: 600; }}"
            )
            del_btn.clicked.connect(self._delete)
            btn_row.addWidget(del_btn)

        save_btn = QPushButton(tr_str("save", self.lang))
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.setFixedHeight(40)
        save_btn.setStyleSheet(
            f"QPushButton {{ background-color: {t['accentGreen']}; color: #FFFFFF; border: none; border-radius: 6px; font-weight: 600; }}"
        )
        save_btn.clicked.connect(self._save)
        btn_row.addWidget(save_btn, 1)
        lay.addLayout(btn_row)

    def _select_color(self, hx: str) -> None:
        self.selected_color = hx
        self._refresh_styles(self.t)

    def _select_icon(self, key: str) -> None:
        self.selected_icon = key
        self._refresh_styles(self.t)

    def _refresh_styles(self, t: dict[str, str]) -> None:
        for hx, b in self._color_btns:
            border = f"3px solid {t['textPrimary']}" if hx == self.selected_color else "1px solid transparent"
            b.setStyleSheet(f"QPushButton {{ background-color: {hx}; border-radius: 16px; border: {border}; }}")
        for key, b in self._icon_btns:
            selected = key == self.selected_icon
            bg = self.selected_color if selected else t["bgSurface"]
            ic_color = "#FFFFFF" if selected else self.selected_color
            b.setIcon(make_qicon(key, ic_color, 26))
            b.setStyleSheet(
                f"QPushButton {{ background-color: {bg}; border: 1px solid {t['divider']}; border-radius: 6px; }}"
            )

    def _delete(self) -> None:
        if not self.cat:
            return
        used = self.db.conn.execute("SELECT COUNT(*) FROM transactions WHERE category_id = ?", (self.cat["id"],)).fetchone()[0]
        disp = localize_category(self.cat["name"], self.lang)
        msg = tr_str("cat_delete_confirm", self.lang, name=disp)
        if used:
            msg += tr_str("cat_delete_used", self.lang, count=used)
        if QMessageBox.question(self, tr_str("delete", self.lang), msg) == QMessageBox.Yes:
            self.db.delete_category(self.cat["id"])
            self.accept()

    def _save(self) -> None:
        name = self.name_edit.text().strip()
        if not name:
            QMessageBox.warning(self, tr_str("warning", self.lang), tr_str("cat_name_empty", self.lang))
            return
        if self.cat:
            # Kullanıcı varsayılan İngilizce çeviriyi değiştirmediyse orijinal anahtarı koru
            orig_localized = localize_category(self.cat["name"], self.lang)
            final_name = self.cat["name"] if name == orig_localized else name
            self.db.update_category(self.cat["id"], final_name, self.selected_icon, self.selected_color)
        else:
            self.db.add_category(name, self.type_cb.currentData(), self.selected_icon, self.selected_color)
        self.accept()


class RecurringRulesDialog(QDialog):
    """Aktif yinelenen kayıt şablonlarını görüntüleme ve silme."""

    def __init__(self, db: ParalogyDB, theme_name: str, currency: str, parent: QWidget | None = None):
        super().__init__(parent)
        self.db = db
        self.currency = currency
        self.lang = db.get_setting("language", "tr")
        self.setWindowTitle(tr_str("rec_rules_title", self.lang))
        self.setMinimumSize(360, 320)
        t = THEMES.get(theme_name, THEMES["light"])

        lay = QVBoxLayout(self)
        self.list_w = QListWidget()
        lay.addWidget(self.list_w)

        del_btn = QPushButton(tr_str("rec_delete_btn", self.lang))
        del_btn.setStyleSheet(f"color: {t['expenseRed']};")
        del_btn.clicked.connect(self._del)
        lay.addWidget(del_btn)
        self._reload()

    def _reload(self) -> None:
        self.list_w.clear()
        freq_map = {
            "daily": tr_str("freq_daily", self.lang),
            "weekly": tr_str("freq_weekly", self.lang),
            "monthly": tr_str("freq_monthly", self.lang),
            "yearly": tr_str("freq_yearly", self.lang),
        }
        nxt_lbl = tr_str("next_date", self.lang)
        for r in self.db.get_recurring_rules():
            cname = localize_category(r["category_name"], self.lang) if r["category_name"] else tr_str(r["type"], self.lang)
            txt = f"{cname} — {format_money(r['amount'], self.currency)} ({freq_map.get(r['frequency'], r['frequency'])}, {nxt_lbl}: {r['next_date']})"
            it = QListWidgetItem(txt)
            it.setData(Qt.UserRole, r["id"])
            self.list_w.addItem(it)

    def _del(self) -> None:
        it = self.list_w.currentItem()
        if it:
            self.db.delete_recurring_rule(it.data(Qt.UserRole))
            self._reload()


class RightHubDialog(QDialog):
    """Sağ Panel: 4 Ana Sekme (Kategoriler, Hesaplar, Para birimleri, Ayarlar) — canlı dil yenilemeli."""

    def __init__(self, db: ParalogyDB, initial_tab: int = 0, parent: QWidget | None = None):
        super().__init__(parent)
        self.db = db
        self.current_tab = initial_tab
        self.setFixedSize(410, 640)
        self._root = QVBoxLayout(self)
        self._root.setContentsMargins(0, 0, 0, 0)
        self._root.setSpacing(0)
        self._build_all(initial_tab)

    def _build_all(self, active_tab: int) -> None:
        while self._root.count():
            w = self._root.takeAt(0).widget()
            if w:
                w.setParent(None)
                w.deleteLater()

        self.theme_name = self.db.get_setting("theme", "light")
        self.lang = self.db.get_setting("language", "tr")
        self.t = THEMES.get(self.theme_name, THEMES["light"])
        self.setWindowTitle(tr_str("hub_title", self.lang))

        nav_frame = QFrame()
        nav_frame.setStyleSheet(
            f"QFrame {{ background-color: {self.t['bgSurface']}; border-bottom: 3px solid {self.t['accentGreen']}; }}"
        )
        nav_lay = QHBoxLayout(nav_frame)
        nav_lay.setContentsMargins(6, 8, 6, 8)
        nav_lay.setSpacing(4)

        self.tab_btns: list[QPushButton] = []
        tabs = [
            ("📒\n" + tr_str("categories", self.lang), 0),
            ("👛\n" + tr_str("accounts", self.lang), 1),
            ("💱\n" + tr_str("currencies", self.lang), 2),
            ("⚙\n" + tr_str("settings", self.lang), 3),
        ]
        for label, idx in tabs:
            b = QPushButton(label)
            b.setCursor(Qt.PointingHandCursor)
            b.setFixedHeight(58)
            b.clicked.connect(lambda _, i=idx: self._switch_tab(i))
            self.tab_btns.append(b)
            nav_lay.addWidget(b)
        self._root.addWidget(nav_frame)

        self.stack = QStackedWidget()
        self._root.addWidget(self.stack, 1)

        self.cat_page = QWidget()
        self.acc_page = QWidget()
        self.cur_page = QWidget()
        self.set_page = QWidget()
        for p in (self.cat_page, self.acc_page, self.cur_page, self.set_page):
            self.stack.addWidget(p)

        self._build_categories_tab()
        self._build_accounts_tab()
        self._build_currencies_tab()
        self._build_settings_tab()
        self._switch_tab(active_tab)

    def _switch_tab(self, idx: int) -> None:
        self.current_tab = idx
        t = self.t
        for i, b in enumerate(self.tab_btns):
            active = i == idx
            bg = t["pillBg"] if active else "transparent"
            col = t["accentGreen"] if active else t["textPrimary"]
            b.setStyleSheet(
                f"QPushButton {{ background-color: {bg}; color: {col}; border: none; border-radius: 6px; "
                f"font-size: 11px; font-weight: {'700' if active else '500'}; }}"
            )
        self.stack.setCurrentIndex(idx)

    def _section_banner(self, title: str, add_callback=None) -> QFrame:
        bar = QFrame()
        bar.setStyleSheet(f"QFrame {{ background-color: {self.t['panelHeader']}; border: none; }}")
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(14, 6, 10, 6)
        lbl = QLabel(title)
        lbl.setStyleSheet("color: #FFFFFF; font-size: 12px; font-weight: 700; letter-spacing: 0.5px;")
        lay.addWidget(lbl)
        lay.addStretch()
        if add_callback:
            plus = QPushButton("+")
            plus.setCursor(Qt.PointingHandCursor)
            plus.setFixedSize(28, 28)
            plus.setStyleSheet(
                "QPushButton { background: transparent; color: #FFFFFF; border: none; font-size: 22px; font-weight: 400; padding: 0; }"
                "QPushButton:hover { background: rgba(255,255,255,0.2); border-radius: 14px; }"
            )
            plus.clicked.connect(add_callback)
            lay.addWidget(plus)
        return bar

    # --- SEKME 0: KATEGORİLER ---
    def _build_categories_tab(self) -> None:
        lay = QVBoxLayout(self.cat_page)
        lay.setContentsMargins(0, 0, 0, 0)
        self.cat_scroll = QScrollArea()
        self.cat_scroll.setWidgetResizable(True)
        lay.addWidget(self.cat_scroll)
        self._reload_categories()

    def _reload_categories(self) -> None:
        holder = QWidget()
        holder.setStyleSheet(f"background-color: {self.t['panelBg']};")
        v = QVBoxLayout(holder)
        v.setContentsMargins(0, 0, 0, 12)
        v.setSpacing(0)

        for ctype, header_key in [("expense", "sec_expenses"), ("income", "sec_incomes")]:
            v.addWidget(self._section_banner(tr_str(header_key, self.lang), lambda _, tp=ctype: self._add_cat(tp)))
            cats = sorted(self.db.get_categories(ctype), key=lambda x: localize_category(x["name"], self.lang).lower())
            for cat in cats:
                row = QPushButton(f"   {localize_category(cat['name'], self.lang)}")
                row.setIcon(make_qicon(cat["icon"], "#FFFFFF", 26))
                row.setCursor(Qt.PointingHandCursor)
                row.setFixedHeight(44)
                row.setStyleSheet(
                    "QPushButton { background: transparent; color: #FFFFFF; border: none; "
                    "border-bottom: 1px solid rgba(255,255,255,0.12); text-align: left; padding-left: 14px; font-size: 14px; }"
                    "QPushButton:hover { background: rgba(255,255,255,0.14); }"
                )
                row.clicked.connect(lambda _, c=cat: self._edit_cat(c))
                v.addWidget(row)
        v.addStretch()
        self.cat_scroll.setWidget(holder)

    def _add_cat(self, ctype: str) -> None:
        if CategoryEditDialog(self.db, self.theme_name, default_type=ctype, parent=self).exec_() == QDialog.Accepted:
            self._reload_categories()

    def _edit_cat(self, cat: dict[str, Any]) -> None:
        if CategoryEditDialog(self.db, self.theme_name, cat=cat, parent=self).exec_() == QDialog.Accepted:
            self._reload_categories()

    # --- SEKME 1: HESAPLAR ---
    def _build_accounts_tab(self) -> None:
        lay = QVBoxLayout(self.acc_page)
        lay.setContentsMargins(0, 0, 0, 0)
        self.acc_scroll = QScrollArea()
        self.acc_scroll.setWidgetResizable(True)
        lay.addWidget(self.acc_scroll)
        self._reload_accounts()

    def _reload_accounts(self) -> None:
        cur = self.db.get_setting("currency", "TRY")
        holder = QWidget()
        holder.setStyleSheet(f"background-color: {self.t['panelBg']};")
        v = QVBoxLayout(holder)
        v.setContentsMargins(0, 0, 0, 12)
        v.setSpacing(0)

        v.addWidget(self._section_banner(tr_str("sec_accounts", self.lang), self._add_account_prompt))
        accounts = self.db.get_accounts()
        for acc in accounts:
            bal = self.db.get_account_balance(acc["id"])
            disp = localize_account(acc["name"], self.lang)
            row = QFrame()
            row.setStyleSheet("QFrame { background: transparent; border-bottom: 1px solid rgba(255,255,255,0.14); }")
            rl = QHBoxLayout(row)
            rl.setContentsMargins(14, 8, 12, 8)
            edit_btn = QPushButton(f"  {disp}   ({format_money(bal, cur)})")
            edit_btn.setIcon(make_qicon(acc["icon"], "#FFFFFF", 24))
            edit_btn.setCursor(Qt.PointingHandCursor)
            edit_btn.setStyleSheet("QPushButton { background: transparent; color: #FFFFFF; border: none; text-align: left; font-size: 14px; font-weight: 600; }")
            edit_btn.clicked.connect(lambda _, a=acc: self._edit_account_prompt(a))
            rl.addWidget(edit_btn, 1)
            if len(accounts) > 1:
                del_b = QPushButton("🗑")
                del_b.setCursor(Qt.PointingHandCursor)
                del_b.setFixedSize(32, 32)
                del_b.setStyleSheet("QPushButton { background: transparent; color: #FFFFFF; border: none; font-size: 14px; }")
                del_b.clicked.connect(lambda _, a=acc: self._delete_account(a))
                rl.addWidget(del_b)
            v.addWidget(row)
        v.addStretch()
        self.acc_scroll.setWidget(holder)

    def _add_account_prompt(self) -> None:
        name, ok = QInputDialog.getText(self, tr_str("acc_new_title", self.lang), tr_str("acc_name_prompt", self.lang))
        if ok and name.strip():
            bal, ok2 = QInputDialog.getDouble(
                self, tr_str("acc_init_bal_title", self.lang), tr_str("acc_init_bal_prompt", self.lang), 0.0, -99999999, 99999999, 2
            )
            self.db.add_account(name.strip(), "card", bal if ok2 else 0.0)
            self._reload_accounts()

    def _edit_account_prompt(self, acc: dict[str, Any]) -> None:
        disp = localize_account(acc["name"], self.lang)
        name, ok = QInputDialog.getText(
            self, tr_str("acc_edit_title", self.lang), tr_str("acc_name_prompt", self.lang), text=disp
        )
        if ok and name.strip():
            bal, ok2 = QInputDialog.getDouble(
                self, tr_str("acc_init_bal_title", self.lang), tr_str("acc_init_bal_prompt", self.lang),
                float(acc["initial_balance"]), -99999999, 99999999, 2
            )
            final_name = acc["name"] if name.strip() == disp else name.strip()
            self.db.update_account(acc["id"], final_name, acc["icon"], bal if ok2 else acc["initial_balance"])
            self._reload_accounts()

    def _delete_account(self, acc: dict[str, Any]) -> None:
        disp = localize_account(acc["name"], self.lang)
        if QMessageBox.question(self, tr_str("delete", self.lang), tr_str("acc_delete_confirm", self.lang, name=disp)) == QMessageBox.Yes:
            self.db.delete_account(acc["id"])
            self._reload_accounts()

    # --- SEKME 2: PARA BİRİMLERİ ---
    def _build_currencies_tab(self) -> None:
        lay = QVBoxLayout(self.cur_page)
        lay.setContentsMargins(0, 0, 0, 0)
        self.cur_scroll = QScrollArea()
        self.cur_scroll.setWidgetResizable(True)
        lay.addWidget(self.cur_scroll)
        self._reload_currencies()

    def _reload_currencies(self) -> None:
        cur_now = self.db.get_setting("currency", "TRY")
        holder = QWidget()
        holder.setStyleSheet(f"background-color: {self.t['panelBg']};")
        v = QVBoxLayout(holder)
        v.setContentsMargins(0, 0, 0, 12)
        v.setSpacing(0)
        v.addWidget(self._section_banner(tr_str("sec_currencies", self.lang)))
        for code, entry in CURRENCIES.items():
            sym = entry[0]
            cname = currency_display_name(code, self.lang)
            mark = "✓  " if code == cur_now else "    "
            b = QPushButton(f"{mark}{sym}  {code} — {cname}")
            b.setCursor(Qt.PointingHandCursor)
            b.setFixedHeight(46)
            b.setStyleSheet(
                "QPushButton { background: transparent; color: #FFFFFF; border: none; "
                "border-bottom: 1px solid rgba(255,255,255,0.14); text-align: left; padding-left: 14px; font-size: 14px; font-weight: 600; }"
                "QPushButton:hover { background: rgba(255,255,255,0.15); }"
            )
            b.clicked.connect(lambda _, c=code: self._set_currency(c))
            v.addWidget(b)
        v.addStretch()
        self.cur_scroll.setWidget(holder)

    def _set_currency(self, code: str) -> None:
        self.db.set_setting("currency", code)
        self._reload_currencies()
        self._reload_accounts()

    # --- SEKME 3: AYARLAR ---
    def _build_settings_tab(self) -> None:
        lay = QVBoxLayout(self.set_page)
        lay.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        lay.addWidget(scroll)

        holder = QWidget()
        holder.setStyleSheet(
            f"QWidget#settingsHolder {{ background-color: {self.t['panelBg']}; }}"
            "QLabel { color: #FFFFFF; font-size: 13px; background: transparent; }"
            "QCheckBox { color: #FFFFFF; font-size: 13px; spacing: 10px; background: transparent; }"
            "QCheckBox::indicator { width: 17px; height: 17px; border: 1.5px solid #FFFFFF; border-radius: 3px; background: rgba(255,255,255,0.08); }"
            "QCheckBox::indicator:checked { background-color: #FFFFFF; border-color: #FFFFFF; }"
        )
        holder.setObjectName("settingsHolder")
        v = QVBoxLayout(holder)
        v.setContentsMargins(0, 0, 0, 16)
        v.setSpacing(6)

        v.addWidget(self._section_banner(tr_str("sec_balance", self.lang)))
        pad1 = QVBoxLayout()
        pad1.setContentsMargins(16, 6, 16, 8)
        pad1.setSpacing(8)

        bud_row = QHBoxLayout()
        self.budget_chk = QCheckBox(tr_str("budget_mode", self.lang))
        self.budget_chk.setChecked(self.db.get_setting("budget_enabled", "0") == "1")
        self.budget_spin = QDoubleSpinBox()
        self.budget_spin.setRange(0, 99999999)
        self.budget_spin.setDecimals(0)
        self.budget_spin.setValue(float(self.db.get_setting("budget_amount", "0") or 0))
        self.budget_spin.setSuffix(f" {self.db.get_setting('currency', 'TRY')}")
        self.budget_chk.toggled.connect(self._save_inline_settings)
        self.budget_spin.valueChanged.connect(self._save_inline_settings)
        bud_row.addWidget(self.budget_chk)
        bud_row.addStretch()
        bud_row.addWidget(self.budget_spin)
        pad1.addLayout(bud_row)

        self.carry_chk = QCheckBox(tr_str("carry_over", self.lang))
        self.carry_chk.setChecked(self.db.get_setting("carry_over", "1") == "1")
        self.carry_chk.toggled.connect(self._save_inline_settings)
        pad1.addWidget(self.carry_chk)

        rec_row = QHBoxLayout()
        self.rec_chk = QCheckBox(tr_str("future_recurring", self.lang))
        self.rec_chk.setChecked(self.db.get_setting("recurring_enabled", "1") == "1")
        self.rec_chk.toggled.connect(self._save_inline_settings)
        rec_row.addWidget(self.rec_chk)
        rec_manage = QPushButton(tr_str("manage", self.lang))
        rec_manage.setCursor(Qt.PointingHandCursor)
        rec_manage.clicked.connect(self._open_recurring_list)
        rec_row.addWidget(rec_manage)
        pad1.addLayout(rec_row)
        v.addLayout(pad1)

        v.addWidget(self._section_banner(tr_str("sec_general", self.lang)))
        pad2 = QVBoxLayout()
        pad2.setContentsMargins(16, 6, 16, 8)
        pad2.setSpacing(8)

        self.dark_chk = QCheckBox(tr_str("dark_theme", self.lang))
        self.dark_chk.setChecked(self.db.get_setting("theme", "light") == "dark")
        self.dark_chk.toggled.connect(self._on_theme_or_lang_changed)
        pad2.addWidget(self.dark_chk)

        lang_row = QHBoxLayout()
        lang_row.addWidget(QLabel(tr_str("language_label", self.lang)))
        self.lang_cb = QComboBox()
        self.lang_cb.addItem("Türkçe", "tr")
        self.lang_cb.addItem("English", "en")
        self.lang_cb.setCurrentIndex(0 if self.lang == "tr" else 1)
        self.lang_cb.currentIndexChanged.connect(self._on_theme_or_lang_changed)
        lang_row.addStretch()
        lang_row.addWidget(self.lang_cb)
        pad2.addLayout(lang_row)

        fdw_row = QHBoxLayout()
        fdw_row.addWidget(QLabel(tr_str("first_day_week", self.lang)))
        self.fdw_cb = QComboBox()
        self.fdw_cb.addItem(tr_str("mon_short", self.lang), "0")
        self.fdw_cb.addItem(tr_str("sun_short", self.lang), "6")
        self.fdw_cb.setCurrentIndex(0 if self.db.get_setting("first_day_week", "0") == "0" else 1)
        self.fdw_cb.currentIndexChanged.connect(self._save_inline_settings)
        fdw_row.addStretch()
        fdw_row.addWidget(self.fdw_cb)
        pad2.addLayout(fdw_row)

        fdm_row = QHBoxLayout()
        fdm_row.addWidget(QLabel(tr_str("first_day_month", self.lang)))
        self.fdm_spin = QSpinBox()
        self.fdm_spin.setRange(1, 28)
        self.fdm_spin.setValue(int(self.db.get_setting("first_day_month", "1") or 1))
        self.fdm_spin.valueChanged.connect(self._save_inline_settings)
        fdm_row.addStretch()
        fdm_row.addWidget(self.fdm_spin)
        pad2.addLayout(fdm_row)

        pin_row = QHBoxLayout()
        pin_row.addWidget(QLabel(tr_str("passcode_protection", self.lang)))
        self.pin_btn = QPushButton()
        self.pin_btn.setCursor(Qt.PointingHandCursor)
        self._refresh_pin_btn()
        self.pin_btn.clicked.connect(self._configure_pin)
        pin_row.addStretch()
        pin_row.addWidget(self.pin_btn)
        pad2.addLayout(pin_row)
        v.addLayout(pad2)

        v.addWidget(self._section_banner(tr_str("sec_backup", self.lang)))
        pad3 = QVBoxLayout()
        pad3.setContentsMargins(16, 8, 16, 8)
        pad3.setSpacing(6)

        for label, fn in [
            (f"📤  {tr_str('export_csv', self.lang)}", self._export_csv),
            (f"☁↑  {tr_str('create_backup', self.lang)}", self._export_json),
            (f"☁↓  {tr_str('restore_data', self.lang)}", self._import_json),
            (f"🗑  {tr_str('clear_data', self.lang)}", self._clear_data),
        ]:
            b = QPushButton(label)
            b.setCursor(Qt.PointingHandCursor)
            b.setFixedHeight(38)
            b.setStyleSheet(
                "QPushButton { background: rgba(255,255,255,0.14); color: #FFFFFF; border: none; "
                "border-radius: 6px; text-align: left; padding-left: 12px; font-weight: 600; }"
                "QPushButton:hover { background: rgba(255,255,255,0.24); }"
            )
            b.clicked.connect(fn)
            pad3.addWidget(b)
        v.addLayout(pad3)
        v.addStretch()
        scroll.setWidget(holder)

    def _save_inline_settings(self) -> None:
        self.db.set_setting("budget_enabled", "1" if self.budget_chk.isChecked() else "0")
        self.db.set_setting("budget_amount", str(self.budget_spin.value()))
        self.db.set_setting("carry_over", "1" if self.carry_chk.isChecked() else "0")
        self.db.set_setting("recurring_enabled", "1" if self.rec_chk.isChecked() else "0")
        self.db.set_setting("first_day_week", self.fdw_cb.currentData())
        self.db.set_setting("first_day_month", str(self.fdm_spin.value()))

    def _on_theme_or_lang_changed(self) -> None:
        self.db.set_setting("theme", "dark" if self.dark_chk.isChecked() else "light")
        self.db.set_setting("language", self.lang_cb.currentData())
        self._build_all(3)

    def _refresh_pin_btn(self) -> None:
        has_pin = bool(self.db.get_setting("pin_code", ""))
        self.pin_btn.setText(tr_str("pin_active" if has_pin else "pin_off", self.lang))

    def _configure_pin(self) -> None:
        has_pin = bool(self.db.get_setting("pin_code", ""))
        if has_pin:
            if QMessageBox.question(self, tr_str("passcode_protection", self.lang), tr_str("pin_remove_confirm", self.lang)) == QMessageBox.Yes:
                self.db.set_setting("pin_code", "")
                self._refresh_pin_btn()
            return
        pin, ok = QInputDialog.getText(self, tr_str("pin_set_title", self.lang), tr_str("pin_set_prompt", self.lang))
        if ok:
            pin = pin.strip()
            if len(pin) == 4 and pin.isdigit():
                self.db.set_setting("pin_code", pin)
                self._refresh_pin_btn()
            else:
                QMessageBox.warning(self, tr_str("warning", self.lang), tr_str("pin_must_be_4", self.lang))

    def _open_recurring_list(self) -> None:
        RecurringRulesDialog(self.db, self.theme_name, self.db.get_setting("currency", "TRY"), self).exec_()

    def _export_csv(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, tr_str("export_csv", self.lang), "paralogy_records.csv", "CSV (*.csv)")
        if path:
            count = self.db.export_csv(path)
            QMessageBox.information(self, tr_str("done", self.lang), tr_str("csv_exported", self.lang, count=count))

    def _export_json(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, tr_str("create_backup", self.lang), "paralogy_backup.json", "JSON (*.json)")
        if path:
            data = self.db.export_json(path)
            QMessageBox.information(self, tr_str("done", self.lang), tr_str("json_exported", self.lang, count=len(data["transactions"])))

    def _import_json(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, tr_str("restore_data", self.lang), "", "JSON (*.json)")
        if path and QMessageBox.question(self, tr_str("confirm", self.lang), tr_str("json_restore_confirm", self.lang)) == QMessageBox.Yes:
            try:
                count = self.db.import_json(path)
                QMessageBox.information(self, tr_str("done", self.lang), tr_str("json_restored", self.lang, count=count))
                self.accept()
            except Exception as e:
                QMessageBox.critical(self, tr_str("error", self.lang), tr_str("json_read_error", self.lang, err=e))

    def _clear_data(self) -> None:
        if QMessageBox.question(self, tr_str("clear_data", self.lang), tr_str("clear_confirm", self.lang)) == QMessageBox.Yes:
            self.db.clear_all_data()
            self._reload_accounts()
            QMessageBox.information(self, tr_str("done", self.lang), tr_str("cleared_done", self.lang))
