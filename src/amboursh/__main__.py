# SPDX-License-Identifier: GPL-3.0-only

### imports

from shared.classes import CommandError
from shared.constants import CONTAINERD_UNIT
from shared.utils import run_fancy, run_norm

from .errmsg import err_message
from .shell import fallback_shell, main_shell

### containerd state generator 1000


def get_containerd_state() -> str:
    return run_norm(
        ["systemctl", "--user", "is-failed", CONTAINERD_UNIT],
        check=False,
    ).stdout.strip()


### main logic


def main() -> None:
    waited_secs = 0

    run_norm(["clear"], capture=False, check=False)

    if get_containerd_state() == "active":
        main_shell()
    elif get_containerd_state() not in ("active", "failed"):
        if get_containerd_state() == "inactive":
            try:
                run_norm(
                    ["systemctl", "--user", "start", CONTAINERD_UNIT],
                    check=False,
                )
            except (CommandError, OSError):
                err_message("service")
                fallback_shell()

        while get_containerd_state() not in ("active", "failed"):
            waited_secs = waited_secs + 1

            run_fancy(msg="Starting...")

            if waited_secs > 60:
                err_message("timeout")
                fallback_shell()

        print()

        if get_containerd_state() == "active":
            main_shell()
        else:
            err_message("service")
            fallback_shell()
    else:
        err_message("service")
        fallback_shell()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        fallback_shell()
