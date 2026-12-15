#!/bin/bash
# R1E: real KDE apps WITHOUT a compositor (no nested lease): Qt's minimal platform dumps each window flush to PNG
# (QT_DEBUG_BACKINGSTORE, as R1C2's sidebar renders). Window contents only: no title bar, no shadow, no window manager.
# Run it with output to a file, not a pipe: D-Bus-activated daemons inherit stdout and keep a pipe open.
# minimal.sh <skeuopear|skeuopear-c|breeze> <outdir> [app...]   apps: dolphin konsole dialog-question dialog-file systemsettings systemsettings-style
set -u
v=$1; out=$2; shift 2; HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$HERE/../../.." && pwd)
source "$HERE/cfg.sh"
apps=${*:-dolphin konsole dialog-question dialog-file systemsettings systemsettings-style}
[ "$v" = skeuopear-c ] && apps=dolphin
H=$APPHOME
cat > "$cfg/demo.sh" <<'DEMO'
cd "$HOME/Documents"; clear; ls -la --color=always; echo
for i in 0 1 2 3 4 5 6 7; do printf "\e[3${i}m ███ \e[0m"; done; echo
for i in 0 1 2 3 4 5 6 7; do printf "\e[9${i}m ███ \e[0m"; done; echo
printf "\n\e[1mbold\e[0m normal \e[2mfaint\e[0m\n\n"; exec bash --norc
DEMO
printf "title: Documents;; workdir: %s;; command: bash %s\ntitle: Server;; workdir: %s;; command: bash --norc\n" "$H/Documents" "$cfg/demo.sh" "$H" > "$cfg/tabs.txt"
run() {  # run <name> <seconds> <WxH> cmd...
  local name=$1 secs=$2 geo=$3; shift 3
  local d="$cfg/shots/$name"; mkdir -p "$d"
  ( cd "$d" && HOME=$H QT_QPA_PLATFORM=minimal:fontconfig QT_DEBUG_BACKINGSTORE=1 QT_QUICK_BACKEND=software \
      QT_QPA_PLATFORMTHEME=kde QT_STYLE_OVERRIDE=$STYLE timeout "$secs" "$@" ${geo:+-qwindowgeometry "$geo"} >"$out/$name.log" 2>&1 )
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
    dolphin) run dolphin 12 1000x620 dolphin --new-window "$H/Documents" ;;
    konsole) run konsole 8 860x520 konsole --hide-toolbars --hide-menubar --tabs-from-file "$cfg/tabs.txt" ;;
    dialog-question) run dialog-question 6 "" kdialog --title "Save changes" --yesnocancel "Do you want to save the changes you made to “Letter to the bank”?

Your changes will be lost if you don’t save them." ;;
    dialog-file) run dialog-file 9 "" kdialog --title Open --getopenfilename "$H/Documents" ;;
    systemsettings) run systemsettings 18 1080x700 systemsettings ;;
    systemsettings-style) run systemsettings-style 18 1080x700 systemsettings kcm_style ;;
  esac
done
rm -rf "$cfg"
