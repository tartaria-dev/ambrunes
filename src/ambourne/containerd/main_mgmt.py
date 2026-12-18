# SPDX-License-Identifier: GPL-3.0-only

### imports

import getpass
import logging
import os
from pathlib import Path

from shared.utils import check_shutdown_state, run, shutdown

from .ctr_cmd import container_cmd
from .ctr_utils import (
    filesystemd_call,
    get_filesystemd_state,
    user_hash,
)

### local constants

logger = logging.getLogger("containerd(main_mgmt)")
user = getpass.getuser()

### main start/stop actions for the Ambourne container


def container_start() -> None:
    while get_filesystemd_state() == "activating":
        shutdown.wait(1)

    if get_filesystemd_state() != "active":
        raise RuntimeError("fs daemon failed to start")

    os.makedirs(Path.home() / ".config/ambourne", exist_ok=True)

    logger.info("Starting Ambourne (container) for %s...", user)

    check_shutdown_state()

    logger.info("(1/2) Mounting rootfs.")

    reply = filesystemd_call("mount")
    if reply != "mounted":
        raise RuntimeError(f"received response {reply!r} from fs daemon")

    check_shutdown_state()

    logger.info("(2/2) Starting container.")

    container_cmd(user_hash)
    check_shutdown_state()

    logger.info("Successfully started Ambourne (container) for %s.", user)


def container_stop() -> None:
    logger.info("Stopping Ambourne (container) for %s...", user)

    logger.info("(1/2) Stopping container.")

    try:
        run(["podman", "container", "stop", "-it", "30", f"ambourne-{user_hash}"])
        run(["podman", "container", "rm", "-if", f"ambourne-{user_hash}"])
    finally:
        logger.info("(2/2) Unmounting rootfs.")

        reply = filesystemd_call("unmount")
        if reply != "unmounted":
            raise RuntimeError(f"received response {reply!r} from fs daemon")

    logger.info("Successfully stopped Ambourne (container) for %s.", user)
