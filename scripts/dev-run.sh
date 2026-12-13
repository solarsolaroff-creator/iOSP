#!/usr/bin/env bash
# Local development: windowed shell in a venv (no Wayland session needed).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV="$ROOT/.venv"

if [ ! -d "$VENV" ]; then
    python3 -m venv "$VENV"
    "$VENV/bin/pip" install --upgrade pip
    "$VENV/bin/pip" install -r "$ROOT/requirements.txt"
fi

cd "$ROOT/src/springboard"
exec "$VENV/bin/python" main.py --windowed --size "${IOSP_SIZE:-430x932}" "$@"
