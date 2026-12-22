# SPDX-License-Identifier: GPL-3.0-only

### imports

import subprocess
import time

### utilities


def get_containerd_state() -> str:
    return subprocess.run(
        ["systemctl", "--user", "is-failed", "ambourne-containerd"],
        text=True,
        capture_output=True,
        check=False,
    ).stdout.strip()


def throbber(msg: str = "Starting...") -> None:
    for frame in "/-\\|":
        print(f"\r[{frame}] {msg}", end="", flush=True)
        time.sleep(0.25)
