#!/bin/bash
# TP2: nested check of kwin/scripts/skeuopear-overview-gesture. Run: WHO=TP2 NOGS= tests/motion/tools/nested.sh tests/overview_gesture/steps.sh OUT
# Swipes cannot be faked in a nested KWin (TP2 2026-12-18: fakeinput.py touch swipes did not reach even KWin's own
# touchscreen 3-finger Overview gesture; touchpad swipes have no fake path at all). So a SECOND copy (Id ...-ts) gets three
# test shortcuts that set the progress a swipe would have left and emit the handler's own `cancelled` signal (what KWin
# emits on release below 100 %): everything after libinput/KWin's recognizer runs. The real copy only has to load.
# Evidence: "A<n>" lines (activeEffects over D-Bus) + the script's own log lines in kwin.log.
set -x
R=$(realpath "$T/../../.."); D=$HOME/.local/share/kwin/scripts; mkdir -p "$D"
cp -r "$R/kwin/scripts/skeuopear-overview-gesture" "$D/"
cp -r "$R/kwin/scripts/skeuopear-overview-gesture" "$D/skeuopear-overview-gesture-ts"
sed -i 's/"skeuopear-overview-gesture"/"skeuopear-overview-gesture-ts"/' "$D/skeuopear-overview-gesture-ts/metadata.json"
python3 - "$D/skeuopear-overview-gesture-ts/contents/ui/main.qml" <<'PY'
import sys; p = sys.argv[1]; s = open(p).read()
s = s.replace('"skeuopear-overview-gesture: "', '"skeuopear-overview-gesture-ts: "')
t = '''    ShortcutHandler { name: "TP2 test up"; text: "TP2 test up"; onActivated: { root.upSeen = 0.5; upHandler.cancelled(); } }
    ShortcutHandler { name: "TP2 test down"; text: "TP2 test down"; onActivated: { root.downSeen = 0.5; downHandler.cancelled(); } }
    ShortcutHandler { name: "TP2 test tiny"; text: "TP2 test tiny"; onActivated: { root.upSeen = 0.06; upHandler.cancelled(); } }
'''
i = s.rindex("    Component.onCompleted"); open(p, "w").write(s[:i] + t + s[i:])
PY
g() { gdbus call --session --dest org.kde.KWin --object-path "$1" --method "${@:2}"; }
id=$(g /Scripting org.kde.kwin.Scripting.loadDeclarativeScript "$D/skeuopear-overview-gesture-ts/contents/ui/main.qml" skeuopear-overview-gesture-ts | tr -dc 0-9)
g /Scripting/Script$id org.kde.kwin.Script.run; sleep 2
echo "A- test copy loaded: $(g /Scripting org.kde.kwin.Scripting.isScriptLoaded skeuopear-overview-gesture-ts)"
q() { g /Effects org.freedesktop.DBus.Properties.Get org.kde.kwin.Effects activeEffects; }
k() { gdbus call --session --dest org.kde.kglobalaccel --object-path /component/kwin --method org.kde.kglobalaccel.Component.invokeShortcut "TP2 test $1" >/dev/null; sleep 1.2; }
up() { k up; }; down() { k down; }
$WIN one 600 400 & sleep 3
echo "A0 start: $(q)"
up;   echo "A1 up -> overview: $(q)"; $KW shot $OUT/a1-overview.png
up;   echo "A2 up again -> grid: $(q)"
down; echo "A3 down -> overview: $(q)"
down; echo "A4 down -> closed: $(q)"
down; echo "A5 down while closed -> stays closed: $(q)"
k tiny; echo "A6 tiny up (progress 0.06) -> stays closed: $(q)"
# the shipped file (comments, [Input] before [Gestures]) with the value flipped: QSettings must parse KConfig's file
sed 's/^ThreeFingerOverview=true/ThreeFingerOverview=false/' "$R/style/data/xdg/skeuopearrc" > "$HOME/.config/skeuopearrc"
up;   echo "A7 switch off -> stays closed: $(q)"
cp "$R/style/data/xdg/skeuopearrc" "$HOME/.config/skeuopearrc"
up;   echo "A8 switch on again -> overview: $(q)"
down; echo "A9 down -> closed: $(q)"
rows() { g /VirtualDesktopManager org.freedesktop.DBus.Properties.Set org.kde.KWin.VirtualDesktopManager rows "<uint32 $1>"; sleep 1; }
rows 2; up;   echo "A10 two rows -> steps aside: $(q)"
down; echo "A11 two rows, down -> nothing: $(q)"
rows 1; up;   echo "A12 one row again -> overview: $(q)"; $KW shot $OUT/a12-overview.png
