"""Safari — QtWebEngine when installed, otherwise a Qt Network reader."""
from __future__ import annotations

from urllib.parse import quote_plus

from PyQt6.QtCore import Qt, QUrl, pyqtSignal
from PyQt6.QtGui import QPainter, QPen
from PyQt6.QtNetwork import QNetworkAccessManager, QNetworkRequest
from PyQt6.QtWidgets import QFrame, QLineEdit, QTextBrowser, QVBoxLayout, QWidget

from .. import theme
from ..uikit import Alert, IconButton

try:  # optional dependency: python3-pyqt6.qtwebengine
    from PyQt6.QtWebEngineWidgets import QWebEngineView

    HAVE_WEBENGINE = True
except Exception:  # noqa: BLE001
    QWebEngineView = None  # type: ignore[assignment]
    HAVE_WEBENGINE = False

START_HTML = """<html><body style="background:#000000;color:#ffffff;
font-family:system-ui,sans-serif;padding:24px">
<h1 style="font-size:32px;margin:0 0 4px 0">Safari</h1>
<p style="color:#8e8e93;margin:0 0 24px 0">Избранное</p>
<p><a href="https://example.com" style="color:#0a84ff;font-size:17px">example.com</a></p>
<p><a href="https://wikipedia.org" style="color:#0a84ff;font-size:17px">wikipedia.org</a></p>
<p><a href="https://github.com/iosp" style="color:#0a84ff;font-size:17px">github.com/iosp</a></p>
<p style="color:#8e8e93;margin-top:28px;font-size:13px">
Stage 3: стартовая страница. Введите адрес в строке сверху.</p>
</body></html>"""


class AddressBar(QWidget):
    submitted = pyqtSignal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedHeight(100)
        self.field = QLineEdit(self)
        self.field.setPlaceholderText("Поиск или веб-сайт")
        self.field.setClearButtonEnabled(True)
        self.field.returnPressed.connect(
            lambda: self.submitted.emit(self.field.text()))
        self.apply_theme()

    def apply_theme(self) -> None:
        pal = theme.palette()
        self.field.setStyleSheet(
            "QLineEdit{"
            f"background:rgba({pal.fill.red()},{pal.fill.green()},"
            f"{pal.fill.blue()},{pal.fill.alpha()});"
            f"color:{pal.text.name()};border:none;border-radius:19px;"
            "padding:0 14px;font-size:16px;}"
            f"QLineEdit:focus{{background:rgba({pal.fill.red()},"
            f"{pal.fill.green()},{pal.fill.blue()},"
            f"{min(255, pal.fill.alpha() + 30)});}}")
        self.field.update()

    def set_text(self, text: str) -> None:
        if not self.field.hasFocus():
            self.field.setText(text)

    def resizeEvent(self, event) -> None:  # noqa: N802
        self.field.setGeometry(14, 52, self.width() - 28, 38)
        super().resizeEvent(event)

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.fillRect(self.rect(), theme.palette().bg)


class Toolbar(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedHeight(58)
        self.back = IconButton("chevron_left", 36, parent=self)
        self.forward = IconButton("chevron_right", 36, parent=self)
        self.share = IconButton("ellipsis", 36, parent=self)
        self.new_tab = IconButton("plus", 36, parent=self)

    def place(self) -> None:
        w, h = self.width(), self.height()
        y = (h - 36) // 2
        step = (w - 24) / 4.0
        for i, button in enumerate((self.back, self.forward, self.share, self.new_tab)):
            button.move(int(12 + i * step + (step - 36) / 2), y)

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        pal = theme.palette()
        p.fillRect(self.rect(), pal.bg)
        p.setPen(QPen(pal.separator))
        p.drawLine(0, 0, self.width(), 0)


class SafariApp(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent, True)
        self._history: list[str] = []
        self._index = -1
        self._net = QNetworkAccessManager(self)
        self._net.finished.connect(self._on_reply)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 46, 0, 0)
        layout.setSpacing(0)
        self.bar = AddressBar(self)
        self.bar.submitted.connect(self._navigate)
        layout.addWidget(self.bar)

        if HAVE_WEBENGINE:
            self._view = QWebEngineView(self)
            self._view.setHtml(START_HTML, QUrl("about:blank"))
        else:
            self._view = QTextBrowser(self)
            self._view.setOpenLinks(False)
            self._view.setFrameShape(QFrame.Shape.NoFrame)
            self._view.anchorClicked.connect(lambda url: self._navigate(url.toString()))
            self._view.setHtml(START_HTML)
        layout.addWidget(self._view, 1)

        self.toolbar = Toolbar(self)
        self.toolbar.back.clicked.connect(self._go_back)
        self.toolbar.forward.clicked.connect(self._go_forward)
        self.toolbar.share.clicked.connect(self._show_about)
        self.toolbar.new_tab.clicked.connect(self._show_about)
        layout.addWidget(self.toolbar)

    def resizeEvent(self, event) -> None:  # noqa: N802
        self.toolbar.place()
        super().resizeEvent(event)

    def refresh_theme(self) -> None:
        self.bar.apply_theme()
        self.update()

    # ----------------------------------------------------------- actions
    def _navigate(self, text: str) -> None:
        text = (text or "").strip()
        if not text or text.startswith("about:"):
            return
        if "://" in text:
            url = text
        elif "." in text and " " not in text:
            url = "https://" + text
        else:
            url = "https://duckduckgo.com/?q=" + quote_plus(text)
        self._load(url)

    def _load(self, url: str) -> None:
        self._history = self._history[: self._index + 1] + [url]
        self._index = len(self._history) - 1
        self.bar.set_text(url)
        if HAVE_WEBENGINE:
            self._view.setUrl(QUrl(url))
        else:
            self._net.get(QNetworkRequest(QUrl(url)))

    def _go_back(self) -> None:
        if self._index > 0:
            self._index -= 1
            self._open_history()
        elif HAVE_WEBENGINE:
            self._view.back()

    def _go_forward(self) -> None:
        if self._index < len(self._history) - 1:
            self._index += 1
            self._open_history()
        elif HAVE_WEBENGINE:
            self._view.forward()

    def _open_history(self) -> None:
        url = self._history[self._index]
        self.bar.set_text(url)
        if HAVE_WEBENGINE:
            self._view.setUrl(QUrl(url))
        else:
            self._net.get(QNetworkRequest(QUrl(url)))

    def _on_reply(self, reply) -> None:
        if HAVE_WEBENGINE:
            reply.deleteLater()
            return
        data = bytes(reply.readAll().data())
        if reply.error():
            self._view.setHtml(
                f"<h3 style='color:#ff453a'>Не удалось открыть</h3>"
                f"<p style='color:#8e8e93'>{reply.errorString()}</p>")
        else:
            self._view.setHtml(data.decode("utf-8", "replace"),
                               reply.url())
        reply.deleteLater()

    def _show_about(self) -> None:
        self._dialog = Alert(
            self, "Safari",
            "Табы, история и закладки — этап 5. Движок: "
            + ("QtWebEngine" if HAVE_WEBENGINE else "QTextBrowser (Qt Network)"),
            (("Понятно", "ok"),))
        self._dialog.show()
