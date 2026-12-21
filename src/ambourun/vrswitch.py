# SPDX-License-Identifier: GPL-3.0-only

### imports

import sys
import textwrap
import time
from typing import Final

from shared.classes import CommandError
from shared.utils import run

from .constants import (
    CMD_SPAWN,
    CURRENT_BASEOS,
    CURRENT_VARIANT,
    SYS_IS_SEALED,
    VALID_VARIANTS_DICT,
)

### variant switch logic


def cmd_switch_variant() -> None:
    while True:
        run("clear", check=False)

        print(
            textwrap.dedent(f"""
                [---] Choose a channel by number. If you don't want to change channels, select the current one.
                [---] Current channel: {CURRENT_VARIANT[0]}

                [-1-] Stable
                [-2-] Unstable
                """)
        )

        try:
            channel = input("\n[-?-]: ")
        except EOFError:
            print("\n[-!-] Unexpected end of file.")
            sys.exit(1)

        match channel:
            case "1" | "2":
                break
            case _:
                print("\n[-!-] Invalid input.")
                time.sleep(1)

    while True:
        run("clear", check=False)

        print(
            textwrap.dedent(f"""
                [---] Choose a base OS by number. If you don't want to change base OS'es, select the current one.
                [---] Current base OS: {CURRENT_BASEOS}

                [-1-] Arch
                [-2-] CachyOS v3
                """)
        )

        try:
            baseos = input("\n[-?-]: ")
        except EOFError:
            print("\n[-!-] Unexpected end of file.")
            sys.exit(1)

        match baseos:
            case "1" | "2":
                break
            case _:
                print("\n[-!-] Invalid input.")
                time.sleep(1)

    target: Final[str] = VALID_VARIANTS_DICT[
        (SYS_IS_SEALED, channel == "1", baseos == "1")
    ]
    
    if target == "-".join(CURRENT_VARIANT):
        print("\n[!!!] You are already on this variant.")
        sys.exit(1)

    run("clear", check=False)

    print(
        textwrap.dedent(f"""
            [-i-] Switching variants from {"-".join(CURRENT_VARIANT)} to {target}.
            [-i-] Press Enter to proceed, or CTRL+C to abort.
            """)
    )

    try:
        input()
    except (KeyboardInterrupt, EOFError):
        print("[-i-] Aborting.")
        sys.exit(0)

    print("[-i-] Please authenticate when prompted.")

    try:
        run(
            [
                *CMD_SPAWN,
                "sudo",
                "bootc",
                "switch",
                f"ghcr.io/tartaria-dev/tartaria:{target}",
            ],
            capture=False,
            timeout=None
        )
    except (CommandError, OSError) as err:
        print(f"[!!!] Variant switch failed: {err}")
        sys.exit(1)

    print(
        textwrap.dedent("""
            [-i-] Variant switch completed successfully.
            [-i-] Reboot now? (y/n)
            """)
    )
    try:
        response = input("\n[-?-]: ")
    except EOFError:
        print("\n[-!-] Unexpected end of file, assuming no.")
        response = "67"

    if response.strip().lower() in ("y", "yes"):
        run([*CMD_SPAWN, "systemctl", "reboot"], check=False)
