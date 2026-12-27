# SPDX-License-Identifier: GPL-3.0-only

### imports

import threading
from pathlib import Path
from typing import Final

### daemon shutdown marker

SHUTDOWN: Final[threading.Event] = threading.Event()

### program lib directories

RW_LIB_DIR: Final[Path] = Path("/var/lib/ambourne")
RO_LIB_DIR: Final[Path] = Path("/usr/lib/ambrunes")

### state/marker paths

AMB_CONFIG_DIR: Final[Path] = Path(".config/ambourne")
AMB_DISABLE_FILE: Final[Path] = AMB_CONFIG_DIR / "disable"
AMB_RESTART_FILE: Final[Path] = Path(".cache/ambourne-restart")
AMB_INITIALIZED_MARKER: Final[Path] = Path("/.ambourne-initialized")
DEVMODE_MARKER: Final[Path] = Path("/run/.developer-mode-active")
SHELL_STATE_FILE: Final[Path] = Path("/etc/dshellext_state")

### systemd/IPC identifiers

CONTAINERD_UNIT: Final[str] = "ambourne-containerd"
FILESYSTEMD_UNIT: Final[str] = "ambourne-filesystemd"
FS_SOCKET_NAME: Final[str] = "fsrequests.sock"

### system variant list/dict

VALID_VARIANTS_LIST: Final[tuple[str, ...]] = tuple(
    f"{channel}-{edition}"
    for channel in ("stable", "unstable")
    for edition in ("crysmawe", "verachocq", "burcombe", "reverchon")
)

VALID_VARIANTS_DICT: Final[dict[tuple[bool, bool, bool], str]] = {
    (False, True, True): VALID_VARIANTS_LIST[0],
    (False, True, False): VALID_VARIANTS_LIST[1],
    (True, True, True): VALID_VARIANTS_LIST[2],
    (True, True, False): VALID_VARIANTS_LIST[3],
    (False, False, True): VALID_VARIANTS_LIST[4],
    (False, False, False): VALID_VARIANTS_LIST[5],
    (True, False, True): VALID_VARIANTS_LIST[6],
    (True, False, False): VALID_VARIANTS_LIST[7],
}
