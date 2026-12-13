#!/usr/bin/env bash
# Build the ISO in Docker (works on any machine with Docker, no Debian host needed).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ARCH="${1:-amd64}"
mkdir -p "$ROOT/dist"

docker build -t iosp-iso -f "$ROOT/build/Dockerfile" "$ROOT"
docker run --rm --privileged \
    -v "$ROOT:/src" \
    -w /src \
    iosp-iso ./scripts/build-iso.sh "$ARCH"

ls -lh "$ROOT/dist"
