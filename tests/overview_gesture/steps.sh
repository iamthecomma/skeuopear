#!/bin/bash
# TP2: nested check of kwin/scripts/skeuopear-overview-gesture. Run: WHO=TP2 NOGS= tests/motion/tools/nested.sh tests/overview_gesture/steps.sh OUT
# Touchpad swipes cannot be faked in a nested KWin, so a SECOND copy (Id ...-ts) swaps Touchpad 3 fingers for Touchscreen
# 4 fingers (KWin binds nothing to 4-finger touchscreen swipes) and fake touch drives the same code. The real copy only
# has to load. Evidence: "A<n>" lines (activeEffects over D-Bus) + the script's own log lines in kwin.log.
set -x
R=$(realpath "$T/../../.."); D=$HOME/.local/share/kwin/scripts; mkdir -p "$D"
cp -r "$R/kwin/scripts/skeuopear-overview-gesture" "$D/"
cp -r "$R/kwin/scripts/skeuopear-overview-gesture" "$D/skeuopear-overview-gesture-ts"
sed -i 's/"skeuopear-overview-gesture"/"skeuopear-overview-gesture-ts"/' "$D/skeuopear-overview-gesture-ts/metadata.json"
sed -i 's/SwipeGestureHandler.Touchpad/SwipeGestureHandler.Touchscreen/g; s/fingerCount: 3/fingerCount: 4/g; s/"skeuopear-overview-gesture: "/"skeuopear-overview-gesture-ts: "/' \
    "$D/skeuopear-overview-gesture-ts/contents/ui/main.qml"
kwriteconfig6 --file kwinrc --group Plugins --key skeuopear-overview-gesture-tsEnabled true
g() { gdbus call --session --dest org.kde.KWin --object-path "$1" --method "${@:2}"; }
g /KWin org.kde.KWin.reconfigure; sleep 3
q() { g /Effects org.freedesktop.DBus.Properties.Get org.kde.kwin.Effects activeEffects; }
FI="python3 $T/fakeinput.py"
up() { $FI swipe 4 640 600 0 -${1:-300} 250; sleep 1.2; }
down() { $FI swipe 4 640 200 0 ${1:-300} 250; sleep 1.2; }
$WIN one 600 400 & sleep 3
echo "A0 start: $(q)"
up;   echo "A1 up -> overview: $(q)"; $KW shot $OUT/a1-overview.png
up;   echo "A2 up again -> grid: $(q)"
down; echo "A3 down -> overview: $(q)"
down; echo "A4 down -> closed: $(q)"
down; echo "A5 down while closed -> stays closed: $(q)"
up 12; echo "A6 tiny up (12 px, 6 %) -> stays closed: $(q)"
printf '[Gestures]\nThreeFingerOverview=false\n' > "$HOME/.config/skeuopearrc"
up;   echo "A7 switch off -> stays closed: $(q)"
printf '[Gestures]\nThreeFingerOverview=true\n' > "$HOME/.config/skeuopearrc"
up;   echo "A8 switch on again -> overview: $(q)"
down; echo "A9 down -> closed: $(q)"
kwriteconfig6 --file kwinrc --group Desktops --key Rows 2; g /KWin org.kde.KWin.reconfigure; sleep 2
up;   echo "A10 two rows -> steps aside: $(q)"
