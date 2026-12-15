#!/bin/bash
# Genie: one window minimised (frames), then restored (frames). Runs inside tools/nested.sh.
set -x
$KW loaded
$WIN genie 640 420 & sleep 3
$KW js 'const w = workspace.windowList().find(w => w.caption.startsWith("genie")); w.frameGeometry = {x: 320, y: 120, width: 640, height: 420}; workspace.activeWindow = w;'
sleep 1; $KW shot $OUT/before.png
( sleep 0.3; $KW js 'workspace.activeWindow.minimized = true' ) &
$KW burst $OUT/min ${BURST:-2}
sleep 1; $KW shot $OUT/minimised.png
( sleep 0.3; $KW js 'workspace.windowList().find(w => w.caption.startsWith("genie")).minimized = false' ) &
$KW burst $OUT/unmin ${BURST:-2}
sleep 0.5; $KW shot $OUT/after.png
