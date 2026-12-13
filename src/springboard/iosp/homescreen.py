"""Home screen: wallpaper, icon grid with paging, page dots, dock."""
from __future__ import annotations

from PyQt6.QtCore import (
    QEasingCurve, QPointF, QPropertyAnimation, QRectF, Qt, pyqtProperty, pyqtSignal,
)
from PyQt6.QtGui import QBrush, QColor, QLinearGradient, QPainter
from PyQt6.QtWidgets import QWidget

from . import theme
from .apps import DOCK_APPS, HOME_APPS, App
from .icons import icon_pixmap, paint_squircle, radial_blob


class HomeScreen(QWidget):
    app_activated = pyqtSignal(object)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent, True)
        self._page = 0
        self._drag = 0.0
        self._press_pos: QPointF | None = None
        self._pressed: str | None = None
        self._dragging = False
        self.pages: list[list[App]] = []
        self._cells: list[tuple[QRectF, App]] = []
        self._m: dict[str, float] = {}
        self._anim = QPropertyAnimation(self, b"drag", self)
        self._anim.setDuration(340)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._recalc()

    # ---------------------------------------------------------- geometry
    def _recalc(self) -> None:
        w, h = max(1, self.width()), max(1, self.height())
        icon = int(max(46, min(104, min(w / 5.6, h / 8.6))))
        gap = int(icon * 0.46)
        cell_w = icon + gap
        label_h = int(icon * 0.26)
        cell_h = icon + label_h + int(icon * 0.20)
        dock_icon = int(icon * 0.92)
        dock_gap = int(dock_icon * 0.34)
        dock_h = dock_icon + int(dock_icon * 0.44)
        grid_top = int(h * 0.095)
        grid_bottom = h - dock_h - int(h * 0.055)
        cols = 4
        rows = max(2, int((grid_bottom - grid_top) // cell_h))
        left = int((w - (cols * cell_w - gap)) / 2)
        dock_w = len(DOCK_APPS) * (dock_icon + dock_gap) - dock_gap + int(dock_icon * 0.5)
        self._m = {
            "icon": icon, "gap": gap, "cell_w": cell_w, "cell_h": cell_h,
            "label_h": label_h, "grid_top": grid_top, "left": left,
            "cols": cols, "rows": rows, "dock_icon": dock_icon,
            "dock_gap": dock_gap, "dock_h": dock_h, "dock_w": dock_w,
            "dock_left": (w - dock_w) / 2,
        }
        per_page = cols * rows
        self.pages = [list(HOME_APPS[i:i + per_page]) for i in range(0, len(HOME_APPS), per_page)]
        self._page = min(self._page, max(0, len(self.pages) - 1))
        self._layout_cells()

    def icon_rect(self, key: str) -> QRectF | None:
        """Rect of the icon (page or dock) for the app-open animation."""
        for rect, app in self._cells:
            if app.key == key:
                return QRectF(rect)
        for index, app in enumerate(DOCK_APPS):
            if app.key != key:
                continue
            icon = self._m["dock_icon"]
            step = icon + self._m["dock_gap"]
            x = self._m["dock_left"] + icon * 0.25 + index * step
            dock_top = self.height() - self._m["dock_h"] - int(self.height() * 0.030)
            y = dock_top + (self._m["dock_h"] - icon) / 2
            return QRectF(x, y, icon, icon)
        return None

    def _layout_cells(self) -> None:
        self._cells = []
        if not self.pages:
            return
        m = self._m
        for idx, app in enumerate(self.pages[self._page]):
            col, row = idx % m["cols"], idx // m["cols"]
            x = m["left"] + col * m["cell_w"]
            y = m["grid_top"] + row * m["cell_h"]
            self._cells.append((QRectF(x, y, m["icon"], m["icon"] + m["label_h"] + 8), app))

    def resizeEvent(self, event) -> None:  # noqa: N802
        self._recalc()
        super().resizeEvent(event)

    # ----------------------------------------------------------- paging
    def get_drag(self) -> float:
        return self._drag

    def set_drag(self, value: float) -> None:
        limit = self.width() * 0.9
        self._drag = max(-limit, min(limit, float(value)))
        self.update()

    drag = pyqtProperty(float, fget=get_drag, fset=set_drag)

    def _settle(self) -> None:
        threshold = self.width() * 0.18
        new_page = self._page
        if self._drag < -threshold and self._page + 1 < len(self.pages):
            new_page += 1
        elif self._drag > threshold and self._page > 0:
            new_page -= 1
        delta = new_page - self._page
        self._page = new_page
        self._layout_cells()
        self._anim.stop()
        self._anim.setStartValue(self._drag + delta * self.width())
        self._anim.setEndValue(0.0)
        self._anim.start()

    # ------------------------------------------------------------ input
    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() != Qt.MouseButton.LeftButton:
            return
        self._press_pos = event.position()
        self._dragging = False
        for rect, app in self._cells:
            if rect.contains(event.position()):
                self._pressed = app.key
                self.update()
                break

    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        if self._press_pos is None:
            return
        delta = event.position().x() - self._press_pos.x()
        if not self._dragging and abs(delta) > 12:
            self._dragging = True
            self._pressed = None
            self._anim.stop()
        if self._dragging:
            edge = len(self.pages) == 1 or (
                (self._page == 0 and delta > 0) or
                (self._page == len(self.pages) - 1 and delta < 0)
            )
            self.set_drag(delta * (0.32 if edge else 1.0))

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        if self._dragging:
            self._settle()
        elif self._pressed:
            for rect, app in self._cells:
                if rect.contains(event.position()) and app.key == self._pressed:
                    self.app_activated.emit(app)
                    break
        self._press_pos = None
        self._pressed = None
        self._dragging = False
        self.update()

    # ------------------------------------------------------------ paint
    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        w, h = self.width(), self.height()
        self._paint_wallpaper(p, w, h)

        offset = -self._page * w + self._drag
        for idx, apps in enumerate(self.pages):
            dx = offset + idx * w
            if dx <= -w or dx >= w:
                continue
            p.save()
            p.translate(dx, 0)
            self._paint_grid(p, apps)
            p.restore()

        self._paint_pages(p, w, h)
        self._paint_dock(p, w, h)

    def _paint_wallpaper(self, p: QPainter, w: int, h: int) -> None:
        top, mid, bottom = theme.wallpaper_colors()
        grad = QLinearGradient(0, 0, w * 0.35, h)
        grad.setColorAt(0.0, top)
        grad.setColorAt(0.45, mid)
        grad.setColorAt(1.0, bottom)
        p.fillRect(self.rect(), QBrush(grad))
        if theme.is_dark():
            blobs = ((0.12, 0.10, 0.95, QColor(138, 63, 242, 110)),
                     (0.92, 0.62, 0.80, QColor(10, 132, 255, 74)),
                     (0.30, 0.95, 0.70, QColor(255, 55, 95, 46)))
        else:
            blobs = ((0.12, 0.10, 0.95, QColor(255, 255, 255, 120)),
                     (0.92, 0.62, 0.80, QColor(255, 137, 196, 70)),
                     (0.30, 0.95, 0.70, QColor(122, 92, 255, 40)))
        for bx, by, br, color in blobs:
            radial_blob(p, QPointF(w * bx, h * by), w * br, color)

    def _paint_grid(self, p: QPainter, apps: list[App]) -> None:
        m = self._m
        icon = m["icon"]
        dpr = self.devicePixelRatioF()
        for idx, app in enumerate(apps):
            col, row = idx % m["cols"], idx // m["cols"]
            x = m["left"] + col * m["cell_w"]
            y = m["grid_top"] + row * m["cell_h"]
            pix = icon_pixmap(app, icon, dpr)
            pressed = self._pressed == app.key
            p.setOpacity(0.72 if pressed else 1.0)
            target = QRectF(x, y, icon, icon)
            if pressed:
                target.adjust(icon * 0.03, icon * 0.03, -icon * 0.03, -icon * 0.03)
            p.drawPixmap(target, pix, QRectF(pix.rect()))
            p.setOpacity(1.0)
            label = theme.font(max(10, int(icon * 0.155)), 500)
            p.setFont(label)
            text_rect = QRectF(x - m["gap"] * 0.6, y + icon + 3,
                               icon + m["gap"] * 1.2, m["label_h"] + 6)
            if theme.is_dark():
                p.setPen(QColor(0, 0, 0, 90))
                p.drawText(text_rect.translated(0, 1), Qt.AlignmentFlag.AlignHCenter, app.label)
            p.setPen(theme.on_wallpaper()[0])
            p.drawText(text_rect, Qt.AlignmentFlag.AlignHCenter, app.label)

    def _paint_pages(self, p: QPainter, w: int, h: int) -> None:
        if len(self.pages) < 2:
            return
        m = self._m
        cy = h - m["dock_h"] - int(h * 0.055) + 12
        r = 4.0
        total = len(self.pages) * 16
        x0 = w / 2 - total / 2 + 8
        for i in range(len(self.pages)):
            p.setPen(Qt.PenStyle.NoPen)
            dot_color = QColor(theme.palette().text)
            dot_color.setAlpha(230 if i == self._page else 70)
            p.setBrush(dot_color)
            p.drawEllipse(QPointF(x0 + i * 16, cy), r, r)

    def _paint_dock(self, p: QPainter, w: int, h: int) -> None:
        m = self._m
        icon = m["dock_icon"]
        dock_rect = QRectF(m["dock_left"], h - m["dock_h"] - int(h * 0.030),
                           m["dock_w"], m["dock_h"])
        dock_top, dock_bottom, dock_border = theme.dock_colors()
        paint_squircle(p, dock_rect, dock_top, dock_bottom,
                       exponent=3.2, border=dock_border, sheen=False)
        dpr = self.devicePixelRatioF()
        step = icon + m["dock_gap"]
        top = dock_rect.center().y() - icon / 2
        for i, app in enumerate(DOCK_APPS):
            x = dock_rect.left() + icon * 0.25 + i * step
            pix = icon_pixmap(app, icon, dpr)
            p.drawPixmap(QRectF(x, top, icon, icon), pix, QRectF(pix.rect()))
        # home indicator
        bar = QRectF(w / 2 - 68, h - 9, 136, 5)
        p.setPen(Qt.PenStyle.NoPen)
        indicator = QColor(theme.on_wallpaper()[2])
        p.setBrush(indicator)
        p.drawRoundedRect(bar, 2.5, 2.5)
