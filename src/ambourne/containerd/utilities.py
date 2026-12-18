# SPDX-License-Identifier: GPL-3.0-only

### imports

import getpass
import socket

from shared.utils import run, usr_calchash

### local constants

user_hash = usr_calchash(getpass.getuser())

### shared daemon utilities


def get_filesystemd_state() -> str:
    return run(
        ["systemctl", "is-failed", "ambourne-filesystemd"], check=False, timeout=10
    ).stdout.strip()


def filesystemd_call(action: str, timeout: float = 120) -> str:
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        sock.connect("/run/ambourne-filesystemd/fsrequests.sock")
        sock.sendall(f"{action}\n".encode())

        with sock.makefile("r") as reply:
            return reply.readline().strip()
