# SPDX-License-Identifier: GPL-3.0-only

### imports

import sys

### user confirmation prompt


def confirmation_prompt() -> None:
    try:
        input("\r")
    except (KeyboardInterrupt, EOFError):
        print("[-i-] Aborting.")
        sys.exit(0)

    print("\033[F\033[2K", end="", flush=True)
