#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only

# check if the shell is interactive, bypassed, disabled, if we are in a TTY, or if we are root
if [[ $- != *i* || "$CSHELL_BYPASS" == "1" || -f "$HOME"/.config/cshell/disable ]]; then
    return
elif [[ "$(cat /proc/cmdline)" == *rd.live.image* ]]; then
    echo "[-i-] Running on a Live ISO."
    echo "[-i-] CShell is disabled on Live ISOs. Install to get the full experience."
    return
elif [[ "$TERM" == "linux" ]]; then
    echo "[-i-] Detected TTY, entering host shell."
    return
elif [[ "$EUID" == "0" ]] || [[ "$EUID" -lt "1000" ]]; then
    echo "[-i-] Detected root user, entering host shell."
    return
fi

# hand off control
exec /usr/lib/cshell/utils/shell
