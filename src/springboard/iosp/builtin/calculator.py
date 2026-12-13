"""Калькулятор — iOS 16 layout and logic (painted keys, no stylesheets)."""
from __future__ import annotations

from PyQt6.QtCore import QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QPainter
from PyQt6.QtWidgets import QGridLayout, QVBoxLayout, QWidget

from .. import theme

DIGITS = "0123456789"
FUNCS = ("AC", "±", "%")
OPS = ("÷", "×", "−", "+")


def fmt(value: float) -> str:
    if value != value or value in (float("inf"), float("-inf")):
        return "Ошибка"
    if abs(value) < 1e-9:
        return "0"
    if abs(value) >= 1e12 or abs(value) < 1e-6:
        return f"{value:.6g}"
    text = f"{value:.10f}".rstrip("0").rstrip(".")
    whole, _, frac = text.partition(".")
    sign = "-" if whole.startswith("-") else ""
    grouped = f"{int(whole.lstrip('-')):,}".replace(",", " ")
    return sign + grouped + ("." + frac if frac else "")


class Key(QWidget):
    pressed = pyqtSignal(str)

    def __init__(self, label: str, kind: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._label = label
        self._kind = kind
        self._pressed = False
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumSize(56, 56)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self._pressed = True
            self.update()

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        if self._pressed:
            self._pressed = False
            self.update()
            if self.rect().contains(event.position().toPoint()):
                self.pressed.emit(self._label)

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        r = QRectF(self.rect()).adjusted(0, 0, 0, 0)
        radius = min(r.height(), r.width()) / 2.0
        if self._kind == "digit":
            bg = QColor("#333333") if theme.is_dark() else QColor("#F2F2F7")
            fg = theme.WHITE if theme.is_dark() else QColor("#1C1C1E")
        elif self._kind == "func":
            bg = QColor("#A5A5A5")
            fg = QColor("#1C1C1E")
        else:
            bg = QColor("#FF9F0A")
            fg = theme.WHITE
        if self._pressed:
            bg = bg.lighter(118) if theme.is_dark() else bg.darker(108)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(bg)
        p.drawRoundedRect(r, radius, radius)
        size = min(r.height() * 0.42, 34)
        p.setFont(theme.font(size, 500 if self._kind == "digit" else 400))
        p.setPen(fg)
        p.drawText(r, Qt.AlignmentFlag.AlignCenter, self._label)


class Display(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._text = "0"
        self.setMinimumHeight(110)

    def text(self) -> str:
        return self._text

    def set_text(self, text: str) -> None:
        self._text = text
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        pal = theme.palette()
        size = 76.0
        while size > 30 and len(self._text) * size * 0.55 > self.width() - 24:
            size -= 4
        p.setFont(theme.font(size, 300))
        p.setPen(pal.text)
        p.drawText(QRectF(12, 0, self.width() - 24, self.height()),
                   Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, self._text)


class CalculatorApp(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent, True)
        self._display = Display(self)
        self._acc: float | None = None
        self._pending: str | None = None
        self._typing = False
        self._current = "0"

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 60, 12, 16)
        layout.setSpacing(8)
        layout.addWidget(self._display, 0)
        grid = QGridLayout()
        grid.setSpacing(10)
        layout.addLayout(grid, 1)

        rows = (("AC", "func"), ("±", "func"), ("%", "func"), ("÷", "op"),
                ("7", "digit"), ("8", "digit"), ("9", "digit"), ("×", "op"),
                ("4", "digit"), ("5", "digit"), ("6", "digit"), ("−", "op"),
                ("1", "digit"), ("2", "digit"), ("3", "digit"), ("+", "op"),
                ("0", "digit"), (",", "digit"), ("=", "op"))
        self._keys: list[Key] = []
        index = 0
        for label, kind in rows:
            key = Key("." if label == "," else label, kind, self)
            key.pressed.connect(self._press)
            if label == "0":
                grid.addWidget(key, index // 4, 0, 1, 2)
            elif label == ",":
                grid.addWidget(key, index // 4, 2)
            elif label == "=":
                grid.addWidget(key, index // 4, 3)
            else:
                grid.addWidget(key, index // 4, index % 4)
            self._keys.append(key)
            index += 1

    # ------------------------------------------------------------- logic
    def _press(self, label: str) -> None:
        if label in DIGITS or label == ".":
            self._input(label)
        elif label == "AC":
            self._acc, self._pending, self._typing = None, None, False
            self._current = "0"
        elif label == "±":
            self._current = fmt(-self._value())
            self._typing = False
        elif label == "%":
            self._current = fmt(self._value() / 100.0)
            self._typing = False
        elif label in OPS:
            self._set_operator(label)
        elif label == "=":
            self._equals()
        self._display.set_text(self._current)

    def _value(self) -> float:
        try:
            return float(self._current.replace(" ", ""))
        except ValueError:
            return 0.0

    def _input(self, char: str) -> None:
        if not self._typing:
            self._current = "0" if char != "." else "0."
            self._typing = True
            return
        if char == "." and "." in self._current:
            return
        if self._current in ("0", "0.") and char != ".":
            self._current = char
            return
        if len(self._current.replace(" ", "").replace(".", "")) >= 12:
            return
        self._current += char

    def _compute(self, left: float, right: float, op: str) -> float:
        if op == "+":
            return left + right
        if op == "−":
            return left - right
        if op == "×":
            return left * right
        if op == "÷":
            return float("inf") if right == 0 else left / right
        return right

    def _set_operator(self, op: str) -> None:
        value = self._value()
        if self._acc is not None and self._pending and self._typing:
            self._acc = self._compute(self._acc, value, self._pending)
        else:
            self._acc = value
        self._pending = op
        self._typing = False
        self._current = fmt(self._acc)

    def _equals(self) -> None:
        if self._acc is None or not self._pending:
            return
        self._acc = self._compute(self._acc, self._value(), self._pending)
        self._current = fmt(self._acc)
        self._pending = None
        self._acc = None
        self._typing = False

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.fillRect(self.rect(), theme.palette().bg)
