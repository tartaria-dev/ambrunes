#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only

### imports

import os
import sys

from shared.classes import CommandError
from shared.constants import VALID_VARIANTS_LIST
from shared.utils import run_fancy

### variant switcher logic


def main() -> None:
    if os.getuid() != 0:
        print("[!!!] Please run this as an administrator.")
        sys.exit(1)
    elif len(sys.argv) < 2:
        print("[!!!] Insufficient arguments.")
        sys.exit(1)

    target_variant = sys.argv[1]

    if target_variant not in VALID_VARIANTS_LIST:
        print(f"[!!!] Invalid variant {target_variant}.")
        sys.exit(1)

    try:
        run_fancy(
            [
                "bootc",
                "switch",
                f"ghcr.io/tartaria-dev/tartaria:{target_variant}",
            ],
            msg="Switching variants...",
        )
    except (CommandError, OSError) as err:
        print(f"[!!!] Failed to switch variants: {err}")
        sys.exit(1)


if __name__ == "__main__":
    main()
