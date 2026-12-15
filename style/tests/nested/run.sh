#!/bin/bash
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# R1E: one style variant (skeuopear|breeze) in a hidden nested KWin, real KDE apps, fresh config + demo home.
# run.sh <variant> <outdir>. Nothing from the user's desktop is read or written; kills only its own KWin (S2).
# Hold `lease.py nested take` around it (go.sh does).
set -u
source "$(dirname "$0")/../../../tests/lib/own-scope.sh"; own_scope "$@"  # own scope, stopped on exit: no leftover daemons
v=$1; out=$2; HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$HERE/../../.." && pwd)
source "$HERE/cfg.sh"
dbus-run-session -- bash -c '
  QT_FORCE_STDERR_LOGGING=1 KWIN_WAYLAND_NO_PERMISSION_CHECKS=1 kwin_wayland --virtual --width 1440 --height 900 \
    --socket "$SOCK" --no-lockscreen >"$KWIN_LOG" 2>&1 &
  export KWIN_PID=$!
  for i in $(seq 100); do [ -S "$XDG_RUNTIME_DIR/$SOCK" ] && break; sleep 0.1; done
  export WAYLAND_DISPLAY=$SOCK QT_QPA_PLATFORM=wayland QT_QPA_PLATFORMTHEME=kde
  python3 "$0" "$1"; rc=$?
  kill $KWIN_PID 2>/dev/null; sleep 0.5; kill -9 $KWIN_PID 2>/dev/null
  exit $rc' "$HERE/driver.py" "$out"
rc=$?
grep -i -E "skeuopear|kdecoration" "$out/kwin.log" | head -5 | cut -c1-200
rm -rf "$cfg"; exit $rc
