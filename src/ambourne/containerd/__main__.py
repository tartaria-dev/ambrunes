# SPDX-License-Identifier: GPL-3.0-only

### imports

import logging
import os
from typing import NoReturn

from shared.classes import ShutdownRequested
from shared.utils import (
    install_shutdown_handler,
    logging_config,
    notify,
    shutdown,
)

from .main_mgmt import container_start, container_stop
from .main_monitor import container_supervisor

### local constants

logger = logging.getLogger("containerd(main)")

### shutdown logic


def attempt_shutdown(exit_code: int = 0) -> NoReturn:
    notify("--status", "Stopping...")
    logger.info("=== Shutting down... ===")

    try:
        container_stop()
    except Exception:
        logger.exception("Failed to stop Ambourne (container).")
        exit_code = 1

    logger.info("=== Shut down. ===")
    notify("--status", "Stopped.")

    raise SystemExit(exit_code)


### main daemon logic


def main() -> None:
    logging_config()

    if os.geteuid() == 0:
        logger.critical("Please do not run this as an administrator.")
        raise SystemExit(77)

    if not os.environ.get("INVOCATION_ID"):
        logger.critical("This cannot be run outside of systemd.")
        raise SystemExit(78)

    try:
        install_shutdown_handler(shutdown)
    except Exception:
        logger.exception("SIGTERM handler installation failed unexpectedly.")
        attempt_shutdown(1)

    notify("--status", "Starting...")
    logger.info("=== Starting up... ===")

    try:
        container_start()
    except ShutdownRequested:
        logger.info("Received SIGTERM, shutting down.")
        attempt_shutdown()
    except Exception:
        logger.exception("Ambourne startup failed unexpectedly.")
        attempt_shutdown(1)

    logger.info("=== Started up. ===")
    notify("--ready", "--status", "Ambourne (container) is running.")

    try:
        exit_code = 0
        container_supervisor()
    except ShutdownRequested:
        exit_code = 0
        logger.info("Received SIGTERM, shutting down.")
    except Exception:
        exit_code = 1
        logger.exception("Supervisor crashed unexpectedly.")

    attempt_shutdown(exit_code)


if __name__ == "__main__":
    main()
