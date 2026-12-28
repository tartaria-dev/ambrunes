# SPDX-License-Identifier: GPL-3.0-only

### imports

import logging
import os
import sys
from typing import Final, NoReturn

from shared.classes import ShutdownRequested
from shared.utils import (
    SHUTDOWN,
    install_shutdown_handler,
    logging_config,
    notify,
)

from .management import container_start, container_stop
from .supervisor import container_supervisor

### local constants

LOGGER: Final[logging.Logger] = logging.getLogger("containerd(main)")

### shutdown logic


def attempt_shutdown(exit_code: int = 0) -> NoReturn:
    notify("--status", "Stopping...")
    LOGGER.info("=== Shutting down... ===")

    try:
        container_stop()
    except Exception:
        LOGGER.exception("Failed to stop Ambourne (container).")
        exit_code = 1

    LOGGER.info("=== Shut down. ===")
    notify("--status", "Stopped.")

    sys.exit(exit_code)


### main daemon logic


def main() -> None:
    logging_config()

    if os.geteuid() == 0:
        LOGGER.critical("Please do not run this as an administrator.")
        sys.exit(77)
    elif not os.environ.get("INVOCATION_ID"):
        LOGGER.critical("This cannot be run outside of systemd.")
        sys.exit(78)

    try:
        install_shutdown_handler(SHUTDOWN)
    except Exception:
        LOGGER.exception("SIGTERM handler installation failed unexpectedly.")
        sys.exit(1)

    notify("--status", "Starting...")
    LOGGER.info("=== Starting up... ===")

    try:
        container_start()
    except ShutdownRequested:
        LOGGER.info("Received SIGTERM, shutting down.")
        attempt_shutdown()
    except Exception:
        LOGGER.exception("Ambourne startup failed unexpectedly.")
        attempt_shutdown(1)

    LOGGER.info("=== Started up. ===")
    notify("--ready", "--status", "Ambourne (container) is running.")

    try:
        exit_code = 0
        container_supervisor()
    except ShutdownRequested:
        exit_code = 0
        LOGGER.info("Received SIGTERM, shutting down.")
    except Exception:
        exit_code = 1
        LOGGER.exception("Supervisor crashed unexpectedly.")

    attempt_shutdown(exit_code)


if __name__ == "__main__":
    main()
