#!/bin/bash
# R2I: offscreen Dolphin renders of the Finder sidebar with Skeuopear symbolic place icons (review 2, R2-9).
# Usage: render.sh OUTDIR   → OUTDIR/{before,after}{,@2x}.png
# Real Dolphin, minimal QPA + backing-store dumps (as RUN1/R1C2-sidebar), private HOME/XDG dirs, own D-Bus, Solid's fake
# backend with an empty machine (no disks: device icons are not wired, see generators/theme/sidebar.py). Breeze widget
# style + SkeuopearDark colours (the Skeuopear style plugin is not built on this machine). Nothing of the user's is read.
set -e
OUT=$(realpath -m "$1"); mkdir -p "$OUT"
REPO=$(cd "$(dirname "$0")/../../.." && pwd)
W=${R2I_WORK:-$HOME/.cache/R2I/render}; rm -rf "$W"; mkdir -p "$W"
printf '<?xml version="1.0"?>\n<machine>\n</machine>\n' > "$W/fakehw.xml"
theme () {  # $1 name, $2 colour or "none" (before: plain breeze-dark)
  local d=$W/icons/$1; mkdir -p "$d"
  [ "$2" = none ] && { printf '[Icon Theme]\nName=%s\nInherits=breeze-dark\nDirectories=\n' "$1" > "$d/index.theme"; return; }
  python3 - "$d" "$2" "$REPO" <<'PY'
import sys, pathlib
sys.path.insert(0, sys.argv[3] + "/generators")
from theme import sidebar
d = pathlib.Path(sys.argv[1]); sub = sidebar.write(d, include_new=True, color=sys.argv[2], also_approved=True)
(d / "index.theme").write_text(f"[Icon Theme]\nName={d.name}\nInherits=breeze-dark\nDirectories={sub}\n\n[{sub}]\nSize=16\n"
                               "MinSize=8\nMaxSize=512\nType=Scalable\nContext=Places\n")
PY
}
run () {  # $1 label, $2 icon theme, $3 patch xbel (yes/no), $4 scale
  local H=$W/home-$1-$4 C=$W/cfg-$1-$4; rm -rf "$H" "$C"; mkdir -p "$H" "$C/config" "$C/data" "$C/state"
  for d in Desktop Documents Downloads Music Pictures Videos; do mkdir -p "$H/$d"; done
  for f in "Song.ogg" "Album notes.txt" "Live set.flac"; do echo demo > "$H/Music/$f"; done
  mkdir -p "$H/Music/Playlists"
  printf 'XDG_DESKTOP_DIR="$HOME/Desktop"\nXDG_DOCUMENTS_DIR="$HOME/Documents"\nXDG_DOWNLOAD_DIR="$HOME/Downloads"\nXDG_MUSIC_DIR="$HOME/Music"\nXDG_PICTURES_DIR="$HOME/Pictures"\nXDG_VIDEOS_DIR="$HOME/Videos"\n' > "$C/config/user-dirs.dirs"
  { echo "[General]"; echo "ColorScheme=SkeuopearDark"; echo "font=Ubuntu,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
    echo "[Icons]"; echo "Theme=$2"; echo "[KDE]"; echo "widgetStyle=Breeze"
    sed -n '/^\[Colors:/,$p' "$REPO/style/data/SkeuopearDark.colors"; } > "$C/config/kdeglobals"
  python3 "$REPO/style/tools/gen_dolphin.py" "$C/dolphin" >/dev/null; cp "$C/dolphin/dolphinrc" "$C/config/"
  printf "[MainWindow]\nMenuBar=Disabled\n[UiSettings]\nColorScheme=SkeuopearDark\n" >> "$C/config/dolphinrc"
  local ENVV=(HOME="$H" XDG_CONFIG_HOME="$C/config" XDG_DATA_HOME="$C/data" XDG_STATE_HOME="$C/state" XDG_CACHE_HOME="$C/cache"
              XDG_DATA_DIRS="$W:/usr/local/share:/usr/share" SOLID_FAKEHW="$W/fakehw.xml" QT_QPA_PLATFORM="minimal:fontconfig")
  [ "$4" = 1 ] || ENVV+=(QT_SCALE_FACTOR="$4")   # an explicit factor 1 made Dolphin ignore the widened dock state
  # 1st run: KIO writes user-places.xbel with its defaults
  # (twice: the state Dolphin saves on its very first run does not restore a wider dock)
  for _ in 1 2; do
  ( cd "$C" && env "${ENVV[@]}" dbus-run-session -- timeout 6 dolphin --new-window "$H" >/dev/null 2>&1 ) || true
  done
  [ -f "$C/data/user-places.xbel" ] || { echo "no xbel written ($1)"; exit 1; }
  [ "$3" = yes ] && python3 "$REPO/style/tools/sidebar_places.py" --xbel "$C/data/user-places.xbel" --with-pending >/dev/null
  for pass in 1 2; do   # pass 1 lets Dolphin re-save the state; only the 2nd widened restore holds (measured, R2I)
  rm -rf "$C/dump"
  # widen the places dock (QMainWindow state from the 1st run: left dock area and placesDock 83 → 170 px, centre shrinks)
  python3 - "$C/state/dolphinstaterc" <<'PY'
import base64, re, struct, sys
p = sys.argv[1]; t = open(p).read(); m = re.search(r"^State=(.*)$", t, re.M); b = bytearray(base64.b64decode(m.group(1)))
old = struct.unpack(">I", b[b.index(b"\xfd") + 9:b.index(b"\xfd") + 13])[0]; new = 170
b = bytearray(bytes(b).replace(struct.pack(">I", old) + struct.pack(">I", 380), struct.pack(">I", new) + struct.pack(">I", 380)))
i = b.index("placesDock".encode("utf-16-be")) + 20; b[i + 9:i + 13] = struct.pack(">I", new)   # placesDock item size
open(p, "w").write(t.replace(m.group(1), base64.b64encode(bytes(b)).decode()))
PY
  mkdir -p "$C/dump"
  ( cd "$C/dump" && env "${ENVV[@]}" QT_DEBUG_BACKINGSTORE=1 dbus-run-session -- timeout 10 dolphin -qwindowgeometry 700x440 --new-window "$H/Music" >/dev/null 2>&1 ) || true
  done
  local best=$(ls -S "$C"/dump/*.png 2>/dev/null | head -1)
  [ -n "$best" ] || { echo "no dump ($1 x$4)"; exit 1; }
  local tag=$1; [ "$4" = 2 ] && tag=$1@2x
  cp "$best" "$OUT/$tag.png"; echo "$tag <- $(basename "$best")"
}
cp "$REPO/style/data/SkeuopearDark.colors" "$W/" ; mkdir -p "$W/color-schemes"; cp "$REPO/style/data/SkeuopearDark.colors" "$W/color-schemes/"
theme SkSideBefore none; theme SkSideNeutral "#dedede"   # a tinted file (tokens sidebar_icon) is recoloured by KIconLoader: no tint variant
for s in 1 2; do
  run before SkSideBefore no $s; run after SkSideNeutral yes $s
done
