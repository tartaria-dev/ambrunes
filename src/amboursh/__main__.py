# SPDX-License-Identifier: GPL-3.0-only

### imports

import os

from shared.classes import CommandError
from shared.utils import run

from .errmsg import errmsg_servfail, errmsg_timeout
from .shell import fallback_shell, main_shell
from .utils import get_containerd_state, throbber

### main logic


def main() -> None:
    waited_secs = 0

    if get_containerd_state() == "active":
        main_shell()
    elif get_containerd_state() not in ("active", "failed"):
        if get_containerd_state() == "inactive":
            try:
                run(
                    ["systemctl", "--user", "start", "ambourne-containerd"],
                    check=False,
                )
            except (CommandError, OSError):
                errmsg_servfail()
                fallback_shell()

        while get_containerd_state() not in ("active", "failed"):
            waited_secs = waited_secs + 1

            throbber(os.environ.get("TMSG", ""))

            if waited_secs > 60:
                errmsg_timeout()
                fallback_shell()

        print()

        if get_containerd_state() == "active":
            main_shell()
        else:
            errmsg_servfail()
            fallback_shell()
    else:
        errmsg_servfail()
        fallback_shell()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        fallback_shell()
