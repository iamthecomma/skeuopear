#!/bin/bash
# Debug full screen A slide-away: two windows side by side, long bursts. kwinrc [Effect-skeuopear_zoom] DebugSlideOnMax=true.
set -x
mark() { echo "$(date +%s.%N) $*" >> $OUT/marks.txt; }
$KW load skeuopear_zoom; $KW loaded
$WIN back 500 350 & BG=$!; sleep 5
$KW js 'const b = workspace.windowList().find(w => w.caption.startsWith("back")); b.frameGeometry = {x: 700, y: 300, width: 500, height: 350};'
$WIN fin 500 350 & APP=$!; sleep 5
J='const w = workspace.windowList().find(w => w.caption.startsWith("fin")); workspace.activeWindow = w;'
$KW js "$J w.frameGeometry = {x: 60, y: 80, width: 500, height: 350};"; sleep 1.5; $KW shot $OUT/start.png
step() { name=$1; shift; mark $name; ( sleep 0.3; $KW js "$J $*" ) & $KW burst $OUT/$name ${BURST:-4}; sleep 1; $KW shot $OUT/$name-end.png; }
step max     'w.setMaximize(true, true);'
step restore 'w.setMaximize(false, false);'
step fs      'w.fullScreen = true;'
step unfs    'w.fullScreen = false;'
mark end; kill $APP $BG
