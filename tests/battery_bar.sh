#!/bin/bash
# Top-bar battery, battery B REVERTED (user 2026-12-18): a FRESH user's top bar under a built image root, in a NESTED
# KWin (virtual output) + plasmashell. Never the live desktop (SAFETY S9). The real battery is read through UPower on the system bus (read-only).
#   tests/battery_bar.sh ROOT OUTDIR [SCALE]     ROOT = generators/image_build.py --out ROOT (or the image's /)
# Checks: no org.skeuopear.battery in the bar and not installed; the stock battery "Always shown" in the tray (not
# hidden); NO Skeuopear Plasma update script is installed (BOOT1: they hang the panel at login); the repo's
# skeuopear-battery-b-undo.js (same logic as pre-shell-layout), evaluated in the session, un-hides a hidden stock battery (1st run) and then changes nothing (2nd run). Shot bar.png.
# Not checked: the battery icon actually drawn (CI runners have no battery). Exit 1 on a failed check.
set -u
ROOT=$(realpath "${1:?root}"); OUT=$(realpath -m "${2:?outdir}"); SCALE=${3:-1}
mkdir -p "$OUT"
HERE=$(cd "$(dirname "$0")" && pwd)
export XDG_RUNTIME_DIR=$(mktemp -d); chmod 700 "$XDG_RUNTIME_DIR"
TH=$(mktemp -d); export HOME=$TH
mkdir -p "$HOME/.local/share"
[ -d "${FONTS_FROM:-}" ] && ln -s "$FONTS_FROM" "$HOME/.local/share/fonts"   # local runs: the user's Ubuntu font
exec timeout -k 10 240 dbus-run-session -- bash -s "$ROOT" "$OUT" "$SCALE" "$HERE" <<'INNER'
ROOT=$1; OUT=$2; SCALE=$3; HERE=$4; SOCK=skeubat-$$; fail=0
unset DISPLAY XAUTHORITY
export XDG_DATA_DIRS="$ROOT/usr/share:/usr/local/share:/usr/share" XDG_CONFIG_DIRS="$ROOT/etc/xdg:/etc/xdg"
export XDG_CURRENT_DESKTOP=KDE XDG_SESSION_DESKTOP=KDE KDE_FULL_SESSION=true KDE_SESSION_VERSION=6 XDG_SESSION_TYPE=wayland
export QT_FORCE_STDERR_LOGGING=1 LP_NUM_THREADS=2
dbus-update-activation-environment WAYLAND_DISPLAY="$SOCK" XDG_DATA_DIRS XDG_CONFIG_DIRS 2>/dev/null
note() { echo "$1" | tee -a "$OUT/checks.txt"; }
: > "$OUT/checks.txt"
KWIN=/usr/libexec/skeuopear-test/kwin_wayland; [ -x "$KWIN" ] || KWIN=$(command -v kwin_wayland)
# a 1280 x 800 logical screen (the 2015's 1x, or its Retina 2560 x 1600 at scale 2); KWin's --scale does not apply to
# the virtual backend, so the output's scale is set through kscreen (inside the nested session) before plasmashell starts
KWIN_WAYLAND_NO_PERMISSION_CHECKS=1 "$KWIN" --virtual --width $((1280 * SCALE)) --height $((800 * SCALE)) --no-lockscreen \
  --socket "$SOCK" >"$OUT/kwin.log" 2>&1 &
KW=$!
for i in $(seq 60); do gdbus introspect --session --dest org.kde.KWin --object-path /KWin >/dev/null 2>&1 && break; sleep 0.5; done
export WAYLAND_DISPLAY=$SOCK QT_QPA_PLATFORM=wayland
if [ "$SCALE" != 1 ]; then
  o=$(kscreen-doctor -o 2>/dev/null | sed 's/\x1b\[[0-9;]*m//g' | awk '/^Output:/ {print $3; exit}')
  kscreen-doctor "output.$o.scale.$SCALE" >>"$OUT/kwin.log" 2>&1
  echo "output $o scale $SCALE: $(kscreen-doctor -o 2>/dev/null | sed 's/\x1b\[[0-9;]*m//g' | grep -i -m1 scale)" >>"$OUT/checks.txt"
fi
python3 "$HERE/tools/powerdevil_name.py" >"$OUT/powerdevil_name.log" 2>&1 &   # tray loads the stock battery only with it
PD=$!
sleep 1
plasmashell --no-respawn >"$OUT/plasmashell.log" 2>&1 &
PS=$!
RC=$HOME/.config/plasma-org.kde.plasma.desktop-appletsrc
for i in $(seq 120); do [ -s "$RC" ] && grep -q "org.kde.panel" "$RC" && break; sleep 0.5; done
sleep 6
js() { gdbus call --session --dest org.kde.plasmashell --object-path /PlasmaShell \
         --method org.kde.PlasmaShell.evaluateScript "$1" 2>&1 | sed -e "s/^('//" -e "s/',)$//" -e 's/\\n/\n/g'; }
shot() { timeout 20 spectacle -b -n -f -o "$OUT/$1" >>"$OUT/spectacle.log" 2>&1 || note "screenshot $1 failed"; }
names=$(js 'var o = []; panels().forEach(function (p) { p.widgets().forEach(function (w) { o.push(w.type); }); }); print(o.join(" "));')
note "bar widgets: $names"
case " $names " in *" org.skeuopear.battery "*) note "FAIL battery B widget still in the bar"; fail=1 ;; esac
case " $names " in *" org.kde.plasma.systemtray "*) ;; *) note "FAIL no system tray in the bar"; fail=1 ;; esac
[ -e "$ROOT/usr/share/plasma/plasmoids/org.skeuopear.battery" ] && { note "FAIL battery B plasmoid still installed"; fail=1; }
tr() { js 'var t = panels()[0].widgets("org.kde.plasma.systemtray")[0]; t.currentConfigGroup = ["General"]; print(t.readConfig("hiddenItems") + "|" + t.readConfig("shownItems"));'; }
hs=$(tr); note "tray hiddenItems|shownItems: $hs"
case "$hs" in *org.kde.plasma.battery*"|"*) note "FAIL stock battery hidden in the tray"; fail=1 ;;
  *"|"*org.kde.plasma.battery*) note "layout: stock battery always shown: ok" ;; *) note "FAIL stock battery not always shown"; fail=1 ;; esac
# BOOT1 (2026-12-18): the undo is no longer installed as a Plasma update script (one that removes a widget inside
# plasmashell's startup leaves the panel never ready: no menu bar, no desktop icons); existing accounts get it from
# /usr/libexec/skeuopear/pre-shell-layout before the shell starts. Running the repo's JS here, in an already LOADED
# shell, is safe and still proves the JS logic (the same steps as the tool).
for x in "$ROOT"/usr/share/plasma/shells/*/contents/updates/skeuopear-*.js; do
  [ -e "$x" ] && { note "FAIL Skeuopear Plasma update script installed (hangs the panel at login): $x"; fail=1; }
done
UPD=$HERE/../plasma/updates/skeuopear-battery-b-undo.js
# an existing account as R3G left it: stock battery hidden in the tray (the B widget itself is no longer installed)
js 'var t = panels()[0].widgets("org.kde.plasma.systemtray")[0]; t.currentConfigGroup = ["General"];
t.writeConfig("hiddenItems", ["org.kde.plasma.battery"]); t.writeConfig("shownItems", []); t.reloadConfig();' >/dev/null
u1=$(js "$(cat "$UPD")"); u2=$(js "$(cat "$UPD")"); sleep 2; hs=$(tr)
note "update script: 1st '$u1' · 2nd '$u2' · tray '$hs'"
case "$u1|$u2|$hs" in
  *"in 1 tray(s)"*"removed 0 widget(s), stock battery set to always shown in 0 tray(s)|"*"|"*org.kde.plasma.battery*)
    case "$hs" in *org.kde.plasma.battery*"|"*) note "FAIL update script: stock battery still hidden"; fail=1 ;; *) note "update script: ok" ;; esac ;;
  *) note "FAIL update script"; fail=1 ;;
esac
shot bar.png
kill $PS $PD 2>/dev/null; sleep 2; kill -9 $PS $PD 2>/dev/null; kill $KW 2>/dev/null; sleep 1; kill -9 $KW 2>/dev/null
note "result: $([ $fail = 0 ] && echo ok || echo FAIL)"
exit $fail
INNER
