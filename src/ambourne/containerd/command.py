# SPDX-License-Identifier: GPL-3.0-only

### imports

import os
import pwd
import socket

from shared.constants import RO_LIB_DIR, RW_LIB_DIR, SHELL_STATE_FILE
from shared.utils import SHUTDOWN, check_shutdown_state, get_usr_ctrname, run_norm

### helper thats probably important but idk


def flatten(*pairs: tuple[str, ...]) -> list[str]:
    return [arg for pair in pairs for arg in pair]


### Ambourne container command (entirely too long)


def container_cmd(usr_hash: str) -> None:
    if (
        run_norm(
            ["podman", "container", "exists", get_usr_ctrname(usr_hash)],
            check=False,
        ).returncode
        == 0
    ):
        run_norm(["podman", "container", "rm", "-if", get_usr_ctrname(usr_hash)])

    usr_uid = os.getuid()
    usr_gid = os.getgid()
    usr_home = os.environ["HOME"]
    usr_name = pwd.getpwuid(os.getuid()).pw_name
    usr_ctr_name = get_usr_ctrname(usr_hash)
    usr_runtime_dir = f"/run/user/{usr_uid}"

    env = {
        "SHELL": "fish",
        "HOME": usr_home,
        "LANG": os.environ.get("LANG", ""),
        "container": "podman",
        "TERMINFO_DIRS": "/usr/share/terminfo:/run/host/usr/share/terminfo",
        "DBUS_SESSION_BUS_ADDRESS": f"unix:path={usr_runtime_dir}/bus",
        "CONTAINER_ID": usr_ctr_name,
    }

    volumes = [
        "/tmp:/tmp:rslave",
        "/usr/bin/distrobox-init:/usr/bin/entrypoint:ro",
        "/usr/libexec/host-spawn:/usr/local/bin/host-spawn:ro",
        f"{usr_runtime_dir}:{usr_runtime_dir}:rslave",
        f"{usr_home}:{usr_home}:rslave",
        "/:/run/host/:rslave",
        "/dev:/dev:rslave",
        "/sys:/sys:rslave",
        "/var/log/journal",
        "/etc/hosts:/etc/hosts:ro",
        "/etc/resolv.conf:/etc/resolv.conf:ro",
        "/etc/hostname:/etc/hostname:ro",
        f"{SHELL_STATE_FILE}:{SHELL_STATE_FILE}:ro",
        f"{RO_LIB_DIR / 'ambourne/containerd/ignition.py'}:/usr/bin/ignition",
        "/dev/null:/run/.distrobox.rootless:ro",
        "/dev/null:/.containersetupdone:ro",
    ]

    run_norm(
        [
            "podman",
            "container",
            "run",
            *flatten(
                ("--init",),
                ("--detach",),
                ("--hostname", socket.gethostname()),
                ("--name", usr_ctr_name),
                ("--privileged",),
                ("--security-opt", "label=disable"),
                ("--security-opt", "apparmor=unconfined"),
                ("--sdnotify=ignore",),
                ("--pids-limit=-1",),
                ("--user", "root:root"),
                ("--ipc", "host"),
                ("--network", "host"),
                ("--log-driver", "journald"),
                ("--label", "manager=distrobox"),
                ("--label", "distrobox.unshare_groups=1"),
                *(("--env", f"{key}={value}") for key, value in env.items()),
                *(("--volume", volume) for volume in volumes),
                ("--runtime=crun",),
                ("--annotation", "run.oci.keep_original_groups=1"),
                ("--ulimit", "host"),
                ("--userns", "keep-id:size=65536"),
                ("--entrypoint", "/usr/bin/entrypoint"),
                ("--rootfs", f"{RW_LIB_DIR / usr_hash / 'rootfs'}"),
                ("--name", usr_name),
                ("--user", str(usr_uid)),
                ("--group", str(usr_gid)),
                ("--home", usr_home),
                ("--init", "0"),
                ("--nvidia", "0"),
                ("--pre-init-hooks", ""),
                ("--additional-packages", ""),
                ("--",),
                ("/usr/bin/ignition",),
            ),
        ]
    )

    while True:
        check_shutdown_state()

        podlogs = run_norm(["podman", "logs", get_usr_ctrname(usr_hash)]).stdout

        if any(
            line.startswith("container_setup_done") for line in podlogs.splitlines()
        ):
            break
        elif (
            str(
                run_norm(
                    [
                        "podman",
                        "container",
                        "inspect",
                        "-f",
                        "{{.State.Running}}",
                        get_usr_ctrname(usr_hash),
                    ]
                ).stdout.strip()
            )
            != "true"
        ):
            raise RuntimeError("container exited prematurely")

        SHUTDOWN.wait(1)
