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

build_static_dsk() {
    mkdir -p /usr/lib/cherries/staticfs

    sed -i 's/^#DisableSandbox/DisableSandbox/' /etc/pacman.conf # sandbox no worky in rootless container

    rm -rf /var/lib/pacman /var/cache/pacman /var/log/pacman.log # not needed, pacman stuff lives in /usr in Tartaria
    
    mkfs.erofs -zzstd,19 -C 65536 -E all-fragments,dedupe,fragdedupe=inode -L etc /etc.dsk /etc >/dev/null
    mkfs.erofs -zzstd,19 -C 65536 -E all-fragments,dedupe,fragdedupe=inode -L var /var.dsk /var >/dev/null
}

### main logic

main() {
    build_install_pkgs
    build_static_dsk
}

main