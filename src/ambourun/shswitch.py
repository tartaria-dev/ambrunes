# SPDX-License-Identifier: GPL-3.0-only

### imports

import os
import subprocess
import sys
import textwrap
import time
from pathlib import Path
from typing import NoReturn

from shared.classes import CommandError
from shared.utils import run

from .constants import AMB_IS_ENVIRON, CMD_SPAWN, CURRENT_SHELL, TARGET_SHELL

### shell switch logic


def cmd_switch_shell() -> None:
    print(
        textwrap.dedent(f"""
        [-i-] Switching shells from {CURRENT_SHELL} to {TARGET_SHELL}.
        [-i-] Press Enter to proceed, or CTRL+C to abort.
        """)
    )

    try:
        input()
    except (KeyboardInterrupt, EOFError):
        print("[-i-] Aborting.")
        sys.exit(0)

    print("[1/4] Stopping desktop shell.")

    try:
        run([*CMD_SPAWN, "systemctl", "--user", "stop", "desktop-shell"])
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to stop desktop shell: {err}")
        run(
            [*CMD_SPAWN, "systemctl", "--user", "start", "desktop-shell"],
            capture=False,
            check=False,
        )
        sys.exit(1)

    print("\n[2/4] Switching desktop shell.")
    print("[-i-] Please authenticate when prompted.")

    try:
        run(
            [*CMD_SPAWN, "sudo", "ambourun", "--shell-switcher-internal", TARGET_SHELL],
            capture=False,
        )
        run([*CMD_SPAWN, "systemctl", "--user", "daemon-reload"])
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to switch desktop shell: {err}")
        rollback()

    print("\n[3/4] Applying default dotfiles.")

    try:
        run(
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
            ]
        )
    except subprocess.CalledProcessError:
        print("[-!-] Some dotfiles failed to get applied.")
    except OSError as err:
        print(f"[-!-] Failed to apply default dotfiles: {err}")
        sys.exit(1)

    print("\n[4/4] Starting desktop shell.")

    try:
        run([*CMD_SPAWN, "systemctl", "--user", "start", "desktop-shell"])
        time.sleep(3)
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to start desktop shell: {err}")
        rollback()

    if (
        run(
            [
                *CMD_SPAWN,
                "systemctl",
                "--user",
                "--quiet",
                "is-active",
                "desktop-shell",
            ],
            check=False,
        ).returncode
        != 0
    ):
        print("[!!!] Desktop shell failed to start.")
        rollback()

    print("\n[-i-] Desktop switch completed successfully.")
    print("[-i-] Press Enter to exit.")

    try:
        input()
    except (KeyboardInterrupt, EOFError):
        pass


def cmd_switcher(args: list[str]) -> None:
    errexit = True
    target = args[0]

    if (
        os.geteuid() != 0
        or AMB_IS_ENVIRON
        or not target
        or target not in ("noctalia", "duxshell")
    ):
        sys.exit(1)

    if "-k" in args:
        errexit = False

    try:
        for sysext in ("noctalia", "duxshell"):
            run(["rm", "-f", Path(f"/etc/extensions/{sysext}.raw")])
        run(
            [
                "ln",
                "-sT",
                Path(f"/usr/lib/dshellext/sysexts/{target}.raw"),
                Path(f"/etc/extensions/{target}.raw"),
            ]
        )
        run(["systemd-sysext", "refresh"])
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to re-link sysexts: {err}")
        if errexit:
            sys.exit(1)

    try:
        run("systemd-sysusers")
        run(["systemd-tmpfiles", "--create", "--prefix=/var"])
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to refresh system state: {err}")
        if errexit:
            sys.exit(1)

    try:
        run(["systemctl", "daemon-reload"])
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to reload system daemon: {err}")
        if errexit:
            sys.exit(1)

    try:
        run("/usr/lib/dshellext/utils/sync-greeter-configs")
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to sync greeter configs: {err}")
        if errexit:
            sys.exit(1)

    try:
        Path("/etc/dshellext_state").write_text(f"{target}")
    except OSError as err:
        print(f"[!!!] Failed to update sysext state: {err}")
        if errexit:
            sys.exit(1)


def rollback() -> NoReturn:
    run(
        [
            *CMD_SPAWN,
            "sudo",
            "ambourun",
            "--shell-switcher-internal",
            CURRENT_SHELL,
            "-k",
        ],
        capture=False,
        check=False,
    )
    for action in (
        ["daemon-reload"],
        ["reset-failed", "desktop-shell"],
        ["start", "desktop-shell"],
    ):
        run([*CMD_SPAWN, "systemctl", "--user", *action], check=False)
    sys.exit(1)
