# SPDX-License-Identifier: GPL-3.0-only

### imports

from typing import Final

### rootfs directory groupings

MERGED_DIRS: Final[tuple] = ("etc", "var", "srv", "opt", "usr")
PLACEHOLDER_DIRS: Final[tuple] = ("home", "root", "tmp", "run", "sys", "dev", "proc")
SYMLINKED_DIRS: Final[tuple] = ("bin", "sbin", "lib", "lib64")

### rootfs directory structures

OVERLAY_DIR_STRUCT: Final[tuple] = tuple(
    f"overlayfs/{directory}/{subdir}"
    for directory in MERGED_DIRS
    for subdir in ("work", "upper")
)
ROOTFS_DIR_STRUCT: Final[tuple] = tuple(
    f"rootfs/{directory}"
    for directories in (MERGED_DIRS, PLACEHOLDER_DIRS)
    for directory in directories
)

SEEDS_DIR_STRUCT: Final[tuple] = tuple(
    f"seeds/{directory}" for directory in ("etc", "var")
)
