"""iOS buttons and modal alert for the iOSP UI kit."""
from __future__ import annotations

from PyQt6.QtCore import QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import QWidget

from .. import theme
from ..icons import paint_glyph


class Button(QWidget):
    clicked = pyqtSignal()

    KINDS = ("filled", "tinted", "gray", "plain")

    def __init__(self, text: str = "", kind: str = "filled",
                 parent: QWidget | None = None, radius: int = 12) -> None:
        super().__init__(parent)
        self._text = text
        self._kind = kind if kind in self.KINDS else "filled"
        self._radius = radius
        self._pressed = False
        self._enabled = True
        self.setFixedHeight(44)
        self.setMinimumWidth(88)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def text(self) -> str:
        return self._text

    def setText(self, text: str) -> None:  # noqa: N802
        self._text = text
        self.update()

    def set_enabled(self, enabled: bool) -> None:
        self._enabled = enabled
        self.setCursor(Qt.CursorShape.ArrowCursor if not enabled
                       else Qt.CursorShape.PointingHandCursor)
        self.update()

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton and self._enabled:
            self._pressed = True
            self.update()

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        was = self._pressed
        self._pressed = False
        self.update()
        if was and self._enabled and self.rect().contains(event.position().toPoint()):
            self.clicked.emit()

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        pal = theme.palette()
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        bg, fg = QColor(0, 0, 0, 0), pal.tint
        if self._kind == "filled":
            bg, fg = pal.tint, theme.WHITE
        elif self._kind == "tinted":
            bg = QColor(pal.tint)
            bg.setAlpha(38)
        elif self._kind == "gray":
            bg, fg = pal.fill, pal.text
        if self._pressed:
            bg = bg.lighter(118) if self._kind == "filled" else bg.darker(112)
        if not self._enabled:
            p.setOpacity(0.45)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(bg)
        p.drawRoundedRect(r, self._radius, self._radius)
        p.setFont(theme.font(17, 600))
        p.setPen(fg)
        p.drawText(r, Qt.AlignmentFlag.AlignCenter, self._text)


class IconButton(QWidget):
    clicked = pyqtSignal()

    def __init__(self, glyph: str, size: int = 32, color: QColor | None = None,
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._glyph = glyph
        self._color = color or theme.palette().tint
        self.setFixedSize(size, size)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def set_glyph(self, glyph: str) -> None:
        self._glyph = glyph
        self.update()

    def set_color(self, color: QColor) -> None:
        self._color = color
        self.update()

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        g = self.width() * 0.62
        paint_glyph(p, self._glyph,
                    QRectF((self.width() - g) / 2, (self.height() - g) / 2, g, g),
                    self._color)


class Alert(QWidget):
    """Modal iOS alert. After hide(), inspect `result` (action key or None)."""

    def __init__(self, parent: QWidget, title: str, message: str = "",
                 actions: tuple[tuple[str, str], ...] = (("ОК", "ok"),),
                 cancel: str | None = None) -> None:
        super().__init__(parent)
        self._title = title
        self._message = message
        self._actions = list(actions)
        self._cancel = cancel
        self.result: str | None = None
        self.setGeometry(parent.rect())
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.raise_()

    def _card(self) -> QRectF:
        w = min(300.0, self.width() - 56.0)
        rows = len(self._actions) + (1 if self._cancel else 0)
        h = 84 + (46 if self._message else 0) + rows * 45
        card = QRectF((self.width() - w) / 2, (self.height() - h) / 2, w, h)
        if card.top() < 40:
            card.moveTop(40)
        return card

    def _button_rects(self) -> list[tuple[QRectF, str]]:
        card = self._card()
        rows: list[tuple[str, str]] = list(self._actions)
        if self._cancel:
            rows.append((self._cancel, "cancel"))
        out, y = [], card.bottom() - len(rows) * 45
        for label, key in rows:
            out.append((QRectF(card.left(), y, card.width(), 45), key))
            y += 45
        return out

    def mousePressEvent(self, event) -> None:  # noqa: N802
        pos = event.position()
        if not self._card().contains(pos):
            self.result = "cancel" if self._cancel else None
            self.hide()
            return
        for rect, key in self._button_rects():
            if rect.contains(pos):
                self.result = key
                self.hide()
                return

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        pal = theme.palette()
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(0, 0, 0, 110))
        p.drawRect(self.rect())
        card = self._card()
        p.setBrush(pal.elevated)
        p.drawRoundedRect(card, 14, 14)
        p.setPen(QPen(pal.separator))
        p.drawLine(card.left() + 12, card.bottom() - (len(self._actions) + (1 if self._cancel else 0)) * 45,
                   card.right() - 12, card.bottom() - (len(self._actions) + (1 if self._cancel else 0)) * 45)
        p.setFont(theme.font(17, 600))
        p.setPen(pal.text)
        p.drawText(QRectF(card.left() + 16, card.top() + 18, card.width() - 32, 24),
                   Qt.AlignmentFlag.AlignHCenter, self._title)
        if self._message:
            p.setFont(theme.font(13, 400))
            p.setPen(pal.text_secondary)
            p.drawText(QRectF(card.left() + 16, card.top() + 46, card.width() - 32, 40),
                       Qt.AlignmentFlag.AlignHCenter.value | Qt.TextFlag.TextWordWrap.value,
                       self._message)
        for rect, key in self._button_rects():
            p.setPen(QPen(pal.separator))
            p.drawLine(rect.left(), rect.top(), rect.right(), rect.top())
            label = next((lbl for lbl, k in self._actions if k == key), None)
            if label is None:
                label = self._cancel or ""
            p.setFont(theme.font(17, 600 if key != "cancel" else 400))
            p.setPen(pal.tint if key != "cancel" else pal.text)
            p.drawText(rect, Qt.AlignmentFlag.AlignCenter, label)
