"""Настройки — iOS-style grouped settings with working toggles."""
from __future__ import annotations

import platform
from datetime import date

from PyQt6.QtCore import QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QLinearGradient, QPainter
from PyQt6.QtWidgets import QWidget

from .. import __version__, theme
from ..icons import paint_glyph
from ..uikit import Alert, Group, Row, SegmentedControl, Slider, Switch
from .base import AppScreen


class ProfileCard(QWidget):
    def __init__(self, name: str = "iOSP User", handle: str = "iosp@localhost",
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._name = name
        self._handle = handle
        self.setFixedHeight(86)

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        pal = theme.palette()
        card = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(pal.card)
        p.drawRoundedRect(card, theme.RADIUS_GROUP, theme.RADIUS_GROUP)
        avatar = QRectF(theme.PAD, 15, 56, 56)
        grad = QLinearGradient(avatar.topLeft(), avatar.bottomRight())
        grad.setColorAt(0.0, QColor("#8E8EFF"))
        grad.setColorAt(1.0, QColor("#5E5CE6"))
        p.setBrush(grad)
        p.drawEllipse(avatar)
        p.setFont(theme.font(26, 600))
        p.setPen(theme.WHITE)
        p.drawText(avatar, Qt.AlignmentFlag.AlignCenter, "i")
        p.setFont(theme.font(20, 600))
        p.setPen(pal.text)
        p.drawText(QRectF(theme.PAD + 70, 18, self.width() - 130, 26),
                   Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self._name)
        p.setFont(theme.font(13, 400))
        p.setPen(pal.text_secondary)
        p.drawText(QRectF(theme.PAD + 70, 44, self.width() - 130, 22),
                   Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self._handle)
        paint_glyph(p, "chevron_right",
                    QRectF(self.width() - 28, self.height() / 2 - 8, 16, 16), pal.text_secondary)


class SettingsApp(AppScreen):
    brightness_changed = pyqtSignal(float)
    appearance_changed = pyqtSignal(str)

    def __init__(self, parent: QWidget | None = None, brightness: float = 0.9) -> None:
        super().__init__("Настройки", parent)
        self._brightness = brightness
        self._dnd = False
        root = self.new_page()
        root.page_title = "Настройки"
        self._build_root(root)
        self.push(root, animated=False)

    # ------------------------------------------------------------ helpers
    def _group(self, page, title: str = "") -> Group:
        group = Group(title, page)
        page.add(group)
        page.add_spacing(22)
        return group

    def _build_root(self, page) -> None:
        page.add(ProfileCard(parent=page))
        page.add_spacing(18)

        net = self._group(page, "Сеть")
        wifi = Row("Wi-Fi", value="iOSP-5G", chevron=True, glyph="wifi", parent=net)
        wifi.clicked.connect(self._open_wifi)
        net.add(wifi)
        bt = Row("Bluetooth", value="Вкл", chevron=True, glyph="bluetooth", parent=net)
        bt.clicked.connect(lambda: self._toast("Bluetooth", "Демо-режим до этапа 4."))
        net.add(bt)
        net.add(Row("Сотовая связь", value="—", chevron=True, glyph="wifi", parent=net))

        focus = self._group(page, "Фокусирование")
        dnd = Switch(self._dnd, page)
        dnd.toggled.connect(self._on_dnd)
        focus.add(Row("Не беспокоить", trailing=dnd, parent=focus))

        main = self._group(page, "Основные")
        look = Row("Экран и яркость", chevron=True, glyph="sun", parent=main)
        look.clicked.connect(self._open_display)
        main.add(look)
        about = Row("Об устройстве", chevron=True, glyph="gear", parent=main)
        about.clicked.connect(self._open_about)
        main.add(about)
        storage = Row("Хранилище iPhone", value="—", chevron=True, glyph="folder", parent=main)
        storage.clicked.connect(lambda: self._toast(
            "Хранилище", "Раздел появится вместе с iosp-appd (этап 4)."))
        main.add(storage)

    # ------------------------------------------------------------- pages
    def _open_wifi(self) -> None:
        page = self.new_page()
        page.page_title = "Wi-Fi"
        master = Switch(True, page)
        group = self._group(page)
        group.add(Row("Wi-Fi", trailing=master, parent=group))
        mine = self._group(page, "Моя сеть")
        connected = Row("iOSP-5G", value="Подключено", chevron=True, glyph="wifi",
                        glyph_color=theme.palette().tint, parent=mine)
        connected.clicked.connect(lambda: self._toast(
            "iOSP-5G", "Пароль и IP — на этапе 4 (NetworkManager)."))
        mine.add(connected)
        others = self._group(page, "Другие сети")
        for name in ("Studio-2.4G", "TP-LINK_8F2C", "MTS_Home_5G"):
            others.add(Row(name, glyph="lock", glyph_color=theme.palette().text_secondary,
                           chevron=True, parent=others))
        self.push(page)

    def _open_display(self) -> None:
        page = self.new_page()
        page.page_title = "Экран и яркость"
        brightness = self._group(page, "Яркость")
        slider = Slider(self._brightness)
        slider.value_changed.connect(self._on_brightness)
        brightness.add_widget(slider, 58)
        look = self._group(page, "Оформление")
        segments = SegmentedControl(["Светлая", "Тёмная"],
                                    0 if not theme.is_dark() else 1)
        segments.changed.connect(self._on_appearance)
        look.add_widget(segments, 52)
        text = self._group(page, "Размер текста")
        size = SegmentedControl(["A", "A", "A"], 1)
        size.changed.connect(lambda i: self._toast(
            "Размер текста", f"Масштаб {i + 1}/3 — применяется на этапе 5."))
        text.add_widget(size, 52)
        self.push(page)

    def _open_about(self) -> None:
        page = self.new_page()
        page.page_title = "Об устройстве"
        device = self._group(page)
        device.add(Row("Имя", value="iOSP", parent=device))
        device.add(Row("Версия iOSP", value=__version__, parent=device))
        device.add(Row("Сборка", value=date.today().isoformat(), parent=device))
        system = self._group(page, "Система")
        system.add(Row("Ядро", value=platform.release()[:18], parent=system))
        system.add(Row("Архитектура", value=platform.machine(), parent=system))
        system.add(Row("Композитор", value="Sway / Wayland", parent=system))
        legal = self._group(page, "Правовая информация")
        lic = Row("Лицензия", chevron=True, parent=legal)
        lic.clicked.connect(lambda: self._alert(
            "MIT License", "iOSP распространяется по лицензии MIT. Шрифт SF Pro "
                           "принадлежит Apple и в поставку не входит.", ("Закрыть", "ok")))
        legal.add(lic)
        self.push(page)

    # --------------------------------------------------------- reactions
    def _on_brightness(self, value: float) -> None:
        self._brightness = value
        self.brightness_changed.emit(value)

    def _on_dnd(self, value: bool) -> None:
        self._dnd = value

    def _on_appearance(self, index: int) -> None:
        mode = "light" if index == 0 else "dark"
        theme.set_appearance(mode)
        self.appearance_changed.emit(mode)

    def _alert(self, title: str, text: str,
               actions: tuple[tuple[str, str], ...]) -> None:
        self._dialog = Alert(self, title, text, actions)
        self._dialog.show()

    def _toast(self, title: str, text: str) -> None:
        self._alert(title, text, (("Понятно", "ok"),))
