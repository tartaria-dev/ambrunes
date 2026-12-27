# SPDX-License-Identifier: GPL-3.0-only

### imports

import sys
import textwrap
from pathlib import Path

from shared.classes import CommandError
from shared.constants import (
    AMB_CONFIG_DIR,
    AMB_DISABLE_FILE,
    AMB_RESTART_FILE,
    CONTAINERD_UNIT,
)
from shared.utils import run_norm

from .constants import AMB_IS_DISABLED, CMD_SPAWN

### Ambourne restart/disable/enable logic


def cmd_restart_ctr() -> None:
    if AMB_IS_DISABLED:
        print("[!!!] Cannot restart your container shell if it is disabled.")
        print("[!!!] Enable it with 'ambourun toggle-ctr'.")
        sys.exit(1)

    print(
        textwrap.dedent("""\
        [-i-] Restarting your container shell.
        [-i-] Any active processes will be terminated.
        [-i-] Press Enter to proceed, or CTRL+C to abort.
        """)
    )

    try:
        input()
    except (KeyboardInterrupt, EOFError):
        print("[-i-] Aborting.")
        sys.exit(0)

    try:
        (Path.home() / AMB_RESTART_FILE.parent).mkdir(parents=True, exist_ok=True)
        (Path.home() / AMB_RESTART_FILE).touch()
    except OSError as err:
        print(f"[!!!] Failed to create marker file: {err}")
        sys.exit(1)

    try:
        run_norm(
            [
                *CMD_SPAWN,
                "systemctl",
                "--user",
                "restart",
                "--no-block",
                CONTAINERD_UNIT,
            ]
        )
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to restart: {err}")
        sys.exit(1)


def cmd_ctr_toggle() -> None:
    if not AMB_IS_DISABLED:
        target_amb_state = "OFF"
    else:
        target_amb_state = "ON"

    print(
        textwrap.dedent(f"""\
        [-i-] Toggling your container shell {target_amb_state}.
        [-i-] You will need to log out and back in to apply changes.
        [-i-] Press Enter to proceed, or CTRL+C to abort.
        """)
    )

    try:
        input()
    except (KeyboardInterrupt, EOFError):
        print("[-i-] Aborting.")
        sys.exit(0)

    try:
        if target_amb_state == "OFF":
            (Path.home() / AMB_CONFIG_DIR).mkdir(parents=True, exist_ok=True)
            (Path.home() / AMB_DISABLE_FILE).touch()
        else:
            run_norm(["rm", "-f", Path.home() / AMB_DISABLE_FILE])
    except OSError as err:
        print(f"[!!!] Failed to modify marker file: {err}")
        sys.exit(1)

    print(f"\n[-i-] Your container shell is now {target_amb_state}.")
