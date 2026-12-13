"""Squircle geometry, glyph dispatch and icon pixmap cache."""
from __future__ import annotations

import math

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush, QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen,
    QPixmap,
)

from . import figures, symbols
from .apps import App

GLYPHS = {**figures.FIGURES, "sun": figures.weather}
GLYPHS.update({k: v for k, v in symbols.SYMBOLS.items() if v is not None})


def squircle_path(rect: QRectF, exponent: float = 4.6, steps: int = 96) -> QPainterPath:
    """Superellipse — the "continuous corner" of iOS icons."""
    path = QPainterPath()
    cx, cy = rect.center().x(), rect.center().y()
    a, b = rect.width() / 2.0, rect.height() / 2.0
    power = 2.0 / exponent
    for i in range(steps + 1):
        t = 2.0 * math.pi * i / steps
        ct, st = math.cos(t), math.sin(t)
        x = cx + a * math.copysign(abs(ct) ** power, ct)
        y = cy + b * math.copysign(abs(st) ** power, st)
        path.moveTo(x, y) if i == 0 else path.lineTo(x, y)
    path.closeSubpath()
    return path


def paint_squircle(painter: QPainter, rect: QRectF, top: QColor, bottom: QColor,
                   exponent: float = 4.6, border: QColor | None = None,
                   sheen: bool = True) -> QPainterPath:
    path = squircle_path(rect, exponent)
    grad = QLinearGradient(rect.topLeft(), rect.bottomLeft())
    grad.setColorAt(0.0, top)
    grad.setColorAt(1.0, bottom)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(grad)
    painter.drawPath(path)
    if sheen:
        painter.save()
        painter.setClipPath(path)
        gloss = QLinearGradient(rect.topLeft(), rect.bottomLeft())
        gloss.setColorAt(0.0, QColor(255, 255, 255, 70))
        gloss.setColorAt(0.55, QColor(255, 255, 255, 0))
        painter.fillRect(rect, QBrush(gloss))
        painter.restore()
    if border is not None:
        pen = QPen(border)
        pen.setWidthF(1.0)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(path)
    return path


def paint_glyph(painter: QPainter, glyph: str, box: QRectF, color: QColor) -> None:
    fn = GLYPHS.get(glyph)
    if fn is None:
        f = QFont()
        f.setPixelSize(max(8, int(box.height() * 0.9)))
        f.setWeight(QFont.Weight.DemiBold)
        painter.save()
        painter.setPen(color)
        painter.setFont(f)
        painter.drawText(box, Qt.AlignmentFlag.AlignCenter, (glyph or "?")[:1].upper())
        painter.restore()
        return
    painter.save()
    painter.translate(box.topLeft())
    painter.scale(box.width(), box.height())
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    fn(painter, color)
    painter.restore()


_cache: dict[tuple[str, int, int], QPixmap] = {}


def icon_pixmap(app: App, size: int, dpr: float = 1.0) -> QPixmap:
    key = (app.key, size, int(dpr * 100))
    cached = _cache.get(key)
    if cached is not None:
        return cached
    px = max(8, int(round(size * dpr)))
    pix = QPixmap(px, px)
    pix.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pix)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    rect = QRectF(0, 0, px, px).adjusted(px * 0.015, px * 0.015, -px * 0.015, -px * 0.015)
    paint_squircle(painter, rect, QColor(app.top), QColor(app.bottom))
    paint_glyph(painter, app.glyph,
                QRectF(px * 0.255, px * 0.255, px * 0.49, px * 0.49), QColor(app.fg))
    painter.end()
    pix.setDevicePixelRatio(dpr)
    _cache[key] = pix
    return pix


def symbol_pixmap(glyph: str, size: int, color: QColor, dpr: float = 1.0) -> QPixmap:
    px = max(8, int(round(size * dpr)))
    key = (f"sym:{glyph}:{color.name(QColor.NameFormat.HexArgb)}", px, int(dpr * 100))
    cached = _cache.get(key)
    if cached is not None:
        return cached
    pix = QPixmap(px, px)
    pix.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pix)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    paint_glyph(painter, glyph, QRectF(0, 0, px, px), color)
    painter.end()
    pix.setDevicePixelRatio(dpr)
    _cache[key] = pix
    return pix


def radial_blob(painter: QPainter, center: QPointF, radius: float, color: QColor) -> None:
    from PyQt6.QtGui import QRadialGradient

    grad = QRadialGradient(center, radius)
    grad.setColorAt(0.0, color)
    transparent = QColor(color)
    transparent.setAlpha(0)
    grad.setColorAt(1.0, transparent)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(grad)
    painter.drawEllipse(center, radius, radius)
