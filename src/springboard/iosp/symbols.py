"""System symbols (status bar, Control Center, lock screen), unit square."""
from __future__ import annotations

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath

from .figures import dot, stroke


def wifi(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.075)
    for r in (0.20, 0.36, 0.52):
        p.drawArc(QRectF(0.5 - r, 0.80 - r, 2 * r, 2 * r), 45 * 16, 90 * 16)
    dot(p, 0.5, 0.74, 0.055, c)


def bluetooth(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.075)
    p.drawLine(QPointF(0.50, 0.14), QPointF(0.50, 0.86))
    p.drawLine(QPointF(0.50, 0.14), QPointF(0.72, 0.32))
    p.drawLine(QPointF(0.72, 0.32), QPointF(0.30, 0.68))
    p.drawLine(QPointF(0.30, 0.32), QPointF(0.72, 0.68))
    p.drawLine(QPointF(0.72, 0.68), QPointF(0.50, 0.86))


def airplane(p: QPainter, c: QColor) -> None:
    path = QPainterPath()
    path.moveTo(0.50, 0.10)
    path.lineTo(0.58, 0.40)
    path.lineTo(0.88, 0.57)
    path.lineTo(0.88, 0.67)
    path.lineTo(0.56, 0.59)
    path.lineTo(0.54, 0.78)
    path.lineTo(0.68, 0.88)
    path.lineTo(0.68, 0.93)
    path.lineTo(0.50, 0.87)
    path.lineTo(0.32, 0.93)
    path.lineTo(0.32, 0.88)
    path.lineTo(0.46, 0.78)
    path.lineTo(0.44, 0.59)
    path.lineTo(0.12, 0.67)
    path.lineTo(0.12, 0.57)
    path.lineTo(0.42, 0.40)
    path.closeSubpath()
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(c)
    p.drawPath(path)


def moon(p: QPainter, c: QColor) -> None:
    outer = QPainterPath()
    outer.addEllipse(QPointF(0.50, 0.50), 0.30, 0.30)
    inner = QPainterPath()
    inner.addEllipse(QPointF(0.63, 0.40), 0.29, 0.29)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(c)
    p.drawPath(outer.subtracted(inner))


def flashlight(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.07)
    p.drawRoundedRect(QRectF(0.36, 0.12, 0.28, 0.24), 0.07, 0.07)
    path = QPainterPath()
    path.moveTo(0.39, 0.38)
    path.lineTo(0.61, 0.38)
    path.lineTo(0.69, 0.84)
    path.lineTo(0.31, 0.84)
    path.closeSubpath()
    p.drawPath(path)


def lock(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.075)
    p.drawArc(QRectF(0.31, 0.16, 0.38, 0.38), 0, 180 * 16)
    p.drawRoundedRect(QRectF(0.25, 0.44, 0.50, 0.40), 0.09, 0.09)


def chevron_up(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.09)
    p.drawLine(QPointF(0.28, 0.62), QPointF(0.50, 0.38))
    p.drawLine(QPointF(0.50, 0.38), QPointF(0.72, 0.62))


def check(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.10)
    p.drawLine(QPointF(0.26, 0.52), QPointF(0.44, 0.71))
    p.drawLine(QPointF(0.44, 0.71), QPointF(0.75, 0.31))


def speaker(p: QPainter, c: QColor) -> None:
    path = QPainterPath()
    path.moveTo(0.18, 0.40)
    path.lineTo(0.34, 0.40)
    path.lineTo(0.52, 0.24)
    path.lineTo(0.52, 0.76)
    path.lineTo(0.34, 0.60)
    path.lineTo(0.18, 0.60)
    path.closeSubpath()
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(c)
    p.drawPath(path)
    stroke(p, c, 0.065)
    p.drawArc(QRectF(0.50, 0.32, 0.26, 0.36), -70 * 16, 140 * 16)
    p.drawArc(QRectF(0.46, 0.22, 0.40, 0.56), -70 * 16, 140 * 16)


def calendar(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.065)
    p.drawRoundedRect(QRectF(0.19, 0.22, 0.62, 0.58), 0.09, 0.09)
    p.drawLine(QPointF(0.19, 0.40), QPointF(0.81, 0.40))
    for i in range(3):
        x = 0.32 + i * 0.18
        p.drawLine(QPointF(x, 0.52), QPointF(x, 0.66))


def timer(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.065)
    p.drawLine(QPointF(0.36, 0.14), QPointF(0.64, 0.14))
    p.drawLine(QPointF(0.50, 0.14), QPointF(0.50, 0.22))
    p.drawEllipse(QPointF(0.50, 0.58), 0.28, 0.28)
    p.drawLine(QPointF(0.50, 0.58), QPointF(0.50, 0.40))


def battery(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.06)
    p.drawRoundedRect(QRectF(0.10, 0.34, 0.68, 0.32), 0.08, 0.08)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(c)
    p.drawRoundedRect(QRectF(0.81, 0.43, 0.08, 0.14), 0.03, 0.03)
    p.drawRoundedRect(QRectF(0.17, 0.40, 0.40, 0.20), 0.05, 0.05)


def chevron_right(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.085)
    p.drawLine(QPointF(0.40, 0.26), QPointF(0.62, 0.50))
    p.drawLine(QPointF(0.62, 0.50), QPointF(0.40, 0.74))


def chevron_left(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.085)
    p.drawLine(QPointF(0.60, 0.26), QPointF(0.38, 0.50))
    p.drawLine(QPointF(0.38, 0.50), QPointF(0.60, 0.74))


def chevron_down(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.085)
    p.drawLine(QPointF(0.26, 0.40), QPointF(0.50, 0.62))
    p.drawLine(QPointF(0.50, 0.62), QPointF(0.74, 0.40))


def search(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.075)
    p.drawEllipse(QPointF(0.44, 0.44), 0.20, 0.20)
    p.drawLine(QPointF(0.60, 0.60), QPointF(0.78, 0.78))


def plus(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.09)
    p.drawLine(QPointF(0.5, 0.22), QPointF(0.5, 0.78))
    p.drawLine(QPointF(0.22, 0.5), QPointF(0.78, 0.5))


def xmark(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.09)
    p.drawLine(QPointF(0.28, 0.28), QPointF(0.72, 0.72))
    p.drawLine(QPointF(0.72, 0.28), QPointF(0.28, 0.72))


def arrow_left(p: QPainter, c: QColor) -> None:
    stroke(p, c, 0.08)
    p.drawLine(QPointF(0.74, 0.50), QPointF(0.26, 0.50))
    p.drawLine(QPointF(0.26, 0.50), QPointF(0.46, 0.30))
    p.drawLine(QPointF(0.26, 0.50), QPointF(0.46, 0.70))


def ellipsis(p: QPainter, c: QColor) -> None:
    for x in (0.26, 0.50, 0.74):
        dot(p, x, 0.50, 0.055, c)


SYMBOLS = {
    "chevron_right": chevron_right, "chevron_left": chevron_left,
    "chevron_down": chevron_down, "search": search, "plus": plus,
    "xmark": xmark, "arrow_left": arrow_left, "ellipsis": ellipsis,
    "wifi": wifi, "bluetooth": bluetooth, "airplane": airplane,
    "moon": moon, "flashlight": flashlight, "lock": lock,
    "chevron_up": chevron_up, "check": check, "speaker": speaker,
    "calendar": calendar, "timer": timer, "battery": battery,
    "sun": None,  # filled in by icons.GLYPHS from figures.weather
}
