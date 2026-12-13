"""iOS 16 UI kit: switch, segmented control, slider (painted, no stylesheets)."""
from __future__ import annotations

from PyQt6.QtCore import (
    QEasingCurve, QPropertyAnimation, QRectF, Qt, pyqtProperty, pyqtSignal,
)
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import QWidget

from .. import theme


def clamp01(v: float) -> float:
    return max(0.0, min(1.0, float(v)))


def mix(a: QColor, b: QColor, t: float) -> QColor:
    t = clamp01(t)
    return QColor(
        int(a.red() + (b.red() - a.red()) * t),
        int(a.green() + (b.green() - a.green()) * t),
        int(a.blue() + (b.blue() - a.blue()) * t),
        int(a.alpha() + (b.alpha() - a.alpha()) * t),
    )


class Switch(QWidget):
    """51x31 iOS toggle: green when on, animated knob, whole row clickable."""

    toggled = pyqtSignal(bool)

    def __init__(self, checked: bool = False, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedSize(theme.SWITCH_W, theme.SWITCH_H)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._checked = bool(checked)
        self._pos = 1.0 if checked else 0.0
        self._anim = QPropertyAnimation(self, b"pos", self)
        self._anim.setDuration(190)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)

    def isChecked(self) -> bool:  # noqa: N802 — Qt-like API
        return self._checked

    def setChecked(self, value: bool, notify: bool = False) -> None:  # noqa: N802
        value = bool(value)
        if value == self._checked:
            return
        self._checked = value
        self._anim.stop()
        self._anim.setStartValue(self._pos)
        self._anim.setEndValue(1.0 if value else 0.0)
        self._anim.start()
        if notify:
            self.toggled.emit(value)

    def get_pos(self) -> float:
        return self._pos

    def set_pos(self, value: float) -> None:
        self._pos = clamp01(value)
        self.update()

    pos = pyqtProperty(float, fget=get_pos, fset=set_pos)

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton and self.rect().contains(
                event.position().toPoint()):
            self.setChecked(not self._checked, notify=True)

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        r = QRectF(0, 0, self.width(), self.height())
        radius = r.height() / 2.0
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(mix(theme.palette().switch_off, theme.TINT_GREEN, self._pos))
        p.drawRoundedRect(r, radius, radius)
        knob = r.height() - 4.0
        x = 2.0 + self._pos * (r.width() - knob - 4.0)
        p.setBrush(QColor(0, 0, 0, 40))
        p.drawEllipse(QRectF(x + 0.5, 2.6, knob, knob))
        p.setBrush(theme.WHITE)
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(QRectF(x, 2.0, knob, knob))


class SegmentedControl(QWidget):
    changed = pyqtSignal(int)

    def __init__(self, items: list[str], index: int = 0,
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._items = list(items)
        self._index = max(0, min(index, len(items) - 1))
        self.setFixedHeight(32)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumWidth(80 * len(items))

    def index(self) -> int:
        return self._index

    def set_index(self, index: int, notify: bool = False) -> None:
        index = max(0, min(index, len(self._items) - 1))
        if index == self._index:
            return
        self._index = index
        self.update()
        if notify:
            self.changed.emit(index)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if not self._items:
            return
        seg = self.width() / len(self._items)
        self.set_index(int(event.position().x() // seg), notify=True)

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        pal = theme.palette()
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(pal.fill)
        p.drawRoundedRect(r, 9, 9)
        seg_w = r.width() / max(1, len(self._items))
        sel = QRectF(r.left() + self._index * seg_w + 2, r.top() + 2,
                     seg_w - 4, r.height() - 4)
        p.setBrush(pal.elevated if not theme.is_dark() else QColor(99, 99, 104, 220))
        p.drawRoundedRect(sel, 7, 7)
        p.setFont(theme.font(13, 600))
        for i, item in enumerate(self._items):
            p.setPen(pal.text if i == self._index else pal.text_secondary)
            p.drawText(QRectF(r.left() + i * seg_w, r.top(), seg_w, r.height()),
                       Qt.AlignmentFlag.AlignCenter, item)


class Slider(QWidget):
    """Thin iOS slider: 4 px track, 26 px knob, tint fill on the left."""

    value_changed = pyqtSignal(float)

    def __init__(self, value: float = 0.5, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._value = clamp01(value)
        self.setMinimumHeight(34)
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

    def _set_from_x(self, x: float) -> None:
        pad = 13.0
        usable = max(1.0, self.width() - pad * 2)
        self.set_value((x - pad) / usable)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        self._set_from_x(event.position().x())

    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        self._set_from_x(event.position().x())

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        pal = theme.palette()
        cy = self.height() / 2.0
        track = QRectF(13, cy - 2, self.width() - 26, 4)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(pal.fill)
        p.drawRoundedRect(track, 2, 2)
        p.setBrush(pal.tint)
        p.drawRoundedRect(QRectF(track.left(), track.top(),
                                 max(2.0, track.width() * self._value), track.height()), 2, 2)
        knob = 26.0
        kx = track.left() + track.width() * self._value
        knob_rect = QRectF(kx - knob / 2, cy - knob / 2, knob, knob)
        p.setBrush(QColor(0, 0, 0, 46))
        p.drawEllipse(knob_rect.adjusted(0, 1.4, 0, 1.4))
        p.setBrush(theme.WHITE)
        p.drawEllipse(knob_rect)
        pen = QPen(QColor(0, 0, 0, 26))
        pen.setWidthF(0.8)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(knob_rect)
