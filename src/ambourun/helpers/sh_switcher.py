#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only

### imports

import os
import sys

from shared.classes import CommandError
from shared.constants import SHELL_STATE_FILE
from shared.utils import run_fancy

### shell switcher logic


def main() -> None:
    if os.getuid() != 0:
        print("[!!!] Please run this as an administrator.")
        sys.exit(1)
    elif len(sys.argv) < 2:
        print("[!!!] Insufficient arguments.")
        sys.exit(1)

    errexit = "-k" not in sys.argv
    target = sys.argv[1]

    if target not in ("noctalia", "duxshell"):
        print(f"[!!!] Invalid shell target {target}.")
        sys.exit(1)

    try:
        for sysext in ("noctalia", "duxshell"):
            run_fancy(
                ["rm", "-f", f"/etc/extensions/{sysext}.raw"],
                msg=f"Removing {sysext} sysext link...",
            )

        run_fancy(
            [
                "ln",
                "-sT",
                f"/usr/lib/dshellext/sysexts/{target}.raw",
                f"/etc/extensions/{target}.raw",
            ],
            msg=f"Creating {target} sysext link...",
        )
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to re-link sysexts: {err}")

        if errexit:
            print("[-i-] Rolling back...")
            sys.exit(1)

    try:
        run_fancy(["systemd-sysext", "refresh"], msg="Refreshing sysexts...")
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to refresh sysexts: {err}")

        if errexit:
            print("[-i-] Rolling back...")
            sys.exit(1)

    try:
        run_fancy(
            ["systemctl", "daemon-reload"], msg="(1/3) Reloading system daemon..."
        )
        run_fancy(["systemd-sysusers"], msg="(2/3) Refreshing system users...")
        run_fancy(
            ["systemd-tmpfiles", "--create", "--prefix=/var"],
            msg="(3/3) Refreshing system files...",
        )
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to refresh system state: {err}")

        if errexit:
            print("[-i-] Rolling back...")
            sys.exit(1)

    try:
        run_fancy(
            [
                "python3",
                "-c",
                f"open('{SHELL_STATE_FILE}','w').write({target!r})",
            ],
            msg="Updating sysext state...",
        )
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to update sysext state: {err}")

        if errexit:
            print("[-i-] Rolling back...")
            sys.exit(1)

    try:
        run_fancy(
            ["/usr/lib/dshellext/utils/sync-greeter-configs", "--force"],
            msg="Syncing greeter configs...",
        )
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to sync greeter configs: {err}")

        if errexit:
            print("[-i-] Rolling back...")
            sys.exit(1)


if __name__ == "__main__":
    main()
