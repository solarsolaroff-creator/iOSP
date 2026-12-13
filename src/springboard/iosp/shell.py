"""Shell composition: wires the lock screen, home screen, island and overlays."""
from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor, QPainter
from PyQt6.QtWidgets import QApplication, QWidget

from . import statusbar, theme
from .apphost import AppHost
from .apps import App
from .control_center import ControlCenter
from .dynamic_island import DynamicIsland
from .homescreen import HomeScreen
from .lockscreen import LockScreen
from .statusbar import StatusBar


class DimOverlay(QWidget):
    """Software brightness: black veil above the UI, below Control Center."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._level = 0.0
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.setVisible(False)

    def level(self) -> float:
        return self._level

    def set_level(self, value: float) -> None:
        self._level = max(0.0, min(0.85, float(value)))
        self.setVisible(self._level > 0.004)
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(0, 0, 0, int(self._level * 255)))


class EdgeGrabber(QWidget):
    """Invisible 54 px strip on the top-right: swipe down for Control Center."""

    drag_started = pyqtSignal()
    dragging = pyqtSignal(float)
    drag_ended = pyqtSignal(float)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._start_y: float | None = None
        self._dy = 0.0
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() != Qt.MouseButton.LeftButton:
            return
        self._start_y = event.position().y()
        self._dy = 0.0
        self.drag_started.emit()

    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        if self._start_y is None:
            return
        self._dy = event.position().y() - self._start_y
        if self._dy > 2:
            self.dragging.emit(self._dy)

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        if self._start_y is None:
            return
        dy, self._start_y, self._dy = self._dy, None, 0.0
        self.drag_ended.emit(dy)


class Shell(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("iOSP — SpringBoard")
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMinimumSize(360, 620)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent, True)

        self.home = HomeScreen(self)
        self.status = StatusBar(self)
        self.island = DynamicIsland(self)
        self.lock = LockScreen(self)
        self.edge = EdgeGrabber(self)
        self.dim = DimOverlay(self)
        self.cc = ControlCenter(self)

        self._app_window: AppHost | None = None
        self._locked = True
        self._volume = 0.55
        self._brightness = 0.9

        self.home.app_activated.connect(self._open_app)
        self.lock.unlocked.connect(self._unlock)
        self.cc.brightness_changed.connect(self._set_brightness)
        self.cc.volume_changed.connect(self._set_volume)
        self.edge.drag_started.connect(self.cc.begin_pull)
        self.edge.dragging.connect(self.cc.set_pull)
        self.edge.drag_ended.connect(self.cc.end_pull)

        self.status.hide()
        self.dim.set_level(0.06)
        self._restack()
        self.setFocus()

    # ---------------------------------------------------------- stacking
    def _restack(self) -> None:
        self.home.lower()
        if self._app_window is not None:
            self._app_window.raise_()
        for widget in (self.status, self.island, self.lock, self.edge, self.dim, self.cc):
            widget.raise_()
        self.setFocus()

    def resizeEvent(self, event) -> None:  # noqa: N802
        w, h = self.width(), self.height()
        self.home.setGeometry(0, 0, w, h)
        self.lock.setGeometry(0, 0, w, h)
        self.status.setGeometry(0, 0, w, statusbar.HEIGHT)
        self.island.move((w - self.island.width()) // 2, max(10, int(h * 0.014)))
        self.edge.setGeometry(int(w * 0.58), 0, w - int(w * 0.58), 54)
        self.dim.setGeometry(0, 0, w, h)
        self.cc.setGeometry(0, 0, w, h)
        if self._app_window is not None:
            self._app_window.setGeometry(0, 0, w, h)
        super().resizeEvent(event)

    # ---------------------------------------------------------- behaviour
    def _unlock(self) -> None:
        self._locked = False
        self.lock.hide()
        self.status.show()
        self._restack()
        self.home.setFocus()
        self.island.show_activity("iOSP", "Система готова", "check", timeout=3600)

    def lock_now(self) -> None:
        self._locked = True
        if self._app_window is not None:
            self._app_window.close_anim()
        self.cc.close()
        self.status.hide()
        self.lock.reset()
        self.lock.show()
        self._restack()

    def _open_app(self, app: App) -> None:
        self.island.show_activity(app.label, "Запуск приложения", app.glyph, timeout=2200)
        if self._app_window is not None:
            self._app_window.deleteLater()
            self._app_window = None
        kwargs = {"brightness": self._brightness} if app.key == "settings" else {}
        host = AppHost(app, self, self.home.icon_rect(app.key), **kwargs)
        host.setGeometry(self.rect())
        host.closed.connect(self._on_app_closed)
        inner = host.inner
        if hasattr(inner, "brightness_changed"):
            inner.brightness_changed.connect(self._set_brightness)
        if hasattr(inner, "appearance_changed"):
            inner.appearance_changed.connect(self._apply_appearance)
        self._app_window = host
        host.open()
        self._restack()

    def _on_app_closed(self) -> None:
        if self._app_window is not None:
            self._app_window.deleteLater()
            self._app_window = None
        self.home.setFocus()

    def _set_brightness(self, value: float) -> None:
        self._brightness = value
        self.dim.set_level(0.62 * (1.0 - value))

    def _apply_appearance(self, mode: str) -> None:
        theme.set_appearance(mode)
        for widget in self.findChildren(QWidget):
            widget.update()
        if self._app_window is not None:
            self._app_window.refresh_theme()

    def _set_volume(self, value: float) -> None:
        self._volume = value

    # ------------------------------------------------------------ keyboard
    def keyPressEvent(self, event) -> None:  # noqa: N802
        key = event.key()
        modifiers = event.modifiers()
        if key == Qt.Key.Key_Q and modifiers & Qt.KeyboardModifier.ControlModifier:
            QApplication.quit()
            return
        if key == Qt.Key.Key_Escape:
            if self._app_window is not None:
                self._app_window.close_anim()
            elif self.cc.isVisible():
                self.cc.close()
            return
        if self._locked:
            if key in (Qt.Key.Key_Space, Qt.Key.Key_Return, Qt.Key.Key_Up):
                self.lock.request_unlock()
            return
        if key == Qt.Key.Key_L:
            self.lock_now()
        elif key == Qt.Key.Key_C:
            self.cc.close() if self.cc.is_open() else self.cc.open()
        elif key == Qt.Key.Key_F:
            self.showNormal() if self.isFullScreen() else self.showFullScreen()
        elif key == Qt.Key.Key_VolumeUp:
            self.cc.volume.set_value(self._volume + 0.1)
        elif key == Qt.Key.Key_VolumeDown:
            self.cc.volume.set_value(self._volume - 0.1)
        else:
            super().keyPressEvent(event)
