#!/bin/bash
# One headless nested KWin (virtual backend, own session bus, own HOME) running STEPS, for the motion lab.
#   tools/nested.sh STEPS.sh OUTDIR        env: SLOW=<AnimationDurationFactor> (default 1), W/H (1280x800),
#   NOGS= (empty) keeps global shortcuts/gestures ON (own bus, so harmless)  EFFECTS="skeuopear_genie skeuopear_zoom" (enabled in kwinrc; stock scale = open/close, see kwin/data/xdg/kwinrc), PERF=1
# STEPS runs inside the nested session (WAYLAND_DISPLAY = nested socket, DBUS = nested bus) with
#   $T (tools dir), $OUT, $KW ("python3 $T/kw.py"), $WIN (testwin.py launcher).
# Takes/gives the nested lease itself (--who "${WHO:-R1G}"). Kills nothing it did not start (timeout owns kwin).
set -uo pipefail
T="$(dirname "$(realpath "$0")")"; R="$(dirname "$T")"
steps=$(realpath "$1"); out=$(realpath -m "$2")
REAL_HOME=/var/home/iamthecomma
rm -rf "$out"; mkdir -p "$out/home/.config" "$out/home/.local/share/kwin/effects"
# SCRIPTS="skeuopear-tiler …": repo copies of KWin scripts shadow the installed ones (user data dir wins)
for sc in ${SCRIPTS:-}; do mkdir -p "$out/home/.local/share/kwin/scripts"; cp -r "$R/../../kwin/scripts/$sc" "$out/home/.local/share/kwin/scripts/"; done
for e in "$R"/../../kwin/effects/*/; do [ -e "$e/CMakeLists.txt" ] && continue; cp -r "$e" "$out/home/.local/share/kwin/effects/"; done  # C++ effects (skeuopear_maximise) come from QT_PLUGIN_PATH   # final effects (kwin/effects/skeuopear_*)
{
  echo "[Plugins]"
  for e in squash magiclamp maximize fullscreen fade; do echo "${e}Enabled=false"; done
  echo "scaleEnabled=${SCALE:-true}"   # open/close = stock scale with Skeuopear values (data rung, R1C5 2026-12-15)
  for e in ${EFFECTS:-}; do echo "${e}Enabled=true"; done
  echo; echo "[Effect-scale]"; sed -n '/^\[Effect-scale\]/,/^$/p' "$R/../../kwin/data/xdg/kwinrc" | grep -v '^\[' | grep .
  echo; echo "[Compositing]"; echo "AnimationSpeed=3"
  echo; echo "[Desktops]"; echo "Number=${DESKTOPS:-3}"; echo "Rows=1"
  [ -n "${KWINRC_EXTRA:-}" ] && printf '\n%b\n' "$KWINRC_EXTRA"
} > "$out/home/.config/kwinrc"
printf '[KDE]\nAnimationDurationFactor=%s\nLookAndFeelPackage=org.kde.breezedark.desktop\n[General]\nColorScheme=BreezeDark\n' "${SLOW:-1}" > "$out/home/.config/kdeglobals"
python3 "$REAL_HOME/.claude/plans/_shared/lease.py" nested take --who "${WHO:-R1G}" || exit 4
(
  export HOME="$out/home" OUT="$out" T KW="python3 $T/kw.py" WIN="python3 $T/testwin.py"
  export XDG_CONFIG_HOME="$HOME/.config" XDG_DATA_HOME="$HOME/.local/share" XDG_CACHE_HOME="$HOME/.cache" XDG_STATE_HOME="$HOME/.local/state"
  export KWIN_WAYLAND_NO_PERMISSION_CHECKS=1 QT_QPA_PLATFORM=wayland QT_FORCE_STDERR_LOGGING=1
  [ "${PERF:-1}" = 1 ] && export KWIN_LOG_PERFORMANCE_DATA=1
  export QT_LOGGING_RULES="${QT_LOGGING_RULES:-js=true;qml=true;kwin_scripting=true;kwin_effects=true}"
  unset WAYLAND_DISPLAY DISPLAY XAUTHORITY SESSION_MANAGER
  cd "$out"
  timeout -k 5 "${TIMEOUT:-240}" dbus-run-session -- kwin_wayland --virtual --no-lockscreen ${NOGS---no-global-shortcuts} \
    --width "${W:-1280}" --height "${H:-800}" --socket "r1g-wl-$$" --exit-with-session "$steps" > "$out/kwin.log" 2>&1
  echo "kwin rc=$?" >> "$out/kwin.log"
)
python3 "$REAL_HOME/.claude/plans/_shared/lease.py" nested give --who "${WHO:-R1G}"
find "$out/home" -iname "*perf*" -newer "$out/home/.config/kwinrc" 2>/dev/null | head -3
tail -3 "$out/kwin.log"
