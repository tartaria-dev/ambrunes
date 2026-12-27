# SPDX-License-Identifier: GPL-3.0-only

### imports

import logging
import pwd
import socket
import socketserver
import struct
from typing import Final

from shared.classes import OperationRefusedError, ShutdownRequested

from .management import (
    OPERATIONAL_USERS,
    rootfs_mount,
    rootfs_unmount,
)

### set local constants

LOGGER: Final[logging.Logger] = logging.getLogger("filesystemd(main_handler)")

### main request handler for Ambourne filesystem handling


class RequestHandler(socketserver.StreamRequestHandler):
    timeout = 120

    def handle(self) -> None:
        try:
            creds = self.request.getsockopt(
                socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("3i")
            )
            _pid, uid, _gid = struct.unpack("3i", creds)
            action = self.rfile.readline(200).decode(errors="replace").strip()

            try:
                user = pwd.getpwuid(uid).pw_name
            except KeyError:
                user = None

            if uid < 1000 or uid == 65534 or user is None:
                reply = "unknown_user"
            elif action not in ("mount", "unmount"):
                reply = "unknown_cmd"
            else:
                LOGGER.info(
                    "Received request to %s Ambourne (filesystem) rootfs for %s.",
                    action,
                    user,
                )

                try:
                    if action == "mount":
                        rootfs_mount(user)
                    else:
                        rootfs_unmount(user)
                except (OperationRefusedError, ShutdownRequested) as err:
                    LOGGER.warning("Request to %s was refused: %s", action, err)

                    active = user in OPERATIONAL_USERS

                    if action == "mount":
                        reply = "mounted" if active else "refused"
                    else:
                        reply = "refused" if active else "unmounted"
                except Exception:
                    LOGGER.exception("Failed to complete %s request.", action)
                    reply = "failed"
                else:
                    active = user in OPERATIONAL_USERS

                    if action == "mount":
                        reply = "mounted" if active else "failed"
                    else:
                        reply = "failed" if active else "unmounted"

            self.wfile.write(f"{reply}\n".encode())
        except (TimeoutError, ConnectionError):
            LOGGER.warning("Client timed out or hung up.", exc_info=True)
        except Exception:
            LOGGER.exception("An unexpected error occured.")
