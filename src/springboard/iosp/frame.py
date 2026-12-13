"""Phone-shaped viewport: the shell always looks like a phone, never a desktop.

On a portrait display the SpringBoard fills the whole screen. On a landscape or
square display (a monitor, a TV, a tablet in landscape) the shell is letterboxed
into an iPhone-shaped screen with a bezel around it.
"""
from __future__ import annotations

from PyQt6.QtCore import QPointF, QRect, QRectF, Qt
from PyQt6.QtGui import (
    QColor, QLinearGradient, QPainter, QPainterPath, QPen, QRegion,
)
from PyQt6.QtWidgets import QWidget

from . import theme

# iPhone 14 Pro logical screen ratio (1170 x 2532)
ASPECT = 1170 / 2532
CORNER_RATIO = 0.072


class PhoneFrame(QWidget):
    """Hosts the Shell and keeps it in a phone-shaped viewport."""

    def __init__(self, shell: QWidget, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._shell = shell
        self._bezel = 10
        self._radius = 0
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent, True)
        shell.setParent(self)
        shell.show()
        self.setFocusProxy(shell)
        self._place()

    # ------------------------------------------------------------- layout
    def viewport(self) -> QRect:
        """Screen area for the shell, in this widget's coordinates."""
        w, h = self.width(), self.height()
        if h >= w * 1.04:  # already a portrait screen: use all of it
            return QRect(0, 0, w, h)
        inset = max(12, int(min(w, h) * 0.04))
        ph = h - inset * 2 - self._bezel * 2
        pw = int(ph * ASPECT)
        if pw > w - inset * 2 - self._bezel * 2:
            pw = w - inset * 2 - self._bezel * 2
            ph = int(pw / ASPECT)
        return QRect((w - pw) // 2, (h - ph) // 2, pw, ph)

    def _place(self) -> None:
        rect = self.viewport()
        self._radius = int(rect.width() * CORNER_RATIO)
        self._shell.setGeometry(rect)
        self._apply_mask(rect)
        self.update()

    def _apply_mask(self, rect: QRect) -> None:
        """Clip the shell to rounded corners when it is a letterboxed phone."""
        if self.height() >= self.width() * 1.04 or self._radius <= 8:
            self._shell.clearMask()
            return
        path = QPainterPath()
        path.addRoundedRect(QRectF(rect), self._radius, self._radius)
        self._shell.setMask(QRegion(path.toFillPolygon().toPolygon()))

    def resizeEvent(self, event) -> None:  # noqa: N802
        self._place()
        super().resizeEvent(event)

    # ------------------------------------------------------------ painting
    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.fillRect(self.rect(), QColor("#050507"))

        rect = self.viewport()
        if rect.top() <= 0 and rect.left() <= 0:
            return

        top, _mid, bottom = theme.wallpaper_colors()
        glow = QLinearGradient(QPointF(0, 0), QPointF(self.width(), self.height()))
        glow.setColorAt(0.0, top.darker(250))
        glow.setColorAt(1.0, bottom.darker(280))
        p.fillRect(self.rect(), glow)

        bezel = QRectF(rect).adjusted(-self._bezel, -self._bezel,
                                      self._bezel, self._bezel)
        path = QPainterPath()
        path.addRoundedRect(bezel, self._radius + self._bezel,
                            self._radius + self._bezel)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#0E0E12"))
        p.drawPath(path)
        p.setPen(QPen(QColor(255, 255, 255, 26), 1))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPath(path)
