# SPDX-License-Identifier: GPL-3.0-only

### imports

import platform
from pathlib import Path
from typing import Final

### constants

AMB_IS_DISABLED: Final[bool] = (Path.home() / ".config/ambourne/disable").exists()
AMB_IS_ENVIRON: Final[bool] = Path("/.ambourne-initialized").exists()
SYS_IS_SEALED: Final[bool] = Path("/usr/share/tartaria/certs/secureboot.der").exists()

CURRENT_BASEOS: Final[str] = platform.freedesktop_os_release().get("ID_LIKE", "")
CURRENT_SHELL: Final[str] = Path("/etc/dshellext_state").read_text().strip()
TARGET_SHELL: Final[str] = "duxshell" if CURRENT_SHELL == "noctalia" else "noctalia"

CMD_SPAWN: Final[list] = ["host-spawn"] if AMB_IS_ENVIRON else []
CURRENT_VARIANT: Final[list] = (
    platform.freedesktop_os_release().get("VARIANT_ID", "").split("-")
)

VALID_VARIANTS_LIST: Final[tuple] = tuple(
    f"{channel}-{edition}"
    for channel in ("stable", "unstable")
    for edition in ("crysmawe", "verachocq", "burcombe", "reverchon")
)

VALID_VARIANTS_DICT: Final[dict] = {
    (False, True, True): VALID_VARIANTS_LIST[0],
    (False, True, False): VALID_VARIANTS_LIST[1],
    (True, True, True): VALID_VARIANTS_LIST[2],
    (True, True, False): VALID_VARIANTS_LIST[3],
    (False, False, True): VALID_VARIANTS_LIST[4],
    (False, False, False): VALID_VARIANTS_LIST[5],
    (True, False, True): VALID_VARIANTS_LIST[6],
    (True, False, False): VALID_VARIANTS_LIST[7],
}
