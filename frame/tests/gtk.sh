#!/bin/bash
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# frame/tests/gtk.sh <outdir> — headless check that KDE's gtkconfig (in kded6) loads our decoration plugin and writes
# GTK 3 + GTK 4 title-bar button assets + window_decorations.css from it (R1D). Fresh config in <outdir>/cfg, private
# D-Bus, offscreen Qt; nothing of the user's is read or written. Runs in its own scope (tests/lib/own-scope.sh):
# kded6 and whatever the private bus activates (kactivitymanagerd, portals, ksecretd) die with it.
# Plugin from $SKEUOPEAR_FRAME_PREFIX (default: tests/devbuild/local.sh frame output).
set -u
source "$(dirname "$0")/../../tests/lib/own-scope.sh"; own_scope "$@"
HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$HERE/../.." && pwd)
out=$(mkdir -p "$1" && cd "$1" && pwd)
PREFIX=${SKEUOPEAR_FRAME_PREFIX:-$HOME/.cache/skeuopear-build/frame/prefix}
mkdir -p "$out/cfg"
export XDG_CONFIG_HOME=$out/cfg QT_QPA_PLATFORM=offscreen QT_PLUGIN_PATH=$PREFIX/lib64/qt6/plugins
export SKEUOPEAR_FRAME_RECIPES_DIR="$REPO/frame/recipes" QT_FORCE_STDERR_LOGGING=1 OUT=$out
dbus-run-session -- bash -c '
 kded6 > "$OUT/kded.log" 2>&1 &
 sleep 5
 kwriteconfig6 --notify --file kwinrc --group org.kde.kdecoration2 --key library org.kde.skeuopear
 kwriteconfig6 --notify --file kwinrc --group org.kde.kdecoration2 --key theme ""
 sleep 6'
# what gtkconfig wrote (the 15 button states + CSS), for GTK 3 and GTK 4
for g in gtk-3.0 gtk-4.0; do
  n=$(ls "$out/cfg/$g/assets" 2>/dev/null | wc -l)
  css=no; [ -s "$out/cfg/$g/window_decorations.css" ] && css=yes
  echo "$g: $n assets, window_decorations.css=$css"
done
grep -i -E 'skeuopear' "$out/kded.log" | head -3 | cut -c1-200
[ -s "$out/cfg/gtk-3.0/window_decorations.css" ]
