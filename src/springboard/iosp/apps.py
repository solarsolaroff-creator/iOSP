"""App registry for the iOSP SpringBoard (stage 2: UI only)."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class App:
    key: str
    label: str
    glyph: str
    top: str
    bottom: str
    fg: str = "#FFFFFF"
    blurb: str = ""


HOME_APPS: tuple[App, ...] = (
    App("settings", "Настройки", "gear", "#B0B0B6", "#5C5C63",
        blurb="Тумблеры в стиле iOS: Wi-Fi, Bluetooth, звук, тема."),
    App("files", "Файлы", "folder", "#63B4FF", "#0A6CF0",
        blurb="Домашняя папка, USB-накопители, корзина."),
    App("calculator", "Калькулятор", "calculator", "#FFC65C", "#FF8A00",
        blurb="Научный режим, история вычислений."),
    App("camera", "Камера", "camera", "#7A7A82", "#313136",
        blurb="V4L2-превью через GStreamer."),
    App("photos", "Фото", "photos", "#FFFFFF", "#E7E7EC", fg="#FF9F0A",
        blurb="Сетка миниатюр и полноэкранный просмотр."),
    App("clock", "Часы", "clock", "#3A3A3E", "#0B0B0D",
        blurb="Будильники, таймер, секундомер."),
    App("maps", "Карты", "maps", "#9BE98F", "#2FA84F",
        blurb="Оффлайн-плитки OSM."),
    App("notes", "Заметки", "notes", "#FFF7C9", "#FFD60A", fg="#8A6D00",
        blurb="Локальные заметки в Markdown."),
    App("mail", "Почта", "mail", "#4CC4FF", "#0A6CF0",
        blurb="IMAP/SMTP клиент на Qt Network."),
    App("weather", "Погода", "weather", "#5CA9FF", "#0A5CFF",
        blurb="Данные met.no, анимация осадков."),
    App("appstore", "App Store", "appstore", "#39A9FF", "#0A5CFF",
        blurb="Каталог iosp-пакетов (.iosapp)."),
    App("health", "Здоровье", "health", "#FFFFFF", "#F1F1F6", fg="#FF375F",
        blurb="Шаги и сон из системного трекера."),
    App("wallet", "Кошелёк", "wallet", "#3C3C40", "#111114",
        blurb="Пропуска и карты лояльности."),
    App("reminders", "Напоминания", "reminders", "#FFFFFF", "#F1F1F6", fg="#FF9F0A",
        blurb="Списки задач с уведомлениями."),
    App("tv", "TV", "tv", "#2E2E33", "#09090B",
        blurb="Видеоплеер и DLNA."),
    App("terminal", "Терминал", "terminal", "#3D3D42", "#121214", fg="#5BF07A",
        blurb="pty через vte/QTermWidget — отладочный вход."),
)

DOCK_APPS: tuple[App, ...] = (
    App("phone", "Телефон", "phone", "#6BE585", "#12A94B"),
    App("safari", "Safari", "compass", "#3EC8FF", "#0A6CF0"),
    App("messages", "Сообщения", "message", "#63E06A", "#0CAF3F"),
    App("music", "Музыка", "music", "#FB5C74", "#E8153F"),
)

ALL_APPS: dict[str, App] = {a.key: a for a in HOME_APPS + DOCK_APPS}


def by_key(key: str) -> App:
    return ALL_APPS[key]
