# SPDX-License-Identifier: GPL-3.0-only

### imports

import hashlib
import logging
import signal
import subprocess
import tempfile
import threading
import time
from collections.abc import Callable, Sequence
from pathlib import Path
from types import FrameType

from .classes import CommandError, ShutdownRequested
from .constants import SHUTDOWN

### command execution wrappers


def run_fancy(args: list[str] | None = None, /, *, msg: str) -> None:
    with tempfile.TemporaryFile("w+") as temp:
        proc = (
            subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=temp, text=True)
            if args
            else None
        )

        while True:
            for frame in "/-\\|":
                print(f"\r[ {frame} ] {msg}", end="", flush=True)
                time.sleep(0.25)

            if proc is None or proc.poll() is not None:
                break

        if proc is None or not args:
            return

        if proc.returncode != 0:
            print("\r[ ✘ ]\n", end="", flush=True)
            temp.seek(0)
            raise CommandError(args, proc.returncode, temp.read())

        print("\r[ ✔ ]\n", end="", flush=True)


def run_norm(
    args: Sequence[str | Path],
    *,
    timeout: float | None = 60,
    check: bool = True,
    capture: bool = True,
    input: str | None = None,
) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            args,
            timeout=timeout,
            check=check,
            input=input,
            capture_output=capture,
            text=True,
        )
    except subprocess.CalledProcessError as err:
        raise CommandError(args, err.returncode, (err.stderr or "").strip()) from err
    except subprocess.TimeoutExpired as err:
        raise CommandError(args, None, f"timed out after {timeout}s") from err


### daemon shutdown thingamajigs


def check_shutdown_state() -> None:
    if SHUTDOWN.is_set():
        raise ShutdownRequested("shutdown requested by manager")


def install_shutdown_handler(
    event: threading.Event, on_shutdown: Callable[[], None] | None = None
) -> None:
    def handler(signum: int, frame: FrameType | None) -> None:
        event.set()
        if on_shutdown:
            on_shutdown()

    signal.signal(signal.SIGTERM, handler)


### user info collection


def get_usr_ctrname(usr_hash: str) -> str:
    return f"ambourne-{usr_hash}"


def get_usr_hash(user: str) -> str:
    machine_id = Path("/etc/machine-id").read_text().strip()
    return hashlib.sha256((machine_id + user).encode()).hexdigest()


### misc daemon stuff


def logging_config() -> None:
    logging.basicConfig(
        level=logging.INFO, format="[%(levelname)s] %(name)s: %(message)s"
    )


def notify(*args: str) -> None:
    try:
        run_norm(["systemd-notify", *args], check=False, timeout=5)
    except (CommandError, OSError):
        pass
