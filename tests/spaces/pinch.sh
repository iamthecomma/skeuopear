#!/bin/bash
# SPACES2 nested check of the Launchpad pinch in kwin/scripts/skeuopear-overview-gesture.
# Run: WHO=SPACES2 NOGS= tests/motion/tools/nested.sh tests/spaces/pinch.sh OUT
# Pinches cannot be faked in a nested KWin (as swipes, TP2): a test copy (Id ...-ts) gets shortcuts that set the progress a
# pinch would have left and emit the handler's own `cancelled` (KWin's release below 100 %); a fake Dock service
# (fake_macdock.py) logs every Launchpad toggle. Evidence: "P<n>" lines (toggle count) + the script's log in kwin.log.
set -x
R=$(realpath "$T/../../.."); D=$HOME/.local/share/kwin/scripts; mkdir -p "$D"
python3 "$R/tests/spaces/fake_macdock.py" "$OUT/toggles.txt" & sleep 1
cp -r "$R/kwin/scripts/skeuopear-overview-gesture" "$D/skeuopear-overview-gesture-ts"
sed -i 's/"skeuopear-overview-gesture"/"skeuopear-overview-gesture-ts"/' "$D/skeuopear-overview-gesture-ts/metadata.json"
python3 - "$D/skeuopear-overview-gesture-ts/contents/ui/main.qml" <<'PY'
import sys; p = sys.argv[1]; s = open(p).read()
s = s.replace('"skeuopear-overview-gesture: "', '"skeuopear-overview-gesture-ts: "')
t = '''    ShortcutHandler { name: "SP2 in 0.5"; text: name; onActivated: { root.inSeen = 0.5; pinchInHandler.cancelled(); } }
    ShortcutHandler { name: "SP2 in 0.2"; text: name; onActivated: { root.inSeen = 0.2; pinchInHandler.cancelled(); } }
    ShortcutHandler { name: "SP2 in full"; text: name; onActivated: { pinchInHandler.activated(); } }
    ShortcutHandler { name: "SP2 out 0.4 misread"; text: name; onActivated: { root.outSeen = 0.4; pinchOutHandler.cancelled(); } }
    ShortcutHandler { name: "SP2 out 0.8"; text: name; onActivated: { root.outSeen = 0.8; pinchOutHandler.cancelled(); } }
'''
i = s.rindex("    Component.onCompleted"); open(p, "w").write(s[:i] + t + s[i:])
PY
g() { gdbus call --session --dest org.kde.KWin --object-path "$1" --method "${@:2}"; }
id=$(g /Scripting org.kde.kwin.Scripting.loadDeclarativeScript "$D/skeuopear-overview-gesture-ts/contents/ui/main.qml" skeuopear-overview-gesture-ts | tr -dc 0-9)
g /Scripting/Script$id org.kde.kwin.Script.run; sleep 2
n() { [ -f "$OUT/toggles.txt" ] && wc -l < "$OUT/toggles.txt" || echo 0; }
k() { gdbus call --session --dest org.kde.kglobalaccel --object-path /component/kwin --method org.kde.kglobalaccel.Component.invokeShortcut "SP2 $1" >/dev/null; sleep 0.8; }
echo "P0 start toggles=$(n)"
k "in 0.5";  echo "P1 pinch in 0.5 -> 1 toggle: toggles=$(n)"
k "in 0.2";  echo "P2 pinch in 0.2 (< 0.35) -> no toggle: toggles=$(n)"
k "in full"; echo "P3 pinch in activated -> toggle: toggles=$(n)"
k "out 0.4 misread"; echo "P4 spread 0.4 (4-finger-up misread size) -> none: toggles=$(n)"
k "out 0.8"; echo "P5 spread 0.8 with no Launchpad up -> none: toggles=$(n)"
sed 's/^PinchLaunchpad=true/PinchLaunchpad=false/' "$R/style/data/xdg/skeuopearrc" > "$HOME/.config/skeuopearrc"
k "in 0.5";  echo "P6 switch off -> none: toggles=$(n)"
cp "$R/style/data/xdg/skeuopearrc" "$HOME/.config/skeuopearrc"
k "in 0.5";  echo "P7 switch on again -> toggle: toggles=$(n)"
kill %1 2>/dev/null
true
