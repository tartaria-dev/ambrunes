# SPDX-License-Identifier: GPL-3.0-only

### imports

import subprocess
import sys
import textwrap
from pathlib import Path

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
    except (subprocess.SubprocessError, OSError) as err:
        print(f"[!!!] Failed to restart: {err}")
        sys.exit(1)


def cmd_disable_ctr() -> None:
    if AMB_IS_DISABLED:
        print("[!!!] Ambourne is already disabled.")
        sys.exit(1)

    print(
        textwrap.dedent("""\
        [-i-] Disabling Ambourne.
        [-i-] This will disable autostart and make bash the default shell.
        [-i-] Press Enter to proceed, or CTRL+C to abort.
        """)
    )

    try:
        input()
    except (KeyboardInterrupt, EOFError):
        print("[-i-] Aborting.")
        sys.exit(0)

    try:
        (Path.home() / ".config/ambourne").mkdir(parents=True, exist_ok=True)
        (Path.home() / ".config/ambourne/disable").touch()
    except OSError as err:
        print(f"[!!!] Failed to create marker file: {err}")
        sys.exit(1)

    print(
        textwrap.dedent("""\
        [-i-] Ambourne has been disabled, log out and back in to apply changes.
        [-i-] If you change your mind and want to enable it, run 'ambourun enable-ctr'.
        [-i-] You'll then need to log out then back in again.
        """)
    )


def cmd_enable_ctr() -> None:
    if not AMB_IS_DISABLED:
        print("[!!!] Ambourne is already enabled.")
        sys.exit(1)

    print(
        textwrap.dedent("""\
        [-i-] Enabling Ambourne.
        [-i-] This will enable autostart and make Ambourne your default shell.
        [-i-] Press Enter to proceed, or CTRL+C to abort.
        """)
    )

    try:
        input()
    except (KeyboardInterrupt, EOFError):
        print("[-i-] Aborting.")
        sys.exit(0)

    try:
        run(["rm", "-f", Path.home() / ".config/ambourne/disable"])
    except (subprocess.SubprocessError, OSError) as err:
        print(f"[!!!] Failed to remove marker file: {err}")
        sys.exit(1)

    print(
        textwrap.dedent("""\
        [-i-] Ambourne has been enabled, log out and back in to apply changes.
        [-i-] If you change your mind and want to enable it, run 'ambourun enable-ctr'.
        [-i-] You'll then need to log out then back in again.
        """)
    )
