"""Full-screen app host: iOS-like zoom open, swipe up from the bottom to go home."""
from __future__ import annotations

from PyQt6.QtCore import (
    QEasingCurve, QPropertyAnimation, QRect, QRectF, Qt, pyqtSignal,
)
from PyQt6.QtWidgets import QWidget

from .apps import App
from .builtin import build_screen


class HomeGrabber(QWidget):
    """18 px strip at the bottom edge: swipe up = close the app."""

    swiped = pyqtSignal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedHeight(18)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._start_y: float | None = None
        self._done = False

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self._start_y = event.position().y()
            self._done = False

    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        if self._start_y is None or self._done:
            return
        if self._start_y - event.position().y() > 15:
            self._done = True
            self.swiped.emit()

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        self._start_y = None


class AppHost(QWidget):
    closed = pyqtSignal()

    def __init__(self, app: App, parent: QWidget, origin: QRectF | None = None,
                 **kwargs) -> None:
        super().__init__(parent)
        self._app = app
        self._origin = QRectF(origin) if origin is not None else QRectF()
        self._closing = False
        self.inner = build_screen(app, self, **kwargs)
        self.inner.setParent(self)
        self.grabber = HomeGrabber(self)
        self.grabber.swiped.connect(self.close_anim)
        if hasattr(self.inner, "close_requested"):
            self.inner.close_requested.connect(self.close_anim)
        self._anim = QPropertyAnimation(self.inner, b"geometry", self)
        self._anim.setDuration(300)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.finished.connect(self._on_finished)

    # ------------------------------------------------------------- state
    def open(self) -> None:
        self.show()
        self.raise_()
        target = QRect(0, 0, self.width(), self.height())
        start = self._origin.toRect() if self._origin.isValid() else target
        if start.width() < 48 or start.height() < 48:
            start = target
        self.inner.setGeometry(start)
        self.inner.show()
        self._place_grabber()
        self._anim.stop()
        self._anim.setStartValue(start)
        self._anim.setEndValue(target)
        self._anim.start()

    def close_anim(self) -> None:
        if self._closing:
            return
        self._closing = True
        if self._origin.isValid():
            target = self._origin.toRect()
        else:
            target = QRect(self.width() // 2 - 30, self.height() // 2 - 30, 60, 60)
        self._anim.stop()
        self._anim.setStartValue(self.inner.geometry())
        self._anim.setEndValue(target)
        self._anim.start()

    def _on_finished(self) -> None:
        if self._closing:
            self.hide()
            self.closed.emit()

    def refresh_theme(self) -> None:
        refresh = getattr(self.inner, "refresh_theme", None)
        if callable(refresh):
            refresh()
        self.inner.update()

    def _place_grabber(self) -> None:
        self.grabber.setGeometry(0, self.height() - 18, self.width(), 18)
        self.grabber.raise_()

    def resizeEvent(self, event) -> None:  # noqa: N802
        if not self._closing:
            self.inner.setGeometry(0, 0, self.width(), self.height())
        self._place_grabber()
        super().resizeEvent(event)
