"""iOSP design tokens: colours, typography, wallpaper.

SF Pro Display is Apple's proprietary font: it must NOT be redistributed.
Put a licensed copy into assets/fonts/ for a local build, otherwise the
shell falls back to Inter / Helvetica / DejaVu Sans.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PyQt6.QtGui import QColor, QFont, QFontDatabase

_HERE = Path(__file__).resolve()
ROOT = _HERE.parents[3]

# repo layout (src/springboard/iosp) / installed layout (/opt/iosp/springboard/iosp)
_FONT_CANDIDATES = (
    _HERE.parents[2] / "assets" / "fonts",
    _HERE.parents[3] / "assets" / "fonts",
    Path("/opt/iosp/assets/fonts"),
    Path("/usr/share/iosp/fonts"),
)
FONT_DIR = next((path for path in _FONT_CANDIDATES if path.is_dir()),
                _FONT_CANDIDATES[0])

PREFERRED_FAMILIES = (
    "SF Pro Display", "SF Pro Text", "Inter Display",
    "Inter", "Helvetica Neue", "DejaVu Sans",
)
_WEIGHTS = {
    100: QFont.Weight.Thin,
    200: QFont.Weight.ExtraLight,
    300: QFont.Weight.Light,
    400: QFont.Weight.Normal,
    500: QFont.Weight.Medium,
    600: QFont.Weight.DemiBold,
    700: QFont.Weight.Bold,
    800: QFont.Weight.ExtraBold,
    900: QFont.Weight.Black,
}

WHITE = QColor("#FFFFFF")
WHITE_80 = QColor(255, 255, 255, 204)
WHITE_60 = QColor(255, 255, 255, 153)
WHITE_40 = QColor(255, 255, 255, 102)
WHITE_22 = QColor(255, 255, 255, 56)
WHITE_12 = QColor(255, 255, 255, 31)
BLACK = QColor("#000000")
TEXT = QColor("#FFFFFF")
TEXT_DIM = QColor(235, 235, 245, 153)

PANEL = QColor(28, 28, 32, 236)
PANEL_BORDER = QColor(255, 255, 255, 34)
CARD = QColor(255, 255, 255, 26)
CARD_STRONG = QColor(255, 255, 255, 44)

TINT_BLUE = QColor("#0A84FF")
TINT_GREEN = QColor("#30D158")
TINT_ORANGE = QColor("#FF9F0A")
TINT_PINK = QColor("#FF375F")
TINT_RED = QColor("#FF453A")
TINT_PURPLE = QColor("#5E5CE6")

WALL_TOP = QColor("#0C0A20")
WALL_MID = QColor("#38206B")
WALL_ACCENT = QColor("#8A3FF2")
WALL_BOTTOM = QColor("#06050E")

_family_cache: str | None = None


def load_fonts() -> None:
    """Register every ttf/otf dropped into assets/fonts/."""
    if not FONT_DIR.is_dir():
        return
    for path in sorted(FONT_DIR.iterdir()):
        if path.suffix.lower() in {".ttf", ".otf"}:
            QFontDatabase.addApplicationFont(str(path))


def family() -> str:
    global _family_cache
    if _family_cache:
        return _family_cache
    available = set(QFontDatabase.families())
    for name in PREFERRED_FAMILIES:
        if name in available:
            _family_cache = name
            break
    else:
        _family_cache = QFont().defaultFamily() or "Sans Serif"
    return _family_cache


def font(size_px: float, weight: int = 400, spacing: float = 0.0) -> QFont:
    f = QFont(family())
    f.setPixelSize(max(1, int(round(size_px))))
    nearest = min(_WEIGHTS, key=lambda v: abs(v - weight))
    f.setWeight(_WEIGHTS[nearest])
    f.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
    if spacing:
        f.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, spacing)
    return f


# ---------------------------------------------------------------- metrics
PAD = 16
ROW_H = 44
RADIUS_CARD = 12
RADIUS_GROUP = 10
RADIUS_SHEET = 16
SWITCH_W, SWITCH_H = 51, 31


@dataclass(frozen=True)
class Palette:
    name: str
    bg: QColor
    card: QColor
    elevated: QColor
    text: QColor
    text_secondary: QColor
    separator: QColor
    tint: QColor
    fill: QColor
    nav: QColor
    switch_off: QColor


DARK_PALETTE = Palette(
    "dark",
    QColor("#000000"), QColor("#1C1C1E"), QColor("#2C2C2E"),
    QColor("#FFFFFF"), QColor(235, 235, 245, 158),
    QColor(84, 84, 88, 150), QColor("#0A84FF"),
    QColor(120, 120, 128, 92), QColor(28, 28, 30, 238),
    QColor(120, 120, 128, 82),
)

LIGHT_PALETTE = Palette(
    "light",
    QColor("#F2F2F7"), QColor("#FFFFFF"), QColor("#FFFFFF"),
    QColor("#000000"), QColor(60, 60, 67, 153),
    QColor(60, 60, 67, 74), QColor("#007AFF"),
    QColor(118, 118, 128, 30), QColor(249, 249, 249, 240),
    QColor(120, 120, 128, 40),
)

_appearance = "dark"


def palette() -> Palette:
    return LIGHT_PALETTE if _appearance == "light" else DARK_PALETTE


def set_appearance(mode: str) -> None:
    global _appearance
    _appearance = "light" if mode == "light" else "dark"


def is_dark() -> bool:
    return _appearance != "light"


def wallpaper_colors() -> tuple[QColor, QColor, QColor]:
    if is_dark():
        return WALL_TOP, WALL_MID, WALL_BOTTOM
    return QColor("#FFE3F1"), QColor("#CDBBFF"), QColor("#D9ECFF")


def on_wallpaper() -> tuple[QColor, QColor, QColor]:
    """Text colours that stay readable on the wallpaper in both themes."""
    if is_dark():
        return WHITE, WHITE_80, WHITE_60
    return QColor("#1C1C1E"), QColor(60, 60, 67, 200), QColor(60, 60, 67, 150)


def dock_colors() -> tuple[QColor, QColor, QColor]:
    if is_dark():
        return CARD_STRONG, CARD, WHITE_22
    return QColor(255, 255, 255, 150), QColor(255, 255, 255, 110), QColor(0, 0, 0, 24)


