"""iOSP SpringBoard entry point.

    python3 main.py --windowed --size 430x932     # dev, windowed
    python3 main.py                               # kiosk, full screen
    python3 main.py --hide-cursor                 # touch devices
    python3 main.py --frame --size 1280x800       # phone on a desktop screen
"""
from __future__ import annotations

import argparse
import os
import sys

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication

from iosp import theme
from iosp.frame import PhoneFrame
from iosp.shell import Shell


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="iosp-springboard")
    parser.add_argument("--windowed", action="store_true", help="run as a desktop window")
    parser.add_argument("--size", default="430x932", help="window size, e.g. 430x932")
    parser.add_argument("--unlocked", action="store_true", help="skip the lock screen")
    parser.add_argument("--hide-cursor", action="store_true", help="blank the pointer")
    parser.add_argument("--frame", action="store_true",
                        help="keep the phone-shaped viewport on wide screens")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    if os.environ.get("WAYLAND_DISPLAY"):
        os.environ.setdefault("QT_QPA_PLATFORM", "wayland")

    app = QApplication([sys.argv[0]])
    app.setApplicationName("iOSP SpringBoard")
    app.setApplicationDisplayName("iOSP")
    app.setOrganizationName("iOSP")
    theme.load_fonts()

    if args.hide_cursor:
        app.setOverrideCursor(Qt.CursorShape.BlankCursor)

    shell = Shell()
    frame: PhoneFrame | None = None
    if args.windowed and not args.frame:
        width, height = (int(v) for v in args.size.lower().split("x"))
        shell.resize(width, height)
        shell.show()
    else:
        frame = PhoneFrame(shell)
        frame.setWindowTitle("iOSP")
        if args.windowed:
            width, height = (int(v) for v in args.size.lower().split("x"))
            frame.resize(width, height)
            frame.show()
        else:
            frame.showFullScreen()
            frame.setFocus()
    shell.setFocus()
    if args.unlocked:
        shell.lock.hide()
        shell._unlock()  # noqa: SLF001 — dev shortcut
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
