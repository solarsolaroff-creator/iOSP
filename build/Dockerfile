# Reproducible iOSP ISO build environment (Debian 12 = the target distro).
# Usage:
#   docker build -t iosp-iso -f build/Dockerfile .
#   docker run --rm --privileged -v "$PWD:/src" -w /src iosp-iso ./scripts/build-iso.sh amd64
FROM debian:bookworm

ENV DEBIAN_FRONTEND=noninteractive LC_ALL=C.UTF-8

RUN apt-get update && apt-get install -y --no-install-recommends \
        live-build \
        debootstrap \
        debian-archive-keyring \
        xorriso \
        isolinux \
        syslinux-common \
        grub-pc-bin \
        grub-efi-amd64-bin \
        squashfs-tools \
        dosfstools \
        mtools \
        ca-certificates \
        git \
        python3 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /src
CMD ["./scripts/build-iso.sh", "amd64"]
