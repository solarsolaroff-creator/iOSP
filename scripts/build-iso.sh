#!/usr/bin/env bash
# Build a bootable iOSP live ISO (Debian 12 base + Sway + SpringBoard).
# Run on a Debian/Ubuntu host as root:  sudo ./scripts/build-iso.sh [amd64]
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ARCH="${1:-amd64}"
BUILD="$ROOT/build/live-$ARCH"
INC="$BUILD/config/includes.chroot"

command -v lb >/dev/null 2>&1 || {
    echo "live-build is missing:  apt install live-build xorriso isolinux" >&2
    exit 1
}

if [ ! -f "$BUILD/config/binary" ]; then
    mkdir -p "$BUILD"
    cd "$BUILD"
    lb config \
        --architectures "$ARCH" \
        --distribution bookworm \
        --archive-areas "main contrib non-free-firmware" \
        --binary-images iso-hybrid \
        --bootappend-live "boot=live components quiet loglevel=3" \
        --debian-installer none \
        --apt-recommends false \
        --iso-application "iOSP" \
        --iso-publisher "iOSP — iOS Open Source Project" \
        --iso-volume "IOSP" \
        --memtest none
fi

# ---------------------------------------------------------------- staging
rm -rf "$INC"
mkdir -p "$INC/opt/iosp"
cp -a "$ROOT/src/springboard" "$INC/opt/iosp/springboard"
find "$INC/opt/iosp" -name '__pycache__' -prune -exec rm -rf {} +
[ -d "$ROOT/assets/fonts" ] && cp -a "$ROOT/assets" "$INC/opt/iosp/" || true

install -Dm755 "$ROOT/config/sway/iosp-session"      "$INC/opt/iosp/bin/iosp-shell"
install -Dm644 "$ROOT/config/sway/config"            "$INC/etc/iosp/sway.conf"
install -Dm644 "$ROOT/config/systemd/iosp-shell.service" \
    "$INC/etc/systemd/system/iosp-shell.service"
install -Dm644 "$ROOT/config/systemd/autologin.conf" \
    "$INC/etc/systemd/system/getty@tty1.service.d/autologin.conf"

install -Dm644 "$ROOT/config/live/packages.list.chroot" \
    "$BUILD/config/package-lists/iosp.list.chroot"
mkdir -p "$BUILD/config/hooks/normal"
install -m755 "$ROOT/config/live/0100-iosp.hook.chroot" \
    "$BUILD/config/hooks/normal/0100-iosp.hook.chroot"

# ---------------------------------------------------------------- build
cd "$BUILD"
lb build

mkdir -p "$ROOT/dist"
OUT="$ROOT/dist/iosp-$ARCH-$(date +%Y%m%d).iso"
cp "$BUILD"/live-image-*.hybrid.iso "$OUT"
sha256sum "$OUT" | tee "$OUT.sha256"

cat <<EOF

ISO ready: $OUT
Boot in QEMU:
  qemu-system-x86_64 -m 4096 -enable-kvm -cdrom "$OUT" -vga virtio
Boot on hardware: dd if="$OUT" of=/dev/sdX bs=4M status=progress oflag=sync
EOF
