#!/bin/bash
# R1I: shell programs in a hidden nested KWin (no Plasma), fresh config + demo home; nothing of the user's is written.
#   run.sh STEPS.sh OUTDIR        (hold `lease.py nested take --who R1I` around it; go.sh does)
# STEPS.sh is sourced inside the nested session with: shot NAME [x y w h] (KWin ScreenShot2, native pixels),
#   dock [ARGS] (start shell/dock/build/macdock), bg (code-drawn backdrop), kjs 'js' (KWin script), lp (toggle Launchpad),
#   $OUT, $REPO, $APPHOME (demo home), $NPIDS (pids to stop at the end: only what this run started, S2).
# Env: SCALE (default 2: the 2015's Retina), W/H logical size (1440x900; KWin 6.8 ignores --scale in --virtual: kscreen-doctor sets it), ICONS (breeze-dark).
set -u
HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$HERE/../../.." && pwd)
steps=$(realpath "$1"); out=$(realpath -m "$2"); mkdir -p "$out"
C=$HOME/.cache/R1I; mkdir -p "$C"; cfg=$(mktemp -d -p "$C" nest.XXXX)
mkdir -p "$cfg/config" "$cfg/data/applications" "$cfg/cache" "$cfg/home/Desktop" "$cfg/home/Downloads" "$cfg/runtime"
chmod 700 "$cfg/runtime"
printf '[General]\nColorScheme=BreezeDark\n[Icons]\nTheme=%s\n' "${ICONS:-breeze-dark}" > "$cfg/config/kdeglobals"
sed -n '/^\[Colors:/,$p' /usr/share/color-schemes/BreezeDark.colors >> "$cfg/config/kdeglobals"
# the Dock's launchers: the user's most-used apps (ARCHITECTURE usage list) + Launchpad first
printf '[General]\nlaunchers=org.fedoramountainlion.launchpad,org.kde.dolphin,com.brave.Browser,org.kde.konsole,systemsettings,org.mozilla.firefox,org.kde.kwrite,org.keepassxc.KeePassXC,com.simplenote.Simplenote\n' > "$cfg/config/macdockrc"
cat > "$cfg/data/applications/org.fedoramountainlion.launchpad.desktop" <<'D'
[Desktop Entry]
Type=Application
Name=Launchpad
Icon=start-here-kde
Exec=dbus-send --session --dest=org.fedoramountainlion.macdock /Launchpad org.fedoramountainlion.macdock.Launchpad.toggle
NoDisplay=true
D
export XDG_DATA_HOME=$cfg/data XDG_CONFIG_HOME=$cfg/config XDG_CACHE_HOME=$cfg/cache HOME_DEMO=$cfg/home APPHOME=$cfg/home
export XDG_DATA_DIRS="$cfg/data:/usr/share:/var/lib/flatpak/exports/share:$HOME/.local/share/flatpak/exports/share"
export OUT=$out REPO STEPS=$steps HERE SOCK=r1i-$$ KWIN_LOG=$out/kwin.log
dbus-run-session -- bash -c '
  W=${W:-1440}; H=${H:-900}; S=${SCALE:-2}
  QT_LOGGING_RULES="js.debug=true;qml.debug=true;kwin_scripting.debug=true" QT_FORCE_STDERR_LOGGING=1 KWIN_WAYLAND_NO_PERMISSION_CHECKS=1 kwin_wayland --virtual --width $((W*S)) --height $((H*S)) \
    --socket "$SOCK" --no-lockscreen >"$KWIN_LOG" 2>&1 &
  KWIN_PID=$!; NPIDS=""
  for i in $(seq 150); do [ -S "$XDG_RUNTIME_DIR/$SOCK" ] && break; sleep 0.1; done
  # --scale is ignored by KWin 6.8 --virtual (shots came out at scale 1): set it through output management instead
  [ "$S" != 1 ] && WAYLAND_DISPLAY=$SOCK kscreen-doctor output.1.scale.$S >"$OUT/kscreen.log" 2>&1; sleep 0.5
  WAYLAND_DISPLAY=$SOCK kscreen-doctor -o >>"$OUT/kscreen.log" 2>&1
  export WAYLAND_DISPLAY=$SOCK QT_QPA_PLATFORM=wayland QT_QPA_PLATFORMTHEME=kde QT_FORCE_STDERR_LOGGING=1
  shot() { python3 "$HERE/kw.py" shot "$OUT/$1.png" && [ $# -ge 5 ] && python3 -c "import sys;from PIL import Image;im=Image.open(sys.argv[1]);x,y,w,h=map(int,sys.argv[2:6]);im.crop((x,y,x+w,y+h)).save(sys.argv[1])" "$OUT/$1.png" $2 $3 $4 $5; true; }
  dock() { local n0; n0=$(grep -c "macdock-pos" "$OUT/macdock.log" 2>/dev/null); n0=${n0:-0}
    MACDOCK_DUMP=1 "$REPO/shell/dock/build/macdock" "$@" >>"$OUT/macdock.log" 2>&1 & DOCKPID=$!; NPIDS="$NPIDS $!"
    # the 2015 under thermal load maps windows late: wait for the Dock position dump (written once it settled), <= 60 s
    for _ in $(seq 120); do [ "$(grep -c "macdock-pos" "$OUT/macdock.log")" -gt "$n0" ] && break; sleep 0.5; done; sleep 2; }
  undock() { kill $DOCKPID 2>/dev/null; wait $DOCKPID 2>/dev/null; sleep 0.5; }
  bg() { python3 "$HERE/backdrop.py" >/dev/null 2>&1 & NPIDS="$NPIDS $!"; sleep 6; }
  kjs() { python3 "$HERE/kw.py" js "$1"; }
  lp() { python3 "$HERE/db.py" org.fedoramountainlion.macdock /Launchpad org.fedoramountainlion.macdock.Launchpad.toggle >/dev/null; }
  . "$STEPS"; rc=$?
  for p in $NPIDS; do kill $p 2>/dev/null; done; sleep 0.5
  kill $KWIN_PID 2>/dev/null; sleep 0.5; kill -9 $KWIN_PID 2>/dev/null
  exit $rc'
rc=$?; rm -rf "$cfg"; exit $rc
