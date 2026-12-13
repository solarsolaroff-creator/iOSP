"""Lock screen: big clock, widgets, swipe-up to unlock."""
from __future__ import annotations

from PyQt6.QtCore import (
    QDateTime, QEasingCurve, QPointF, QPropertyAnimation, QRectF, Qt,
    QTimer, pyqtProperty, pyqtSignal,
)
from PyQt6.QtGui import QBrush, QColor, QLinearGradient, QPainter, QPen
from PyQt6.QtWidgets import QWidget

from . import theme
from .icons import paint_glyph, radial_blob
from .statusbar import paint_status_icons

WEEKDAYS = ("понедельник", "вторник", "среда", "четверг",
            "пятница", "суббота", "воскресенье")
MONTHS = ("января", "февраля", "марта", "апреля", "мая", "июня", "июля",
          "августа", "сентября", "октября", "ноября", "декабря")


class LockScreen(QWidget):
    unlocked = pyqtSignal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent, True)
        self._slide = 0.0
        self._press_y: float | None = None
        self._armed = False
        self._anim = QPropertyAnimation(self, b"slide", self)
        self._anim.setDuration(430)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.finished.connect(self._on_anim_finished)
        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self.update)
        self._timer.start()

    # ------------------------------------------------------------ state
    def get_slide(self) -> float:
        return self._slide

    def set_slide(self, value: float) -> None:
        self._slide = max(0.0, min(1.0, float(value)))
        self.update()

    slide = pyqtProperty(float, fget=get_slide, fset=set_slide)

    def reset(self) -> None:
        self._anim.stop()
        self._armed = False
        self._slide = 0.0
        self._press_y = None
        self.update()

    def request_unlock(self) -> None:
        self._armed = True
        self._animate_to(1.0)

    def _animate_to(self, target: float) -> None:
        self._anim.stop()
        self._anim.setStartValue(self._slide)
        self._anim.setEndValue(target)
        self._anim.start()

    def _on_anim_finished(self) -> None:
        if self._armed and self._slide >= 0.999:
            self._armed = False
            self._slide = 0.0
            self.update()
            self.unlocked.emit()

    # ------------------------------------------------------------ input
    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self._press_y = event.position().y()
            self._anim.stop()

    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        if self._press_y is None:
            return
        dy = self._press_y - event.position().y()
        self.set_slide(dy / (self.height() * 0.55))

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        if self._press_y is None:
            return
        self._press_y = None
        if self._slide > 0.18:
            self.request_unlock()
        else:
            self._animate_to(0.0)

    def wheelEvent(self, event) -> None:  # noqa: N802
        if event.angleDelta().y() > 0:
            self.request_unlock()

    # ------------------------------------------------------------ paint
    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        w, h = self.width(), self.height()
        top, mid, bottom = theme.wallpaper_colors()
        grad = QLinearGradient(0, 0, w * 0.35, h)
        grad.setColorAt(0.0, top)
        grad.setColorAt(0.45, mid)
        grad.setColorAt(1.0, bottom)
        p.fillRect(self.rect(), QBrush(grad))
        if theme.is_dark():
            radial_blob(p, QPointF(w * 0.12, h * 0.10), w * 0.95, QColor(138, 63, 242, 110))
            radial_blob(p, QPointF(w * 0.92, h * 0.62), w * 0.80, QColor(10, 132, 255, 74))
        else:
            radial_blob(p, QPointF(w * 0.12, h * 0.10), w * 0.95, QColor(255, 255, 255, 130))
            radial_blob(p, QPointF(w * 0.92, h * 0.62), w * 0.80, QColor(255, 137, 196, 60))

        p.save()
        p.setOpacity(1.0 - 0.75 * self._slide)
        p.translate(0, -self._slide * h * 1.02)
        self._paint_content(p, w, h)
        p.restore()

    def _paint_content(self, p: QPainter, w: int, h: int) -> None:
        margin = max(18, int(w * 0.06))
        paint_status_icons(p, w, 24, theme.on_wallpaper()[0], battery=0.76)

        lock_box = QRectF(w / 2 - 11, 44, 22, 22)
        paint_glyph(p, "lock", lock_box, theme.on_wallpaper()[1])

        now = QDateTime.currentDateTime()
        date = f"{WEEKDAYS[now.date().dayOfWeek() - 1]}, {now.date().day()} {MONTHS[now.date().month() - 1]}"
        p.setFont(theme.font(max(13, int(h * 0.020)), 500))
        p.setPen(theme.on_wallpaper()[1])
        p.drawText(QRectF(0, 74, w, 26), Qt.AlignmentFlag.AlignHCenter, date)

        clock_size = int(min(w * 0.31, h * 0.19))
        p.setFont(theme.font(clock_size, 700, spacing=-clock_size * 0.02))
        p.setPen(theme.on_wallpaper()[0])
        p.drawText(QRectF(0, 96, w, clock_size * 1.25),
                   Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop,
                   now.time().toString("HH:mm"))

        widget_top = 96 + int(clock_size * 1.25) + int(h * 0.02)
        card_w = min((w - margin * 2 - 14) / 2, 232)
        card_h = min(112, int(h * 0.14))
        self._paint_weather_card(p, QRectF(w / 2 - card_w - 7, widget_top, card_w, card_h))
        self._paint_calendar_card(p, QRectF(w / 2 + 7, widget_top, card_w, card_h), now)

        hint_y = h - 92
        hint_font = theme.font(max(11, int(h * 0.017)), 500)
        p.setFont(hint_font)
        p.setPen(theme.on_wallpaper()[2])
        p.drawText(QRectF(0, hint_y, w, 24), Qt.AlignmentFlag.AlignHCenter,
                   "Смахните вверх, чтобы открыть")
        paint_glyph(p, "chevron_up", QRectF(w / 2 - 13, hint_y - 26, 26, 26), theme.on_wallpaper()[2])

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(theme.on_wallpaper()[2])
        p.drawRoundedRect(QRectF(w / 2 - 68, h - 9, 136, 5), 2.5, 2.5)

    def _paint_card_bg(self, p: QPainter, rect: QRectF) -> None:
        if theme.is_dark():
            bg, border = theme.CARD, theme.WHITE_22
        else:
            bg, border = QColor(255, 255, 255, 170), QColor(0, 0, 0, 22)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(bg)
        p.drawRoundedRect(rect, 22, 22)
        pen = QPen(border)
        pen.setWidthF(1.0)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(rect, 22, 22)

    def _paint_weather_card(self, p: QPainter, rect: QRectF) -> None:
        self._paint_card_bg(p, rect)
        paint_glyph(p, "weather", QRectF(rect.left() + 16, rect.top() + 16, 26, 26),
                    theme.TINT_ORANGE)
        p.setFont(theme.font(max(11, rect.height() * 0.12), 600))
        p.setPen(theme.WHITE_60)
        p.drawText(QRectF(rect.left() + 16, rect.top() + 48, rect.width() - 32, 18),
                   Qt.AlignmentFlag.AlignLeft, "МОСКВА")
        p.setFont(theme.font(max(20, rect.height() * 0.34), 600))
        p.setPen(theme.WHITE)
        p.drawText(QRectF(rect.left() + 14, rect.top() + 62, rect.width() - 28, 44),
                   Qt.AlignmentFlag.AlignLeft, "18°")
        p.setFont(theme.font(max(10, rect.height() * 0.105), 500))
        p.setPen(theme.WHITE_60)
        p.drawText(QRectF(rect.left() + 16, rect.bottom() - 22, rect.width() - 32, 18),
                   Qt.AlignmentFlag.AlignLeft, "Ясно · данные-заглушка")

    def _paint_calendar_card(self, p: QPainter, rect: QRectF, now: QDateTime) -> None:
        self._paint_card_bg(p, rect)
        day_name = WEEKDAYS[now.date().dayOfWeek() - 1].capitalize()
        p.setFont(theme.font(max(11, rect.height() * 0.12), 600))
        p.setPen(theme.TINT_RED)
        p.drawText(QRectF(rect.left() + 16, rect.top() + 16, rect.width() - 32, 18),
                   Qt.AlignmentFlag.AlignLeft, day_name.upper())
        p.setFont(theme.font(max(20, rect.height() * 0.34), 600))
        p.setPen(theme.WHITE)
        p.drawText(QRectF(rect.left() + 14, rect.top() + 36, rect.width() - 28, 44),
                   Qt.AlignmentFlag.AlignLeft, str(now.date().day()))
        p.setFont(theme.font(max(10, rect.height() * 0.105), 500))
        p.setPen(theme.WHITE_60)
        p.drawText(QRectF(rect.left() + 16, rect.bottom() - 40, rect.width() - 32, 36),
                   Qt.AlignmentFlag.AlignLeft.value | Qt.TextFlag.TextWordWrap.value,
                   "Нет событий на сегодня")
