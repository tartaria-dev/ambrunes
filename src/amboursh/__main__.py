# SPDX-License-Identifier: GPL-3.0-only

### imports

import os
import sys
from pathlib import Path

from shared.classes import CommandError
from shared.utils import run

from .errmsg import errmsg_servfail, errmsg_timeout
from .shell import host_shell, main_shell
from .utils import get_containerd_state, throbber

### main logic


def main() -> None:
    waited_secs = 0

    if (
        not set(sys.argv[1:]) <= {"-i", "-l", "--login"}
        or not os.isatty(0)
        or not os.isatty(2)
        or os.environ.get("AMB_BYPASS") == "1"
    ):
        host_shell(*sys.argv[1:])
    elif (Path.home() / ".config/ambourne/disable").exists():
        host_shell("-l")
    elif "rd.live.image" in Path("/proc/cmdline").read_text():
        print("Running on a Live ISO.")
        print("Ambourne is disabled on Live ISOs. Install to get the full experience.")
        host_shell("-l")
    elif os.environ.get("TERM") == "linux":
        print("Detected TTY, entering host shell.")
        host_shell("-l")
    elif os.geteuid() < 1000:
        print("Detected root user, entering host shell.")
        host_shell("-l")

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
                host_shell("-l", bypass=True)

        while get_containerd_state() not in ("active", "failed"):
            waited_secs = waited_secs + 1

            throbber(os.environ.get("TMSG", ""))

            if waited_secs > 60:
                errmsg_timeout()
                host_shell("-l", bypass=True)

        if get_containerd_state() == "active":
            main_shell()
        else:
            errmsg_servfail()
            host_shell("-l", bypass=True)
    else:
        errmsg_servfail()
        host_shell("-l", bypass=True)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        host_shell("-l", bypass=True)
