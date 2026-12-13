# SPDX-License-Identifier: GPL-3.0-only

### imports

import logging
import os
import socketserver
import threading
from pathlib import Path
from typing import Final, NoReturn

from shared.utils import (
    install_shutdown_handler,
    logging_config,
    notify,
    run,
    shutdown,
)

from .main_constants import RO_LIB_DIR, sfsdir_struct
from .main_handler import RequestHandler
from .rootfs_mgmt import rootfs_clean_all, rootfs_unmount_all
from .rootfs_utils import get_runtime_dir, mount_erofs

### set constants

logger = logging.getLogger("filesystemd(main)")
runtime_dir: Final = get_runtime_dir()
socket_path: Final = runtime_dir / "fsrequests.sock"

### shutdown logic


def attempt_shutdown(exit_code: int = 0) -> NoReturn:
    logger.info("=== Shutting down... ===")
    notify("--status", "Stopping...")

    try:
        socket_path.unlink(missing_ok=True)
    except Exception:
        logger.exception("Unable to unlink socket.")

    try:
        rootfs_unmount_all()
    except Exception:
        logger.exception("Unable to unmount rootfs directories.")

    try:
        for directory in sfsdir_struct:
            run(["umount", runtime_dir / directory], check=True, timeout=15)
    except Exception:
        logger.exception("Unable to unmount static filesystems.")

    try:
        rootfs_clean_all()
    except Exception:
        logger.exception("Unable to clean rootfs directories.")

    logger.info("=== Shut down. ===")
    notify("--status", "Stopped.")

    raise SystemExit(exit_code)


### main daemon logic


def main() -> None:
    logging_config()

    if os.geteuid() != 0:
        logger.critical("Please run this as an administrator.")
        raise SystemExit(77)

    notify("--status", "Starting...")
    logger.info("=== Starting up... ===")

    try:
        rootfs_clean_all()
    except Exception:
        logger.exception("Unable to clean rootfs directories.")

    try:
        socket_path.unlink(missing_ok=True)
        server = socketserver.UnixStreamServer(str(socket_path), RequestHandler)
        os.chmod(socket_path, 0o666)
    except Exception:
        logger.exception("Socket creation failed unexpectedly.")
        attempt_shutdown(1)

    try:
        for directory in sfsdir_struct:
            (runtime_dir / directory).mkdir(parents=True, exist_ok=True)
            mount_erofs(RO_LIB_DIR / f"{directory}.dsk", runtime_dir / directory)
    except Exception:
        logger.exception("Unable to mount static filesystems.")
        attempt_shutdown(1)

    try:
        install_shutdown_handler(
            shutdown, lambda: threading.Thread(target=server.shutdown).start()
        )
    except Exception:
        logger.exception("SIGTERM handler installation failed unexpectedly.")
        attempt_shutdown(1)

    logger.info("=== Started up. ===")
    notify("--ready", "--status", "Monitoring for requests.")

    try:
        exit_code = 0
        with server:
            server.serve_forever()
    except Exception:
        exit_code = 1
        logger.exception("Request handler crashed unexpectedly.")

    attempt_shutdown(exit_code)


if __name__ == "__main__":
    main()
