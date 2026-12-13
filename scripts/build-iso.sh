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

# Disable live-build kernel auto-detection (broken Contents path on bookworm).
for _lb in /usr/lib/live/build/chroot_linux-image /usr/lib/live/build/lb_chroot_linux-image; do
    if [ -f "$_lb" ] && ! grep -q "iOSP: disabled" "$_lb"; then
        sed -i '2i # iOSP: disabled (kernel installed via package list)\nexit 0' "$_lb" || true
    fi
done

mkdir -p "$BUILD"
cd "$BUILD"

# Always (re)configure so option changes take effect.
lb config \
    --mode debian \
    --architectures "$ARCH" \
    --distribution bookworm \
    --archive-areas "main contrib non-free-firmware" \
    --mirror-bootstrap "http://deb.debian.org/debian/" \
    --mirror-chroot "http://deb.debian.org/debian/" \
    --mirror-binary "http://deb.debian.org/debian/" \
    --security false \
    --binary-images iso-hybrid \
    --linux-packages "linux-image" \
    --linux-flavours "$ARCH" \
    --bootappend-live "boot=live components quiet loglevel=3 systemd.show_status=0 hostname=iosp username=iosp" \
    --debian-installer none \
    --apt-recommends false \
    --apt-indices false \
    --iso-application "iOSP" \
    --iso-publisher "iOSP — iOS Open Source Project" \
    --iso-volume "IOSP" \
    --memtest none

# Force bootloader config in a way compatible with old & new live-build.
case "$ARCH" in
    amd64) BOOTLOADERS="syslinux,grub-efi" ;;
    arm64) BOOTLOADERS="grub-efi" ;;
    *)     BOOTLOADERS="syslinux" ;;
esac
if [ -f config/binary ]; then
    sed -i "s/^LB_BOOTLOADERS=.*/LB_BOOTLOADERS=\"$BOOTLOADERS\"/" config/binary || true
    sed -i "s/^LB_BOOTLOADER=.*/LB_BOOTLOADER=\"$BOOTLOADERS\"/" config/binary || true
    grep -q '^LB_BOOTLOADERS=' config/binary || echo "LB_BOOTLOADERS=\"$BOOTLOADERS\"" >> config/binary
fi

# Disable live-build's kernel auto-detection (it tries to fetch Contents-*.gz
# from an old path and fails on bookworm). We install the kernel via the
# package list ourselves.
for f in config/chroot config/common config/binary; do
    [ -f "$f" ] || continue
    sed -i 's/^LB_LINUX_PACKAGES=.*/LB_LINUX_PACKAGES=""/' "$f" || true
    sed -i 's/^LB_LINUX_FLAVOURS=.*/LB_LINUX_FLAVOURS=""/' "$f" || true
done
# Also drop the helper if present (belt and suspenders).
rm -f config/chroot_linux-image config/bootstrap_linux-image 2>/dev/null || true

# ---------------------------------------------------------------- staging
rm -rf "$INC"
mkdir -p "$INC/opt/iosp"
cp -a "$ROOT/src/springboard" "$INC/opt/iosp/springboard"
find "$INC/opt/iosp" -name '__pycache__' -prune -exec rm -rf {} +
[ -d "$ROOT/assets" ] && cp -a "$ROOT/assets" "$INC/opt/iosp/" || true

install -Dm755 "$ROOT/config/sway/iosp-session"      "$INC/opt/iosp/bin/iosp-shell"
install -Dm644 "$ROOT/config/sway/config"            "$INC/etc/iosp/sway.conf"
install -Dm644 "$ROOT/config/systemd/iosp-shell.service" \
    "$INC/etc/systemd/system/iosp-shell.service"
install -Dm644 "$ROOT/config/systemd/autologin.conf" \
    "$INC/etc/systemd/system/getty@tty1.service.d/autologin.conf"

# write package list and swap kernel name per arch
sed "s/^linux-image-amd64$/linux-image-$ARCH/" \
    "$ROOT/config/live/packages.list.chroot" > "$BUILD/config/package-lists/iosp.list.chroot"
mkdir -p "$BUILD/config/hooks/normal"
install -m755 "$ROOT/config/live/0100-iosp.hook.chroot" \
    "$BUILD/config/hooks/normal/0100-iosp.hook.chroot"

# ---------------------------------------------------------------- build
cd "$BUILD"
lb build

mkdir -p "$ROOT/dist"
OUT="$ROOT/dist/iosp-$ARCH-$(date +%Y%m%d).iso"
ISO=$(ls "$BUILD"/live-image-*.hybrid.iso "$BUILD"/live-image-*.iso "$BUILD"/*.iso 2>/dev/null | head -1)
if [ -z "$ISO" ]; then
    echo "ISO not found in $BUILD" >&2
    ls -la "$BUILD" >&2 || true
    exit 1
fi
cp "$ISO" "$OUT"
( cd "$ROOT/dist" && sha256sum "$(basename "$OUT")" > "$(basename "$OUT").sha256" )

cat <<EOF

ISO ready: $OUT
Boot in QEMU:
  qemu-system-x86_64 -m 4096 -enable-kvm -cdrom "$OUT" -vga virtio
Boot on hardware: dd if="$OUT" of=/dev/sdX bs=4M status=progress oflag=sync
EOF
