"""Base screen and page navigation for the built-in iOSP apps."""
from __future__ import annotations

from PyQt6.QtCore import (
    QEasingCurve, QPoint, QPropertyAnimation, Qt, pyqtSignal,
)
from PyQt6.QtGui import QPainter
from PyQt6.QtWidgets import QVBoxLayout, QWidget

from .. import theme
from ..uikit import NavBar, ScrollView

SAFE_TOP = 46
NAV_H = 96


class AppScreen(QWidget):
    """Full-screen app: status-bar safe area, large-title nav bar, sliding pages."""

    close_requested = pyqtSignal()

    def __init__(self, title: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent, True)
        self._title = title
        self._pages: list[ScrollView] = []
        self._anim = QPropertyAnimation(self)
        self._anim.setDuration(280)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, SAFE_TOP, 0, 0)
        root.setSpacing(0)
        self.nav = NavBar(title, height=NAV_H)
        self.nav.back.connect(self.go_back)
        root.addWidget(self.nav)
        self.stage = QWidget(self)
        root.addWidget(self.stage, 1)

    # -------------------------------------------------------------- pages
    def new_page(self) -> ScrollView:
        page = ScrollView(self.stage)
        page.hide()
        return page

    def push(self, page: ScrollView, animated: bool = True) -> ScrollView:
        w, h = self.stage.width(), self.stage.height()
        page.setParent(self.stage)
        page.setGeometry(w if animated else 0, 0, w, h)
        page.show()
        self._pages.append(page)
        if animated:
            self._anim.stop()
            try:
                self._anim.finished.disconnect()
            except TypeError:
                pass
            self._anim.setStartValue(QPoint(w, 0))
            self._anim.setEndValue(QPoint(0, 0))
            self._anim.setTargetObject(page)
            self._anim.setPropertyName(b"pos")
            self._anim.start()
        self._update_nav(page)
        return page

    def current_page(self) -> ScrollView | None:
        return self._pages[-1] if self._pages else None

    def pop(self, animated: bool = True) -> None:
        if len(self._pages) < 2:
            return
        page = self._pages.pop()
        previous = self._pages[-1]
        previous.setGeometry(0, 0, self.stage.width(), self.stage.height())
        previous.show()
        self._update_nav(previous)
        if not animated:
            page.deleteLater()
            return
        self._anim.stop()
        try:
            self._anim.finished.disconnect()
        except TypeError:
            pass
        self._anim.setTargetObject(page)
        self._anim.setPropertyName(b"pos")
        self._anim.setStartValue(page.pos())
        self._anim.setEndValue(QPoint(self.stage.width(), 0))
        self._anim.finished.connect(page.deleteLater)
        self._anim.start()

    def go_back(self) -> None:
        if len(self._pages) > 1:
            self.pop()
        else:
            self.close_requested.emit()

    def _update_nav(self, page: ScrollView) -> None:
        self.nav.set_back_visible(len(self._pages) > 1)
        self.nav.set_title(getattr(page, "page_title", self._title))

    def resizeEvent(self, event) -> None:  # noqa: N802
        for page in self._pages:
            page.setGeometry(0, 0, self.stage.width(), self.stage.height())
        super().resizeEvent(event)

    def add(self, widget: QWidget, page: ScrollView | None = None) -> QWidget:
        target = page or self.current_page()
        if target is None:
            raise RuntimeError("no page pushed yet")
        return target.add(widget)

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.fillRect(self.rect(), theme.palette().bg)
