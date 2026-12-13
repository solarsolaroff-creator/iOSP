"""iOS list primitives: scroll view, grouped cards, rows, navigation bar."""
from __future__ import annotations

from PyQt6.QtCore import QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QScrollArea, QVBoxLayout, QWidget

from .. import theme
from ..icons import paint_glyph


class ScrollView(QScrollArea):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.viewport().setAutoFillBackground(False)
        self.setStyleSheet("QScrollArea{background:transparent;border:none;}")
        content = QWidget()
        content.setAutoFillBackground(False)
        self._layout = QVBoxLayout(content)
        self._layout.setContentsMargins(theme.PAD, 8, theme.PAD, 28)
        self._layout.setSpacing(0)
        self.setWidget(content)
        try:
            from PyQt6.QtWidgets import QScroller
            QScroller.grabGesture(
                self.viewport(), QScroller.ScrollerGestureType.LeftMouseButtonGesture)
            QScroller.grabGesture(
                self.viewport(), QScroller.ScrollerGestureType.TouchGesture)
        except Exception:  # noqa: BLE001 — older Qt or no touch
            pass

    def add(self, widget: QWidget) -> QWidget:
        self._layout.addWidget(widget)
        return widget

    def add_spacing(self, px: int) -> None:
        self._layout.addSpacing(px)

    def add_stretch(self) -> None:
        self._layout.addStretch(1)

    def scroll_to_top(self) -> None:
        self.verticalScrollBar().setValue(0)


class Row(QWidget):
    clicked = pyqtSignal()

    def __init__(self, title: str, value: str = "", chevron: bool = False,
                 glyph: str | None = None, glyph_color: QColor | None = None,
                 trailing: QWidget | None = None, subtitle: str = "",
                 height: int = 44, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._title = title
        self._subtitle = subtitle
        self._value = value
        self._chevron = chevron
        self._glyph = glyph
        self._glyph_color = glyph_color or theme.palette().tint
        self._trailing = trailing
        self._separator = True
        self.setFixedHeight(height + (18 if subtitle else 0))
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        if trailing is not None:
            trailing.setParent(self)

    def set_value(self, value: str) -> None:
        self._value = value
        self.update()

    def set_separator(self, visible: bool) -> None:
        self._separator = visible
        self.update()

    def resizeEvent(self, event) -> None:  # noqa: N802
        if self._trailing is not None:
            tw, th = self._trailing.width(), self._trailing.height()
            self._trailing.move(self.width() - tw - theme.PAD,
                                (self.height() - th) // 2)
        super().resizeEvent(event)

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        pal = theme.palette()
        left = theme.PAD
        if self._glyph:
            box = QRectF(left, (self.height() - 26) / 2 - (9 if self._subtitle else 0),
                         26, 26)
            paint_glyph(p, self._glyph, box, self._glyph_color)
            left += 38
        p.setFont(theme.font(17, 400))
        p.setPen(pal.text)
        text_rect = QRectF(left, 0, self.width() - left - 90, self.height())
        p.drawText(text_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                   self._title)
        if self._subtitle:
            p.setFont(theme.font(12, 400))
            p.setPen(pal.text_secondary)
            p.drawText(QRectF(left, self.height() / 2, self.width() - left - 90, 22),
                       Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                       self._subtitle)
        right = self.width() - theme.PAD
        if self._chevron:
            paint_glyph(p, "chevron_right", QRectF(right - 12, (self.height() - 16) / 2, 16, 16),
                        pal.text_secondary)
            right -= 22
        if self._value:
            p.setFont(theme.font(16, 400))
            p.setPen(pal.text_secondary)
            p.drawText(QRectF(0, 0, right, self.height()),
                       Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                       self._value)
        if self._separator:
            p.setPen(QPen(pal.separator))
            p.drawLine(int(left), self.height() - 1, self.width(), self.height() - 1)


class Group(QWidget):
    def __init__(self, title: str = "", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._title = title
        self._rows: list[Row] = []
        self._top = 30 if title else 0
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, self._top, 0, 0)
        self._layout.setSpacing(0)

    def add(self, row: Row) -> Row:
        if self._rows and hasattr(self._rows[-1], "set_separator"):
            self._rows[-1].set_separator(True)
        self._rows.append(row)
        if hasattr(row, "set_separator"):
            row.set_separator(False)
        self._layout.addWidget(row)
        return row

    def add_widget(self, widget: QWidget, height: int = 58,
                   pad: int = theme.PAD) -> QWidget:
        holder = QWidget()
        holder.setFixedHeight(height)
        lay = QHBoxLayout(holder)
        lay.setContentsMargins(pad, 0, pad, 0)
        lay.addWidget(widget)
        self._layout.addWidget(holder)
        self._rows.append(None)  # type: ignore[arg-type]
        return holder

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        super().mouseReleaseEvent(event)

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        pal = theme.palette()
        if self._title:
            p.setFont(theme.font(13, 400, spacing=0.4))
            p.setPen(pal.text_secondary)
            p.drawText(QRectF(theme.PAD, 4, self.width(), 20),
                       Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                       self._title.upper())
        card = QRectF(0.5, self._top + 0.5, self.width() - 1,
                      self.height() - self._top - 1)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(pal.card)
        p.drawRoundedRect(card, theme.RADIUS_GROUP, theme.RADIUS_GROUP)


class NavBar(QWidget):
    back = pyqtSignal()

    def __init__(self, title: str, back_visible: bool = False,
                 parent: QWidget | None = None, height: int = 96) -> None:
        super().__init__(parent)
        self._title = title
        self._back = back_visible
        self.setFixedHeight(height)
        self.setCursor(Qt.CursorShape.ArrowCursor)

    def set_title(self, title: str) -> None:
        self._title = title
        self.update()

    def set_back_visible(self, visible: bool) -> None:
        self._back = visible
        self.update()

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        pos = event.position()
        if self._back and pos.x() < 64 and pos.y() > self.height() - 52:
            self.back.emit()

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        pal = theme.palette()
        p.fillRect(self.rect(), pal.bg)
        p.setFont(theme.font(34, 700, spacing=-0.4))
        p.setPen(pal.text)
        x = theme.PAD
        if self._back:
            paint_glyph(p, "chevron_left", QRectF(6, self.height() - 38, 18, 18), pal.tint)
            x += 12
        p.drawText(QRectF(x, self.height() - 52, self.width() - x - theme.PAD, 46),
                   Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self._title)
