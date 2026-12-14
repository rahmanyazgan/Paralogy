"""Paralogy Desktop — Monefy tarzı satır içi 3 sütunlu kategori seçici + '+ EKLE' + 4x4 hesap makinesi."""

from __future__ import annotations

import re
from datetime import date
from typing import Any

from PyQt5.QtCore import QDate, QSize, Qt
from PyQt5.QtWidgets import (
    QComboBox,
    QDateEdit,
    QDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMenu,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from db import ParalogyDB, advance_recurring_date
from icons import make_qicon
from theme import THEMES, localize_account, localize_category, tr_str

RECURRING_KEYS = [
    ("", "rec_none"),
    ("daily", "rec_daily"),
    ("weekly", "rec_weekly"),
    ("monthly", "rec_monthly"),
    ("yearly", "rec_yearly"),
]


def evaluate_expression(expr: str) -> float:
    """Güvenli temel dört işlem (+, -, ×, ÷) hesaplayıcı."""
    cleaned = expr.replace("×", "*").replace("÷", "/").replace(",", ".").strip()
    if not cleaned:
        return 0.0
    if not re.fullmatch(r"[0-9.+\-*/\s]+", cleaned):
        raise ValueError("Geçersiz ifade")
    tokens = re.findall(r"\d+(?:\.\d+)?|[+\-*/]", cleaned)
    if not tokens:
        return 0.0

    nums: list[float] = []
    ops: list[str] = []
    idx = 0
    if tokens[0] in ("+", "-"):
        nums.append(0.0)
    while idx < len(tokens):
        tok = tokens[idx]
        if tok in ("*", "/"):
            if not nums or idx + 1 >= len(tokens):
                break
            rhs = float(tokens[idx + 1])
            lhs = nums.pop()
            if tok == "*":
                nums.append(lhs * rhs)
            else:
                if rhs == 0:
                    raise ZeroDivisionError("Sıfıra bölünemez")
                nums.append(lhs / rhs)
            idx += 2
        elif tok in ("+", "-"):
            ops.append(tok)
            idx += 1
        else:
            nums.append(float(tok))
            idx += 1

    if not nums:
        return 0.0
    result = nums[0]
    for op, val in zip(ops, nums[1:]):
        result = result + val if op == "+" else result - val
    return round(result, 2)


class EntryDialog(QDialog):
    """Yeni gider / gelir ekleme veya mevcut işlemi düzenleme (satır içi kategori ızgarası + '+ EKLE')."""

    def __init__(
        self,
        db: ParalogyDB,
        tx_type: str,
        theme_name: str,
        currency: str,
        preselected_category_id: int | None = None,
        default_account_id: int | None = None,
        edit_tx: dict[str, Any] | None = None,
        parent: QWidget | None = None,
    ):
        super().__init__(parent)
        self.db = db
        self.tx_type = edit_tx["type"] if edit_tx else tx_type
        self.theme_name = theme_name
        self.currency = currency
        self.lang = db.get_setting("language", "tr")
        self.edit_tx = edit_tx
        self.selected_category_id = edit_tx["category_id"] if edit_tx else preselected_category_id
        self.expr = f"{edit_tx['amount']:g}" if edit_tx else "0"
        self.recurring_freq = ""

        self.accounts = db.get_accounts()
        target_acc = edit_tx["account_id"] if edit_tx else default_account_id
        self.selected_account_id = (
            target_acc if any(a["id"] == target_acc for a in self.accounts) else self.accounts[0]["id"]
        )

        self.setFixedWidth(400)
        self.setMinimumHeight(560)
        t = self.t = THEMES.get(theme_name, THEMES["light"])

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 14)
        root.setSpacing(10)

        # --- ÜST MAVİ BAR (Geri, Başlık, Tür Değiştir / Yinelenen) ---
        top_bar = QFrame()
        top_bar.setObjectName("topBar")
        top_bar.setFixedHeight(52)
        tb = QHBoxLayout(top_bar)
        tb.setContentsMargins(8, 4, 8, 4)

        back_nav = QPushButton("←")
        back_nav.setCursor(Qt.PointingHandCursor)
        back_nav.setFocusPolicy(Qt.NoFocus)
        back_nav.clicked.connect(self._on_back_pressed)
        tb.addWidget(back_nav)

        self.title_lbl = QLabel()
        self.title_lbl.setStyleSheet("font-size: 16px; font-weight: 600;")
        tb.addWidget(self.title_lbl)
        tb.addStretch()

        if not edit_tx:
            self.rec_btn = QPushButton("🔁")
            self.rec_btn.setToolTip(tr_str("tip_recurring", self.lang))
            self.rec_btn.setCursor(Qt.PointingHandCursor)
            self.rec_btn.setFocusPolicy(Qt.NoFocus)
            self.rec_btn.clicked.connect(self._open_recurring_menu)
            tb.addWidget(self.rec_btn)

            switch_btn = QPushButton("⇄")
            switch_btn.setToolTip(tr_str("tip_switch_type", self.lang))
            switch_btn.setCursor(Qt.PointingHandCursor)
            switch_btn.setFocusPolicy(Qt.NoFocus)
            switch_btn.clicked.connect(self._toggle_tx_type)
            tb.addWidget(switch_btn)
        root.addWidget(top_bar)

        body = QVBoxLayout()
        body.setContentsMargins(16, 4, 16, 0)
        body.setSpacing(10)
        root.addLayout(body, 1)

        # --- TARİH SATIRI ---
        date_row = QHBoxLayout()
        date_row.addStretch()
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setFocusPolicy(Qt.ClickFocus)
        self.date_edit.setDisplayFormat("dddd, d MMMM")
        if edit_tx:
            d = date.fromisoformat(edit_tx["date"])
            self.date_edit.setDate(QDate(d.year, d.month, d.day))
        else:
            self.date_edit.setDate(QDate.currentDate())
        date_row.addWidget(self.date_edit)
        date_row.addStretch()
        body.addLayout(date_row)

        # --- MAVİ TUTAR BANDI (Solda Hesap/TRY, Ortada Tutar, Sağda Silme Etiketi) ---
        self.banner = QFrame()
        self.banner.setObjectName("amountBanner")
        b_lay = QHBoxLayout(self.banner)
        b_lay.setContentsMargins(10, 10, 10, 10)
        b_lay.setSpacing(8)

        self.acc_btn = QPushButton()
        self.acc_btn.setCursor(Qt.PointingHandCursor)
        self.acc_btn.setFocusPolicy(Qt.NoFocus)
        self.acc_btn.setToolTip(tr_str("tip_switch_acc", self.lang))
        self.acc_btn.setStyleSheet(
            "QPushButton { background: transparent; color: #FFFFFF; border: none; "
            "border-right: 1px solid rgba(255,255,255,0.45); border-radius: 0px; padding: 4px 10px 4px 4px; font-size: 11px; font-weight: 600; }"
            "QPushButton:hover { background: rgba(255,255,255,0.14); }"
        )
        self.acc_btn.clicked.connect(self._open_account_menu)
        b_lay.addWidget(self.acc_btn)

        self.amount_lbl = QLabel(self.expr)
        self.amount_lbl.setAlignment(Qt.AlignCenter)
        self.amount_lbl.setStyleSheet("color: #FFFFFF; font-size: 32px; font-weight: 600; background: transparent;")
        self.amount_lbl.mousePressEvent = lambda _: self.lower_stack.setCurrentIndex(0)
        b_lay.addWidget(self.amount_lbl, 1)

        back_btn = QPushButton("⌫")
        back_btn.setCursor(Qt.PointingHandCursor)
        back_btn.setFixedSize(42, 34)
        back_btn.setFocusPolicy(Qt.NoFocus)
        back_btn.setStyleSheet(
            "QPushButton { background: rgba(255,255,255,0.22); color: #FFFFFF; border: none; border-radius: 6px; font-size: 16px; }"
            "QPushButton:hover { background: rgba(255,255,255,0.34); }"
        )
        back_btn.clicked.connect(self._backspace)
        b_lay.addWidget(back_btn)
        body.addWidget(self.banner)

        # --- NOT GİRİŞİ ---
        self.note_edit = QLineEdit()
        self.note_edit.setFocusPolicy(Qt.ClickFocus)
        self.note_edit.setPlaceholderText(f"✎  {tr_str('note_placeholder', self.lang)}")
        self.note_edit.setStyleSheet(
            f"QLineEdit {{ background: transparent; border: none; border-bottom: 1px solid {t['divider']}; "
            f"border-radius: 0px; padding: 6px 4px; font-size: 13px; color: {t['textPrimary']}; }}"
        )
        if edit_tx:
            self.note_edit.setText(edit_tx["note"])
        body.addWidget(self.note_edit)

        # --- ALT ALAN: SAYFA 0 = 4x4 HESAP MAKİNESİ, SAYFA 1 = 3 SÜTUNLU KATEGORİ IZGARASI + '+ EKLE' ---
        self.lower_stack = QStackedWidget()
        body.addWidget(self.lower_stack, 1)

        # Sayfa 0: Hesap Makinesi
        calc_page = QWidget()
        calc_lay = QVBoxLayout(calc_page)
        calc_lay.setContentsMargins(0, 4, 0, 0)
        calc_lay.setSpacing(8)

        grid = QGridLayout()
        grid.setSpacing(6)
        keys = [
            ("1", 0, 0), ("2", 0, 1), ("3", 0, 2), ("+", 0, 3),
            ("4", 1, 0), ("5", 1, 1), ("6", 1, 2), ("-", 1, 3),
            ("7", 2, 0), ("8", 2, 1), ("9", 2, 2), ("×", 2, 3),
            (".", 3, 0), ("0", 3, 1), ("=", 3, 2), ("÷", 3, 3),
        ]
        for label, r, c in keys:
            btn = QPushButton(label)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setFixedHeight(50)
            btn.setFocusPolicy(Qt.NoFocus)
            is_op = label in ("+", "-", "×", "÷", "=")
            btn.setStyleSheet(
                f"QPushButton {{ background-color: {t['pillBg'] if is_op else t['bgSurface']}; "
                f"color: {t['textPrimary']}; border: 1px solid {t['accentGreen']}; border-radius: 4px; "
                f"font-size: 20px; font-weight: {'600' if is_op else '400'}; }}"
                f"QPushButton:hover {{ background-color: {t['pillBg']}; }}"
            )
            btn.clicked.connect(lambda _, k=label: self._press_key(k))
            grid.addWidget(btn, r, c)
        calc_lay.addLayout(grid)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(6)
        if edit_tx:
            del_btn = QPushButton(tr_str("delete", self.lang))
            del_btn.setCursor(Qt.PointingHandCursor)
            del_btn.setFixedHeight(46)
            del_btn.setFocusPolicy(Qt.NoFocus)
            del_btn.setAutoDefault(False)
            del_btn.setStyleSheet(
                f"QPushButton {{ background: transparent; color: {t['expenseRed']}; "
                f"border: 1px solid {t['expenseRed']}; border-radius: 4px; padding: 0 14px; font-weight: 600; }}"
            )
            del_btn.clicked.connect(self._on_delete)
            btn_row.addWidget(del_btn)

        self.cat_change_btn = QPushButton(tr_str("change_category", self.lang))
        self.cat_change_btn.setCursor(Qt.PointingHandCursor)
        self.cat_change_btn.setFixedHeight(46)
        self.cat_change_btn.setFocusPolicy(Qt.NoFocus)
        self.cat_change_btn.setAutoDefault(False)
        self.cat_change_btn.clicked.connect(self._show_category_grid)
        btn_row.addWidget(self.cat_change_btn)

        self.save_btn = QPushButton()
        self.save_btn.setCursor(Qt.PointingHandCursor)
        self.save_btn.setFixedHeight(46)
        self.save_btn.setFocusPolicy(Qt.NoFocus)
        self.save_btn.setAutoDefault(False)
        self.save_btn.clicked.connect(self._on_primary_action)
        btn_row.addWidget(self.save_btn, 1)
        calc_lay.addLayout(btn_row)
        self.lower_stack.addWidget(calc_page)

        # Sayfa 1: Satır içi 3 sütunlu Kategori Izgarası (+ sonda '+ EKLE')
        self.cat_scroll = QScrollArea()
        self.cat_scroll.setWidgetResizable(True)
        self.lower_stack.addWidget(self.cat_scroll)

        self._refresh_header_and_categories()

    def _refresh_header_and_categories(self) -> None:
        t = self.t
        title = (
            tr_str("edit_tx", self.lang)
            if self.edit_tx
            else (tr_str("new_expense", self.lang) if self.tx_type == "expense" else tr_str("new_income", self.lang))
        )
        if self.recurring_freq:
            title += " 🔁"
        self.setWindowTitle(title)
        self.title_lbl.setText(title)

        # Monefy'de tutar bandı her iki türde de ana tema renginde (#3378D0 mavi)
        self.banner.setStyleSheet(
            f"QFrame#amountBanner {{ background-color: {t['accentGreen']}; border: 1px solid {t['accentDark']}; border-radius: 6px; }}"
            "QFrame#amountBanner QLabel { border: none; background: transparent; }"
        )
        acc = next((a for a in self.accounts if a["id"] == self.selected_account_id), self.accounts[0])
        self.acc_btn.setText(f"{localize_account(acc['name'], self.lang)}\n{self.currency}")

        self.categories = sorted(
            self.db.get_categories(self.tx_type),
            key=lambda c: localize_category(c["name"], self.lang).lower(),
        )
        self._rebuild_category_grid()
        self._refresh_save_button()

    def _rebuild_category_grid(self) -> None:
        t = self.t
        holder = QWidget()
        holder.setStyleSheet("background: transparent;")
        grid = QGridLayout(holder)
        grid.setContentsMargins(0, 4, 0, 4)
        grid.setSpacing(8)

        for idx, cat in enumerate(self.categories):
            card = QToolButton()
            card.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
            card.setIcon(make_qicon(cat["icon"], cat["color_hex"], 34))
            card.setIconSize(QSize(34, 34))
            card.setText(localize_category(cat["name"], self.lang))
            card.setCursor(Qt.PointingHandCursor)
            card.setMinimumSize(108, 80)
            card.setStyleSheet(
                f"QToolButton {{ background-color: {t['bgSurface']}; color: {cat['color_hex']}; "
                f"border: 1px solid {t['divider']}; border-bottom: 2px solid {t['accentGreen']}; "
                f"border-radius: 4px; padding: 8px 4px; font-size: 11px; font-weight: 600; }}"
                f"QToolButton:hover {{ background-color: {t['pillBg']}; }}"
            )
            card.clicked.connect(lambda _, cid=cat["id"]: self._pick_and_save(cid))
            grid.addWidget(card, idx // 3, idx % 3)

        # Son kutu: '+ EKLE' (resim 1 ve resim 3'teki gibi doğrudan yeni kategori ekleme)
        add_idx = len(self.categories)
        add_card = QToolButton()
        add_card.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
        add_card.setText(f"⊕\n{tr_str('add_new', self.lang)}")
        add_card.setCursor(Qt.PointingHandCursor)
        add_card.setMinimumSize(108, 80)
        add_card.setStyleSheet(
            f"QToolButton {{ background: transparent; color: {t['textSecondary']}; "
            f"border: 1px dashed {t['divider']}; border-radius: 4px; padding: 10px 4px; font-size: 13px; font-weight: 600; }}"
            f"QToolButton:hover {{ background-color: {t['pillBg']}; color: {t['accentGreen']}; }}"
        )
        add_card.clicked.connect(self._create_new_category_inline)
        grid.addWidget(add_card, add_idx // 3, add_idx % 3)

        self.cat_scroll.setWidget(holder)
        self.cat_scroll.viewport().setStyleSheet("background: transparent;")

    def _create_new_category_inline(self) -> None:
        from widgets.dialogs import CategoryEditDialog

        dlg = CategoryEditDialog(self.db, self.theme_name, default_type=self.tx_type, parent=self)
        if dlg.exec_() == QDialog.Accepted:
            self._refresh_header_and_categories()

    def _open_account_menu(self) -> None:
        menu = QMenu(self)
        for acc in self.accounts:
            prefix = "✓ " if acc["id"] == self.selected_account_id else ""
            act = menu.addAction(f"{prefix}{localize_account(acc['name'], self.lang)} ({self.currency})")
            act.triggered.connect(lambda _, aid=acc["id"]: self._set_account(aid))
        menu.exec_(self.acc_btn.mapToGlobal(self.acc_btn.rect().bottomLeft()))

    def _set_account(self, aid: int) -> None:
        self.selected_account_id = aid
        self._refresh_header_and_categories()

    def _open_recurring_menu(self) -> None:
        menu = QMenu(self)
        for freq, key in RECURRING_KEYS:
            prefix = "✓ " if self.recurring_freq == freq else ""
            act = menu.addAction(f"{prefix}{tr_str(key, self.lang)}")
            act.triggered.connect(lambda _, f=freq: self._set_recurring(f))
        menu.exec_(self.rec_btn.mapToGlobal(self.rec_btn.rect().bottomRight()))

    def _set_recurring(self, freq: str) -> None:
        self.recurring_freq = freq
        self._refresh_header_and_categories()

    def _toggle_tx_type(self) -> None:
        self.tx_type = "income" if self.tx_type == "expense" else "expense"
        self.selected_category_id = None
        self._refresh_header_and_categories()

    def _on_back_pressed(self) -> None:
        if self.lower_stack.currentIndex() == 1:
            self.lower_stack.setCurrentIndex(0)
        else:
            self.reject()

    def _category_name(self, cid: int | None) -> str | None:
        for c in self.categories:
            if c["id"] == cid:
                return localize_category(c["name"], self.lang)
        return None

    def _refresh_save_button(self) -> None:
        t = self.t
        cname = self._category_name(self.selected_category_id)
        self.cat_change_btn.setVisible(cname is not None)
        if cname:
            prefix = tr_str("update_prefix", self.lang) if self.edit_tx else tr_str("add_new", self.lang)
            self.save_btn.setText(f"{prefix}: {cname.upper()}")
            self.save_btn.setStyleSheet(
                f"QPushButton {{ background-color: {t['accentGreen']}; color: #FFFFFF; border: none; "
                f"border-radius: 4px; font-size: 14px; font-weight: 700; }}"
            )
        else:
            self.save_btn.setText(tr_str("pick_category", self.lang))
            self.save_btn.setStyleSheet(
                f"QPushButton {{ background-color: {t['bgSurface']}; color: {t['textSecondary']}; "
                f"border: 1px solid {t['accentGreen']}; border-radius: 4px; font-size: 13px; font-weight: 600; }}"
                f"QPushButton:hover {{ background-color: {t['pillBg']}; color: {t['accentGreen']}; }}"
            )

    def _press_key(self, key: str) -> None:
        if key == "=":
            try:
                val = evaluate_expression(self.expr)
                self.expr = f"{val:g}" if val >= 0 else "0"
            except Exception:
                self.expr = "0"
        elif key in ("+", "-", "×", "÷"):
            if self.expr and self.expr[-1] in ("+", "-", "×", "÷"):
                self.expr = self.expr[:-1] + key
            else:
                self.expr += key
        elif key == ".":
            last_num = re.split(r"[+\-×÷]", self.expr)[-1]
            if "." not in last_num:
                self.expr = self.expr + "." if last_num else self.expr + "0."
        else:
            self.expr = key if self.expr == "0" else self.expr + key
        self.amount_lbl.setText(self.expr)

    def _backspace(self) -> None:
        self.expr = self.expr[:-1] if len(self.expr) > 1 else "0"
        self.amount_lbl.setText(self.expr)

    def keyPressEvent(self, event) -> None:
        if event.key() == Qt.Key_Escape and self.lower_stack.currentIndex() == 1:
            self.lower_stack.setCurrentIndex(0)
            return
        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            if any(op in self.expr for op in ("+", "-", "×", "÷")):
                self._press_key("=")
            else:
                self._on_primary_action()
            return
        if self.note_edit.hasFocus():
            super().keyPressEvent(event)
            return
        txt = event.text()
        if txt and txt in "0123456789.+-":
            self._press_key(txt)
        elif txt == ",":
            self._press_key(".")
        elif txt in ("*", "x", "X"):
            self._press_key("×")
        elif txt == "/":
            self._press_key("÷")
        elif event.key() == Qt.Key_Backspace:
            self._backspace()
        else:
            super().keyPressEvent(event)

    def _show_category_grid(self) -> None:
        self.lower_stack.setCurrentIndex(1)

    def _on_primary_action(self) -> None:
        try:
            amount = evaluate_expression(self.expr)
        except Exception as e:
            QMessageBox.warning(self, tr_str("error", self.lang), str(e))
            return
        if amount <= 0:
            QMessageBox.warning(self, tr_str("invalid_amount", self.lang), tr_str("amount_gt_zero", self.lang))
            return
        if self.selected_category_id is None:
            self._show_category_grid()
            return
        self._commit_transaction(amount, self.selected_category_id)

    def _pick_and_save(self, category_id: int) -> None:
        self.selected_category_id = category_id
        self._refresh_save_button()
        try:
            amount = evaluate_expression(self.expr)
        except Exception as e:
            QMessageBox.warning(self, tr_str("error", self.lang), str(e))
            self.lower_stack.setCurrentIndex(0)
            return
        if amount <= 0:
            self.lower_stack.setCurrentIndex(0)
            QMessageBox.warning(self, tr_str("invalid_amount", self.lang), tr_str("amount_gt_zero", self.lang))
            return
        self._commit_transaction(amount, category_id)

    def _commit_transaction(self, amount: float, category_id: int) -> None:
        tx_date = self.date_edit.date().toString("yyyy-MM-dd")
        note = self.note_edit.text().strip()
        if self.edit_tx:
            self.db.update_transaction(
                self.edit_tx["id"], self.tx_type, amount, self.selected_account_id, tx_date,
                category_id=category_id, note=note,
            )
        else:
            self.db.add_transaction(
                self.tx_type, amount, self.selected_account_id, tx_date,
                category_id=category_id, note=note,
            )
            if self.recurring_freq and self.db.get_setting("recurring_enabled", "1") == "1":
                next_dt = advance_recurring_date(date.fromisoformat(tx_date), self.recurring_freq)
                self.db.add_recurring_rule(
                    self.tx_type, amount, self.selected_account_id, category_id,
                    self.recurring_freq, next_dt.isoformat(), note,
                )
        self.accept()

    def _on_delete(self) -> None:
        if self.edit_tx and QMessageBox.question(
            self, tr_str("delete", self.lang), tr_str("confirm_delete_tx", self.lang)
        ) == QMessageBox.Yes:
            self.db.delete_transaction(self.edit_tx["id"])
            self.accept()
