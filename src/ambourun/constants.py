# SPDX-License-Identifier: GPL-3.0-only

### imports

import platform
from pathlib import Path
from typing import Final

from shared.constants import (
    AMB_DISABLE_FILE,
    AMB_INITIALIZED_MARKER,
    RO_LIB_DIR,
    SHELL_STATE_FILE,
)

### no idea what to name this btw

HELPER_DIR: Final[Path] = RO_LIB_DIR / "ambourun" / "helpers"
DESKTOP_SHELL_UNIT: Final[str] = "desktop-shell"

### system environment info

AMB_IS_DISABLED: Final[bool] = (Path.home() / AMB_DISABLE_FILE).exists()
AMB_IS_ENVIRON: Final[bool] = AMB_INITIALIZED_MARKER.exists()
SYS_IS_SEALED: Final[bool] = Path("/usr/share/tartaria/certs/secureboot.der").exists()

### current system state

CURRENT_BASEOS: Final[str] = platform.freedesktop_os_release().get("ID_LIKE", "")
CURRENT_SHELL: Final[str] = SHELL_STATE_FILE.read_text().strip()
CURRENT_VARIANT: Final[list[str]] = (
    platform.freedesktop_os_release().get("VARIANT_ID", "").split("-")
)

### target system state

TARGET_SHELL: Final[str] = "duxshell" if CURRENT_SHELL == "noctalia" else "noctalia"

### if inside a container shell, use host-spawn

CMD_SPAWN: Final[list[str]] = ["host-spawn"] if AMB_IS_ENVIRON else []
