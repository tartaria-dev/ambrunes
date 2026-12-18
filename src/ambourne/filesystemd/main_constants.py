# SPDX-License-Identifier: GPL-3.0-only

### imports

from pathlib import Path
from typing import Final

### shared constants (RO)

RW_LIB_DIR: Final = Path("/var/lib/ambourne")
RO_LIB_DIR: Final = Path("/usr/lib/cherries")

### shared tuples (RO)

merged_dirs: Final = ("etc", "var", "srv", "opt", "usr")
placeholder_dirs: Final = ("home", "root", "tmp", "run", "sys", "dev", "proc")
symlinked_dirs: Final = ("bin", "sbin", "lib", "lib64")

sfsdir_struct: Final = tuple(f"staticfs/{directory}" for directory in ("etc", "var"))

rfsdir_struct: Final = tuple(
    f"rootfs/{directory}"
    for directories in (merged_dirs, placeholder_dirs)
    for directory in directories
)
ovldir_struct: Final = tuple(
    f"overlayfs/{directory}/{subdir}"
    for directory in merged_dirs
    for subdir in ("work", "upper")
)
