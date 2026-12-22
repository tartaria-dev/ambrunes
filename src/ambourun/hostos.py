# SPDX-License-Identifier: GPL-3.0-only

### imports

import sys
import textwrap
from pathlib import Path

from shared.classes import CommandError
from shared.utils import run

from .constants import AMB_IS_ENVIRON, CMD_SPAWN

### host command execution logic


def cmd_sys_exec(args: list[str]) -> None:
    if not AMB_IS_ENVIRON:
        print("[!!!] This cannot be run outside of Ambourne.")
        sys.exit(1)

    if args:
        cmd = ["env", "AMB_BYPASS=1", "bash", "-lic", " ".join(args)]
    else:
        prefix = "\033[36m[host] \033[0m"
        cmd = ["env", f"SHELL_PROMPT_PREFIX={prefix}", "fish", "-l"]
        print()  # we LOVE making output look good (we LOVE casting spells)

    raise SystemExit(run(["host-spawn", *cmd], capture=False, check=False, timeout=None).returncode)


### devmode logic


def cmd_dev_toggle(toggle: str) -> None:
    exit_code = 0

    match toggle:
        case "enable":
            if Path("/run/.developer-mode-active").exists():
                print("[!!!] Developer mode is already enabled.")
                sys.exit(1)

            merge_flag = "--mutable=ephemeral"
        case "disable":
            if not Path("/run/.developer-mode-active").exists():
                print("[!!!] Developer mode is already disabled.")
                sys.exit(1)

            merge_flag = ""
        case _ as opt:
            print(f"[!!!] Unknown option {opt}.")
            sys.exit(1)

    print(
        textwrap.dedent("""\
        [-i-] Enabling developer mode for this boot.
        [-i-] A writable overlay will be mounted over /usr, and your desktop shell will be restarted to prevent issues.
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
        sys.exit(1)

    print("\n[2/3] Remounting /usr.")
    print("[-i-] Please authenticate when prompted.")

    try:
        run([*CMD_SPAWN, "sudo", "systemd-sysext", "unmerge"], capture=False)
        run([*CMD_SPAWN, "sudo", "systemd-sysext", "merge", merge_flag], capture=False)
        run([*CMD_SPAWN, "pkexec", "touch", "/run/.developer-mode-active"], capture=False)
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to remount /usr: {err}")
        try:
            run([*CMD_SPAWN, "sudo", "systemd-sysext", "merge"], capture=False)
        except (CommandError, OSError) as err2:
            print(f"[!!!] Failed to restore sysexts: {err2}")
            print("[!!!] Please run `sudo systemd-sysext merge` manually.")
        exit_code = 1

    print("\n[3/3] Starting desktop shell.")

    try:
        run([*CMD_SPAWN, "systemctl", "--user", "start", "desktop-shell"])
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to start desktop shell: {err}")
        sys.exit(1)

    if exit_code == 0:
        print(f"\n[-i-] Developer mode successfully {toggle}d.")

    sys.exit(exit_code)
