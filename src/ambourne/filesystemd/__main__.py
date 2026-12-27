# SPDX-License-Identifier: GPL-3.0-only

### imports

import logging
import os
import socketserver
import sys
import threading
from pathlib import Path
from typing import Final, NoReturn

from shared.constants import FS_SOCKET_NAME, RO_LIB_DIR
from shared.utils import (
    SHUTDOWN,
    install_shutdown_handler,
    logging_config,
    notify,
    run_norm,
)

from .constants import SEEDS_DIR_STRUCT
from .handler import RequestHandler
from .management import rootfs_clean_all, rootfs_unmount_all
from .utilities import get_runtime_dir, mount_erofs

### set constants

LOGGER: Final[logging.Logger] = logging.getLogger("filesystemd(main)")
RUNTIME_DIR: Final[Path] = get_runtime_dir()
SOCKET_PATH: Final[Path] = RUNTIME_DIR / FS_SOCKET_NAME

### shutdown logic


def attempt_shutdown(exit_code: int = 0) -> NoReturn:
    LOGGER.info("=== Shutting down... ===")
    notify("--status", "Stopping...")

    try:
        SOCKET_PATH.unlink(missing_ok=True)
    except Exception:
        LOGGER.exception("Unable to unlink socket.")

    try:
        rootfs_unmount_all()
    except Exception:
        LOGGER.exception("Unable to unmount rootfs directories.")

    try:
        for directory in SEEDS_DIR_STRUCT:
            run_norm(["umount", RUNTIME_DIR / directory], check=True, timeout=15)
    except Exception:
        LOGGER.exception("Unable to unmount static filesystems.")

    try:
        rootfs_clean_all()
    except Exception:
        LOGGER.exception("Unable to clean rootfs directories.")

    LOGGER.info("=== Shut down. ===")
    notify("--status", "Stopped.")

    sys.exit(exit_code)


### main daemon logic


def main() -> None:
    logging_config()

    if os.geteuid() != 0:
        LOGGER.critical("Please run this as an administrator.")
        sys.exit(77)

    notify("--status", "Starting...")
    LOGGER.info("=== Starting up... ===")

    try:
        rootfs_clean_all()
    except Exception:
        LOGGER.exception("Unable to clean rootfs directories.")

    try:
        SOCKET_PATH.unlink(missing_ok=True)
        REQUEST_SERVER: Final[socketserver.UnixStreamServer] = (
            socketserver.UnixStreamServer(str(SOCKET_PATH), RequestHandler)
        )
        os.chmod(SOCKET_PATH, 0o666)
    except Exception:
        LOGGER.exception("Socket creation failed unexpectedly.")
        attempt_shutdown(1)

    try:
        for directory in SEEDS_DIR_STRUCT:
            (RUNTIME_DIR / directory).mkdir(parents=True, exist_ok=True)
            mount_erofs(RO_LIB_DIR / f"{directory}.dsk", RUNTIME_DIR / directory)
    except Exception:
        LOGGER.exception("Unable to mount static filesystems.")
        attempt_shutdown(1)

    try:
        install_shutdown_handler(
            SHUTDOWN, lambda: threading.Thread(target=REQUEST_SERVER.shutdown).start()
        )
    except Exception:
        LOGGER.exception("SIGTERM handler installation failed unexpectedly.")
        attempt_shutdown(1)

    LOGGER.info("=== Started up. ===")
    notify("--ready", "--status", "Monitoring for requests.")

    try:
        exit_code = 0
        with REQUEST_SERVER:
            REQUEST_SERVER.serve_forever()
    except Exception:
        exit_code = 1
        LOGGER.exception("Request handler crashed unexpectedly.")

    attempt_shutdown(exit_code)


if __name__ == "__main__":
    main()
