#!/usr/bin/env bash
# Build the ISO in Docker (works on any machine with Docker, no Debian host needed).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ARCH="${1:-amd64}"
mkdir -p "$ROOT/dist"

docker build -t iosp-iso "$ROOT/build"
docker run --rm --privileged \
    -v "$ROOT/dist:/src/dist" \
    -v "$ROOT/build/live-$ARCH:/src/build/live-$ARCH" \
    iosp-iso "$ARCH"

ls -lh "$ROOT/dist"
