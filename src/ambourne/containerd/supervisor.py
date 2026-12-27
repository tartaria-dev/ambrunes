# SPDX-License-Identifier: GPL-3.0-only

### imports

import logging
import subprocess
from typing import Final

from shared.utils import SHUTDOWN, check_shutdown_state, run_norm

from .command import container_cmd
from .constants import USR_CTRNAME, USR_HASH

### local constants

LOGGER: Final[logging.Logger] = logging.getLogger("containerd(supervisor)")

### main supervisor for handling container exits


def container_supervisor() -> None:
    LOGGER.info("Ambourne (container) supervisor established.")

    while not SHUTDOWN.is_set():
        proc = subprocess.Popen(
            ["podman", "wait", USR_CTRNAME],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        try:
            while proc.poll() is None:
                if SHUTDOWN.wait(1):
                    proc.terminate()

                    try:
                        proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        proc.kill()

                    break
        finally:
            if proc.poll() is None:
                proc.kill()
            proc.wait()

        check_shutdown_state()

        return_code = (
            run_norm(
                [
                    "podman",
                    "container",
                    "inspect",
                    "--format",
                    "{{.State.ExitCode}}",
                    USR_CTRNAME,
                ],
                check=False,
            ).stdout.strip()
            or "unknown"
        )

        LOGGER.info(
            "Ambourne (container) exited with code %s, restarting.", return_code
        )

        container_cmd(USR_HASH)
