#!/bin/bash
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# R1F2 scroll side-by-side: run_scroll.sh <ours|kvantum|stock> <dolphin|konsole|qmllist|systemsettings> <outdir> <minimal|nested>
# One app, one style, scripted gesture from the r1f2inject plugin; JSON trajectory in <outdir>/<app>.json.
# minimal = Qt's minimal platform, every flush dumped as PNG in <outdir>/frames (the clip); nested = hidden
# nested KWin (caller holds the nested lease), real 60 Hz frame pacing for the timing numbers.
# Fresh config + demo home from R1E's cfg.sh; nothing of the user's is read or written; kills only its own KWin (S2).
set -u
source "$(dirname "$0")/../../tests/lib/own-scope.sh"; own_scope "$@"  # own scope, stopped on exit: no leftover daemons
var=$1; app=$2; out=$3; plat=$4
HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$HERE/../.." && pwd)
[ -z "${R1F2_OWN_BUS:-}" ] && exec env R1F2_OWN_BUS=1 dbus-run-session -- "$0" "$@"
C=$HOME/.cache/R1F2
v=breeze; [ "$var" = ours ] && v=skeuopear
export SKEUOPEAR_STYLE_PREFIX=$C/prefix
NEST=$HERE/../../style/tests/nested
HERE0=$HERE; HERE=$NEST; source "$NEST/cfg.sh"; HERE=$HERE0; C=$HOME/.cache/R1F2
mkdir -p "$out"; out=$(cd "$out" && pwd)
for i in $(seq -w 1 400); do echo demo > "$APPHOME/Documents/file-$i.txt"; done
export QT_PLUGIN_PATH=$C/qprefix/lib64/qt6/plugins:$QT_PLUGIN_PATH QT_QPA_GENERIC_PLUGINS=r1f2inject
export QT_FORCE_STDERR_LOGGING=1 R1F2_OUT=$out/$app.json R1F2_START=${R1F2_START:-5000}
case $var in
  ours) export QT_STYLE_OVERRIDE=Skeuopear QT_QUICK_CONTROLS_STYLE=org.kde.skeuopear QML_IMPORT_PATH=$C/qprefix/lib64/qt6/qml
        printf '[Scrolling]\nMomentum=true\nBounce=true\n' > "$XDG_CONFIG_HOME/skeuopearrc" ;;
  kvantum) export QT_STYLE_OVERRIDE=kvantum QT_PLUGIN_PATH=$C/kvplug:$QT_PLUGIN_PATH FML_MOMENTUM_SCROLL=1 FML_SCROLL_BOUNCE=1 FML_QUICK_BOUNCE=1 ;;
  stock) export QT_STYLE_OVERRIDE=Breeze ;;
esac
case $app in
  dolphin) export R1F2_TARGET=KItemListContainer R1F2_SCRIPT=${R1F2_SCRIPT:-"fling:12:-30:8;wait:2500;fling:12:-70:8;wait:3500;fling:12:90:8;wait:3500;wheel:3:150:-1;wait:1500"}
           cmd=(dolphin --new-window "$APPHOME/Documents"); geo=1000x620 ;;
  konsole) export R1F2_TARGET=Konsole::TerminalDisplay R1F2_SCRIPT=${R1F2_SCRIPT:-"fling:12:30:8;wait:3000;fling:12:-25:8;wait:3000;wheel:3:150:1;wait:1500"}
           sed -i 's/^sleep 3; cd .*/sleep 1; seq -f "line %g of the history" 1 3000/' "$cfg/demo.sh"
           cmd=(konsole $KONSOLE_ARGS); geo=860x520 ;;
  qmllist) export R1F2_TARGET=quick:r1f2list R1F2_SCRIPT=${R1F2_SCRIPT:-"fling:12:-30:8;wait:2500;fling:12:-70:8;wait:3500;fling:12:90:8;wait:3500;wheel:3:150:-1;wait:1500"}
           cmd=($C/qprefix/bin/r1f2qml "$REPO/qtquick/tests/list.qml"); geo= ;;
  systemsettings) export R1F2_TARGET=quick: R1F2_SCRIPT=${R1F2_SCRIPT:-"fling:12:-30:8;wait:2500;fling:12:90:8;wait:3000"}
           cmd=(systemsettings ${R1F2_KCM:-kcm_keys}); geo=1080x700 ;;
esac
log=$out/$app.log
if [ "$plat" = minimal ]; then
  mkdir -p "$out/frames"; rm -f "$out/frames"/*.png
  ( cd "$out/frames" && QT_QPA_PLATFORM=minimal:fontconfig QT_DEBUG_BACKINGSTORE=1 QT_QUICK_BACKEND=software QT_QPA_PLATFORMTHEME=kde \
      timeout 60 "${cmd[@]}" ${geo:+-qwindowgeometry $geo} >"$log" 2>&1 )
else
  SOCK=r1f2-$$
  QT_FORCE_STDERR_LOGGING=1 KWIN_WAYLAND_NO_PERMISSION_CHECKS=1 kwin_wayland --virtual --width 1440 --height 900 --socket "$SOCK" --no-lockscreen >"$out/kwin.log" 2>&1 &
  KW=$!
  for i in $(seq 100); do [ -S "$XDG_RUNTIME_DIR/$SOCK" ] && break; sleep 0.1; done
  WAYLAND_DISPLAY=$SOCK QT_QPA_PLATFORM=wayland QT_QPA_PLATFORMTHEME=kde timeout 60 "${cmd[@]}" >"$log" 2>&1
  kill $KW 2>/dev/null; sleep 0.5; kill -9 $KW 2>/dev/null
fi
rm -rf "$cfg"
[ -s "$R1F2_OUT" ] && echo "$var $app $plat: $(python3 -c "import json,sys;d=json.load(open(sys.argv[1]));print(len(d['frames']),'frames',round(d['cpu_ms']),'cpu ms')" "$R1F2_OUT")" || { echo "$var $app $plat: NO RESULT"; tail -5 "$log"; }
