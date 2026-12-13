"""Vector glyphs for app icons, drawn in a unit square (0..1)."""
from __future__ import annotations

import math

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen


def stroke(p: QPainter, color: QColor, width: float = 0.075) -> None:
    pen = QPen(color)
    pen.setWidthF(width)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)


def dot(p: QPainter, x: float, y: float, r: float, color: QColor) -> None:
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(color)
    p.drawEllipse(QPointF(x, y), r, r)


def gear(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.115)
    p.drawEllipse(QPointF(0.5, 0.5), 0.22, 0.22)
    stroke(p, c, 0.085)
    for i in range(8):
        a = i * math.pi / 4
        p.drawLine(QPointF(0.5 + 0.27 * math.cos(a), 0.5 + 0.27 * math.sin(a)),
                   QPointF(0.5 + 0.40 * math.cos(a), 0.5 + 0.40 * math.sin(a)))


def compass(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.065)
    p.drawEllipse(QPointF(0.5, 0.5), 0.30, 0.30)
    path = QPainterPath()
    path.moveTo(0.5, 0.17)
    path.lineTo(0.63, 0.5)
    path.lineTo(0.5, 0.83)
    path.lineTo(0.37, 0.5)
    path.closeSubpath()
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(c)
    p.drawPath(path)


def calculator(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.055)
    p.drawRoundedRect(QRectF(0.26, 0.14, 0.48, 0.72), 0.10, 0.10)
    p.drawLine(QPointF(0.26, 0.34), QPointF(0.74, 0.34))
    for row in range(2):
        for col in range(3):
            dot(p, 0.36 + col * 0.14, 0.47 + row * 0.17, 0.033, c)


def folder(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.065)
    path = QPainterPath()
    path.moveTo(0.17, 0.76)
    path.lineTo(0.17, 0.28)
    path.lineTo(0.41, 0.28)
    path.lineTo(0.48, 0.37)
    path.lineTo(0.83, 0.37)
    path.lineTo(0.83, 0.76)
    path.closeSubpath()
    p.drawPath(path)


def message(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.065)
    p.drawRoundedRect(QRectF(0.15, 0.22, 0.70, 0.44), 0.17, 0.17)
    path = QPainterPath()
    path.moveTo(0.32, 0.64)
    path.lineTo(0.29, 0.82)
    path.lineTo(0.48, 0.64)
    p.drawPath(path)


def phone(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.11)
    path = QPainterPath()
    path.moveTo(0.30, 0.20)
    path.lineTo(0.42, 0.36)
    path.lineTo(0.33, 0.48)
    path.cubicTo(0.42, 0.62, 0.52, 0.68, 0.64, 0.72)
    path.lineTo(0.71, 0.60)
    path.lineTo(0.84, 0.70)
    path.cubicTo(0.80, 0.80, 0.62, 0.80, 0.46, 0.72)
    path.cubicTo(0.30, 0.62, 0.18, 0.44, 0.20, 0.24)
    path.closeSubpath()
    p.drawPath(path)


def camera(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.06)
    p.drawRoundedRect(QRectF(0.13, 0.31, 0.74, 0.42), 0.10, 0.10)
    p.drawEllipse(QPointF(0.5, 0.52), 0.13, 0.13)
    p.drawRoundedRect(QRectF(0.37, 0.22, 0.26, 0.10), 0.04, 0.04)


def photos(p: QPainter, c: QColor) -> None:
    for i in range(8):
        a = i * math.pi / 4
        col = QColor(c)
        col.setAlpha(160 + (i % 2) * 70)
        dot(p, 0.5 + 0.15 * math.cos(a), 0.5 + 0.15 * math.sin(a), 0.14, col)
    dot(p, 0.5, 0.5, 0.07, c)


def music(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.07)
    p.drawLine(QPointF(0.60, 0.20), QPointF(0.60, 0.66))
    p.drawLine(QPointF(0.60, 0.20), QPointF(0.82, 0.15))
    p.drawLine(QPointF(0.82, 0.15), QPointF(0.82, 0.44))
    p.setBrush(c)
    p.setPen(Qt.PenStyle.NoPen)
    p.drawEllipse(QPointF(0.51, 0.68), 0.10, 0.08)
    p.drawEllipse(QPointF(0.73, 0.63), 0.10, 0.08)


def mail(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.06)
    p.drawRoundedRect(QRectF(0.14, 0.28, 0.72, 0.44), 0.09, 0.09)
    p.drawLine(QPointF(0.17, 0.31), QPointF(0.5, 0.55))
    p.drawLine(QPointF(0.5, 0.55), QPointF(0.83, 0.31))


def clock(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.065)
    p.drawEllipse(QPointF(0.5, 0.5), 0.30, 0.30)
    p.drawLine(QPointF(0.5, 0.5), QPointF(0.5, 0.27))
    p.drawLine(QPointF(0.5, 0.5), QPointF(0.69, 0.60))


def maps(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.065)
    p.drawEllipse(QPointF(0.5, 0.40), 0.19, 0.19)
    path = QPainterPath()
    path.moveTo(0.35, 0.53)
    path.lineTo(0.65, 0.53)
    path.lineTo(0.5, 0.84)
    path.closeSubpath()
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(c)
    p.drawPath(path)


def notes(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.06)
    p.drawRoundedRect(QRectF(0.20, 0.16, 0.60, 0.68), 0.08, 0.08)
    for i in range(3):
        y = 0.35 + i * 0.16
        p.drawLine(QPointF(0.30, y), QPointF(0.70 - i * 0.10, y))


def terminal(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.07)
    p.drawLine(QPointF(0.30, 0.34), QPointF(0.45, 0.50))
    p.drawLine(QPointF(0.45, 0.50), QPointF(0.30, 0.66))
    p.drawLine(QPointF(0.53, 0.66), QPointF(0.73, 0.66))


def weather(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.065)
    p.drawEllipse(QPointF(0.5, 0.5), 0.15, 0.15)
    for i in range(8):
        a = i * math.pi / 4
        p.drawLine(QPointF(0.5 + 0.24 * math.cos(a), 0.5 + 0.24 * math.sin(a)),
                   QPointF(0.5 + 0.35 * math.cos(a), 0.5 + 0.35 * math.sin(a)))


def appstore(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.075)
    p.drawLine(QPointF(0.30, 0.76), QPointF(0.50, 0.26))
    p.drawLine(QPointF(0.50, 0.26), QPointF(0.70, 0.76))
    p.drawLine(QPointF(0.38, 0.60), QPointF(0.62, 0.60))


def health(p: QPainter, c: QColor) -> None:
    path = QPainterPath()
    path.moveTo(0.5, 0.80)
    path.cubicTo(0.14, 0.56, 0.20, 0.26, 0.37, 0.26)
    path.cubicTo(0.45, 0.26, 0.50, 0.32, 0.50, 0.37)
    path.cubicTo(0.50, 0.32, 0.55, 0.26, 0.63, 0.26)
    path.cubicTo(0.80, 0.26, 0.86, 0.56, 0.5, 0.80)
    path.closeSubpath()
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(c)
    p.drawPath(path)


def reminders(p: QPainter, c: QColor) -> None:
    for i in range(3):
        y = 0.31 + i * 0.19
        dot(p, 0.27, y, 0.045, c)
        stroke(p, c, 0.055)
        p.drawLine(QPointF(0.39, y), QPointF(0.73, y))


def wallet(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.06)
    p.drawRoundedRect(QRectF(0.15, 0.32, 0.70, 0.40), 0.09, 0.09)
    p.drawRoundedRect(QRectF(0.22, 0.22, 0.56, 0.11), 0.05, 0.05)
    dot(p, 0.70, 0.52, 0.045, c)


def tv(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.06)
    p.drawRoundedRect(QRectF(0.14, 0.24, 0.72, 0.48), 0.09, 0.09)
    p.drawLine(QPointF(0.40, 0.83), QPointF(0.60, 0.83))
    p.drawLine(QPointF(0.40, 0.72), QPointF(0.40, 0.83))
    p.drawLine(QPointF(0.60, 0.72), QPointF(0.60, 0.83))


FIGURES = {
    "gear": gear, "compass": compass, "calculator": calculator,
    "folder": folder, "message": message, "phone": phone, "camera": camera,
    "photos": photos, "music": music, "mail": mail, "clock": clock,
    "maps": maps, "notes": notes, "terminal": terminal, "weather": weather,
    "appstore": appstore, "health": health, "reminders": reminders,
    "wallet": wallet, "tv": tv,
}
