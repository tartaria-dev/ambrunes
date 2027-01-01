# SPDX-License-Identifier: GPL-3.0-only

### imports

import os
import sys
import textwrap

from .ambourne import cmd_ctr_toggle, cmd_restart_ctr
from .hostos import cmd_dev_toggle, cmd_sys_exec
from .shswitch import cmd_switch_shell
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
            exec [command(s)...]        execute [command(s)...] on the host (only works inside a container shell)
            pkexec [command(s)...]      execute [command(s)...] on the host as root (only works inside a container shell)
            toggle-ctr                  toggle your container shell on or off (return to a normal bash shell when toggled off)
            toggle-dev                  toggle developer mode on or off (makes /usr writable)
            restart-ctr                 restart your container shell (warning: terminates all active processes in the container)
            switch-variant              helper for switching between Tartaria variants (image rebasing)
            switch-shell                helper for switching between the Noctalia and Dux shells (sysext switching)
        """),
        end="",
    )


### main logic


def main(argv: list[str] | None = None) -> None:
    argv = sys.argv[1:] if argv is None else argv

    if os.getuid() == 0:
        print("[!!!] Please do not run this as an administrator.")
        sys.exit(1)
    elif not argv:
        print("[!!!] No option was given.\n")
        help_msg()
        sys.exit(2)

    command, *args = argv

    match command:
        case "-h" | "--help" | "help":
            help_msg()
        case "exec":
            cmd_sys_exec(args, root=False)
        case "pkexec":
            cmd_sys_exec(args, root=True)
        case "toggle-ctr":
            cmd_ctr_toggle()
        case "toggle-dev":
            cmd_dev_toggle()
        case "restart-ctr":
            cmd_restart_ctr()
        case "switch-variant":
            cmd_switch_variant()
        case "switch-shell":
            cmd_switch_shell()
        case _ as seventeenthirtyeight:
            print(f"[!!!] '{seventeenthirtyeight}' is not an option.\n")
            help_msg()
            sys.exit(2)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("[!!!] Keyboard interrupt received.")
        sys.exit(130)
