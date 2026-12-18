#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only

### imports

import os
import shutil
import stat
import subprocess
import sys
import textwrap
from pathlib import Path

### container preparation


def shellprep() -> None:
    print("[1/2] Configuring shell.")

    subprocess.run(["rm", "-f", "/etc/fish/functions/fish_prompt.fish"], check=False)

    os.makedirs("/etc/fish/conf.d", exist_ok=True)

    Path("/etc/fish/conf.d/startup.fish").write_text(
        textwrap.dedent("""\
        alias fastfetch="fastfetch --logo /usr/share/tartaria/ascii-logo/logo.txt"
        alias neofetch="fastfetch --logo /usr/share/tartaria/ascii-logo/logo.txt"
        alias hyfetch="fastfetch --logo /usr/share/tartaria/ascii-logo/logo.txt"

        function fish_greeting
            if not test -e ~/.config/ambourne/suppress-notice
                echo "Welcome! This is a per-user container that acts as your shell."
                echo -e "Changes besides those to your homedir reset on reboot/shutdown.\n"
                echo "Since this is a container, some commands may have undefined behavior."
                echo "To help counteract this, some commands are already linked from the host:"
                echo -e "distrobox, distrobox-*, podman, flatpak, niri, noctalia/dms, bootc\n"
                echo "For help on executing commands on the host and managing this container:"
                echo -e "ambourun --help\n"
                echo "To hide this lovely, friendly, first-run notice and never see it again:"
                echo -e "touch ~/.config/ambourne/suppress-notice\n"
            end
        end

        if status is-interactive
            atuin init fish | source
        end
        """)
    )


def cmdprep() -> None:
    print("[2/2] Linking default commands.")

    for cmd in list(Path("/usr/bin").glob("distrobox-*")):
        subprocess.run(["rm", "-f", cmd], check=False)
        subprocess.run(["ln", "-sT", "/usr/local/bin/host-spawn", cmd], check=False)

    for cmd in (
        "podman",
        "flatpak",
        "niri",
        "noctalia",
        "dms",
        "systemctl",
        "journalctl",
    ):
        cmd_path = shutil.which(cmd)

        if cmd_path is None:
            print(f"[-!-] {cmd} was not found, skipping.")
            continue

        subprocess.run(["rm", "-f", cmd_path], check=True)
        subprocess.run(["ln", "-sT", "/usr/local/bin/host-spawn", cmd_path], check=True)

    subprocess.run(["rm", "-f", "/usr/bin/bootc"], check=True)

    Path("/usr/bin/bootc").write_text(
        textwrap.dedent("""\
    #!/bin/bash
    /usr/local/bin/host-spawn pkexec /usr/bin/bootc "$@"
    """)
    )

    os.chmod(
        "/usr/bin/bootc",
        os.stat("/usr/bin/bootc").st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH,
    )


### main logic


def main() -> None:
    if os.geteuid() != 0:
        print("[!!!] Please run this as an administrator.")
        sys.exit(77)
    elif not Path("/run/.containerenv").exists():
        print("[!!!] Please run this inside a container.")
        sys.exit(1)

    print("[---] Adding final touches...")

    shellprep()
    cmdprep()

    Path("/.ambourne-initialized").touch()

    print("[---] Startup finished.")


if __name__ == "__main__":
    main()
