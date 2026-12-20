# SPDX-License-Identifier: GPL-3.0-only

### imports

import sys
import textwrap
from pathlib import Path

from shared.classes import CommandError
from shared.utils import run

from .constants import AMB_IS_DISABLED, CMD_SPAWN

### Ambourne restart/disable/enable logic


def cmd_restart_ctr() -> None:
    if AMB_IS_DISABLED:
        print("[!!!] Cannot restart your Ambourne if it is disabled.")
        print("[!!!] Enable it with 'ambourun enable-ctr'.")
        sys.exit(1)

    print(
        textwrap.dedent("""\
        [-i-] Restarting Ambourne.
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
        (Path.home() / ".cache").mkdir(parents=True, exist_ok=True)
        (Path.home() / ".cache/ambourne-restart").touch()
    except OSError as err:
        print(f"[!!!] Failed to create marker file: {err}")
        sys.exit(1)

    try:
        run(
            [
                *CMD_SPAWN,
                "systemctl",
                "--user",
                "restart",
                "--no-block",
                "ambourne-containerd",
            ]
        )
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to restart: {err}")
        sys.exit(1)


def cmd_ctr_toggle(toggle: str) -> None:
    match toggle:
        case "enable":
            if not AMB_IS_DISABLED:
                print("[!!!] Ambourne is already enabled.")
                sys.exit(1)

            msg_shell = "Ambourne"
        case "disable":
            if AMB_IS_DISABLED:
                print("[!!!] Ambourne is already disabled.")
                sys.exit(1)

            msg_shell = "bash"
        case _ as opt:
            print(f"[!!!] Unknown option {opt}.")
            sys.exit(1)

    print(
        textwrap.dedent(f"""\
        [-i-] {toggle[:-1].capitalize()}ing Ambourne.
        [-i-] This will {toggle} autostart and make {msg_shell} the default shell.
        [-i-] Press Enter to proceed, or CTRL+C to abort.
        """)
    )

    try:
        input()
    except (KeyboardInterrupt, EOFError):
        print("[-i-] Aborting.")
        sys.exit(0)

    try:
        if toggle == "enable":
            run(["rm", "-f", Path.home() / ".config/ambourne/disable"])
        else:
            (Path.home() / ".config/ambourne").mkdir(parents=True, exist_ok=True)
            (Path.home() / ".config/ambourne/disable").touch()
    except OSError as err:
        print(f"[!!!] Failed to modify marker file: {err}")
        sys.exit(1)

    print(f"\n[-i-] Ambourne has been {toggle}d, log out and back in to apply changes.")
