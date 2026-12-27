# SPDX-License-Identifier: GPL-3.0-only

### imports

import textwrap
from typing import Final

from shared.constants import CONTAINERD_UNIT
from shared.utils import run_norm

### set escape colors

COLOR_NORM: Final[str] = "\033[0m"
COLOR_GRAY: Final[str] = "\033[37m"
COLOR_RED: Final[str] = "\033[31m"

### error message


def err_message(type: str) -> None:
    run_norm(["clear"], capture=False, check=False)

    match type:
        case "entry":
            statement = (
                "Something went wrong while trying to enter your container shell."
            )
        case "timeout":
            statement = (
                "It has taken longer than 60 seconds for your container shell to start."
            )
        case "service":
            statement = (
                "Your container shell has failed to start for an unknown reason."
            )
        case _:
            raise RuntimeError("no error message type was passed")

    print(
        textwrap.dedent(f"""\
        {COLOR_RED}Oops,

        {statement}
        Logs containing relevant information can be viewed with the following command:{COLOR_NORM}

        {COLOR_GRAY}journalctl --user -xeu {CONTAINERD_UNIT}{COLOR_NORM}

        {COLOR_RED}Manual intervention/debugging may be required.
        Falling back to host shell...{COLOR_NORM}
        """)
    )
