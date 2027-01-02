# SPDX-License-Identifier: GPL-3.0-only

### imports

import os
from pathlib import Path

from shared.utils import run_norm

### flock camera info collection


def dir_has_mounts(directory: Path) -> bool:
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


def get_usr_subids(user: str, file: Path) -> tuple[int, int] | None:
    with open(file) as f:
        for line in f:
            if not line.strip():
                continue

            name, start, count = line.strip().split(":")

            if name == user:
                return int(start), int(count)


### filesystem mount funcs


def mount_erofs(src_dir: Path, dest_dir: Path) -> None:
    run_norm(
        [
            "aa-exec",
            "-p",
            "unconfined",
            "--",
            "mount",
            "-o",
            "ro,acl,loop,user_xattr",
            "-t",
            "erofs",
            src_dir,
            dest_dir,
        ]
    )


def mount_overlay(
    lower_dir: Path,
    upper_dir: Path,
    work_dir: Path,
    dest_dir: Path,
    *,
    usr_subuid_start: int,
    usr_subuid_range: int,
    usr_subgid_start: int,
    usr_subgid_range: int,
) -> None:
    run_norm(
        [
            "aa-exec",
            "-p",
            "unconfined",
            "--",
            "mount",
            "-t",
            "overlay",
            "overlay",
            "--map-users",
            f"0:{usr_subuid_start}:{usr_subuid_range}",
            "--map-groups",
            f"0:{usr_subgid_start}:{usr_subgid_range}",
            "-o",
            (f"index=off,lowerdir={lower_dir},upperdir={upper_dir},workdir={work_dir}"),
            dest_dir,
        ]
    )
