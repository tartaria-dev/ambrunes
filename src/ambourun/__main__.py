# SPDX-License-Identifier: GPL-3.0-only

### imports

import sys
import textwrap

from .ambourne import cmd_ctr_toggle, cmd_restart_ctr
from .hostos import cmd_dev_toggle, cmd_sys_exec
from .shswitch import cmd_switch_shell, cmd_switcher
from .vrswitch import cmd_switch_variant

### help message


def help_msg() -> None:
    print(
        textwrap.dedent("""\
        usage:
            ambourun <option> [args...]

        synopsis:
            a manager for your container shell and helper for switching between shells and Tartaria variants

        options:
            -h|--help|help              show this help message
            sys-exec [command(s)...]    execute [command(s)...] on the host (only works inside a container shell)
            restart-ctr                 restart your container shell (warning: terminates all active processes in the container)
            switch-variant              helper for switching between Tartaria variants
            switch-shell                helper for switching between the Noctalia and Dux shells
            enable-dev                  enable system developer mode (makes /usr writeable, changes are ephemeral)
            disable-dev                 disable system developer mode (if it was previously enabled)
            enable-ctr                  enable your container shell (if it was previously disabled)
            disable-ctr                 disable your container shell if not already disabled (return to a normal bash shell)
        """)
    )


### main logic


def main(argv: list[str] | None = None) -> None:
    argv = sys.argv[1:] if argv is None else argv

    if not argv:
        print("[!!!] No option was given.")
        help_msg()
        sys.exit(2)

    command, *args = argv

    match command:
        case "-h" | "--help" | "help":
            help_msg()
        case "sys-exec":
            cmd_sys_exec(args)
        case "restart-ctr":
            cmd_restart_ctr()
        case "switch-variant":
            cmd_switch_variant()
        case "switch-shell":
            cmd_switch_shell()
        case "enable-dev":
            cmd_dev_toggle("enable")
        case "disable-dev":
            cmd_dev_toggle("disable")
        case "enable-ctr":
            cmd_ctr_toggle("enable")
        case "disable-ctr":
            cmd_ctr_toggle("disable")
        case "--shell-switcher-internal":
            cmd_switcher(
                args
            )  # self privilege escalation so it doesnt have to go into a seperate utility
        case _ as seventeenthirtyeight:
            print(f"[!!!] '{seventeenthirtyeight}' is not an option.")
            help_msg()
            sys.exit(2)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("[!!!] Keyboard interrupt received.")
        sys.exit(130)
