# SPDX-License-Identifier: GPL-3.0-only

### imports

import os
from pathlib import Path

from shared.utils import run

### daemon utilities


def dir_isactive(directory: Path) -> bool:
    with open("/proc/self/mountinfo") as file:
        for line in file:
            fields = line.split()

            if fields[4].startswith(str(directory) + "/"):
                return True

    return False


def get_runtime_dir() -> Path:
    runtime_dir = os.environ.get("RUNTIME_DIRECTORY")
    
    if not runtime_dir:
        raise ValueError("RUNTIME_DIRECTORY not set, running outside of systemd?")
    
    return Path(runtime_dir)


def usr_get_subids(user: str, file: Path) -> tuple[int, int] | None:
    with open(file) as f:
        for line in f:
            if not line.strip():
                continue

            name, start, count = line.strip().split(":")

            if name == user:
                return int(start), int(count)

    return None


### mount funcs


def mount_erofs(src: Path, dst: Path) -> None:
    run(
        [
            "mount",
            "-o",
            "ro,acl,loop,user_xattr",
            "-t",
            "erofs",
            src,
            dst,
        ]
    )


def mount_overlay(
    lowerdir: Path,
    upperdir: Path,
    workdir: Path,
    dst: Path,
    *,
    suid_start: int,
    suid_range: int,
    sgid_start: int,
    sgid_range: int,
) -> None:
    run(
        [
            "mount",
            "-t",
            "overlay",
            "overlay",
            "--map-users",
            f"0:{suid_start}:{suid_range}",
            "--map-groups",
            f"0:{sgid_start}:{sgid_range}",
            "-o",
            (f"index=off,lowerdir={lowerdir},upperdir={upperdir},workdir={workdir}"),
            dst,
        ]
    )
