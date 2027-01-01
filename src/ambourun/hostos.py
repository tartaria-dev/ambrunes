# SPDX-License-Identifier: GPL-3.0-only

### imports

import sys
import textwrap
from pathlib import Path

from shared.classes import CommandError
from shared.constants import DEVMODE_MARKER, RO_LIB_DIR
from shared.utils import run_fancy, run_norm

from .constants import (
    AMB_IS_ENVIRON,
    CMD_SPAWN,
    DESKTOP_SHELL_UNIT,
    HELPER_DIR,
)
from .utilities import confirmation_prompt

### host command execution logic


def cmd_sys_exec(args: list[str], *, root: bool) -> None:
    pkexec = ["host-spawn"] if root else []

    if not AMB_IS_ENVIRON:
        print("[!!!] This cannot be run outside of your container shell.")
        sys.exit(1)

    if args:
        cmd = [*pkexec, "env", "AMB_BYPASS=1", "bash", "-lic", " ".join(args)]
    else:
        prefix = "\033[36m[host] \033[0m"
        cmd = [*pkexec, "env", f"SHELL_PROMPT_PREFIX={prefix}", "fish", "-l"]
        print()  # we LOVE making output look good (we LOVE casting spells)

    sys.exit(
        run_norm(
            ["host-spawn", *cmd], capture=False, check=False, timeout=None
        ).returncode
    )


### devmode logic


def cmd_dev_toggle() -> None:
    exit_code = 0
    marker = DEVMODE_MARKER

    if AMB_IS_ENVIRON:
        marker = Path("/run/host") / DEVMODE_MARKER.relative_to("/")

    if not marker.exists():
        target_dev_state = "ON"
        merge_flag = "--mutable=ephemeral"
    else:
        target_dev_state = "OFF"
        merge_flag = ""

    print(
        textwrap.dedent(f"""\
        [-i-] Toggling developer mode {target_dev_state}.
        [-i-] Your desktop shell will be temporarily stopped to prevent issues.
        [-i-] Press Enter to proceed, or CTRL+C to abort.
        """)
    )

    confirmation_prompt()
    print("[-i-] Please authenticate when prompted.\n")

    try:
        run_fancy(
            [*CMD_SPAWN, "systemctl", "--user", "stop", DESKTOP_SHELL_UNIT],
            msg="Stopping desktop shell...",
        )
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to stop desktop shell: {err}")
        run_norm(
            [*CMD_SPAWN, "systemctl", "--user", "start", DESKTOP_SHELL_UNIT],
            check=False,
        )
        sys.exit(1)

    try:
        run_norm(
            [
                *CMD_SPAWN,
                "sudo",
                "env",
                f"PYTHONPATH={RO_LIB_DIR}",
                HELPER_DIR / "hs_sysext_remount.py",
                merge_flag,
            ],
            capture=False,
            timeout=None,
        )
    except (CommandError, OSError):
        exit_code = 1

    try:
        run_fancy(
            [*CMD_SPAWN, "systemctl", "--user", "start", DESKTOP_SHELL_UNIT],
            msg="Starting desktop shell...",
        )
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to start desktop shell: {err}")
        exit_code = 1

    if exit_code == 0:
        print(f"\n[-i-] Developer mode is now {target_dev_state}.")

    sys.exit(exit_code)
