"""Reusable Control Center controls: pill slider, toggle tile, media card."""
from __future__ import annotations

from PyQt6.QtCore import QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPen
from PyQt6.QtWidgets import QWidget

from . import theme
from .icons import paint_glyph


def clamp01(value: float) -> float:
    return max(0.0, min(1.0, float(value)))


class PillSlider(QWidget):
    """iOS-style horizontal slider: white fill, white knob with a dark glyph."""

    value_changed = pyqtSignal(float)

    def __init__(self, glyph: str, value: float = 0.6,
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._glyph = glyph
        self._value = clamp01(value)
        self.setMinimumHeight(48)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def value(self) -> float:
        return self._value

    def set_value(self, value: float, notify: bool = True) -> None:
        value = clamp01(value)
        if abs(value - self._value) < 1e-4:
            return
        self._value = value
        self.update()
        if notify:
            self.value_changed.emit(value)

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        rect = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        radius = rect.height() / 2.0
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(255, 255, 255, 56))
        p.drawRoundedRect(rect, radius, radius)

        knob = rect.height() - 8.0
        knob_cx = rect.left() + 4 + knob / 2 + self._value * (rect.width() - 8 - knob)
        fill = QRectF(rect.left(), rect.top(), max(knob, knob_cx - rect.left() + knob / 2 - 4), rect.height())
        p.setBrush(theme.WHITE)
        p.drawRoundedRect(fill, radius, radius)

        knob_rect = QRectF(knob_cx - knob / 2, rect.center().y() - knob / 2, knob, knob)
        p.setBrush(theme.WHITE)
        p.drawEllipse(knob_rect)
        pen = QPen(QColor(0, 0, 0, 40))
        pen.setWidthF(1.0)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(knob_rect)

        g = knob * 0.52
        paint_glyph(p, self._glyph,
                    QRectF(knob_rect.center().x() - g / 2, knob_rect.center().y() - g / 2, g, g),
                    QColor("#3A3A3C"))

    def _set_from_x(self, x: float) -> None:
        rect = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        knob = rect.height() - 8.0
        usable = rect.width() - 8 - knob
        if usable <= 0:
            return
        self.set_value((x - 4 - knob / 2) / usable)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        self._set_from_x(event.position().x())

    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        self._set_from_x(event.position().x())


class TileButton(QWidget):
    toggled = pyqtSignal(bool)

    def __init__(self, glyph: str, active: bool = False, accent: QColor | None = None,
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._glyph = glyph
        self._active = active
        self._accent = accent or theme.TINT_BLUE
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumSize(56, 56)

    def is_active(self) -> bool:
        return self._active

    def set_active(self, active: bool, notify: bool = False) -> None:
        self._active = bool(active)
        self.update()
        if notify:
            self.toggled.emit(self._active)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.set_active(not self._active, notify=True)

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        rect = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        if self._active:
            grad = QLinearGradient(rect.topLeft(), rect.bottomLeft())
            grad.setColorAt(0.0, self._accent.lighter(112))
            grad.setColorAt(1.0, self._accent)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(grad)
        else:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(255, 255, 255, 58))
        p.drawRoundedRect(rect, min(24, rect.width() * 0.34), min(24, rect.width() * 0.34))
        g = rect.width() * 0.42
        paint_glyph(p, self._glyph,
                    QRectF(rect.center().x() - g / 2, rect.center().y() - g / 2, g, g),
                    theme.WHITE if self._active else theme.WHITE_80)


class MusicCard(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._playing = False
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(120)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self._playing = not self._playing
            self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        rect = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        grad = QLinearGradient(rect.topLeft(), rect.bottomRight())
        if self._playing:
            grad.setColorAt(0.0, QColor("#FF5E7A"))
            grad.setColorAt(1.0, QColor("#C2185B"))
        else:
            grad.setColorAt(0.0, QColor(255, 255, 255, 46))
            grad.setColorAt(1.0, QColor(255, 255, 255, 22))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(grad)
        p.drawRoundedRect(rect, 26, 26)

        tile = min(48.0, rect.width() * 0.34)
        tile_rect = QRectF(rect.left() + 14, rect.top() + 14, tile, tile)
        p.setBrush(QColor(255, 255, 255, 46 if not self._playing else 70))
        p.drawRoundedRect(tile_rect, 14, 14)
        g = tile * 0.52
        paint_glyph(p, "music",
                    QRectF(tile_rect.center().x() - g / 2, tile_rect.center().y() - g / 2, g, g),
                    theme.WHITE)

        title = "iOSP Radio" if self._playing else "Не играет"
        subtitle = "Waveform · эфир" if self._playing else "Нажмите, чтобы включить"
        p.setFont(theme.font(max(11, tile * 0.32), 600))
        p.setPen(theme.WHITE)
        p.drawText(QRectF(tile_rect.right() + 10, rect.top() + 14,
                          rect.width() - tile - 34, 20),
                   Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, title)
        p.setFont(theme.font(max(10, tile * 0.26), 400))
        p.setPen(theme.WHITE_60 if not self._playing else theme.WHITE_80)
        p.drawText(QRectF(tile_rect.right() + 10, rect.top() + 32,
                          rect.width() - tile - 34, 20),
                   Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, subtitle)

        bar = QRectF(rect.left() + 16, rect.bottom() - 26, rect.width() - 32, 4)
        p.setBrush(QColor(255, 255, 255, 60))
        p.drawRoundedRect(bar, 2, 2)
        if self._playing:
            p.setBrush(theme.WHITE)
            p.drawRoundedRect(QRectF(bar.left(), bar.top(), bar.width() * 0.42, bar.height()),
                              2, 2)
