#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only

### script setup

set -ouex pipefail

### build steps

build_install_pkgs() {
    pacman -Syu --noconfirm --needed \
        base \
        dbus \
        shadow \
        bash \
        bash-completion \
        curl \
        erofs-utils \
        glibc-locales \
        jq \
        less \
        lsof \
        man-db \
        nano \
        openssh \
        rsync \
        tar \
        udev \
        unzip \
        usbutils \
        wget \
        atuin \
        fastfetch \
        git \
        vim \
        nvim \
        reflector >/dev/null
}

build_seed_dsks() {
    sed -i 's/^#DisableSandbox/DisableSandbox/' /etc/pacman.conf # sandbox no worky in rootless container

    rm -rf /var/lib/pacman /var/cache/pacman /var/log/pacman.log # not needed, pacman stuff lives in /usr in Tartaria
    
    mkfs.erofs -zzstd,19 -C65536 -Eall-fragments,dedupe,fragdedupe=inode -T0 -Uclear -L etc /etc.dsk /etc >/dev/null
    mkfs.erofs -zzstd,19 -C65536 -Eall-fragments,dedupe,fragdedupe=inode -T0 -Uclear -L var /var.dsk /var >/dev/null
}

build_get_bins() {
    mkdir -p /usr/libexec/
    
    wget -q https://github.com/1player/host-spawn/releases/download/v1.6.2/host-spawn-x86_64 -O /usr/libexec/host-spawn
    chmod +x /usr/libexec/host-spawn
}

### main logic

main() {
    build_install_pkgs
    build_seed_dsks
    build_get_bins
}

main