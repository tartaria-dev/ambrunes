# SPDX-License-Identifier: GPL-3.0-only

### imports

import logging
import os
import pwd
from pathlib import Path
from typing import Final

from shared.constants import AMB_CONFIG_DIR
from shared.utils import SHUTDOWN, check_shutdown_state, run_norm

from .command import container_cmd
from .constants import USR_CTRNAME, USR_HASH
from .utilities import (
    filesystemd_call,
    get_filesystemd_state,
)

### local constants

LOGGER: Final[logging.Logger] = logging.getLogger("containerd(main_mgmt)")
USR_NAME: Final[str] = pwd.getpwuid(os.getuid()).pw_name

### main start/stop actions for the Ambourne container


def container_start() -> None:
    while get_filesystemd_state() == "activating":
        SHUTDOWN.wait(1)

    if get_filesystemd_state() != "active":
        raise RuntimeError("fs daemon failed to start")

    (Path.home() / AMB_CONFIG_DIR).mkdir(parents=True, exist_ok=True)

    LOGGER.info("Starting Ambourne (container) for %s...", USR_NAME)

    check_shutdown_state()

    LOGGER.info("(1/2) Mounting rootfs.")

    if (reply := filesystemd_call("mount")) != "mounted":
        raise RuntimeError(f"received response {reply!r} from fs daemon")

    check_shutdown_state()

    LOGGER.info("(2/2) Starting container.")

    container_cmd(USR_HASH)
    check_shutdown_state()

    LOGGER.info("Successfully started Ambourne (container) for %s.", USR_NAME)


def container_stop() -> None:
    LOGGER.info("Stopping Ambourne (container) for %s...", USR_NAME)

    LOGGER.info("(1/2) Stopping container.")

    try:
        run_norm(["podman", "container", "stop", "-it", "30", USR_CTRNAME])
        run_norm(["podman", "container", "rm", "-if", USR_CTRNAME])
    finally:
        LOGGER.info("(2/2) Unmounting rootfs.")

        if (reply := filesystemd_call("unmount")) != "unmounted":
            raise RuntimeError(f"received response {reply!r} from fs daemon")

        LOGGER.info("Successfully stopped Ambourne (container) for %s.", USR_NAME)
