#!/bin/bash
# Skeuopear motion "try it" desk (R2K, review 2 R2-5): a nested KWin WINDOW on this desktop with the final Skeuopear
# effects (kwin/effects + kwin/data/xdg/kwinrc), 2 desktops, Dolphin + Konsole and the speed panel (tools/trypanel.py):
# switch the GLOBAL animation speed (0,5x … 1,5x) and open / minimise / maximise / full-screen / close windows.
#   tests/motion/try-desk.sh               start it (closing its window ends everything it started)
#   W=1440 H=900 tests/motion/try-desk.sh  other size (default 1200x740: fits the 2015's 1280x800 screen)
#   TRY_VIRTUAL=1 TRY_DRIVER=steps.sh …    headless (kwin --virtual) + a driver script inside, for tests
# Nothing touches the real settings: own XDG_CONFIG/DATA/STATE/CACHE homes and own session bus (dbus-run-session);
# kills only the processes it started itself (SAFETY S2). Runs in ~/.cache/skeuopear-try-desk/run.* (old runs: 1 day).
set -u
R=$(cd "$(dirname "$(realpath "$0")")/../.." && pwd)
T=$R/tests/motion/tools
base=${XDG_CACHE_HOME:-$HOME/.cache}/skeuopear-try-desk; mkdir -p "$base"
find "$base" -maxdepth 1 -name 'run.*' -mmin +1440 -exec rm -rf {} + 2>/dev/null
work=$(mktemp -d -p "$base" run.XXXX)
cfg=$work/config; data=$work/data
mkdir -p "$cfg" "$data/kwin/effects" "$work/share" "$work/state" "$work/cache"
cp -r "$R"/kwin/effects/skeuopear_* "$data/kwin/effects/"
# Breeze frame: the Skeuopear frame plugin is not installed on the hosts (install = the user's step), and a system
# aurorae theme from /etc/xdg would not be found with the private data home (9,2: no title bars at all)
{ cat "$R/kwin/data/xdg/kwinrc"; printf '\n[Desktops]\nNumber=2\nRows=1\n\n[org.kde.kdecoration2]\nlibrary=org.kde.breeze\ntheme=Breeze\n'; } > "$cfg/kwinrc"
{ printf '[KDE]\nAnimationDurationFactor=1\nLookAndFeelPackage=org.kde.breezedark.desktop\n\n[General]\nColorScheme=BreezeDark\n\n'
  sed -n '/^\[Colors:/,$p' /usr/share/color-schemes/BreezeDark.colors; } > "$cfg/kdeglobals"
if [ "${TRY_VIRTUAL:-}" = 1 ]; then backend="--virtual"
elif [ -n "${WAYLAND_DISPLAY:-}" ]; then backend="--wayland-display $WAYLAND_DISPLAY"
elif [ -n "${DISPLAY:-}" ]; then backend="--x11-display $DISPLAY"
else echo "try-desk: no desktop to open the window on (no WAYLAND_DISPLAY/DISPLAY)" >&2; exit 2; fi
export XDG_CONFIG_HOME=$cfg XDG_DATA_HOME=$work/share XDG_STATE_HOME=$work/state XDG_CACHE_HOME=$work/cache
export XDG_DATA_DIRS=$data:${XDG_DATA_DIRS:-/usr/local/share:/usr/share}
export TRY_SOCK=skeuopear-try-$$ TRY_LOG=$work/run.log TRY_BACKEND=$backend TRY_W=${W:-1200} TRY_H=${H:-740} T R
unset DBUS_SESSION_BUS_ADDRESS SESSION_MANAGER XAUTHORITY
echo "try-desk: $work (log run.log)"
exec dbus-run-session -- bash -c '
: > "$TRY_LOG"
dbus-update-activation-environment WAYLAND_DISPLAY="$TRY_SOCK" QT_QPA_PLATFORM=wayland XDG_SESSION_DESKTOP=KDE \
  XDG_CURRENT_DESKTOP=KDE KDE_FULL_SESSION=true XDG_CONFIG_HOME XDG_DATA_HOME XDG_STATE_HOME XDG_CACHE_HOME XDG_DATA_DIRS \
  >>"$TRY_LOG" 2>&1
QT_LOGGING_RULES="js=true;qml=true;kwin_scripting=true;kwin_effects=true" QT_FORCE_STDERR_LOGGING=1 \
  KWIN_WAYLAND_NO_PERMISSION_CHECKS=1 kwin_wayland $TRY_BACKEND --width "$TRY_W" --height "$TRY_H" --socket "$TRY_SOCK" \
  --no-lockscreen >>"$TRY_LOG" 2>&1 &
kwin=$!
for i in $(seq 100); do [ -S "$XDG_RUNTIME_DIR/$TRY_SOCK" ] && break; sleep 0.1; done
export WAYLAND_DISPLAY=$TRY_SOCK QT_QPA_PLATFORM=wayland XDG_SESSION_DESKTOP=KDE XDG_CURRENT_DESKTOP=KDE KDE_FULL_SESSION=true TRY_NESTED=1
unset DISPLAY
sleep 1
if kill -0 $kwin 2>/dev/null; then
  cd "$HOME"
  python3 "$T/trypanel.py" >>"$TRY_LOG" 2>&1 &
  if [ -n "${TRY_DRIVER:-}" ]; then
    bash "$TRY_DRIVER" >>"$TRY_LOG" 2>&1; kill $kwin 2>/dev/null
  else
    dolphin >>"$TRY_LOG" 2>&1 &
    konsole >>"$TRY_LOG" 2>&1 &
    echo "TRY-READY" >>"$TRY_LOG"
  fi
  wait $kwin
fi
echo "TRY-END" >>"$TRY_LOG"
for p in $(jobs -p); do kill $p 2>/dev/null; done   # only what this script started (S2)
'
