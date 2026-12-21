# SPDX-License-Identifier: GPL-3.0-only

### imports

import sys
import textwrap
import time
from pathlib import Path

from shared.classes import CommandError
from shared.utils import run

from .constants import CMD_SPAWN, CURRENT_SHELL, TARGET_SHELL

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

    print("[1/3] Stopping desktop shell.")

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

    print("\n[2/3] Applying default dotfiles.")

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
    except CommandError:
        print("[-!-] Some dotfiles failed to get applied.")
    except OSError as err:
        print(f"[-!-] Failed to apply default dotfiles: {err}")
        run(
            [*CMD_SPAWN, "systemctl", "--user", "start", "desktop-shell"],
            capture=False,
            check=False,
        )
        sys.exit(1)

    print("\n[3/3] Switching desktop shell.")
    print("[-i-] Please authenticate when prompted.")

    try:
        cmd_switcher(TARGET_SHELL, True)
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to switch desktop shell: {err}")
        cmd_switcher(CURRENT_SHELL, False)
        sys.exit(1)

    print("\n[-i-] Desktop switch completed successfully.")
    print("[-i-] Press Enter to exit.")

    try:
        input()
    except (KeyboardInterrupt, EOFError):
        pass


def cmd_switcher(target: str, errexit: bool) -> None:
    try:
        for sysext in ("noctalia", "duxshell"):
            run(
                [*CMD_SPAWN, "sudo", "rm", "-f", Path(f"/etc/extensions/{sysext}.raw")],
                capture=False,
            )

        run(
            [
                *CMD_SPAWN,
                "sudo",
                "ln",
                "-sT",
                Path(f"/usr/lib/dshellext/sysexts/{target}.raw"),
                Path(f"/etc/extensions/{target}.raw"),
            ],
            capture=False,
        )
        run([*CMD_SPAWN, "sudo", "systemd-sysext", "refresh"], capture=False)
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to re-link sysexts: {err}")
        if errexit:
            raise

    try:
        run([*CMD_SPAWN, "sudo", "systemd-sysusers"], capture=False)
        run(
            [*CMD_SPAWN, "sudo", "systemd-tmpfiles", "--create", "--prefix=/var"],
            capture=False,
        )
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to refresh system state: {err}")
        if errexit:
            raise

    try:
        run([*CMD_SPAWN, "sudo", "systemctl", "daemon-reload"], capture=False)
        run([*CMD_SPAWN, "systemctl", "--user", "daemon-reload"], capture=False)
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to reload systemd daemons: {err}")
        if errexit:
            raise

    try:
        run(
            [
                *CMD_SPAWN,
                "sudo",
                "python3",
                "-c",
                f"open('/etc/dshellext_state','w').write({target!r})",
            ],
            capture=False,
        )
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to update sysext state: {err}")
        if errexit:
            raise

    try:
        run(
            [*CMD_SPAWN, "sudo", "/usr/lib/dshellext/utils/sync-greeter-configs", "--force"],
            capture=False,
        )
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to sync greeter configs: {err}")
        if errexit:
            raise

    try:
        for action in (["reset-failed", "desktop-shell"], ["start", "desktop-shell"]):
            run([*CMD_SPAWN, "systemctl", "--user", *action], capture=False)

        time.sleep(3)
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
                capture=False,
                check=False,
            ).returncode
            != 0
        ):
            raise CommandError(
                ["systemctl", "--user", "is-active", "desktop-shell"],
                None,
                "shell failed to start",
            )
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to start desktop shell: {err}")
        if errexit:
            raise
