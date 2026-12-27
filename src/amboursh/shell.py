# SPDX-License-Identifier: GPL-3.0-only

### imports

import os
import pwd
import sys
from pathlib import Path
from typing import NoReturn

from shared.classes import CommandError
from shared.constants import AMB_RESTART_FILE
from shared.utils import get_usr_ctrname, get_usr_hash, run_norm

from .errmsg import err_message

### shell logic


def fallback_shell() -> NoReturn:
    os.execvpe("bash", ["bash", "-l"], {**os.environ, "AMB_BYPASS": "1"})


def main_shell() -> NoReturn:
    usr_name = pwd.getpwuid(os.getuid()).pw_name
    usr_hash = get_usr_hash(usr_name)
    try_counter = 0

    run_norm(["rm", "-f", Path.home() / AMB_RESTART_FILE], check=False)

    while try_counter < 10:
        try:
            run_norm(
                [
                    "distrobox-enter",
                    get_usr_ctrname(usr_hash),
                    "--",
                    "/bin/fish",
                    "-l",
                ],
                capture=False,
                timeout=None,
            )
            sys.exit(0)
        except (CommandError, OSError):
            if (Path.home() / AMB_RESTART_FILE).exists():
                print("\n")
                os.execvp("amboursh", ["amboursh"])
            else:
                try_counter = try_counter + 1

    err_message("entry")
    fallback_shell()
