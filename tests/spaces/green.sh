#!/bin/bash
# SPACES1 nested check: green = full screen, Option-click green / double-click title = maximise, Meta+Ctrl+F = toggle.
# Run (frame plugin built by tests/devbuild/local.sh frame into $FRAME):
#   WHO=SPACES1 NOGS= DESKTOPS=1 QT_PLUGIN_PATH=$FRAME/lib64/qt6/plugins tests/motion/tools/nested.sh tests/spaces/green.sh OUT
# Evidence: "G<n>" lines (the window's state read by a KWin script) in kwin.log + screenshots g<n>.png.
set -x
R=$(realpath "$T/../../.."); D=$HOME/.local/share/kwin/scripts; mkdir -p "$D"
CLICK="python3 $R/tests/tools/fakeclick.py"
g() { gdbus call --session --dest org.kde.KWin --object-path "$1" --method "${@:2}"; }
for s in "$R"/kwin/scripts/skeuopear-fullscreen ${EXTRA_SCRIPTS:-}; do
  cp -r "$s" "$D/"; n=$(basename "$s")
  id=$(g /Scripting org.kde.kwin.Scripting.loadDeclarativeScript "$D/$n/contents/ui/main.qml" "$n" | tr -dc 0-9)
  g /Scripting/Script$id org.kde.kwin.Script.run
done
sleep 1
st() { $KW js "var w=workspace.windowList().filter(function(x){return x.caption=='one'})[0]; print('$1 fs='+w.fullScreen+' geo='+w.frameGeometry.x+','+w.frameGeometry.y+','+w.frameGeometry.width+'x'+w.frameGeometry.height+' desk='+workspace.currentDesktop.name+' n='+workspace.desktops.length+' wdesk='+w.desktops.map(function(d){return d.name}).join('|'))"; sleep 0.4; }
$WIN one 600 400 & sleep 3
st G0-start; $KW shot $OUT/g0.png
GX=${GX:-402}; GY=${GY:-200}
$CLICK $GX $GY; sleep 1.5; st G1-green-click; $KW shot $OUT/g1.png
gdbus call --session --dest org.kde.kglobalaccel --object-path /component/kwin --method org.kde.kglobalaccel.Component.invokeShortcut "Skeuopear Full Screen: toggle" >/dev/null
sleep 1.5; st G2-meta-ctrl-f-back; $KW shot $OUT/g2.png
$CLICK $GX $GY alt; sleep 1.5; st G3-option-click-maximise; $KW shot $OUT/g3.png
$CLICK $((GX-340)) 12 alt; sleep 1.5; st G4-option-click-restore
$CLICK 640 $GY double; sleep 1.5; st G5-double-click-title-maximise; $KW shot $OUT/g5.png
$CLICK 640 12 double; sleep 1.5; st G6-double-click-restore
g /Scripting org.kde.kwin.Scripting.unloadScript skeuopear-fullscreen; sleep 0.5
$CLICK $GX $GY; sleep 1.5; st G7-script-off-green-falls-back-to-maximise
[ -n "${MORE:-}" ] && . "$MORE"
true
