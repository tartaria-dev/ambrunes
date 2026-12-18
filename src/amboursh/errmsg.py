# SPDX-License-Identifier: GPL-3.0-only

### imports

import textwrap

from shared.utils import run

### set escape colors

NORM = "\033[0m"
GRAY = "\033[37m"
RED = "\033[31m"

### error messages


def errmsg_entry() -> None:
    run("clear", check=False)
    print(
        textwrap.dedent(f"""\
        {RED}Oops,

        Something went wrong while trying to enter your container shell.
        Logs containing relevant information can be viewed with the following command:{NORM}

        {GRAY}journalctl --user -xeu ambourne-containerd{NORM}

        {RED}Manual intervention/debugging may be required.
        Falling back to host shell...{NORM}
        """)
    )


def errmsg_timeout() -> None:
    run("clear", check=False)
    print(
        textwrap.dedent(f"""\
        {RED}Oops,

        It has taken longer than 60 seconds for your container shell to start.
        Logs containing relevant information can be viewed with the following command:{NORM}

        {GRAY}journalctl --user -xeu ambourne-containerd{NORM}

        {RED}Manual intervention/debugging may be required.
        Falling back to host shell...{NORM}
        """)
    )


def errmsg_servfail() -> None:
    run("clear", check=False)
    print(
        textwrap.dedent(f"""\
        {RED}Oops,

        Your container shell has failed to start.
        Logs containing relevant information can be viewed with the following command:{NORM}

        {GRAY}journalctl --user -xeu ambourne-containerd{NORM}

        {RED}Manual intervention/debugging may be required.
        Falling back to host shell...{NORM}
        """)
    )
