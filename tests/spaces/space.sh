#!/bin/bash
# SPACES1 nested check: a full-screen window gets its own Space (desktop created, switched to, removed on leaving/closing).
#   WHO=SPACES1 NOGS= DESKTOPS=1 EFFECTS="skeuopear_zoom" QT_PLUGIN_PATH=$FRAME/lib64/qt6/plugins \
#     tests/motion/tools/nested.sh tests/spaces/space.sh OUT
# Evidence: "S<n>" lines in kwin.log, screenshots s<n>.png, bursts b<n>/ (frames of the slide).
set -x
R=$(realpath "$T/../../.."); D=$HOME/.local/share/kwin/scripts; mkdir -p "$D"
CLICK="python3 $R/tests/tools/fakeclick.py"
g() { gdbus call --session --dest org.kde.KWin --object-path "$1" --method "${@:2}"; }
load() { cp -r "$R/kwin/scripts/skeuopear-fullscreen" "$D/"
  id=$(g /Scripting org.kde.kwin.Scripting.loadDeclarativeScript "$D/skeuopear-fullscreen/contents/ui/main.qml" skeuopear-fullscreen | tr -dc 0-9)
  g /Scripting/Script$id org.kde.kwin.Script.run; sleep 1; }
k() { gdbus call --session --dest org.kde.kglobalaccel --object-path /component/kwin --method org.kde.kglobalaccel.Component.invokeShortcut "$1" >/dev/null; }
st() { $KW js "var w=workspace.windowList().filter(function(x){return x.caption=='one'})[0]; print('$1 '+(w?'fs='+w.fullScreen+' all='+w.onAllDesktops+' geo='+w.frameGeometry.width+'x'+w.frameGeometry.height+' wdesk='+w.desktops.map(function(d){return d.name}).join('|'):'one gone')+' cur='+workspace.currentDesktop.name+' n='+workspace.desktops.length+' names='+workspace.desktops.map(function(d){return d.name}).join('|'))"; sleep 0.4; }
# a Space left over from an earlier session (KWin restart / logout while full screen): removed when the script starts
$KW js 'workspace.createDesktop(1, "Stale\u200B"); print("S-1 made stale n=" + workspace.desktops.length)'; sleep 1
load; st S-0-stale-cleaned
$WIN two 500 300 &
sleep 2; $WIN one 600 400 & ONE=$!; sleep 3
st S0-start; $KW shot $OUT/s0.png
# green button = frame x + 62, y + 12 (Skeuopear recipe: close, minimise, zoom from the left edge)
$KW js "var w=workspace.windowList().filter(function(x){return x.caption=='one'})[0]; print('GEO '+Math.round(w.frameGeometry.x)+' '+Math.round(w.frameGeometry.y))"; sleep 1.5
read GX GY < <(grep -a '^js: GEO' kwin.log | tail -1 | awk '{print $3+62, $4+12}')
echo "green at $GX $GY"
$CLICK $GX $GY; $KW burst $OUT/b1 1.2; sleep 1.5; st S1-green-own-space; $KW shot $OUT/s1.png
k Overview; sleep 1.5; $KW shot $OUT/s2-overview.png; st S2-overview; k Overview; sleep 1.5
k "Skeuopear Full Screen: toggle"; $KW burst $OUT/b3 1.2; sleep 1.5; st S3-left-space-removed; $KW shot $OUT/s3.png
k "Skeuopear Full Screen: toggle"; sleep 2.5; st S4-again
kill $ONE; sleep 2.5; st S5-closed-space-removed
true
