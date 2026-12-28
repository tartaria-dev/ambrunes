#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only

### imports

import os
import sys

from shared.classes import CommandError
from shared.constants import DEVMODE_MARKER
from shared.utils import run_fancy, run_norm

### sysext remounting


def main() -> None:
    if os.getuid() != 0:
        print("[!!!] Please run this as an administrator.")
        sys.exit(1)

    arg = sys.argv[1] if len(sys.argv) > 1 else ""

    if arg not in ("", "--mutable=ephemeral"):
        print(f"[!!!] Invalid argument '{arg}'.")
        sys.exit(1)

    mod_cmd = ["touch"] if arg != "" else ["rm", "-f"]

    try:
        run_fancy(["systemd-sysext", "unmerge"], msg="Unmerging sysexts...")
        run_fancy(
            ["systemd-sysext", "merge", *([arg] if arg else [])],
            msg="Merging sysexts...",
        )
        run_fancy(
            [*mod_cmd, str(DEVMODE_MARKER)],
            msg="Updating developer mode state...",
        )
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to remount /usr: {err}")

        try:
            run_norm(["systemd-sysext", "merge"], capture=False)
        except (CommandError, OSError) as err2:
            print(f"[!!!] Failed to recover from failed remount: {err2}")
            print("[!!!] Please run `sudo systemd-sysext merge` manually.")

        sys.exit(1)


if __name__ == "__main__":
    main()
