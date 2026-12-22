# SPDX-License-Identifier: GPL-3.0-only

### imports

import hashlib
import os
import pwd
import sys
from pathlib import Path
from typing import NoReturn

from shared.classes import CommandError
from shared.utils import run

from .errmsg import errmsg_entry

### shell logic


def fallback_shell() -> NoReturn:
    os.execvpe("bash", ["bash", "-l"], {**os.environ, "AMB_BYPASS": "1"})


def main_shell() -> None:
    machine_id = Path("/etc/machine-id").read_text().strip()
    user = pwd.getpwuid(os.getuid()).pw_name
    user_hash = hashlib.sha256((machine_id + user).encode()).hexdigest()
    try_counter = 0

    run(["rm", "-f", Path.home() / ".cache/ambourne-restart"], check=False)

    while try_counter < 10:
        try:
            run(["distrobox-enter", f"ambourne-{user_hash}", "--", "/bin/fish", "-l"], capture=False, timeout=None)
            sys.exit(0)
        except (CommandError, OSError):
            if (Path.home() / ".cache/ambourne-restart").exists():
                print("\n")
                os.execvpe(
                    "amboursh",
                    ["amboursh"],
                    {**os.environ, "TMSG": "Restarting..."},
                )
            else:
                try_counter = try_counter + 1

    errmsg_entry()
    fallback_shell()
