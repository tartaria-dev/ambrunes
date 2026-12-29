# SPDX-License-Identifier: GPL-3.0-only

### imports

import sys
import textwrap
import time
from pathlib import Path

from shared.classes import CommandError
from shared.constants import RO_LIB_DIR
from shared.utils import run_fancy, run_norm

from .constants import (
    CMD_SPAWN,
    CURRENT_SHELL,
    DESKTOP_SHELL_UNIT,
    HELPER_DIR,
    TARGET_SHELL,
)
from .utilities import confirmation_prompt

### shell switch logic


def cmd_switch_shell() -> None:
    exit_code = 0

    print(
        textwrap.dedent(f"""\
        [-i-] Switching desktop shells from {CURRENT_SHELL} to {TARGET_SHELL}.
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
                HELPER_DIR / "sh_switcher.py",
                TARGET_SHELL,
            ],
            capture=False,
            timeout=None,
        )
    except (CommandError, OSError):
        run_norm(
            [
                *CMD_SPAWN,
                "sudo",
                "env",
                f"PYTHONPATH={RO_LIB_DIR}",
                HELPER_DIR / "sh_switcher.py",
                CURRENT_SHELL,
                "-k",
            ],
            check=False,
            timeout=None,
        )
        exit_code = 1

    try:
        run_fancy(
            [
                *CMD_SPAWN,
                "chezmoi",
                "apply",
                "--force",
                "--keep-going",
                "-S",
                "/usr/share/tartaria/cherries",
                "--config",
                str(Path.home() / ".config/tartaria/chezmoi/chezmoi.toml"),
            ],
            msg="Applying default dotfiles...",
        )
    except CommandError:
        print("[-!-] Some dotfiles failed to get applied.")
    except OSError as err:
        print(f"[-!-] Failed to apply default dotfiles: {err}")
        exit_code = 1

    try:
        run_fancy(
            [*CMD_SPAWN, "systemctl", "--user", "daemon-reload"],
            msg="Reloading systemd (user) daemon...",
        )
        run_fancy(
            [*CMD_SPAWN, "systemctl", "--user", "reset-failed", DESKTOP_SHELL_UNIT],
            msg="Resetting desktop shell service...",
        )
        run_fancy(
            [*CMD_SPAWN, "systemctl", "--user", "start", DESKTOP_SHELL_UNIT],
            msg="Starting desktop shell...",
        )

        time.sleep(3)

        if (
            run_norm(
                [
                    *CMD_SPAWN,
                    "systemctl",
                    "--user",
                    "--quiet",
                    "is-active",
                    DESKTOP_SHELL_UNIT,
                ],
                check=False,
            ).returncode
            != 0
        ):
            raise CommandError(
                ["systemctl", "--user", "--quiet", "is-active", DESKTOP_SHELL_UNIT],
                None,
                "shell failed to start",
            )
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to start desktop shell: {err}")
        exit_code = 1

    if exit_code == 0:
        print("\n[-i-] Desktop switch completed successfully.")

    sys.exit(exit_code)
