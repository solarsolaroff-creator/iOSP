"""Control Center: pull-down panel with toggles, sliders and media card."""
from __future__ import annotations

from PyQt6.QtCore import (
    QEasingCurve, QPropertyAnimation, QRectF, Qt, pyqtProperty, pyqtSignal,
)
from PyQt6.QtGui import QPainter, QPen
from PyQt6.QtWidgets import QWidget

from . import theme
from .controls import MusicCard, PillSlider, TileButton, clamp01


class _Panel(QWidget):
    def __init__(self, owner: "ControlCenter") -> None:
        super().__init__(owner)
        self._owner = owner
        self._press_y: float | None = None
        self.setCursor(Qt.CursorShape.ArrowCursor)

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        rect = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(theme.PANEL)
        p.drawRoundedRect(rect, 34, 34)
        pen = QPen(theme.PANEL_BORDER)
        pen.setWidthF(1.0)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(rect, 34, 34)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(theme.WHITE_40)
        p.drawRoundedRect(QRectF(rect.center().x() - 20, 10, 40, 5), 2.5, 2.5)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self._press_y = event.position().y()
            self._owner._anim.stop()

    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        if self._press_y is None:
            return
        dy = event.position().y() - self._press_y
        if dy < 0:
            self._owner.set_progress(1.0 - min(1.0, -dy / (self.height() * 0.8)))

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        self._press_y = None
        self._owner.animate_to(1.0 if self._owner.progress > 0.55 else 0.0)


class ControlCenter(QWidget):
    brightness_changed = pyqtSignal(float)
    volume_changed = pyqtSignal(float)
    closed = pyqtSignal()
    opened = pyqtSignal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, False)
        self._progress = 0.0
        self._panel_h = 380.0
        self._anim = QPropertyAnimation(self, b"progress", self)
        self._anim.setDuration(400)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.finished.connect(self._on_anim_finished)

        self.panel = _Panel(self)
        self.wifi = TileButton("wifi", True)
        self.bt = TileButton("bluetooth", True)
        self.airplane = TileButton("airplane", False, theme.TINT_ORANGE)
        self.dnd = TileButton("moon", False, theme.TINT_PURPLE)
        self.brightness = PillSlider("sun", 0.88)
        self.volume = PillSlider("speaker", 0.55)
        self.tiles = [
            TileButton("flashlight"), TileButton("timer"),
            TileButton("camera"), TileButton("calculator"),
        ]
        self.music = MusicCard()
        for widget in (self.wifi, self.bt, self.airplane, self.dnd, self.brightness,
                       self.volume, self.music, *self.tiles):
            widget.setParent(self.panel)

        self.brightness.value_changed.connect(self.brightness_changed)
        self.volume.value_changed.connect(self.volume_changed)
        self.hide()

    # ------------------------------------------------------------ state
    def get_progress(self) -> float:
        return self._progress

    def set_progress(self, value: float) -> None:
        self._progress = clamp01(value)
        self._apply()
        self.update()

    progress = pyqtProperty(float, fget=get_progress, fset=set_progress)

    def is_open(self) -> bool:
        return self.isVisible() and self._progress > 0.5

    def open(self) -> None:
        self.show()
        self.raise_()
        self.opened.emit()
        self.animate_to(1.0)

    def close(self) -> None:
        self.animate_to(0.0)

    def animate_to(self, target: float) -> None:
        self._anim.stop()
        self._anim.setStartValue(self._progress)
        self._anim.setEndValue(clamp01(target))
        self._anim.start()

    def _on_anim_finished(self) -> None:
        if self._progress <= 0.001:
            self.hide()
            self.closed.emit()

    # ----------------------------------------------------- edge pull API
    def begin_pull(self) -> None:
        self.show()
        self.raise_()
        self._anim.stop()

    def set_pull(self, dy: float) -> None:
        self.set_progress(dy / max(1.0, self._panel_h * 0.8))

    def end_pull(self, dy: float) -> None:
        self.animate_to(1.0 if self._progress > 0.42 else 0.0)

    # ---------------------------------------------------------- layout
    def _apply(self) -> None:
        w, h = self.width(), self.height()
        if w <= 0 or h <= 0:
            return
        pw = min(w - 32, 396)
        ph = min(h - 80, 380)
        self._panel_h = float(ph)
        top = max(8, int(h * 0.012))
        y = int(-ph + (ph + top) * self._progress)
        self.panel.setGeometry(int((w - pw) / 2), y, pw, ph)
        self.panel.setVisible(self._progress > 0.001)

    def resizeEvent(self, event) -> None:  # noqa: N802
        self._apply()
        self._layout_children(self.panel.width(), self.panel.height())
        super().resizeEvent(event)

    def _layout_children(self, w: int, h: int) -> None:
        m = 14
        tile = max(52, min(68, int((h - 200) / 2)))
        gap = 8
        for i, widget in enumerate((self.wifi, self.bt, self.airplane, self.dnd)):
            col, row = i % 2, i // 2
            widget.setGeometry(m + col * (tile + gap), m + row * (tile + gap), tile, tile)
        block = 2 * tile + gap
        music_x = m + 2 * tile + gap + 10
        self.music.setGeometry(music_x, m, max(80, w - music_x - m), block)
        y = m + block + 14
        self.brightness.setGeometry(m, y, w - 2 * m, 48)
        self.volume.setGeometry(m, y + 54, w - 2 * m, 48)
        y3 = y + 54 + 48 + 8
        tw = int((w - 2 * m - 30) / 4)
        for i, widget in enumerate(self.tiles):
            widget.setGeometry(m + i * (tw + 10), y3, tw, min(66, max(44, h - y3 - m)))

    # ------------------------------------------------------------ input
    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.close()

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(theme.BLACK)
        p.setOpacity(0.34 * self._progress)
        p.drawRect(self.rect())
        p.setOpacity(1.0)
