# SPDX-License-Identifier: GPL-3.0-only

### imports

import subprocess
import sys
import textwrap

from shared.utils import run

from .constants import AMB_IS_DISABLED, AMB_IS_ENVIRON, CMD_SPAWN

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

    raise SystemExit(run(["host-spawn", *cmd], check=False).returncode)


### devmode logic


def cmd_sys_devmode() -> None:
    print(
        textwrap.dedent("""\
        [-i-] Enabling developer mode for this boot.
        [-i-] A writable overlay will be mounted over /usr and Ambourne services will be stopped.
        [-i-] Press Enter to proceed, or CTRL+C to abort.
        """)
    )

    try:
        input()
    except (KeyboardInterrupt, EOFError):
        print("[-i-] Aborting.")
        sys.exit(0)

    print("[1/2] Mounting overlay over /usr.")
    print("[-i-] Please authenticate when prompted.")

    try:
        run([*CMD_SPAWN, "pkexec", "bootc", "usr-overlay"])
    except (subprocess.SubprocessError, OSError) as err:
        print(f"[!!!] Failed to mount overlay over /usr: {err}")
        sys.exit(1)

    print("\n[2/2] Stopping Ambourne services.")
    print("[-i-] Please authenticate when prompted.")

    if not AMB_IS_DISABLED:
        try:
            run([*CMD_SPAWN, "systemctl", "--user", "stop", "ambourne-containerd"])
        except (subprocess.SubprocessError, OSError) as err:
            print(f"[!!!] Failed to stop user Ambourne service: {err}")
            sys.exit(1)

    try:
        run([*CMD_SPAWN, "pkexec", "systemctl", "stop", "ambourne-filesystemd"])
    except (subprocess.SubprocessError, OSError) as err:
        print(f"[!!!] Failed to stop system Ambourne service: {err}")
        sys.exit(1)

    print(
        textwrap.dedent("""\
        \n[-i-] Developer mode enabled.
        [-i-] To exit developer mode, reboot or shut down.
        """)
    )
