#!/bin/sh
# Skeuopear: install in ONE command (gate G7). Options and what it decides: tools/deploy.py --help.
# UPD1 (2026-12-18): the client side runs at low priority (its own user scope, IOWeight 10, CPUWeight 20) so an install never
# competes with the desktop; the heavy part (pull, checkout, composefs) runs in rpm-ostreed, which the image puts in
# skeuopear-updates.slice. No systemd user manager (ssh without a session, containers) -> runs as before.
d="$(dirname "$(readlink -f "$0")")"
state="$(systemctl --user is-system-running 2>/dev/null)"
if [ -z "$SKEUOPEAR_NO_SCOPE" ] && command -v systemd-run >/dev/null 2>&1; then
    case "$state" in running|degraded|starting)
        SKEUOPEAR_NO_SCOPE=1 exec systemd-run --user --scope --quiet --collect --unit="skeuopear-install-$$" \
            -p IOWeight=10 -p CPUWeight=20 /usr/bin/python3 "$d/deploy.py" install "$@" ;;
    esac
fi
exec /usr/bin/python3 "$d/deploy.py" install "$@"
