# SPDX-License-Identifier: GPL-3.0-only

### imports

import socket

from shared.constants import FILESYSTEMD_UNIT, FS_SOCKET_NAME
from shared.utils import run_norm

### comms or something


def filesystemd_call(action: str, timeout: float = 120) -> str:
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        sock.connect(f"/run/{FILESYSTEMD_UNIT}/{FS_SOCKET_NAME}")
        sock.sendall(f"{action}\n".encode())

        with sock.makefile("r") as reply:
            return reply.readline().strip()


def get_filesystemd_state() -> str:
    return run_norm(
        ["systemctl", "is-failed", FILESYSTEMD_UNIT], check=False, timeout=10
    ).stdout.strip()
