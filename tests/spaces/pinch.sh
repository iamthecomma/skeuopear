#!/bin/bash
# SPACES2 nested check of the Launchpad pinch in kwin/scripts/skeuopear-overview-gesture (LPAD1: it now follows the fingers:
# SetProgress during the pinch, Commit/Cancel on release; the real Dock is tested in shell/tests/nested/steps/launchpad-follow.sh).
# Run: WHO=SPACES2 NOGS= tests/motion/tools/nested.sh tests/spaces/pinch.sh OUT
# Pinches cannot be faked in a nested KWin (as swipes, TP2): a test copy (Id ...-ts) gets shortcuts that set the progress a
# pinch would report and emit the handler's own `cancelled` (KWin's release below 100 %); a fake Dock service
# (fake_macdock.py) logs every call. It never shows a Launchpad, so only opening is checked here.
# Evidence: "P<n>" lines (Commit/Cancel counts) + the script's log in kwin.log.
set -x
R=$(realpath "$T/../../.."); D=${XDG_DATA_HOME:-$HOME/.local/share}/kwin/scripts; mkdir -p "$D"
python3 "$R/tests/spaces/fake_macdock.py" "$OUT/calls.txt" & sleep 1
cp -r "$R/kwin/scripts/skeuopear-overview-gesture" "$D/skeuopear-overview-gesture-ts"
sed -i 's/"skeuopear-overview-gesture"/"skeuopear-overview-gesture-ts"/' "$D/skeuopear-overview-gesture-ts/metadata.json"
python3 - "$D/skeuopear-overview-gesture-ts/contents/ui/main.qml" <<'PY'
import sys; p = sys.argv[1]; s = open(p).read()
s = s.replace('"skeuopear-overview-gesture: "', '"skeuopear-overview-gesture-ts: "')
t = '''    ShortcutHandler { name: "SP2 in 0.5"; text: name; onActivated: { root.pinchMove("in", 0.2); root.pinchMove("in", 0.5); pinchInHandler.cancelled(); } }
    ShortcutHandler { name: "SP2 in 0.2"; text: name; onActivated: { root.pinchMove("in", 0.2); pinchInHandler.cancelled(); } }
    ShortcutHandler { name: "SP2 in full"; text: name; onActivated: { root.pinchMove("in", 1.0); pinchInHandler.activated(); } }
    ShortcutHandler { name: "SP2 out 0.4 misread"; text: name; onActivated: { root.pinchMove("out", 0.4); pinchOutHandler.cancelled(); } }
    ShortcutHandler { name: "SP2 out 0.8"; text: name; onActivated: { root.pinchMove("out", 0.8); pinchOutHandler.cancelled(); } }
'''
i = s.rindex("    Component.onCompleted"); open(p, "w").write(s[:i] + t + s[i:])
PY
g() { gdbus call --session --dest org.kde.KWin --object-path "$1" --method "${@:2}"; }
id=$(g /Scripting org.kde.kwin.Scripting.loadDeclarativeScript "$D/skeuopear-overview-gesture-ts/contents/ui/main.qml" skeuopear-overview-gesture-ts | tr -dc 0-9)
g /Scripting/Script$id org.kde.kwin.Script.run; sleep 2
n() { [ -f "$OUT/calls.txt" ] && grep -c "^$1" "$OUT/calls.txt"; true; }
c() { echo "commits=$(n Commit) cancels=$(n Cancel) steps=$(n SetProgress)"; }
k() { gdbus call --session --dest org.kde.kglobalaccel --object-path /component/kwin --method org.kde.kglobalaccel.Component.invokeShortcut "SP2 $1" >/dev/null; sleep 0.8; }
echo "P0 start $(c)"
k "in 0.5";  echo "P1 pinch in to 0.5 -> 2 steps + Commit: $(c)"
k "in 0.2";  echo "P2 pinch in 0.2 (< 0.35) -> 1 step + Cancel: $(c)"
k "in full"; echo "P3 pinch in activated -> 1 step + Commit: $(c)"
k "out 0.4 misread"; echo "P4 spread 0.4 with no Launchpad up -> nothing: $(c)"
k "out 0.8"; echo "P5 spread 0.8 with no Launchpad up -> nothing: $(c)"
sed 's/^PinchLaunchpad=true/PinchLaunchpad=false/' "$R/style/data/xdg/skeuopearrc" > "${XDG_CONFIG_HOME:-$HOME/.config}/skeuopearrc"
k "in 0.5";  echo "P6 switch off -> nothing: $(c)"
cp "$R/style/data/xdg/skeuopearrc" "${XDG_CONFIG_HOME:-$HOME/.config}/skeuopearrc"
k "in 0.5";  echo "P7 switch on again -> 2 steps + Commit: $(c)"
kill %1 2>/dev/null
true
