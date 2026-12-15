#!/bin/bash
# Zoom: maximise, restore, full screen on/off, quick tile left, then the same maximise with a SLOW app (300 ms paints).
set -x
$KW loaded
$WIN zoom 560 380 & APP=$!; sleep 3
J='const w = workspace.windowList().find(w => w.caption.startsWith("zoom")); workspace.activeWindow = w;'
$KW js "$J w.frameGeometry = {x: 300, y: 160, width: 560, height: 380};"
sleep 1; $KW shot $OUT/before.png
step() { name=$1; shift; ( sleep 0.3; $KW js "$J $*" ) & $KW burst $OUT/$name ${BURST:-1.6}; sleep 0.6; $KW shot $OUT/$name-end.png; }
step max    'w.setMaximize(true, true);'
step restore 'w.setMaximize(false, false);'
step fs     'w.fullScreen = true;'
step unfs   'w.fullScreen = false;'
step tile   'workspace.slotWindowQuickTileLeft();'
step untile 'workspace.slotWindowQuickTileLeft();'
kill -USR1 $APP; sleep 0.5
step slowmax 'w.setMaximize(true, true);'
step slowrestore 'w.setMaximize(false, false);'
kill $APP
