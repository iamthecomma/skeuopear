#!/bin/bash
# R1E: one style variant (skeuopear|breeze) in a hidden nested KWin, real KDE apps, fresh config + demo home.
# run.sh <variant> <outdir>. Nothing from the user's desktop is read or written; kills only its own KWin (S2).
# Hold `lease.py nested take` around it (go.sh does).
set -u
v=$1; out=$2; HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$HERE/../../.." && pwd)
C=$HOME/.cache/R1E; D=$HOME/.cache/R1D
PREFIX=${SKEUOPEAR_STYLE_PREFIX:-$C/prefix}; FONTS=${SKEUOPEAR_FONTS:-$C/fonts}
mkdir -p "$out"; cfg=$(mktemp -d -p "$C" nest.XXXX)
mkdir -p "$cfg/config" "$cfg/data/color-schemes" "$cfg/cache" "$cfg/home"
ln -s "$FONTS" "$cfg/data/fonts"
# demo home: the folders a fresh account has, a few files (nothing of the user's)
for d in Desktop Documents Downloads Music Pictures Videos Projects; do mkdir -p "$cfg/home/$d"; done
for f in "Budget 2027.ods" "Letter to the bank.odt" "Notes.txt" "Trip plan.pdf" "Holiday.jpg" "Song.ogg" "Report.md" "setup.sh"; do
  echo demo > "$cfg/home/Documents/$f"; done
mkdir -p "$cfg/home/Documents/Archive" "$cfg/home/Documents/Recipes"
if [ "${v%%-*}" = skeuopear ]; then
  side=A; [ "$v" = skeuopear-c ] && { side=C; export ONLY=dolphin; }
  itheme=$(python3 "$HERE/sideicons.py" $side "$cfg/data/icons")
  cp "$REPO/style/data/SkeuopearDark.colors" "$cfg/data/color-schemes/"; scheme=$REPO/style/data/SkeuopearDark.colors
  { echo "[General]"; echo "ColorScheme=SkeuopearDark"; echo "font=Ubuntu,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
    echo "fixed=Ubuntu Mono,11,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"; echo "menuFont=Ubuntu,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
    echo "toolBarFont=Ubuntu,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"; echo "smallestReadableFont=Ubuntu,8,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
    echo "[Icons]"; echo "Theme=$itheme"; echo "[KDE]"; echo "widgetStyle=Skeuopear"; sed -n '/^\[Colors:/,$p' "$scheme"; } > "$cfg/config/kdeglobals"
  mkdir -p "$cfg/data/konsole"; cp "$REPO"/style/data/konsole/* "$cfg/data/konsole/"
  printf '[Desktop Entry]\nDefaultProfile=Skeuopear.profile\n\n[TabBar]\nExpandTabWidth=true\nCloseTabOnMiddleMouseButton=true\nNewTabButton=false\n' > "$cfg/config/konsolerc"
  python3 "$REPO/style/tools/gen_dolphin.py" "$cfg/dolphin" >/dev/null && cp "$cfg/dolphin/dolphinrc" "$cfg/config/" && cp -r "$cfg/dolphin/kxmlgui5" "$cfg/data/"
  printf '[org.kde.kdecoration2]\nlibrary=org.kde.skeuopear\ntheme=\n' > "$cfg/config/kwinrc"; style=Skeuopear
else
  { echo "[General]"; echo "ColorScheme=BreezeDark"; echo "[Icons]"; echo "Theme=breeze-dark"; echo "[KDE]"; echo "widgetStyle=Breeze"
    sed -n '/^\[Colors:/,$p' /usr/share/color-schemes/BreezeDark.colors; } > "$cfg/config/kdeglobals"
  printf '[org.kde.kdecoration2]\nlibrary=org.kde.breeze\ntheme=Breeze\n' > "$cfg/config/kwinrc"; style=Breeze
fi
export XDG_DATA_HOME=$cfg/data XDG_CONFIG_HOME=$cfg/config XDG_CACHE_HOME=$cfg/cache VARIANT=$v STYLE=$style APPHOME=$cfg/home
export QT_PLUGIN_PATH=$PREFIX/lib64/qt6/plugins:$D/prefix/lib64/qt6/plugins
export SKEUOPEAR_FRAME_RECIPES_DIR="$REPO/frame/recipes" SKEUOPEAR_FRAME_RECIPE=skeuopear SOCK=r1e-$$ KWIN_LOG=$out/kwin.log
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
