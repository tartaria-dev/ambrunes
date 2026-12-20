#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only

# check if the shell is interactive, bypassed, disabled, if we are in a TTY, or if we are root
if [[ $- != *i* || "$AMB_BYPASS" == "1" || -f "$HOME"/.config/ambourne/disable ]]; then
    return
elif [[ "$(cat /proc/cmdline)" == *rd.live.image* ]]; then
    echo -e "\n [-i-] Running on a Live ISO."
    echo -e "[-i-] Ambourne is disabled on Live ISOs. Install to get the full experience.\n"
    return
elif [[ "$TERM" == "linux" ]]; then
    echo -e "\n[-i-] Detected TTY, entering host shell.\n"
    return
elif [[ "$EUID" == "0" ]] || [[ "$EUID" -lt "1000" ]]; then
    echo -e "\n[-i-] Detected root user, entering host shell.\n"
    return
fi

# hand off control
exec amboursh
