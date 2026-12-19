# SPDX-License-Identifier: GPL-3.0-only

### imports

import logging
import os
from pathlib import Path
from typing import Final

from shared.utils import CommandError, run

from .constants import (
    ovldir_struct,
    placeholder_dirs,
    rfsdir_struct,
    symlinked_dirs,
)
from .utilities import dir_isactive, get_runtime_dir, mount_overlay

### set local constants

logger = logging.getLogger("filesystemd(rootfs_steps)")
runtime_dir: Final = get_runtime_dir()

### mount steps for Ambourne filesystems


def mount_step_base(user_dir: Path, suid_start: int, sgid_start: int, *_: int) -> None:
    logger.info("(1/2) Preparing base directories.")

    if user_dir.is_dir():
        for directory in (user_dir / "rootfs").glob("*"):
            run(["umount", directory], check=False)

        if dir_isactive(user_dir):
            raise RuntimeError("mounts present")

        run(["rm", "--one-file-system", "-rf", *user_dir.glob("*")], timeout=600)

    for directory in ovldir_struct + rfsdir_struct:
        (user_dir / directory).mkdir(parents=True, exist_ok=True)

    for directory in symlinked_dirs:
        os.symlink(f"usr/{directory}", user_dir / "rootfs" / directory)

    for directory in placeholder_dirs + symlinked_dirs:
        os.chown(
            user_dir / "rootfs" / directory,
            suid_start,
            sgid_start,
            follow_symlinks=False,
        )

    os.chown(user_dir / "rootfs", suid_start, sgid_start)
    os.chown(user_dir, suid_start, sgid_start)
    os.chmod(user_dir, 0o700)


def mount_step_overlay(
    user_dir: Path, suid_start: int, sgid_start: int, suid_range: int, sgid_range: int
) -> None:
    logger.info("(2/2) Mounting overlay filesystems.")

    for directory in ("etc", "var"):
        mount_overlay(
            runtime_dir / "seeds" / directory,
            user_dir / "overlayfs" / directory / "upper",
            user_dir / "overlayfs" / directory / "work",
            user_dir / "rootfs" / directory,
            suid_start=suid_start,
            suid_range=suid_range,
            sgid_start=sgid_start,
            sgid_range=sgid_range,
        )

    for directory in ("srv", "opt", "usr"):
        mount_overlay(
            Path(f"/{directory}"),
            user_dir / "overlayfs" / directory / "upper",
            user_dir / "overlayfs" / directory / "work",
            user_dir / "rootfs" / directory,
            suid_start=suid_start,
            suid_range=suid_range,
            sgid_start=sgid_start,
            sgid_range=sgid_range,
        )

    mount_overlay(
        Path("/sysusr"),
        user_dir / "overlayfs/usr/upper",
        user_dir / "overlayfs/usr/work",
        user_dir / "rootfs/usr",
        suid_start=suid_start,
        suid_range=suid_range,
        sgid_start=sgid_start,
        sgid_range=sgid_range,
    )


### unmount steps for Ambourne filesystems


def unmount_step_recurse(user_dir: Path, *_: str) -> None:
    logger.info("(1/2) Unmounting overlay filesystems.")

    for directory in (user_dir / "rootfs").glob("*"):
        try:
            run(["umount", directory], check=False, timeout=15)
        except (CommandError, OSError) as err:
            logger.warning("Failed to unmount directory %s.", err)


def unmount_step_clean(user_dir: Path, *_: str) -> None:
    logger.info("(2/2) Cleaning base directories.")

    if dir_isactive(user_dir):
        raise RuntimeError("unhandled mounts present in rootfs")
    else:
        run(["rm", "--one-file-system", "-rf", *user_dir.glob("*")], timeout=600)
