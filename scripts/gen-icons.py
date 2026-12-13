"""Export app icons as SVG into assets/icons/ (used from stage 3 onward)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "springboard"))

from PyQt6.QtCore import QRectF, QSize  # noqa: E402
from PyQt6.QtGui import QColor, QGuiApplication, QPainter  # noqa: E402

try:
    from PyQt6.QtSvg import QSvgGenerator  # noqa: E402
except ImportError:  # QtSvg is optional for running the shell
    QSvgGenerator = None

from iosp.apps import HOME_APPS, DOCK_APPS, App  # noqa: E402
from iosp.icons import paint_glyph, paint_squircle  # noqa: E402

SIZE = 512


def export(app: App, out_dir: Path) -> Path:
    gen = QSvgGenerator()
    out = out_dir / f"{app.key}.svg"
    gen.setFileName(str(out))
    gen.setSize(QSize(SIZE, SIZE))
    gen.setViewBox(QRectF(0, 0, SIZE, SIZE))
    gen.setTitle(f"iOSP {app.label}")
    gen.setDescription("iOSP squircle icon, generated from src/springboard/iosp")
    painter = QPainter(gen)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    rect = QRectF(0, 0, SIZE, SIZE)
    paint_squircle(painter, rect, QColor(app.top), QColor(app.bottom))
    paint_glyph(painter, app.glyph,
                QRectF(SIZE * 0.255, SIZE * 0.255, SIZE * 0.49, SIZE * 0.49),
                QColor(app.fg))
    painter.end()
    return out


def main() -> int:
    if QSvgGenerator is None:
        print("PyQt6.QtSvg is required: pip install PyQt6", file=sys.stderr)
        return 1
    QGuiApplication(sys.argv[:1])
    out_dir = ROOT / "assets" / "icons"
    out_dir.mkdir(parents=True, exist_ok=True)
    for entry in HOME_APPS + DOCK_APPS:
        print("wrote", export(entry, out_dir).relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
