"""Paralogy Desktop — Ana uygulama penceresi (#3378D0 Mavi tema, Arama, Sol/Sağ Paneller, Bütçe & PIN)."""

from __future__ import annotations

import sys
from datetime import date, timedelta
from pathlib import Path

from PyQt5.QtCore import QLocale, Qt
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtWidgets import (
    QApplication,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from db import ParalogyDB
from theme import (
    ENGLISH_MONTHS,
    THEMES,
    TURKISH_MONTHS,
    build_palette,
    build_stylesheet,
    format_money,
    localize_account,
    tr_str,
)
from widgets.calculator import EntryDialog
from widgets.dialogs import (
    LeftFilterDrawerDialog,
    PinLockDialog,
    RightHubDialog,
    TransferDialog,
)
from widgets.donut_chart import DonutDashboardWidget
from widgets.transactions import TransactionListWidget


class ParalogyWindow(QMainWindow):
    def __init__(self, db: ParalogyDB | None = None):
        super().__init__()
        self.db = db or ParalogyDB()
        self.period_type = "month"  # day | week | month | year | all | custom
        self.ref_date = date.today()
        self.custom_range: tuple[str, str] | None = None
        self.selected_account_id: int | None = None
        self.showing_list = False
        self.search_query = ""

        self.setWindowTitle("Paralogy — Kişisel Finans")
        icon_file = Path(__file__).resolve().parent / "images" / "paralogy.png"
        if icon_file.exists():
            self.setWindowIcon(QIcon(str(icon_file)))
        self.resize(440, 770)
        self.setMinimumSize(390, 670)

        self._build_ui()
        self._apply_theme()
        self.refresh()

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("rootCanvas")
        self.setCentralWidget(root)

        main_lay = QVBoxLayout(root)
        main_lay.setContentsMargins(0, 0, 0, 14)
        main_lay.setSpacing(6)

        # --- ÜST MAVİ BAR (☰, Paralogy / Hesap, 🔍 Arama, ⇄ Transfer, ⋮ Sağ Panel) ---
        top_bar = QFrame()
        top_bar.setObjectName("topBar")
        top_bar.setFixedHeight(58)
        tb_lay = QHBoxLayout(top_bar)
        tb_lay.setContentsMargins(10, 4, 10, 4)
        tb_lay.setSpacing(6)

        self.filter_btn = QPushButton("☰")
        self.filter_btn.setToolTip("Hesap ve Dönem Çekmecesi")
        self.filter_btn.setCursor(Qt.PointingHandCursor)
        self.filter_btn.clicked.connect(self._open_left_drawer)
        tb_lay.addWidget(self.filter_btn)

        title_col = QVBoxLayout()
        title_col.setSpacing(0)
        app_lbl = QLabel("Paralogy")
        app_lbl.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.acc_subtitle = QLabel("Tüm hesaplar")
        self.acc_subtitle.setStyleSheet("font-size: 11px;")
        title_col.addWidget(app_lbl)
        title_col.addWidget(self.acc_subtitle)
        tb_lay.addLayout(title_col)
        tb_lay.addStretch()

        self.search_btn = QPushButton("🔍")
        self.search_btn.setToolTip("İşlemlerde Ara")
        self.search_btn.setCursor(Qt.PointingHandCursor)
        self.search_btn.clicked.connect(self._toggle_search_bar)
        tb_lay.addWidget(self.search_btn)

        self.transfer_btn = QPushButton("⇄")
        self.transfer_btn.setToolTip("Hesaplar Arası Transfer")
        self.transfer_btn.setCursor(Qt.PointingHandCursor)
        self.transfer_btn.clicked.connect(self._open_transfer)
        tb_lay.addWidget(self.transfer_btn)

        self.more_btn = QPushButton("⋮")
        self.more_btn.setToolTip("Kategoriler, Hesaplar, Para Birimleri ve Ayarlar")
        self.more_btn.setCursor(Qt.PointingHandCursor)
        self.more_btn.clicked.connect(lambda: self._open_right_hub(0))
        tb_lay.addWidget(self.more_btn)
        main_lay.addWidget(top_bar)

        # --- SATIR İÇİ ARAMA ÇUBUĞU (🔍 tıklandığında açılır) ---
        self.search_bar = QFrame()
        self.search_bar.setVisible(False)
        sb_lay = QHBoxLayout(self.search_bar)
        sb_lay.setContentsMargins(14, 4, 14, 2)
        self.search_input = QLineEdit()
        self.search_input.textChanged.connect(self._on_search_changed)
        close_search = QPushButton("✕")
        close_search.setObjectName("iconFlat")
        close_search.setCursor(Qt.PointingHandCursor)
        close_search.clicked.connect(self._close_search_bar)
        sb_lay.addWidget(self.search_input, 1)
        sb_lay.addWidget(close_search)
        main_lay.addWidget(self.search_bar)

        # --- DÖNEM NAVİGASYONU ---
        period_row = QHBoxLayout()
        period_row.setContentsMargins(16, 2, 16, 0)
        self.prev_btn = QPushButton("‹")
        self.prev_btn.setObjectName("iconFlat")
        self.prev_btn.setCursor(Qt.PointingHandCursor)
        self.prev_btn.clicked.connect(lambda: self._shift_period(-1))

        self.period_lbl = QPushButton()
        self.period_lbl.setObjectName("iconFlat")
        self.period_lbl.setCursor(Qt.PointingHandCursor)
        self.period_lbl.setStyleSheet("font-size: 14px; font-weight: 600;")
        self.period_lbl.clicked.connect(self._open_left_drawer)

        self.next_btn = QPushButton("›")
        self.next_btn.setObjectName("iconFlat")
        self.next_btn.setCursor(Qt.PointingHandCursor)
        self.next_btn.clicked.connect(lambda: self._shift_period(1))

        period_row.addWidget(self.prev_btn)
        period_row.addStretch()
        period_row.addWidget(self.period_lbl)
        period_row.addStretch()
        period_row.addWidget(self.next_btn)
        main_lay.addLayout(period_row)

        # --- ORTA ALAN: DONUT GRAFİK ↔ DETAYLI LİSTE ---
        self.stack = QStackedWidget()
        self.donut = DonutDashboardWidget()
        self.donut.categoryClicked.connect(self._on_category_quick_add)
        self.tx_list = TransactionListWidget()
        self.tx_list.transactionClicked.connect(self._on_edit_transaction)
        self.stack.addWidget(self.donut)
        self.stack.addWidget(self.tx_list)
        main_lay.addWidget(self.stack, 1)

        # --- BAKİYE KAPSÜLÜ (Pozitifse #3378D0 Mavi, Negatifse Kırmızı) ---
        bal_row = QHBoxLayout()
        bal_row.setContentsMargins(20, 4, 20, 4)

        left_list_btn = QPushButton("≡")
        left_list_btn.setObjectName("iconFlat")
        left_list_btn.setCursor(Qt.PointingHandCursor)
        left_list_btn.clicked.connect(self._toggle_view)

        self.balance_btn = QPushButton("Bakiye ₺0,00")
        self.balance_btn.setCursor(Qt.PointingHandCursor)
        self.balance_btn.clicked.connect(self._toggle_view)

        right_list_btn = QPushButton("≡")
        right_list_btn.setObjectName("iconFlat")
        right_list_btn.setCursor(Qt.PointingHandCursor)
        right_list_btn.clicked.connect(self._toggle_view)

        bal_row.addWidget(left_list_btn)
        bal_row.addStretch()
        bal_row.addWidget(self.balance_btn)
        bal_row.addStretch()
        bal_row.addWidget(right_list_btn)
        main_lay.addLayout(bal_row)

        # --- ALT EYLEM BUTONLARI (GİDER / GELİR HALKALARI — Resim 4-9 tarzı) ---
        action_row = QHBoxLayout()
        action_row.setContentsMargins(46, 6, 46, 4)

        self.minus_btn = QPushButton("GİDER")
        self.minus_btn.setFixedSize(82, 82)
        self.minus_btn.setCursor(Qt.PointingHandCursor)
        self.minus_btn.clicked.connect(lambda: self._open_entry("expense"))

        self.plus_btn = QPushButton("GELİR")
        self.plus_btn.setFixedSize(82, 82)
        self.plus_btn.setCursor(Qt.PointingHandCursor)
        self.plus_btn.clicked.connect(lambda: self._open_entry("income"))

        action_row.addWidget(self.minus_btn)
        action_row.addStretch()
        action_row.addWidget(self.plus_btn)
        main_lay.addLayout(action_row)

    def _apply_theme(self) -> None:
        theme_name = self.db.get_setting("theme", "light")
        t = THEMES.get(theme_name, THEMES["light"])
        app = QApplication.instance()
        app.setPalette(build_palette(theme_name))
        app.setStyleSheet(build_stylesheet(theme_name))
        self.minus_btn.setStyleSheet(
            f"QPushButton {{ background: transparent; color: {t['expenseRed']}; "
            f"border: 5px solid {t['expenseRed']}; border-radius: 41px; font-size: 13px; font-weight: 700; padding: 0; }}"
            f"QPushButton:hover {{ background-color: rgba(224, 90, 90, 0.12); }}"
        )
        self.plus_btn.setStyleSheet(
            f"QPushButton {{ background: transparent; color: {t['accentGreen']}; "
            f"border: 5px solid {t['accentGreen']}; border-radius: 41px; font-size: 13px; font-weight: 700; padding: 0; }}"
            f"QPushButton:hover {{ background-color: rgba(51, 120, 208, 0.14); }}"
        )

    def _style_balance_pill(self, balance: float, theme_name: str) -> None:
        t = THEMES.get(theme_name, THEMES["light"])
        bg = t["expenseRed"] if balance < 0 else t["accentGreen"]
        hover = "#C94A4A" if balance < 0 else t["accentDark"]
        self.balance_btn.setStyleSheet(
            f"QPushButton {{ background-color: {bg}; color: #FFFFFF; border: none; "
            f"border-radius: 6px; padding: 10px 26px; font-size: 15px; font-weight: 600; }}"
            f"QPushButton:hover {{ background-color: {hover}; }}"
        )

    def _period_label_text(self) -> str:
        lang = self.db.get_setting("language", "tr")
        months = TURKISH_MONTHS if lang == "tr" else ENGLISH_MONTHS
        d = self.ref_date
        if self.period_type == "custom" and self.custom_range:
            s, e = self.custom_range
            return s if s == e else f"{s} – {e}"
        if self.period_type == "day":
            return f"{d.day} {months[d.month]} {d.year}"
        if self.period_type == "week":
            fdw = int(self.db.get_setting("first_day_week", "0") or 0)
            offset = (d.weekday() - fdw) % 7
            s = d - timedelta(days=offset)
            e = s + timedelta(days=6)
            return f"{s.day} {months[s.month][:3]} – {e.day} {months[e.month][:3]}"
        if self.period_type == "month":
            fdm = int(self.db.get_setting("first_day_month", "1") or 1)
            if fdm > 1:
                summary = self.db.get_period_summary("month", d, self.selected_account_id)
                return f"{summary['start_date']} – {summary['end_date']}"
            return f"{months[d.month]} {d.year}"
        if self.period_type == "year":
            return str(d.year)
        return tr_str("all", lang)

    def _shift_period(self, delta: int) -> None:
        d = self.ref_date
        if self.period_type == "day":
            self.ref_date = d + timedelta(days=delta)
        elif self.period_type == "week":
            self.ref_date = d + timedelta(days=7 * delta)
        elif self.period_type == "month":
            m = d.month + delta
            y = d.year
            if m < 1:
                m, y = 12, y - 1
            elif m > 12:
                m, y = 1, y + 1
            self.ref_date = date(y, m, min(d.day, 28))
        elif self.period_type == "year":
            self.ref_date = date(d.year + delta, 1, 1)
        self.refresh()

    def refresh(self) -> None:
        self.db.process_due_recurring()
        theme_name = self.db.get_setting("theme", "light")
        currency = self.db.get_setting("currency", "TRY")
        lang = self.db.get_setting("language", "tr")

        QLocale.setDefault(QLocale(QLocale.English, QLocale.UnitedStates) if lang == "en" else QLocale(QLocale.Turkish, QLocale.Turkey))
        self.setWindowTitle(tr_str("app_window_title", lang))
        self.filter_btn.setToolTip(tr_str("tip_drawer", lang))
        self.search_btn.setToolTip(tr_str("tip_search", lang))
        self.transfer_btn.setToolTip(tr_str("tip_transfer", lang))
        self.more_btn.setToolTip(tr_str("tip_more", lang))

        self.minus_btn.setText(tr_str("expense_btn", lang))
        self.plus_btn.setText(tr_str("income_btn", lang))
        self.search_input.setPlaceholderText(tr_str("search_hint", lang))

        if self.selected_account_id is None:
            self.acc_subtitle.setText(tr_str("all_accounts", lang))
        else:
            acc = next((a for a in self.db.get_accounts() if a["id"] == self.selected_account_id), None)
            self.acc_subtitle.setText(localize_account(acc["name"], lang) if acc else tr_str("all_accounts", lang))

        self.period_lbl.setText(self._period_label_text())
        can_shift = self.period_type not in ("all", "custom")
        self.prev_btn.setVisible(can_shift)
        self.next_btn.setVisible(can_shift)

        summary = self.db.get_period_summary(
            self.period_type, self.ref_date, self.selected_account_id, self.custom_range
        )
        expense_cats = self.db.get_categories("expense")

        budget_on = self.db.get_setting("budget_enabled", "0") == "1"
        budget_amt = float(self.db.get_setting("budget_amount", "0") or 0) if budget_on else 0.0

        self.donut.set_data(
            expense_cats,
            summary["expense_by_category"],
            summary["income"],
            summary["expense"],
            currency,
            theme_name,
            budget_amount=budget_amt,
            lang=lang,
        )

        txs = (
            self.db.search_transactions(self.search_query, self.selected_account_id)
            if self.search_query
            else summary["transactions"]
        )
        self.tx_list.set_transactions(txs, currency, theme_name, lang=lang)

        bal = summary["balance"]
        self._style_balance_pill(bal, theme_name)
        self.balance_btn.setText(f"{tr_str('balance', lang)} {format_money(bal, currency)}")

    def _toggle_view(self) -> None:
        self.showing_list = not self.showing_list
        self.stack.setCurrentIndex(1 if self.showing_list else 0)

    def _toggle_search_bar(self) -> None:
        vis = not self.search_bar.isVisible()
        self.search_bar.setVisible(vis)
        if vis:
            self.showing_list = True
            self.stack.setCurrentIndex(1)
            self.search_input.setFocus()
        else:
            self._close_search_bar()

    def _close_search_bar(self) -> None:
        self.search_input.clear()
        self.search_query = ""
        self.search_bar.setVisible(False)
        self.refresh()

    def _on_search_changed(self, text: str) -> None:
        self.search_query = text.strip()
        if self.search_query and not self.showing_list:
            self.showing_list = True
            self.stack.setCurrentIndex(1)
        self.refresh()

    def _open_entry(self, tx_type: str, preselected_cat: int | None = None) -> None:
        dlg = EntryDialog(
            self.db,
            tx_type,
            self.db.get_setting("theme", "light"),
            self.db.get_setting("currency", "TRY"),
            preselected_category_id=preselected_cat,
            default_account_id=self.selected_account_id,
            parent=self,
        )
        if dlg.exec_() == QDialog.Accepted:
            self.refresh()

    def _on_category_quick_add(self, cat_id: int) -> None:
        self._open_entry("expense", preselected_cat=cat_id)

    def _on_edit_transaction(self, tx: dict) -> None:
        lang = self.db.get_setting("language", "tr")
        if tx["type"] == "transfer":
            if QMessageBox.question(
                self, tr_str("confirm_delete_transfer_title", lang), tr_str("confirm_delete_transfer", lang)
            ) == QMessageBox.Yes:
                self.db.delete_transaction(tx["id"])
                self.refresh()
            return
        dlg = EntryDialog(
            self.db,
            tx["type"],
            self.db.get_setting("theme", "light"),
            self.db.get_setting("currency", "TRY"),
            edit_tx=tx,
            parent=self,
        )
        if dlg.exec_() == QDialog.Accepted:
            self.refresh()

    def _open_transfer(self) -> None:
        dlg = TransferDialog(self.db, self.db.get_setting("theme", "light"), self)
        if dlg.exec_() == QDialog.Accepted:
            self.refresh()

    def _open_left_drawer(self) -> None:
        dlg = LeftFilterDrawerDialog(
            self.db,
            self.selected_account_id,
            self.period_type,
            self.db.get_setting("theme", "light"),
            self,
        )
        if dlg.exec_() == QDialog.Accepted:
            self.selected_account_id = dlg.chosen_account_id
            self.period_type = dlg.chosen_period
            if dlg.chosen_period == "custom":
                self.custom_range = dlg.chosen_custom_range
            else:
                self.custom_range = None
                self.ref_date = date.today()
            self.refresh()

    def _open_right_hub(self, tab: int = 0) -> None:
        RightHubDialog(self.db, initial_tab=tab, parent=self).exec_()
        self._apply_theme()
        self.refresh()


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName("Paralogy")
    db = ParalogyDB()
    lang = db.get_setting("language", "tr")
    QLocale.setDefault(QLocale(QLocale.English, QLocale.UnitedStates) if lang == "en" else QLocale(QLocale.Turkish, QLocale.Turkey))
    pin = db.get_setting("pin_code", "")
    if pin:
        theme = db.get_setting("theme", "light")
        app.setPalette(build_palette(theme))
        app.setStyleSheet(build_stylesheet(theme))
        lock = PinLockDialog(pin, theme, lang=lang)
        if lock.exec_() != QDialog.Accepted:
            sys.exit(0)
    win = ParalogyWindow(db=db)
    win.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
