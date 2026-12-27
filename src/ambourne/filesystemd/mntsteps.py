# SPDX-License-Identifier: GPL-3.0-only

### imports

import logging
import os
from pathlib import Path
from typing import Final

from shared.utils import CommandError, run_norm

from .constants import (
    OVERLAY_DIR_STRUCT,
    PLACEHOLDER_DIRS,
    ROOTFS_DIR_STRUCT,
    SYMLINKED_DIRS,
)
from .utilities import dir_has_mounts, get_runtime_dir, mount_overlay

### set local constants

LOGGER: Final[logging.Logger] = logging.getLogger("filesystemd(rootfs_steps)")
RUNTIME_DIR: Final[Path] = get_runtime_dir()

### mount steps for Ambourne filesystems


def mount_step_base(
    usr_dir: Path, usr_subuid_start: int, usr_subgid_start: int, *_: int
) -> None:
    LOGGER.info("(1/2) Preparing base directories.")

    if usr_dir.is_dir():
        for directory in (usr_dir / "rootfs").glob("*"):
            run_norm(["umount", directory], check=False)

        if dir_has_mounts(usr_dir):
            raise RuntimeError("mounts present")

        run_norm(["rm", "--one-file-system", "-rf", *usr_dir.glob("*")], timeout=600)

    for directory in OVERLAY_DIR_STRUCT + ROOTFS_DIR_STRUCT:
        (usr_dir / directory).mkdir(parents=True, exist_ok=True)

    for directory in SYMLINKED_DIRS:
        os.symlink(f"usr/{directory}", usr_dir / "rootfs" / directory)

    for directory in PLACEHOLDER_DIRS + SYMLINKED_DIRS:
        os.chown(
            usr_dir / "rootfs" / directory,
            usr_subuid_start,
            usr_subgid_start,
            follow_symlinks=False,
        )

    os.chown(usr_dir / "rootfs", usr_subuid_start, usr_subgid_start)
    os.chown(usr_dir, usr_subuid_start, usr_subgid_start)
    os.chmod(usr_dir, 0o700)


def mount_step_overlay(
    usr_dir: Path,
    usr_subuid_start: int,
    usr_subgid_start: int,
    usr_subuid_range: int,
    usr_subgid_range: int,
) -> None:
    LOGGER.info("(2/2) Mounting overlay filesystems.")

    for directory in ("etc", "var"):
        mount_overlay(
            RUNTIME_DIR / "seeds" / directory,
            usr_dir / "overlayfs" / directory / "upper",
            usr_dir / "overlayfs" / directory / "work",
            usr_dir / "rootfs" / directory,
            usr_subuid_start=usr_subuid_start,
            usr_subuid_range=usr_subuid_range,
            usr_subgid_start=usr_subgid_start,
            usr_subgid_range=usr_subgid_range,
        )

    for directory in ("srv", "opt"):
        mount_overlay(
            Path(f"/{directory}"),
            usr_dir / "overlayfs" / directory / "upper",
            usr_dir / "overlayfs" / directory / "work",
            usr_dir / "rootfs" / directory,
            usr_subuid_start=usr_subuid_start,
            usr_subuid_range=usr_subuid_range,
            usr_subgid_start=usr_subgid_start,
            usr_subgid_range=usr_subgid_range,
        )

    mount_overlay(
        Path("/sysusr"),
        usr_dir / "overlayfs/usr/upper",
        usr_dir / "overlayfs/usr/work",
        usr_dir / "rootfs/usr",
        usr_subuid_start=usr_subuid_start,
        usr_subuid_range=usr_subuid_range,
        usr_subgid_start=usr_subgid_start,
        usr_subgid_range=usr_subgid_range,
    )


### unmount steps for Ambourne filesystems


def unmount_step_recurse(usr_dir: Path, *_: str) -> None:
    LOGGER.info("(1/2) Unmounting overlay filesystems.")

    for directory in (usr_dir / "rootfs").glob("*"):
        try:
            run_norm(["umount", directory], check=False, timeout=15)
        except (CommandError, OSError) as err:
            LOGGER.warning("Failed to unmount directory %s.", err)


def unmount_step_clean(usr_dir: Path, *_: str) -> None:
    LOGGER.info("(2/2) Cleaning base directories.")

    if dir_has_mounts(usr_dir):
        raise RuntimeError("unhandled mounts present in rootfs")
    else:
        run_norm(["rm", "--one-file-system", "-rf", *usr_dir.glob("*")], timeout=600)
