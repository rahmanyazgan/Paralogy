"""Paralogy Desktop — Etkileşimli Donut Grafik + Bütçe Halkası + 16 Çevre Kategori İkonu."""

from __future__ import annotations

import math
from typing import Any

from PyQt5.QtCore import QPointF, QRectF, Qt, pyqtSignal
from PyQt5.QtGui import QColor, QFont, QFontMetrics, QPainter, QPen
from PyQt5.QtWidgets import QToolTip, QWidget

from icons import draw_category_icon
from theme import THEMES, format_money, localize_category, tr_str

SLOT_POSITIONS = [
    (0.12, 0.09), (0.37, 0.09), (0.63, 0.09), (0.88, 0.09),  # üst  →
    (0.92, 0.28), (0.92, 0.43), (0.92, 0.57), (0.92, 0.72),  # sağ  ↓
    (0.88, 0.91), (0.63, 0.91), (0.37, 0.91), (0.12, 0.91),  # alt  ←
    (0.08, 0.72), (0.08, 0.57), (0.08, 0.43), (0.08, 0.28),  # sol  ↑
]
START_ANGLE = 135.0


class DonutDashboardWidget(QWidget):
    categoryClicked = pyqtSignal(int)

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setMouseTracking(True)
        self.setMinimumSize(360, 400)
        self.theme_name = "light"
        self.currency = "TRY"
        self.lang = "tr"
        self.total_income = 0.0
        self.total_expense = 0.0
        self.budget_amount = 0.0
        self.all_categories: list[dict[str, Any]] = []
        self.expense_by_cat: dict[int, float] = {}
        self._hit_rects: list[tuple[QRectF, dict[str, Any]]] = []
        self._hovered_cat_id: int | None = None

    @property
    def slot_categories(self) -> list[dict[str, Any]]:
        return self.all_categories[: len(SLOT_POSITIONS)]

    def set_data(
        self,
        categories: list[dict[str, Any]],
        expense_by_cat: dict[int, float],
        total_income: float,
        total_expense: float,
        currency: str,
        theme_name: str,
        budget_amount: float = 0.0,
        lang: str = "tr",
    ) -> None:
        self.all_categories = categories
        self.expense_by_cat = expense_by_cat
        self.total_income = total_income
        self.total_expense = total_expense
        self.currency = currency
        self.theme_name = theme_name
        self.budget_amount = budget_amount
        self.lang = lang
        self.update()

    def _slot_center(self, idx: int) -> QPointF:
        nx, ny = SLOT_POSITIONS[idx]
        return QPointF(nx * self.width(), ny * self.height())

    def _slices(self, t: dict[str, str]) -> list[tuple[int | None, QColor, float]]:
        if self.total_expense <= 0:
            return []
        result: list[tuple[int | None, QColor, float]] = []
        covered = 0.0
        for idx, cat in enumerate(self.all_categories):
            val = self.expense_by_cat.get(cat["id"], 0.0)
            if val > 0:
                covered += val
                slot = idx if idx < len(SLOT_POSITIONS) else None
                result.append((slot, QColor(cat["color_hex"]), val / self.total_expense))
        rest = self.total_expense - covered
        if rest > 0.005:
            result.append((None, QColor(t["textSecondary"]), rest / self.total_expense))
        return result

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        t = THEMES.get(self.theme_name, THEMES["light"])

        w, h = self.width(), self.height()
        cx, cy = w / 2.0, h / 2.0
        outer_r = min(w, h) * 0.265
        ring_w = max(24.0, outer_r * 0.34)
        inner_r = outer_r - ring_w
        arc_r = outer_r - ring_w / 2
        donut_rect = QRectF(cx - arc_r, cy - arc_r, arc_r * 2, arc_r * 2)

        slices = self._slices(t)
        if not slices:
            p.setPen(QPen(QColor(t["emptyRing"]), ring_w, Qt.SolidLine, Qt.FlatCap))
            p.drawEllipse(donut_rect)
        else:
            start = START_ANGLE
            link_offset = outer_r + (10 if self.budget_amount > 0 else 3)
            for slot, color, ratio in slices:
                span = -ratio * 360.0
                if slot is not None:
                    mid = math.radians(start + span / 2.0)
                    edge = QPointF(cx + math.cos(mid) * link_offset, cy - math.sin(mid) * link_offset)
                    target = self._slot_center(slot)
                    dx, dy = target.x() - edge.x(), target.y() - edge.y()
                    dist = math.hypot(dx, dy)
                    if dist > 30:
                        line = QColor(color)
                        line.setAlpha(155)
                        p.setPen(QPen(line, 1.2))
                        p.drawLine(edge, QPointF(target.x() - dx / dist * 26, target.y() - dy / dist * 26))
                p.setPen(QPen(color, ring_w, Qt.SolidLine, Qt.FlatCap))
                p.drawArc(donut_rect, int(start * 16), int(span * 16))
                start += span

        # Bütçe modu aktifse dış bütçe ilerleme halkası
        if self.budget_amount > 0:
            b_r = outer_r + 5
            b_rect = QRectF(cx - b_r, cy - b_r, b_r * 2, b_r * 2)
            p.setPen(QPen(QColor(t["emptyRing"]), 4.0, Qt.SolidLine, Qt.RoundCap))
            p.drawEllipse(b_rect)
            ratio = min(1.0, self.total_expense / self.budget_amount)
            over = self.total_expense > self.budget_amount
            b_color = QColor(t["expenseRed"] if over else t["accentGreen"])
            p.setPen(QPen(b_color, 4.5, Qt.SolidLine, Qt.RoundCap))
            p.drawArc(b_rect, 90 * 16, int(-ratio * 360 * 16))

        # Merkez: dönem geliri, gideri ve varsa kalan bütçe
        font = QFont("Segoe UI", max(10, int(inner_r * 0.19)), QFont.DemiBold)
        p.setFont(font)
        box_w = (inner_r - 6) * 2
        if self.budget_amount > 0:
            p.setPen(QColor(t["incomeGreen"]))
            p.drawText(QRectF(cx - box_w / 2, cy - inner_r * 0.56, box_w, inner_r * 0.36),
                       Qt.AlignHCenter | Qt.AlignBottom, format_money(self.total_income, self.currency))
            p.setPen(QColor(t["expenseRed"]))
            p.drawText(QRectF(cx - box_w / 2, cy - inner_r * 0.16, box_w, inner_r * 0.36),
                       Qt.AlignHCenter | Qt.AlignVCenter, format_money(self.total_expense, self.currency))
            rem = self.budget_amount - self.total_expense
            b_font = QFont("Segoe UI", max(8, int(inner_r * 0.13)), QFont.Medium)
            p.setFont(b_font)
            p.setPen(QColor(t["expenseRed"] if rem < 0 else t["textSecondary"]))
            p.drawText(QRectF(cx - box_w / 2, cy + inner_r * 0.22, box_w, inner_r * 0.32),
                       Qt.AlignHCenter | Qt.AlignTop, f"{tr_str('budget', self.lang)}: {format_money(rem, self.currency)}")
        else:
            p.setPen(QColor(t["incomeGreen"]))
            p.drawText(QRectF(cx - box_w / 2, cy - inner_r * 0.45, box_w, inner_r * 0.42),
                       Qt.AlignHCenter | Qt.AlignBottom, format_money(self.total_income, self.currency))
            p.setPen(QColor(t["expenseRed"]))
            p.drawText(QRectF(cx - box_w / 2, cy + 3, box_w, inner_r * 0.42),
                       Qt.AlignHCenter | Qt.AlignTop, format_money(self.total_expense, self.currency))

        # Çevre ikonları
        self._hit_rects.clear()
        icon_size = max(26.0, min(36.0, min(w, h) * 0.08))
        pct_font = QFont("Segoe UI", 9, QFont.DemiBold)
        name_font = QFont("Segoe UI", 8)
        for idx, cat in enumerate(self.slot_categories):
            pt = self._slot_center(idx)
            icon_rect = QRectF(pt.x() - icon_size / 2, pt.y() - icon_size / 2 - 7, icon_size, icon_size)
            hit_rect = icon_rect.adjusted(-14, -6, 14, 22)
            self._hit_rects.append((hit_rect, cat))

            if self._hovered_cat_id == cat["id"]:
                bg = QColor(cat["color_hex"])
                bg.setAlpha(35)
                p.setPen(Qt.NoPen)
                p.setBrush(bg)
                p.drawRoundedRect(hit_rect, 10, 10)

            draw_category_icon(p, cat["icon"], icon_rect, QColor(cat["color_hex"]), stroke=1.9)

            val = self.expense_by_cat.get(cat["id"], 0.0)
            if self.total_expense > 0 and val > 0:
                p.setFont(pct_font)
                p.setPen(QColor(t["textPrimary"]))
                label = f"{round(val / self.total_expense * 100)}%"
            else:
                p.setFont(name_font)
                p.setPen(QColor(t["textSecondary"]))
                disp_name = localize_category(cat["name"], self.lang)
                label = QFontMetrics(name_font).elidedText(disp_name, Qt.ElideRight, 76)
            text_x = min(max(pt.x() - 40, 0.0), w - 80.0)
            p.drawText(QRectF(text_x, icon_rect.bottom() + 2, 80, 16), Qt.AlignCenter, label)
        p.end()

    def _cat_at(self, pos) -> dict[str, Any] | None:
        return next((cat for rect, cat in self._hit_rects if rect.contains(pos)), None)

    def mouseMoveEvent(self, event) -> None:
        cat = self._cat_at(event.pos())
        new_id = cat["id"] if cat else None
        if new_id != self._hovered_cat_id:
            self._hovered_cat_id = new_id
            self.setCursor(Qt.PointingHandCursor if cat else Qt.ArrowCursor)
            self.update()
        if cat:
            val = self.expense_by_cat.get(cat["id"], 0.0)
            disp_name = localize_category(cat["name"], self.lang)
            QToolTip.showText(event.globalPos(), f"{disp_name}: {format_money(val, self.currency)}\n{tr_str('tip_quick_expense', self.lang)}", self)
        else:
            QToolTip.hideText()

    def leaveEvent(self, event) -> None:
        if self._hovered_cat_id is not None:
            self._hovered_cat_id = None
            self.update()

    def mousePressEvent(self, event) -> None:
        cat = self._cat_at(event.pos()) if event.button() == Qt.LeftButton else None
        if cat:
            self.categoryClicked.emit(cat["id"])
