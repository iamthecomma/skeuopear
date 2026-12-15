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
export SKEUOPEAR_FRAME_RECIPES_DIR="$REPO/frame/recipes" QT_FORCE_STDERR_LOGGING=1 OUT=$out GTK_WAIT_START=${GTK_WAIT_START:-12} GTK_WAIT_WRITE=${GTK_WAIT_WRITE:-10}
# the decoration is set before kded6 starts (gtkconfig applies it when it loads) and written again with --notify
# once kded6 runs (the path a live settings change takes)
# Mac button order; GTK theme Breeze (gtkconfig writes title-bar assets only for it); no Welcome Center
printf '[org.kde.kdecoration2]\nButtonsOnLeft=XIA\nButtonsOnRight=\nlibrary=org.kde.skeuopear\ntheme=\n' > "$out/cfg/kwinrc"
printf '[Module-plasma-welcome]\nautoload=false\n[Module-kded_plasma-welcome]\nautoload=false\n' > "$out/cfg/kded6rc"
for g in gtk-3.0 gtk-4.0; do mkdir -p "$out/cfg/$g"; printf '[Settings]\ngtk-theme-name=Breeze\n' > "$out/cfg/$g/settings.ini"; done
dbus-run-session -- bash -c '
 kded6 > "$OUT/kded.log" 2>&1 &
 sleep "${GTK_WAIT_START:-12}"
 kwriteconfig6 --notify --file kwinrc --group org.kde.kdecoration2 --key library org.kde.breeze
 sleep 2
 kwriteconfig6 --notify --file kwinrc --group org.kde.kdecoration2 --key library org.kde.skeuopear
 sleep "${GTK_WAIT_WRITE:-10}"'
# what gtkconfig wrote (the 15 button states + CSS), for GTK 3 and GTK 4
for g in gtk-3.0 gtk-4.0; do
  n=$(ls "$out/cfg/$g/assets" 2>/dev/null | wc -l)
  css=no; [ -s "$out/cfg/$g/window_decorations.css" ] && css=yes
  echo "$g: $n assets, window_decorations.css=$css"
done
[ "$(ls "$out/cfg/gtk-4.0/assets" 2>/dev/null | wc -l)" = 0 ] && echo "WARN gtk-4.0: CSS points at assets/*.svg but gtkconfig wrote none (review RVB 2026-12-15: GTK 4 buttons have no images)"
grep -i -E 'skeuopear' "$out/kded.log" | head -3 | cut -c1-200
[ -s "$out/cfg/gtk-3.0/window_decorations.css" ]
