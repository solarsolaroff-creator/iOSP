"""Файлы — iOS-style file browser with text and image previews."""
from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QPainter, QPixmap
from PyQt6.QtWidgets import QFrame, QLabel, QPlainTextEdit, QWidget

from .. import theme
from ..uikit import Group, Row, Switch
from .base import AppScreen

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif"}
TEXT_SUFFIXES = {".txt", ".md", ".py", ".cfg", ".conf", ".json", ".log",
                 ".sh", ".ini", ".yaml", ".yml", ".toml", ".csv", ".html", ".css"}


def human_size(size: int) -> str:
    value = float(size)
    for unit in ("Б", "КБ", "МБ", "ГБ"):
        if value < 1024 or unit == "ГБ":
            return f"{value:.0f} {unit}" if unit == "Б" else f"{value:.1f} {unit}"
        value /= 1024.0
    return f"{size} Б"


class TextPreview(QPlainTextEdit):
    def __init__(self, text: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        pal = theme.palette()
        self.setPlainText(text)
        self.setReadOnly(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setStyleSheet(
            f"QPlainTextEdit{{background:transparent;color:{pal.text.name()};"
            "font-family:monospace;font-size:13px;border:none;}}")
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setFixedHeight(360)


class ImagePreview(QWidget):
    def __init__(self, path: Path, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._pixmap = QPixmap(str(path))
        self.setFixedHeight(320)
        self._name = path.name

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        if self._pixmap.isNull():
            p.setPen(theme.palette().text_secondary)
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "Не удалось открыть")
            return
        area = QRectF(self.rect()).adjusted(8, 8, -8, -8)
        scaled = self._pixmap.scaled(area.size().toSize(),
                                     Qt.AspectRatioMode.KeepAspectRatio,
                                     Qt.TransformationMode.SmoothTransformation)
        x = area.left() + (area.width() - scaled.width()) / 2
        y = area.top() + (area.height() - scaled.height()) / 2
        p.drawPixmap(int(x), int(y), scaled)


class FilesApp(AppScreen):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__("Файлы", parent)
        self._show_hidden = False
        root = self.new_page()
        root.page_title = "Файлы"
        self._build_root(root)
        self.push(root, animated=False)

    # ------------------------------------------------------------ helpers
    def _group(self, page, title: str = "") -> Group:
        group = Group(title, page)
        page.add(group)
        page.add_spacing(22)
        return group

    def _open(self, path: Path) -> None:
        try:
            entries = sorted(path.iterdir(),
                             key=lambda p: (p.is_file(), p.name.lower()))
        except OSError as exc:
            self._notice(path.name or str(path), f"Нет доступа: {exc}")
            return
        page = self.new_page()
        page.page_title = path.name or str(path)
        group = self._group(page)
        shown = 0
        for entry in entries:
            if entry.name.startswith(".") and not self._show_hidden:
                continue
            if shown >= 300:
                break
            shown += 1
            is_dir = entry.is_dir()
            value = ""
            if not is_dir:
                try:
                    value = human_size(entry.stat().st_size)
                except OSError:
                    value = "—"
            row = Row(entry.name, value=value, chevron=is_dir,
                      glyph="folder" if is_dir else "notes",
                      glyph_color=theme.palette().tint if is_dir
                      else theme.palette().text_secondary,
                      parent=group)
            if is_dir:
                row.clicked.connect(lambda _=False, p=entry: self._open(p))
            else:
                row.clicked.connect(lambda _=False, p=entry: self._preview(p))
            group.add(row)
        if shown == 0:
            empty = QLabel("Пусто", page)
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setStyleSheet(
                f"color:{theme.palette().text_secondary.name()};font-size:15px;")
            empty.setFixedHeight(120)
            page.add(empty)
        self.push(page)

    def _preview(self, path: Path) -> None:
        page = self.new_page()
        page.page_title = path.name
        suffix = path.suffix.lower()
        if suffix in IMAGE_SUFFIXES:
            page.add(ImagePreview(path, page))
        else:
            try:
                text = path.read_text(encoding="utf-8", errors="replace")[:20000]
            except OSError as exc:
                self._notice(path.name, f"Не удалось прочитать: {exc}")
                return
            page.add(TextPreview(text, page))
        info = self._group(page)
        try:
            stat = path.stat()
            info.add(Row("Размер", value=human_size(stat.st_size), parent=info))
        except OSError:
            pass
        info.add(Row("Тип", value=suffix or "без расширения", parent=info))
        self.push(page)

    def _build_root(self, page) -> None:
        home = Path.home()
        locations = (
            ("Домашняя папка", home),
            ("Документы", home / "Documents"),
            ("Загрузки", home / "Downloads"),
            ("Картинки", home / "Pictures"),
            ("Корень", Path("/etc")),
        )
        group = self._group(page, "Места")
        for label, path in locations:
            if not path.exists():
                continue
            row = Row(label, value=path.name, chevron=True, glyph="folder",
                      parent=group)
            row.clicked.connect(lambda _=False, p=path: self._open(p))
            group.add(row)
        options = self._group(page, "Параметры")
        hidden = Switch(self._show_hidden, page)
        hidden.toggled.connect(self._on_hidden)
        options.add(Row("Показывать скрытые", trailing=hidden, parent=options))

    def _on_hidden(self, value: bool) -> None:
        self._show_hidden = value

    def _notice(self, title: str, text: str) -> None:
        from ..uikit import Alert

        self._dialog = Alert(self, title, text, (("Понятно", "ok"),))
        self._dialog.show()
