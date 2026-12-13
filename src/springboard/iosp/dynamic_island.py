"""Dynamic Island: a pill that expands for activity notifications."""
from __future__ import annotations

import math

from PyQt6.QtCore import (
    QEasingCurve, QPropertyAnimation, QRectF, Qt, QTimer, pyqtProperty,
)
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import QWidget

from . import theme
from .icons import paint_glyph


class DynamicIsland(QWidget):
    IDLE = (128, 38)
    FULL = (352, 92)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._expand = 0.0
        self._title = ""
        self._subtitle = ""
        self._glyph = "check"
        self._phase = 0.0
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._anim = QPropertyAnimation(self, b"expand", self)
        self._anim.setDuration(480)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._collapse_timer = QTimer(self)
        self._collapse_timer.setSingleShot(True)
        self._collapse_timer.timeout.connect(self.collapse)
        self._wave_timer = QTimer(self)
        self._wave_timer.setInterval(90)
        self._wave_timer.timeout.connect(self._tick_wave)
        self.resize(*self.IDLE)

    # ------------------------------------------------------------ state
    def get_expand(self) -> float:
        return self._expand

    def set_expand(self, value: float) -> None:
        self._expand = max(0.0, min(1.0, float(value)))
        self._apply_geometry()
        self.update()

    expand = pyqtProperty(float, fget=get_expand, fset=set_expand)

    def _apply_geometry(self) -> None:
        w = int(self.IDLE[0] + (self.FULL[0] - self.IDLE[0]) * self._expand)
        h = int(self.IDLE[1] + (self.FULL[1] - self.IDLE[1]) * self._expand)
        self.resize(w, h)
        parent = self.parentWidget()
        if parent is not None:
            self.move(int((parent.width() - w) / 2), max(10, int(parent.height() * 0.014)))
        if self._expand > 0.4 and not self._wave_timer.isActive():
            self._wave_timer.start()
        elif self._expand <= 0.4 and self._wave_timer.isActive():
            self._wave_timer.stop()

    def _tick_wave(self) -> None:
        self._phase += 0.55
        self.update()

    def show_activity(self, title: str, subtitle: str = "", glyph: str = "check",
                      timeout: int = 4200) -> None:
        self._title, self._subtitle, self._glyph = title, subtitle, glyph
        self._anim.stop()
        self._anim.setStartValue(self._expand)
        self._anim.setEndValue(1.0)
        self._anim.start()
        self._collapse_timer.start(timeout)

    def collapse(self) -> None:
        self._anim.stop()
        self._anim.setStartValue(self._expand)
        self._anim.setEndValue(0.0)
        self._anim.start()

    def toggle(self) -> None:
        if self._expand > 0.5:
            self.collapse()
        else:
            self.show_activity(self._title or "iOSP", self._subtitle or "Система готова",
                               self._glyph)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.toggle()

    # ------------------------------------------------------------ paint
    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        rect = QRectF(self.rect())
        radius = rect.height() / 2.0
        path = QPainterPath()
        path.addRoundedRect(rect, radius, radius)
        p.setClipPath(path)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(theme.BLACK)
        p.drawPath(path)

        if self._expand > 0.04 and self._title:
            p.setOpacity(min(1.0, (self._expand - 0.04) / 0.30))
            gh = min(40.0, rect.height() * 0.46)
            paint_glyph(p, self._glyph,
                        QRectF(rect.left() + 18, rect.center().y() - gh / 2, gh, gh),
                        theme.TINT_GREEN)
            text_left = rect.left() + 18 + gh + 12
            p.setFont(theme.font(max(11, gh * 0.42), 600))
            p.setPen(theme.WHITE)
            p.drawText(QRectF(text_left, rect.center().y() - 20, rect.width() * 0.55, 20),
                       Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self._title)
            p.setFont(theme.font(max(10, gh * 0.34), 400))
            p.setPen(theme.WHITE_60)
            p.drawText(QRectF(text_left, rect.center().y() + 1, rect.width() * 0.55, 18),
                       Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self._subtitle)
            # live waveform
            base_x = rect.right() - 54
            for i in range(5):
                amp = 0.35 + 0.65 * abs(math.sin(self._phase + i * 0.9))
                bh = 6 + 20 * amp * min(1.0, self._expand)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(theme.TINT_GREEN)
                p.drawRoundedRect(
                    QRectF(base_x + i * 8, rect.center().y() - bh / 2, 3.5, bh), 1.75, 1.75)

        p.setOpacity(1.0)
        pen = QPen(QColor(255, 255, 255, 20))
        pen.setWidthF(1.0)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPath(path)
