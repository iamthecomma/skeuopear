#!/bin/bash
# One hidden nested KWin (1440x900 virtual, fresh config) with the tiler installed from kwin/scripts/skeuopear-tiler,
# then runs DRIVER (bash) inside its session. run.sh DRIVER OUTDIR. Kills only its own KWin + clients (S2).
set -u
drv=$1; out=$2; K=$(cd "$(dirname "$0")" && pwd); C=${TILER_CACHE:-$HOME/.cache/skeuopear-tiler-tests}; mkdir -p "$out" "$C"; cfg=$(mktemp -d -p "$C" cfg.XXXX)
{ echo "[General]"; echo "ColorScheme=BreezeDark"; sed -n '/^\[Colors:/,$p' /usr/share/color-schemes/BreezeDark.colors; } > "$cfg/kdeglobals"
printf '[Plugins]\nskeuopear-tilerEnabled=%s\n' "${TILER_ON:-true}" > "$cfg/kwinrc"
# the tiler is OFF per desktop by default since R2K; drivers t1-t6 were written for "on" -> on unless the driver says
# "# tiler: default-off" (t7)
grep -q '^# tiler: default-off' "$drv" || printf '[Script-skeuopear-tiler]\nenabledByDefault=true\n' >> "$cfg/kwinrc"
[ -n "${KWINRC_EXTRA:-}" ] && cat "$KWINRC_EXTRA" >> "$cfg/kwinrc"
mkdir -p "$cfg/data/kwin/scripts"; cp -r "$K/../../kwin/scripts/skeuopear-tiler" "$cfg/data/kwin/scripts/skeuopear-tiler"
export XDG_DATA_HOME=$cfg/data XDG_CONFIG_HOME=$cfg SOCK=r1j-$$ KWIN_LOG=$out/kwin.log OUT=$out K
dbus-run-session -- bash -c '
  QT_LOGGING_RULES="kwin_scripting.debug=true;js.debug=true;qml.debug=true;kwin_core.debug=false" QT_FORCE_STDERR_LOGGING=1 KWIN_WAYLAND_NO_PERMISSION_CHECKS=1 kwin_wayland --virtual --width 1440 --height 900 \
    --socket "$SOCK" --no-lockscreen >"$KWIN_LOG" 2>&1 &
  export KWIN_PID=$!
  for i in $(seq 100); do [ -S "$XDG_RUNTIME_DIR/$SOCK" ] && break; sleep 0.1; done
  export WAYLAND_DISPLAY=$SOCK QT_QPA_PLATFORM=wayland
  sleep 1.5
  bash "$0"; rc=$?
  for p in $(jobs -p); do kill $p 2>/dev/null; done
  kill $KWIN_PID 2>/dev/null; sleep 0.5; kill -9 $KWIN_PID 2>/dev/null
  exit $rc' "$drv"
rc=$?; rm -rf "$cfg"; exit $rc
