#!/bin/bash
# Top-bar battery B (R3G): a FRESH user's top bar under a built image root, in a NESTED KWin (virtual output) +
# plasmashell. Never the live desktop (SAFETY S9). The real battery is read through UPower on the system bus (read-only).
#   tests/battery_bar.sh ROOT OUTDIR [SCALE]     ROOT = generators/image_build.py --out ROOT (or the image's /)
# Checks: the layout put org.skeuopear.battery just left of the tray and hid the stock battery there; the widget shows
# (machine with a battery) or is hidden (no battery); a click on it opens the stock Power and Battery popup.
# Shots (SCALE 1 or 2): bar-real.png, then FAKE states set through the widget's TEST-ONLY config (testPercent/testMode,
# never set by the image): bar-100.png bar-64.png bar-18.png bar-5.png bar-64-chg.png bar-100-ac.png, then popup.png
# (after the click) and desktop.png. Report: checks.txt. Exit 1 on a failed check.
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
setstate() {
  js "var w = panels()[0].widgets(\"org.skeuopear.battery\")[0]; w.currentConfigGroup = [\"General\"];
      w.writeConfig(\"testPercent\", $1); w.writeConfig(\"testMode\", \"$2\"); w.reloadConfig();" >/dev/null
  sleep 1.5
}
up=$(upower -e 2>/dev/null | grep -c battery_BAT)
note "machine batteries (upower): $up"
# a machine without a battery (CI runner) starts with the widget hidden: it has no place in the bar until it shows,
# so show a fake state for the layout check and go back to the real state after it
[ "$up" -gt 0 ] || setstate 64 bat
# layout: order of the bar's widgets (wait until the bar has laid them out), and the tray's hidden items
for i in $(seq 20); do
  bx=$(js 'print(Math.round(panels()[0].widgets("org.skeuopear.battery")[0].geometry.x));')
  [ "${bx:-0}" -gt 100 ] 2>/dev/null && break; sleep 0.5
done
order=$(js 'var p = panels()[0]; var w = p.widgets(); var o = [];
for (var i = 0; i < w.length; ++i) o.push(w[i].type + "@" + Math.round(w[i].geometry.x));
print(o.join(" "));')
note "bar widgets (type@x): $order"
python3 - "$order" <<'PY' | tee -a "$OUT/checks.txt"
import sys
w = sorted((float(t.rsplit("@", 1)[1]), t.rsplit("@", 1)[0]) for t in sys.argv[1].split() if "@" in t)
names = [n for _, n in w]
ok = "org.skeuopear.battery" in names and "org.kde.plasma.systemtray" in names and \
     names.index("org.kde.plasma.systemtray") == names.index("org.skeuopear.battery") + 1
print("layout: battery B just left of the tray: " + ("ok" if ok else f"FAIL {names}"))
PY
grep -q "^layout: .*FAIL" "$OUT/checks.txt" && fail=1
hid=$(js 'var t = panels()[0].widgets("org.kde.plasma.systemtray")[0]; t.currentConfigGroup = ["General"]; print(t.readConfig("hiddenItems"));')
note "tray hiddenItems: $hid"
case "$hid" in *org.kde.plasma.battery*) ;; *) note "FAIL stock battery not hidden in the tray"; fail=1 ;; esac
shot() { timeout 20 spectacle -b -n -f -o "$OUT/$1" >>"$OUT/spectacle.log" 2>&1 || note "screenshot $1 failed"; }
crop() {   # the right end of the bar (tray, B, clock), device px
  python3 - "$OUT/$1" "$SCALE" <<'PY'
import sys
from PIL import Image
im = Image.open(sys.argv[1]); s = float(sys.argv[2])
im.crop((int(im.width - 360 * s), 0, im.width, int(26 * s))).save(sys.argv[1].replace(".png", "-bar.png"))
PY
}
peak() {   # brightest grey level inside the battery widget's box in a shot (outline #8e8e8e, number #ececec; bar < ~70)
  python3 - "$OUT/$1" "$SCALE" "$GX" "$GW" <<'PY'
import sys
from PIL import Image
s, gx, gw = float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
print(max(Image.open(sys.argv[1]).convert("L").crop((int((gx + 2) * s), int(4 * s), int((gx + gw - 2) * s), int(22 * s))).getdata()))
PY
}
[ "$up" -gt 0 ] || setstate -1 ""   # back to the real state (none here)
shot bar-real.png; crop bar-real.png      # the real battery (none on a CI runner: then the widget is hidden)
GX=
for st in "100 bat" "64 bat" "18 bat" "5 bat" "64 chg" "100 ac"; do
  set -- $st
  setstate "$1" "$2"
  if [ -z "$GX" ]; then   # where the widget is (read while a state shows it; stale for a hidden one)
    geo=$(js 'var g = panels()[0].widgets("org.skeuopear.battery")[0].geometry; print(g.x + " " + g.y + " " + g.width + " " + g.height);')
    read -r GX GY GW GH <<<"$geo"; note "battery widget geometry (x y w h, logical px): $geo"
  fi
  n=bar-$1$([ "$2" = bat ] || echo "-$2").png; shot "$n"; crop "$n"; note "fake state $1 % $2: $n"
done
if [ "$up" -gt 0 ]; then
  pr=$(peak bar-real.png); [ "${pr:-0}" -gt 120 ] && note "real battery: widget shown (brightest $pr): ok" \
    || { note "FAIL real battery: widget not drawn (brightest $pr)"; fail=1; }
else
  note "no battery on this machine: bar-real.png shows the bar without the widget (not checked by pixels: the tray moves)"
fi
# no battery (fake: testMode none): the widget must leave the bar
js 'var w = panels()[0].widgets("org.skeuopear.battery")[0]; w.currentConfigGroup = ["General"];
    w.writeConfig("testPercent", 0); w.writeConfig("testMode", "none"); w.reloadConfig();' >/dev/null
sleep 2
shot bar-none.png; crop bar-none.png
# (the scripting geometry stays stale for a hidden widget: judge by pixels where the battery was drawn)
p64=$(peak bar-64.png); p0=$(peak bar-none.png)
if [ "${p64:-0}" -gt 120 ] && [ "${p0:-255}" -lt 100 ]; then note "no battery (fake testMode none): brightest $p0 (shown: $p64) -> widget hidden: ok"
else note "FAIL no battery (fake testMode none): brightest $p0 (shown: $p64), the battery is still drawn"; fail=1; fi
# the click: the real state where there is a battery, else a fake one (a hidden widget cannot be clicked)
if [ "$up" -gt 0 ]; then setstate -1 ""; else setstate 64 bat; fi
cx=$(python3 -c "print(${GX:-0} + ${GW:-0} / 2)"); cy=$(python3 -c "print(${GY:-0} + ${GH:-0} / 2)")
shot before-click.png
python3 "$HERE/tools/fakeclick.py" "$cx" "$cy" >>"$OUT/checks.txt" 2>&1
sleep 2.5
shot popup.png
python3 - "$OUT/before-click.png" "$OUT/popup.png" <<'PY' | tee -a "$OUT/checks.txt"
import sys
from PIL import Image, ImageChops
a, b = (Image.open(p).convert("RGB") for p in sys.argv[1:3])
box = ImageChops.difference(a, b).point(lambda v: 255 if v > 24 else 0).getbbox()
area = (box[2] - box[0]) * (box[3] - box[1]) / (a.width * a.height) if box else 0
# the stock Power and Battery popup is ~440 x 470 logical px (~20 % of 1280 x 800); our own fallback ~240 x 150 (~4 %)
print(f"click: changed region {box} ({area:.0%} of the screen) -> " + (
    "stock Power and Battery popup opened: ok" if area > .10 else
    "FAIL only our own fallback popup opened (no stock battery applet found in the tray)" if area > .02 else
    "FAIL nothing like a popup appeared"))
PY
grep -q "^click: .*FAIL" "$OUT/checks.txt" && fail=1
python3 "$HERE/tools/fakeclick.py" "$cx" "$cy" >/dev/null 2>&1; sleep 1.5   # a second click closes it
shot closed.png
setstate -1 ""
# undo (R1C12, user question in review 4): plasma/battery-b-undo.sh removes our widget and un-hides the stock battery;
# a 2nd run must change nothing. Not checked here: the stock icon actually drawn (CI runners have no battery).
UNDO=$ROOT/usr/share/skeuopear/battery-b-undo.sh; [ -f "$UNDO" ] || { note "FAIL undo: $UNDO not shipped"; fail=1; UNDO=$HERE/../plasma/battery-b-undo.sh; }
u1=$(bash "$UNDO" 2>&1); u2=$(bash "$UNDO" 2>&1); sleep 2; shot undone.png   # the stock tray battery back (where the machine has one)
left=$(js 'var n = 0; panels().forEach(function (p) { n += p.widgets("org.skeuopear.battery").length; }); print(n);')
hid=$(js 'var t = panels()[0].widgets("org.kde.plasma.systemtray")[0]; t.currentConfigGroup = ["General"]; print(t.readConfig("hiddenItems") + "|" + t.readConfig("shownItems"));')
note "undo: 1st '$u1' · 2nd '$u2' · widgets left $left · tray hiddenItems|shownItems '$hid'"
case "$u1|$u2|$left|$hid" in
  *"removed 1 widget(s), stock battery set to always shown in 1 tray(s)"*"removed 0 widget(s), stock battery set to always shown in 0 tray(s)|0|"*)
    case "$hid" in *org.kde.plasma.battery*"|"*) note "FAIL undo: stock battery still hidden"; fail=1 ;;
      *"|"*org.kde.plasma.battery*) note "undo: ok" ;; *) note "FAIL undo: stock battery not always shown"; fail=1 ;; esac ;;
  *) note "FAIL undo"; fail=1 ;;
esac
grep -n "org.skeuopear.battery" "$OUT/plasmashell.log" | grep -i -E "error|warn|unavailable|TypeError|ReferenceError|undefined" \
  > "$OUT/plasmashell-errors.txt"
note "plasmashell errors/warnings from org.skeuopear.battery: $(wc -l < "$OUT/plasmashell-errors.txt") (plasmashell-errors.txt)"
[ -s "$OUT/plasmashell-errors.txt" ] && fail=1
kill $PS $PD 2>/dev/null; sleep 2; kill -9 $PS $PD 2>/dev/null; kill $KW 2>/dev/null; sleep 1; kill -9 $KW 2>/dev/null
note "result: $([ $fail = 0 ] && echo ok || echo FAIL)"
exit $fail
INNER
