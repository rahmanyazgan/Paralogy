"""Paralogy Desktop — Kategori gruplu, açılır-kapanır işlem listesi."""

from __future__ import annotations

from datetime import date
from typing import Any

from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtWidgets import QFrame, QHBoxLayout, QLabel, QScrollArea, QSizePolicy, QVBoxLayout, QWidget

from icons import make_qicon
from theme import THEMES, format_money, format_short_date, localize_account, localize_category, tr_str


class ClickableFrame(QFrame):
    clicked = pyqtSignal()

    def __init__(self, object_name: str):
        super().__init__()
        self.setObjectName(object_name)
        self.setCursor(Qt.PointingHandCursor)
        self.setAttribute(Qt.WA_Hover, True)

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.LeftButton and self.rect().contains(event.pos()):
            self.clicked.emit()
        super().mouseReleaseEvent(event)


def _label(text: str, style: str) -> QLabel:
    lbl = QLabel(text)
    lbl.setStyleSheet(style)
    return lbl


class TransactionListWidget(QScrollArea):
    """Kategori gruplu açılır/kapanır işlem özeti."""

    transactionClicked = pyqtSignal(dict)

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.NoFrame)
        self.theme_name = "light"
        self.currency = "TRY"
        self.lang = "tr"
        self._txs: list[dict[str, Any]] = []
        self._expanded_keys: set[str] = set()
        self._rebuild()

    def set_transactions(self, txs: list[dict[str, Any]], currency: str, theme_name: str, lang: str = "tr") -> None:
        self.currency = currency
        self.theme_name = theme_name
        self.lang = lang
        self._txs = txs
        self._rebuild()

    def _group(self, tx: dict[str, Any], t: dict[str, str]) -> tuple[str, str, str, str]:
        if tx["type"] == "transfer":
            return "transfer", tr_str("transfer", self.lang), "card", t["transferBlue"]
        return (
            f"{tx['type']}_{tx['category_id']}",
            localize_category(tx["category_name"], self.lang),
            tx["category_icon"] or "savings",
            tx["category_color"] or t["textSecondary"],
        )

    def _rebuild(self) -> None:
        old_scroll = self.verticalScrollBar().value()
        t = THEMES.get(self.theme_name, THEMES["light"])

        container = QWidget()
        container.setObjectName("txContainer")
        container.setStyleSheet("#txContainer { background: transparent; }")
        lay = QVBoxLayout(container)
        lay.setContentsMargins(14, 6, 14, 14)
        lay.setSpacing(8)

        if not self._txs:
            empty = QLabel(tr_str("no_records_period", self.lang))
            empty.setAlignment(Qt.AlignCenter)
            empty.setStyleSheet(f"color: {t['textSecondary']}; font-size: 13px; padding: 48px 16px;")
            lay.addWidget(empty)
            lay.addStretch()
        else:
            # Gelirler, giderler, transferler; her grupta toplam tutara göre büyükten küçüğe
            groups: dict[str, dict[str, Any]] = {}
            for tx in self._txs:
                key, name, icon, color = self._group(tx, t)
                g = groups.setdefault(
                    key, {"key": key, "type": tx["type"], "name": name, "icon": icon, "color": color, "total": 0.0, "items": []}
                )
                g["total"] += tx["amount"]
                g["items"].append(tx)
            priority = {"income": 0, "expense": 1, "transfer": 2}
            ordered = sorted(groups.values(), key=lambda g: (priority[g["type"]], -g["total"]))

            for grp in ordered:
                lay.addWidget(self._build_card(grp, t))
            lay.addStretch()

        self._container = container
        self._layout = lay
        self.setWidget(container)
        self.viewport().setStyleSheet("background: transparent;")
        self.verticalScrollBar().setValue(old_scroll)

    def _build_card(self, grp: dict[str, Any], t: dict[str, str]) -> QFrame:
        key = grp["key"]
        expanded = key in self._expanded_keys
        amt_color = {"income": t["incomeGreen"], "transfer": t["transferBlue"]}.get(grp["type"], t["expenseRed"])

        card = QFrame()
        card.setObjectName("txCard")
        # Sabit dikey boyut: yer yetmezse kartlar ezilmez, liste kaydırılır
        card.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        card.setStyleSheet(
            f"QFrame#txCard {{ background-color: {t['bgSurface']}; border: 1px solid {t['divider']}; border-radius: 10px; }}"
            f"QFrame#txRow {{ border-top: 1px solid {t['divider']}; }}"
            f"QFrame#txRow:hover, QFrame#txHeader:hover {{ background-color: {t['pillBg']}; border-radius: 8px; }}"
        )
        card_lay = QVBoxLayout(card)
        card_lay.setContentsMargins(4, 4, 4, 4)
        card_lay.setSpacing(0)

        header = ClickableFrame("txHeader")
        h_lay = QHBoxLayout(header)
        h_lay.setContentsMargins(8, 8, 10, 8)
        h_lay.setSpacing(10)
        h_lay.addWidget(_label("▲" if expanded else "▼", f"color: {t['textSecondary']}; font-size: 9px;"))
        icon = QLabel()
        icon.setPixmap(make_qicon(grp["icon"], grp["color"], 26).pixmap(26, 26))
        h_lay.addWidget(icon)
        h_lay.addWidget(_label(grp["name"], f"font-size: 14px; font-weight: 600; color: {grp['color']};"))
        badge = _label(
            str(len(grp["items"])),
            f"background-color: {t['accentGreen']}; color: #FFFFFF; border-radius: 9px; "
            f"font-size: 10px; font-weight: 700; padding: 0 6px;",
        )
        badge.setFixedHeight(18)
        h_lay.addWidget(badge)
        h_lay.addStretch()
        h_lay.addWidget(_label(format_money(grp["total"], self.currency), f"font-size: 14px; font-weight: 600; color: {amt_color};"))
        header.clicked.connect(lambda k=key: self._toggle_group(k))
        card_lay.addWidget(header)

        if expanded:
            for tx in sorted(grp["items"], key=lambda x: (x["date"], x["id"]), reverse=True):
                card_lay.addWidget(self._build_row(tx, amt_color, t))
        return card

    def _build_row(self, tx: dict[str, Any], amt_color: str, t: dict[str, str]) -> QFrame:
        row = ClickableFrame("txRow")
        r_lay = QHBoxLayout(row)
        r_lay.setContentsMargins(34, 8, 10, 8)
        r_lay.setSpacing(10)
        r_lay.addWidget(_label("●", f"color: {amt_color}; font-size: 9px;"))
        r_lay.addWidget(_label(format_money(tx["amount"], self.currency), f"font-size: 13px; color: {t['textPrimary']};"))

        if tx["type"] == "transfer":
            meta = [f"{localize_account(tx['account_name'], self.lang)} → {localize_account(tx['to_account_name'], self.lang)}"]
        else:
            meta = [localize_account(tx["account_name"], self.lang)]
        if tx["note"]:
            meta.append(tx["note"])
        meta_lbl = _label(" · ".join(m for m in meta if m), f"font-size: 12px; color: {t['textSecondary']};")
        meta_lbl.setMinimumWidth(0)
        r_lay.addWidget(meta_lbl, 1)
        r_lay.addWidget(_label(format_short_date(tx["date"], self.lang), f"font-size: 12px; color: {t['textSecondary']};"))
        row.clicked.connect(lambda item=tx: self.transactionClicked.emit(item))
        return row

    def _toggle_group(self, key: str) -> None:
        self._expanded_keys ^= {key}
        self._rebuild()
