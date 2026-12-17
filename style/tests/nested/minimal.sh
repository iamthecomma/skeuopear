#!/bin/bash
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# R1E: real KDE apps WITHOUT a compositor (no nested lease): Qt's minimal platform dumps each window flush to PNG
# (QT_DEBUG_BACKINGSTORE, as R1C2's sidebar renders). Window contents only: no title bar, no shadow, no window manager.
# Run it with output to a file, not a pipe: D-Bus-activated daemons inherit stdout and keep a pipe open.
# R1E_SLOW=n multiplies every app timeout (cold private bus, hot CPU: 2-3).
# minimal.sh <skeuopear|skeuopear-c|breeze> <outdir> [app...]   apps: dolphin konsole dialog-question dialog-file systemsettings systemsettings-style
set -u
source "$(dirname "$0")/../../../tests/lib/own-scope.sh"; own_scope "$@"  # own scope, stopped on exit: no leftover daemons
# own session bus: apps and the daemons they activate never touch the user's bus
[ -z "${R1E_OWN_BUS:-}" ] && exec env R1E_OWN_BUS=1 dbus-run-session -- "$0" "$@"
v=$1; out=$2; shift 2; HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$HERE/../../.." && pwd)
source "$HERE/cfg.sh"
apps=${*:-dolphin konsole dialog-question dialog-file systemsettings systemsettings-style}
[ "$v" = skeuopear-c ] && apps=dolphin
[ "$v" = skeuopear-pack ] && apps=dolphin
H=$APPHOME
run() {  # run <name> <seconds> <WxH> cmd...
  local name=$1 secs=$2 geo=$3; shift 3
  local d="$cfg/shots/$name"; mkdir -p "$d"
  ( cd "$d" && HOME=$H QT_QPA_PLATFORM=minimal:fontconfig QT_DEBUG_BACKINGSTORE=1 QT_QUICK_BACKEND=software \
      QT_QPA_PLATFORMTHEME=kde QT_STYLE_OVERRIDE=$STYLE timeout "$((secs * ${R1E_SLOW:-1}))" "$@" ${geo:+-qwindowgeometry "$geo"} >"$out/$name.log" 2>&1 )
  # the last full-size flush = the settled window
  local best; best=$(python3 - "$d" <<'PY'
import sys, glob, os
from PIL import Image
fs = sorted(glob.glob(sys.argv[1] + '/*.png'), key=os.path.getmtime)
if fs:
    big = max(Image.open(f).size[0] * Image.open(f).size[1] for f in fs)
    print([f for f in fs if Image.open(f).size[0] * Image.open(f).size[1] == big][-1])
PY
)
  if [ -n "$best" ]; then cp "$best" "$out/$name.png"; echo "$name <- $(basename "$best") ($(ls "$d" | wc -l) flushes)"; else echo "$name: no flush"; fi
}
mkdir -p "$out"
export -f run 2>/dev/null
for a in $apps; do
  case $a in
    dolphin)
      if [ "$v" = skeuopear-pack ]; then  # R3D: KIO writes user-places.xbel on the first run; then point the places at the symbols
        run dolphin-first 8 1000x620 dolphin --new-window "$H/Documents" >/dev/null
        XDG_DATA_HOME=$cfg/data python3 "$REPO/style/tools/sidebar_places.py" --with-pending > "$out/sidebar_places.log" 2>&1
      fi
      run dolphin 12 1000x620 dolphin --new-window "$H/Documents" ;;
    konsole) run konsole 14 860x520 konsole $KONSOLE_ARGS ;;  # word-split on purpose
    dialog-question) run dialog-question 6 "" kdialog --title "Save changes" --yesnocancel "Do you want to save the changes you made to “Letter to the bank”?

Your changes will be lost if you don’t save them." ;;
    dialog-file) run dialog-file 9 "" kdialog --title Open --getopenfilename "$H/Documents" ;;
    systemsettings) run systemsettings 18 1080x700 systemsettings ;;
    systemsettings-style) run systemsettings-style 18 1080x700 systemsettings kcm_style ;;
  esac
done
rm -rf "$cfg"
