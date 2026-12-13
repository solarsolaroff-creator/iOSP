"""Status bar painting helpers (shared by the shell and the lock screen)."""
from __future__ import annotations

from PyQt6.QtCore import QPointF, QRectF, Qt, QTime, QTimer
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import QWidget

from . import theme

HEIGHT = 46


def paint_wifi(p: QPainter, cx: float, cy: float, size: float, color: QColor,
               pen_w: float = 1.5) -> None:
    pen = QPen(color)
    pen.setWidthF(pen_w)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)
    for k in (0.44, 0.72, 1.0):
        r = size * k / 2.0
        p.drawArc(QRectF(cx - r, cy - r, 2 * r, 2 * r), 45 * 16, 90 * 16)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(color)
    p.drawEllipse(QPointF(cx, cy - size * 0.02), pen_w * 1.1, pen_w * 1.1)


def paint_signal(p: QPainter, rect: QRectF, color: QColor) -> None:
    n = 4
    gap = rect.width() * 0.17
    bar = (rect.width() - gap * (n - 1)) / n
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(color)
    for i in range(n):
        h = rect.height() * (0.34 + 0.66 * i / (n - 1))
        p.drawRoundedRect(
            QRectF(rect.left() + i * (bar + gap), rect.bottom() - h, bar, h),
            bar * 0.35, bar * 0.35,
        )


def paint_battery(p: QPainter, rect: QRectF, level: float, color: QColor) -> None:
    level = max(0.0, min(1.0, level))
    pen = QPen(color)
    pen.setWidthF(1.2)
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)
    body = QRectF(rect.left(), rect.top(), rect.width() - 3.0, rect.height())
    p.drawRoundedRect(body, 3.6, 3.6)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(color)
    p.drawRoundedRect(QRectF(body.right() + 1.3, rect.center().y() - 2.1, 1.8, 4.2), 0.9, 0.9)
    inner = body.adjusted(2.2, 2.2, -2.2, -2.2)
    if level > 0.02:
        p.drawRoundedRect(
            QRectF(inner.left(), inner.top(), inner.width() * level, inner.height()),
            1.6, 1.6,
        )


def paint_status_icons(p: QPainter, width: float, cy: float, color: QColor,
                       battery: float = 0.82) -> None:
    x = width - 24.0 - 25.0
    paint_battery(p, QRectF(x, cy - 6.5, 25.0, 13.0), battery, color)
    x -= 25.0
    paint_wifi(p, x + 9.0, cy + 6.0, 18.0, color)
    x -= 26.0
    paint_signal(p, QRectF(x, cy + 1.0, 16.0, 11.0), color)


class StatusBar(QWidget):
    """Thin overlay bar: clock on the left, radios and battery on the right."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedHeight(HEIGHT)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self.update)
        self._timer.start()

    def paintEvent(self, event) -> None:  # noqa: N802 (Qt naming)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        cy = self.height() / 2.0
        color = theme.on_wallpaper()[0]
        p.setPen(color)
        p.setFont(theme.font(max(12, self.height() * 0.34), 600))
        p.drawText(QRectF(26, 0, 120, self.height()),
                   Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                   QTime.currentTime().toString("HH:mm"))
        paint_status_icons(p, self.width(), cy, color)
