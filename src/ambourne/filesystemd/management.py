# SPDX-License-Identifier: GPL-3.0-only

### imports

import logging
import pwd
from pathlib import Path
from typing import Final

from shared.classes import OperationRefusedError
from shared.constants import AMB_DISABLE_FILE, RW_LIB_DIR
from shared.utils import (
    check_shutdown_state,
    get_usr_hash,
    run_norm,
)

from .mntsteps import (
    mount_step_base,
    mount_step_overlay,
    unmount_step_clean,
    unmount_step_recurse,
)
from .utilities import dir_has_mounts, get_usr_subids

### set local constants

OPERATIONAL_USERS: Final[set[str]] = set()
LOGGER: Final[logging.Logger] = logging.getLogger("filesystemd(rootfs_mgmt)")

### main mount/unmount actions for Ambourne root filesystems


def rootfs_mount(user: str) -> None:
    usr_hash = get_usr_hash(user)
    usr_dir = RW_LIB_DIR / usr_hash

    if not user:
        raise ValueError("no target user given")
    elif (Path("/var/home") / user / AMB_DISABLE_FILE).exists():
        raise OperationRefusedError("target user has Ambourne disabled")
    elif user in OPERATIONAL_USERS:
        raise OperationRefusedError("target user already has Ambourne rootfs mounted")

    LOGGER.info("Mounting Ambourne (filesystem) rootfs for user %s...", user)

    usr_subuids = get_usr_subids(user, Path("/etc/subuid"))
    usr_subgids = get_usr_subids(user, Path("/etc/subgid"))

    if usr_subuids is None or usr_subgids is None:
        raise ValueError("target user has improper subuid/subgid config")

    usr_subuid_start, usr_subuid_range = usr_subuids
    usr_subgid_start, usr_subgid_range = usr_subgids

    OPERATIONAL_USERS.add(user)

    try:
        for step in (mount_step_base, mount_step_overlay):
            check_shutdown_state()
            step(
                usr_dir,
                usr_subuid_start,
                usr_subgid_start,
                usr_subuid_range,
                usr_subgid_range,
            )
    except Exception:
        LOGGER.warning("Mount process failed, unmounting.")

        try:
            rootfs_unmount(user)
        except Exception:
            OPERATIONAL_USERS.discard(user)
            LOGGER.exception("Unable to unmount rootfs.")

        raise

    LOGGER.info("Successfully mounted Ambourne (filesystem) rootfs for user %s.", user)


def rootfs_unmount(user: str) -> None:
    usr_hash = get_usr_hash(user)
    usr_dir = RW_LIB_DIR / usr_hash

    if not user:
        raise ValueError("no target user given")
    elif not usr_dir.is_dir():
        LOGGER.warning(
            "User %s does not have an Ambourne (filesystem) rootfs, skipping unmount.",
            user,
        )
        OPERATIONAL_USERS.discard(user)
        return
    elif user not in OPERATIONAL_USERS:
        raise OperationRefusedError("target user already has Ambourne rootfs unmounted")

    LOGGER.info("Unmounting Ambourne (filesystem) rootfs for user %s...", user)

    for step in (unmount_step_recurse, unmount_step_clean):
        step(usr_dir, user)

    OPERATIONAL_USERS.discard(user)

    LOGGER.info(
        "Successfully unmounted Ambourne (filesystem) rootfs for user %s.", user
    )


def rootfs_clean_all() -> None:
    active_udirs = set()
    all_udirs = list(RW_LIB_DIR.glob("*"))

    LOGGER.info("Cleaning user Ambourne (filesystem) root filesystems...")

    for entry in pwd.getpwall():
        if entry.pw_uid >= 1000 and entry.pw_uid != 65534:
            active_udirs.add(RW_LIB_DIR / get_usr_hash(entry.pw_name))

    for directory in all_udirs:
        if directory not in active_udirs and not dir_has_mounts(directory):
            try:
                run_norm(["rm", "--one-file-system", "-rf", directory], timeout=600)
            except Exception:
                LOGGER.exception("Failed to clean %s.", directory)

    LOGGER.info("Cleaned user Ambourne (filesystem) root filesystems.")


def rootfs_unmount_all() -> None:
    LOGGER.info("Unmounting user Ambourne (filesystem) root filesystems...")

    for user in list(OPERATIONAL_USERS):
        try:
            rootfs_unmount(user)
        except Exception:
            LOGGER.exception("Unmount operation failed for %s.", user)

    LOGGER.info("Unmounted user Ambourne (filesystem) root filesystems.")
