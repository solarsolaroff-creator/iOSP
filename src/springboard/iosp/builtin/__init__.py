"""Built-in app registry: real screens for stage 3, placeholder for the rest."""
from __future__ import annotations

from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QPainter
from PyQt6.QtWidgets import QWidget

from .. import theme
from ..apps import App
from ..icons import icon_pixmap
from ..uikit import Group, Row
from .base import AppScreen
from .calculator import CalculatorApp
from .files import FilesApp
from .safari import SafariApp
from .settings import SettingsApp

BUILTIN = {
    "settings": SettingsApp,
    "safari": SafariApp,
    "calculator": CalculatorApp,
    "files": FilesApp,
}


class PlaceholderScreen(AppScreen):
    """iOS-style stub for apps that land in stage 4+."""

    def __init__(self, app: App, parent: QWidget | None = None) -> None:
        super().__init__(app.label, parent)
        page = self.new_page()
        page.page_title = app.label
        header = _Header(app, page)
        page.add(header)
        page.add_spacing(22)
        group = Group("Статус", page)
        page.add(group)
        group.add(Row("Оболочка", value="готова", parent=group))
        group.add(Row("Экран приложения", value="этап 3", parent=group))
        group.add(Row("Системные сервисы", value="этап 4", parent=group))
        settings = Group(parent=page)
        page.add_spacing(22)
        page.add(settings)
        settings.add(Row("Конфигурация",
                         value=f"~/.config/iosp/{app.key}.conf", parent=settings))
        self.push(page, animated=False)


class _Header(QWidget):
    def __init__(self, app: App, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._app = app
        self.setFixedHeight(150)

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        pal = theme.palette()
        icon = 84
        pix = icon_pixmap(self._app, icon, self.devicePixelRatioF())
        p.drawPixmap(QRectF((self.width() - icon) / 2, 8, icon, icon), pix,
                     QRectF(pix.rect()))
        p.setFont(theme.font(21, 700))
        p.setPen(pal.text)
        p.drawText(QRectF(16, 100, self.width() - 32, 26),
                   Qt.AlignmentFlag.AlignHCenter, self._app.label)
        if self._app.blurb:
            p.setFont(theme.font(12, 400))
            p.setPen(pal.text_secondary)
            p.drawText(QRectF(24, 126, self.width() - 48, 20),
                       Qt.AlignmentFlag.AlignHCenter, self._app.blurb)


def build_screen(app: App, parent: QWidget | None = None, **kwargs) -> QWidget:
    factory = BUILTIN.get(app.key)
    if factory is None:
        return PlaceholderScreen(app, parent)
    return factory(parent=parent, **kwargs)


__all__ = ["BUILTIN", "PlaceholderScreen", "build_screen"]
