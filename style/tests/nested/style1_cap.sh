#!/bin/bash
# STYLE1: KDE apps (APPS env, default kwrite ark systemsettings konsole dolphin) at QT_SCALE_FACTOR=$APPSCALE (1|1.75) in a hidden nested KWin, Skeuopear frame (FRAMEP).
# dolphin_cap.sh <variant> <outdir>: variant skeuopear|breeze = cfg.sh (fresh config, demo home);
# variant mod = sources $PREP (a local script that points XDG dirs at a read-only copy of another setup's config).
# Hold `lease.py nested take` around it. Kills only its own KWin (S2).
set -u
v=$1; out=$2; HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$HERE/../../.." && pwd); mkdir -p "$out"
if [ "$v" = mod ]; then source "$PREP"; SOCK=r2do-$$; KWIN_LOG=$out/kwin.log
else source "$HERE/cfg.sh"; mkdir -p "$cfg/state"; export XDG_STATE_HOME=$cfg/state; fi
# demo files for both setups: Documents (icons view), Projects (details view through its .directory)
for d in Desktop Documents Downloads Music Pictures Videos Projects; do mkdir -p "$APPHOME/$d"; done
mkdir -p "$APPHOME/Documents/Archive" "$APPHOME/Documents/Recipes" "$APPHOME/Projects/website" "$APPHOME/Projects/notes"
for f in "Budget 2027.ods" "Letter to the bank.odt" "Notes.txt" "Trip plan.pdf" "Holiday.jpg" "Song.ogg" "Report.md" "setup.sh"; do
  echo demo > "$APPHOME/Documents/$f"; cp "$APPHOME/Documents/$f" "$APPHOME/Projects/"; done
printf '[Dolphin]\nViewMode=1\nVersion=4\n' > "$APPHOME/Projects/.directory"
export SOCK KWIN_LOG QT_PLUGIN_PATH=$QT_PLUGIN_PATH${FRAMEP:+:$FRAMEP/lib64/qt6/plugins}
dbus-run-session -- bash -c '
  QT_FORCE_STDERR_LOGGING=1 KWIN_WAYLAND_NO_PERMISSION_CHECKS=1 kwin_wayland --virtual --width 1440 --height 900 \
    --socket "$SOCK" --no-lockscreen >"$KWIN_LOG" 2>&1 &
  export KWIN_PID=$!
  for i in $(seq 100); do [ -S "$XDG_RUNTIME_DIR/$SOCK" ] && break; sleep 0.1; done
  export WAYLAND_DISPLAY=$SOCK QT_QPA_PLATFORM=wayland QT_QPA_PLATFORMTHEME=kde
  python3 "$0" "$1"; rc=$?
  kill $KWIN_PID 2>/dev/null; sleep 0.5; kill -9 $KWIN_PID 2>/dev/null
  exit $rc' "$HERE/style1_cap.py" "$out"
rc=$?; sleep 1; rm -rf "$cfg" 2>/dev/null; exit $rc
