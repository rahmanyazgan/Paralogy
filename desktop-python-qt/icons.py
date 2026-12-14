"""Paralogy Desktop — QPainter tabanlı ince çizgili vektör kategori ikonları."""

from PyQt5.QtCore import QPointF, QRectF, Qt
from PyQt5.QtGui import QColor, QFont, QIcon, QPainter, QPainterPath, QPen, QPixmap

ICON_KEYS = [
    "sports", "home", "entertainment", "restaurant",
    "clothes", "toiletry", "transport", "car",
    "gift", "phone", "health", "pets",
    "food", "taxi", "bills", "salary",
    "deposits", "savings", "cash", "card",
]

PALETTE_COLORS = [
    "#3378D0", "#5C9CE6", "#4BA89C", "#6BB384",
    "#E89D54", "#E5A91A", "#D4AC2B", "#EE7B7B",
    "#E05252", "#F080A8", "#E57A9E", "#9E72B8",
    "#6D7AA8", "#7A8599", "#9B86A8", "#B39DA4",
]


def draw_category_icon(p: QPainter, icon_key: str, rect: QRectF, color: QColor, stroke: float = 1.8) -> None:
    """Belirtilen dikdörtgen içine ince çizgili özgün vektör ikon çizer."""
    p.save()
    p.setRenderHint(QPainter.Antialiasing, True)
    pen = QPen(color, stroke, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.NoBrush)

    x, y, w, h = rect.x(), rect.y(), rect.width(), rect.height()
    cx, cy = x + w / 2, y + h / 2

    if icon_key == "home":
        roof = QPainterPath()
        roof.moveTo(x + w * 0.12, y + h * 0.48)
        roof.lineTo(cx, y + h * 0.14)
        roof.lineTo(x + w * 0.88, y + h * 0.48)
        p.drawPath(roof)
        p.drawRect(QRectF(x + w * 0.22, y + h * 0.46, w * 0.56, h * 0.40))
        p.drawRect(QRectF(cx - w * 0.10, y + h * 0.62, w * 0.20, h * 0.24))

    elif icon_key == "car":
        body = QPainterPath()
        body.moveTo(x + w * 0.12, y + h * 0.68)
        body.lineTo(x + w * 0.16, y + h * 0.48)
        body.lineTo(x + w * 0.30, y + h * 0.30)
        body.lineTo(x + w * 0.70, y + h * 0.30)
        body.lineTo(x + w * 0.84, y + h * 0.48)
        body.lineTo(x + w * 0.88, y + h * 0.68)
        body.closeSubpath()
        p.drawPath(body)
        p.drawLine(QPointF(x + w * 0.16, y + h * 0.50), QPointF(x + w * 0.84, y + h * 0.50))
        p.drawEllipse(QPointF(x + w * 0.28, y + h * 0.70), w * 0.08, w * 0.08)
        p.drawEllipse(QPointF(x + w * 0.72, y + h * 0.70), w * 0.08, w * 0.08)

    elif icon_key == "taxi":
        p.drawRect(QRectF(cx - w * 0.12, y + h * 0.18, w * 0.24, h * 0.12))
        body = QPainterPath()
        body.moveTo(x + w * 0.14, y + h * 0.72)
        body.lineTo(x + w * 0.18, y + h * 0.48)
        body.lineTo(x + w * 0.30, y + h * 0.30)
        body.lineTo(x + w * 0.70, y + h * 0.30)
        body.lineTo(x + w * 0.82, y + h * 0.48)
        body.lineTo(x + w * 0.86, y + h * 0.72)
        body.closeSubpath()
        p.drawPath(body)
        p.drawEllipse(QPointF(x + w * 0.28, y + h * 0.60), w * 0.05, w * 0.05)
        p.drawEllipse(QPointF(x + w * 0.72, y + h * 0.60), w * 0.05, w * 0.05)
        p.drawLine(QPointF(x + w * 0.24, y + h * 0.72), QPointF(x + w * 0.24, y + h * 0.82))
        p.drawLine(QPointF(x + w * 0.76, y + h * 0.72), QPointF(x + w * 0.76, y + h * 0.82))

    elif icon_key == "transport":
        p.drawRoundedRect(QRectF(x + w * 0.22, y + h * 0.16, w * 0.56, h * 0.60), 5, 5)
        p.drawRect(QRectF(x + w * 0.30, y + h * 0.26, w * 0.40, h * 0.22))
        p.drawEllipse(QPointF(x + w * 0.34, y + h * 0.62), w * 0.04, w * 0.04)
        p.drawEllipse(QPointF(x + w * 0.66, y + h * 0.62), w * 0.04, w * 0.04)
        p.drawLine(QPointF(x + w * 0.32, y + h * 0.76), QPointF(x + w * 0.22, y + h * 0.88))
        p.drawLine(QPointF(x + w * 0.68, y + h * 0.76), QPointF(x + w * 0.78, y + h * 0.88))

    elif icon_key == "food":
        p.drawRoundedRect(QRectF(x + w * 0.16, y + h * 0.46, w * 0.68, h * 0.36), 4, 4)
        p.drawLine(QPointF(x + w * 0.26, y + h * 0.46), QPointF(x + w * 0.38, y + h * 0.22))
        p.drawLine(QPointF(x + w * 0.74, y + h * 0.46), QPointF(x + w * 0.62, y + h * 0.22))
        p.drawLine(QPointF(x + w * 0.36, y + h * 0.56), QPointF(x + w * 0.36, y + h * 0.72))
        p.drawLine(QPointF(cx, y + h * 0.56), QPointF(cx, y + h * 0.72))
        p.drawLine(QPointF(x + w * 0.64, y + h * 0.56), QPointF(x + w * 0.64, y + h * 0.72))

    elif icon_key == "restaurant":
        p.drawLine(QPointF(x + w * 0.34, y + h * 0.18), QPointF(x + w * 0.34, y + h * 0.84))
        p.drawLine(QPointF(x + w * 0.26, y + h * 0.18), QPointF(x + w * 0.26, y + h * 0.42))
        p.drawLine(QPointF(x + w * 0.42, y + h * 0.18), QPointF(x + w * 0.42, y + h * 0.42))
        p.drawLine(QPointF(x + w * 0.26, y + h * 0.42), QPointF(x + w * 0.42, y + h * 0.42))
        p.drawLine(QPointF(x + w * 0.66, y + h * 0.18), QPointF(x + w * 0.66, y + h * 0.84))
        p.drawArc(QRectF(x + w * 0.56, y + h * 0.18, w * 0.20, h * 0.36), -90 * 16, 180 * 16)

    elif icon_key == "health":
        # Termometre (resimdeki gibi çapraz derece)
        therm = QPainterPath()
        therm.moveTo(x + w * 0.66, y + h * 0.18)
        therm.lineTo(x + w * 0.82, y + h * 0.34)
        therm.lineTo(x + w * 0.38, y + h * 0.78)
        therm.lineTo(x + w * 0.22, y + h * 0.62)
        therm.closeSubpath()
        p.drawPath(therm)
        p.drawEllipse(QPointF(x + w * 0.26, y + h * 0.74), w * 0.10, h * 0.10)
        p.drawLine(QPointF(x + w * 0.32, y + h * 0.68), QPointF(x + w * 0.66, y + h * 0.34))

    elif icon_key == "sports":
        # Koşan sporcu + top
        p.drawEllipse(QPointF(x + w * 0.54, y + h * 0.20), w * 0.08, h * 0.08)
        p.drawLine(QPointF(x + w * 0.48, y + h * 0.32), QPointF(x + w * 0.38, y + h * 0.56))
        p.drawLine(QPointF(x + w * 0.24, y + h * 0.38), QPointF(x + w * 0.72, y + h * 0.36))
        p.drawLine(QPointF(x + w * 0.38, y + h * 0.56), QPointF(x + w * 0.26, y + h * 0.82))
        p.drawLine(QPointF(x + w * 0.38, y + h * 0.56), QPointF(x + w * 0.54, y + h * 0.72))
        p.drawEllipse(QPointF(x + w * 0.68, y + h * 0.78), w * 0.07, h * 0.07)

    elif icon_key == "entertainment":
        # Kokteyl kadehi + limon dilimi
        p.drawEllipse(QPointF(x + w * 0.26, y + h * 0.24), w * 0.10, h * 0.10)
        p.drawLine(QPointF(x + w * 0.24, y + h * 0.28), QPointF(x + w * 0.80, y + h * 0.28))
        p.drawLine(QPointF(x + w * 0.24, y + h * 0.28), QPointF(x + w * 0.52, y + h * 0.58))
        p.drawLine(QPointF(x + w * 0.80, y + h * 0.28), QPointF(x + w * 0.52, y + h * 0.58))
        p.drawLine(QPointF(x + w * 0.52, y + h * 0.58), QPointF(x + w * 0.52, y + h * 0.82))
        p.drawLine(QPointF(x + w * 0.36, y + h * 0.82), QPointF(x + w * 0.68, y + h * 0.82))

    elif icon_key == "clothes":
        shirt = QPainterPath()
        shirt.moveTo(x + w * 0.34, y + h * 0.20)
        shirt.lineTo(x + w * 0.14, y + h * 0.34)
        shirt.lineTo(x + w * 0.24, y + h * 0.48)
        shirt.lineTo(x + w * 0.30, y + h * 0.42)
        shirt.lineTo(x + w * 0.30, y + h * 0.82)
        shirt.lineTo(x + w * 0.70, y + h * 0.82)
        shirt.lineTo(x + w * 0.70, y + h * 0.42)
        shirt.lineTo(x + w * 0.76, y + h * 0.48)
        shirt.lineTo(x + w * 0.86, y + h * 0.34)
        shirt.lineTo(x + w * 0.66, y + h * 0.20)
        shirt.quadTo(cx, y + h * 0.32, x + w * 0.34, y + h * 0.20)
        p.drawPath(shirt)

    elif icon_key == "toiletry":
        p.drawLine(QPointF(x + w * 0.30, y + h * 0.20), QPointF(x + w * 0.30, y + h * 0.84))
        p.drawRect(QRectF(x + w * 0.22, y + h * 0.20, w * 0.14, h * 0.16))
        p.drawRect(QRectF(x + w * 0.54, y + h * 0.26, w * 0.24, h * 0.48))
        p.drawRect(QRectF(x + w * 0.60, y + h * 0.74, w * 0.12, h * 0.10))

    elif icon_key == "gift":
        p.drawRect(QRectF(x + w * 0.18, y + h * 0.38, w * 0.64, h * 0.44))
        p.drawLine(QPointF(cx, y + h * 0.38), QPointF(cx, y + h * 0.82))
        p.drawLine(QPointF(x + w * 0.18, y + h * 0.54), QPointF(x + w * 0.82, y + h * 0.54))
        p.drawEllipse(QPointF(cx - w * 0.12, y + h * 0.28), w * 0.10, h * 0.08)
        p.drawEllipse(QPointF(cx + w * 0.12, y + h * 0.28), w * 0.10, h * 0.08)

    elif icon_key == "phone":
        # Klasik telefon ahizesi
        handset = QPainterPath()
        handset.moveTo(x + w * 0.26, y + h * 0.20)
        handset.quadTo(x + w * 0.16, y + h * 0.48, x + w * 0.52, y + h * 0.78)
        handset.quadTo(x + w * 0.72, y + h * 0.88, x + w * 0.82, y + h * 0.72)
        handset.lineTo(x + w * 0.68, y + h * 0.58)
        handset.lineTo(x + w * 0.58, y + h * 0.66)
        handset.quadTo(x + w * 0.38, y + h * 0.52, x + w * 0.36, y + h * 0.42)
        handset.lineTo(x + w * 0.44, y + h * 0.32)
        handset.closeSubpath()
        p.drawPath(handset)

    elif icon_key == "pets":
        # Kedi silueti (resimdeki gibi)
        cat = QPainterPath()
        cat.moveTo(x + w * 0.30, y + h * 0.82)
        cat.lineTo(x + w * 0.30, y + h * 0.50)
        cat.quadTo(x + w * 0.20, y + h * 0.24, x + w * 0.36, y + h * 0.20)
        cat.moveTo(x + w * 0.30, y + h * 0.50)
        cat.lineTo(x + w * 0.56, y + h * 0.50)
        cat.lineTo(x + w * 0.60, y + h * 0.36)
        cat.lineTo(x + w * 0.66, y + h * 0.44)
        cat.lineTo(x + w * 0.74, y + h * 0.36)
        cat.lineTo(x + w * 0.76, y + h * 0.52)
        cat.lineTo(x + w * 0.68, y + h * 0.60)
        cat.lineTo(x + w * 0.66, y + h * 0.82)
        p.drawPath(cat)
        p.drawLine(QPointF(x + w * 0.42, y + h * 0.62), QPointF(x + w * 0.42, y + h * 0.82))
        p.drawLine(QPointF(x + w * 0.56, y + h * 0.62), QPointF(x + w * 0.56, y + h * 0.82))

    elif icon_key == "bills":
        # Fiyat etiketi ($) — resimdeki Faturalar ikonu
        tag = QPainterPath()
        tag.moveTo(x + w * 0.52, y + h * 0.18)
        tag.lineTo(x + w * 0.82, y + h * 0.18)
        tag.lineTo(x + w * 0.82, y + h * 0.48)
        tag.lineTo(x + w * 0.46, y + h * 0.84)
        tag.lineTo(x + w * 0.16, y + h * 0.54)
        tag.closeSubpath()
        p.drawPath(tag)
        p.drawEllipse(QPointF(x + w * 0.70, y + h * 0.30), w * 0.04, h * 0.04)
        f = QFont("Segoe UI", max(8, int(h * 0.28)), QFont.Bold)
        p.setFont(f)
        p.drawText(QRectF(x + w * 0.28, y + h * 0.36, w * 0.40, h * 0.36), Qt.AlignCenter, "$")

    elif icon_key == "salary":
        # Üst üste madeni paralar (1)
        p.drawEllipse(QPointF(x + w * 0.42, cy), w * 0.24, h * 0.24)
        p.drawArc(QRectF(x + w * 0.32, cy - h * 0.24, w * 0.48, h * 0.48), -70 * 16, 140 * 16)
        p.drawArc(QRectF(x + w * 0.42, cy - h * 0.24, w * 0.48, h * 0.48), -70 * 16, 140 * 16)
        f = QFont("Segoe UI", max(8, int(h * 0.26)), QFont.Bold)
        p.setFont(f)
        p.drawText(QRectF(x + w * 0.24, cy - h * 0.20, w * 0.36, h * 0.40), Qt.AlignCenter, "1")

    elif icon_key in ("deposits", "bonus"):
        # Para kesesi ($) — Mevduatlar ikonu
        p.drawEllipse(QPointF(cx, y + h * 0.60), w * 0.28, h * 0.24)
        tie = QPainterPath()
        tie.moveTo(x + w * 0.38, y + h * 0.36)
        tie.lineTo(x + w * 0.62, y + h * 0.36)
        tie.lineTo(x + w * 0.56, y + h * 0.22)
        tie.lineTo(x + w * 0.44, y + h * 0.22)
        tie.closeSubpath()
        p.drawPath(tie)
        f = QFont("Segoe UI", max(8, int(h * 0.26)), QFont.Bold)
        p.setFont(f)
        p.drawText(QRectF(x + w * 0.32, y + h * 0.42, w * 0.36, h * 0.36), Qt.AlignCenter, "$")

    elif icon_key == "savings":
        # Kumbara (Tasarruf ikonu)
        p.drawEllipse(QPointF(cx, y + h * 0.56), w * 0.28, h * 0.22)
        p.drawRect(QRectF(x + w * 0.76, y + h * 0.50, w * 0.08, h * 0.12))
        p.drawLine(QPointF(x + w * 0.36, y + h * 0.76), QPointF(x + w * 0.36, y + h * 0.84))
        p.drawLine(QPointF(x + w * 0.64, y + h * 0.76), QPointF(x + w * 0.64, y + h * 0.84))
        p.drawLine(QPointF(x + w * 0.42, y + h * 0.38), QPointF(x + w * 0.58, y + h * 0.38))
        p.drawArc(QRectF(x + w * 0.14, y + h * 0.44, w * 0.12, h * 0.14), 60 * 16, 220 * 16)

    elif icon_key == "cash":
        p.drawRoundedRect(QRectF(x + w * 0.14, y + h * 0.28, w * 0.72, h * 0.44), 4, 4)
        p.drawEllipse(QPointF(cx, cy), w * 0.12, h * 0.12)

    else:  # card
        p.drawRoundedRect(QRectF(x + w * 0.14, y + h * 0.26, w * 0.72, h * 0.48), 4, 4)
        p.drawLine(QPointF(x + w * 0.14, y + h * 0.42), QPointF(x + w * 0.86, y + h * 0.42))

    p.restore()


def make_qicon(icon_key: str, color_hex: str, size: int = 28) -> QIcon:
    pix = QPixmap(size, size)
    pix.fill(Qt.transparent)
    p = QPainter(pix)
    draw_category_icon(p, icon_key, QRectF(2, 2, size - 4, size - 4), QColor(color_hex), stroke=1.8)
    p.end()
    return QIcon(pix)
