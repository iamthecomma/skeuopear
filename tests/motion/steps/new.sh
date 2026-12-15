#!/bin/bash
# New animations: Lift open/close, Sheet open/close (modal dialog), then Fold close. Effects loaded live.
set -x
mark() { echo "$(date +%s.%N) $*" >> $OUT/marks.txt; }
$KW loaded
J='const w = workspace.windowList().find(w => w.caption.startsWith("lift")); workspace.activeWindow = w;'
$KW load skeuopear_lift
mark lift-open; $WIN lift 600 400 & APP=$!; $KW burst $OUT/lift-open ${BURST:-1.5}
$KW js "$J w.frameGeometry = {x: 340, y: 140, width: 600, height: 400};"; sleep 1
mark sheet-open; ( sleep 0.3; kill -USR2 $APP ) & $KW burst $OUT/sheet-open ${BURST:-1.5}
$KW shot $OUT/sheet-end.png
mark sheet-close; ( sleep 0.3; kill -USR2 $APP ) & $KW burst $OUT/sheet-close ${BURST:-1.5}
mark lift-close; ( sleep 0.3; kill $APP ) & $KW burst $OUT/lift-close ${BURST:-1.5}
$KW unload skeuopear_lift; $KW load skeuopear_fold
$WIN fold 600 400 & APP=$!; sleep 3
$KW js 'const w = workspace.windowList().find(w => w.caption.startsWith("fold")); w.frameGeometry = {x: 340, y: 140, width: 600, height: 400};'; sleep 1
mark fold-close; ( sleep 0.3; kill $APP ) & $KW burst $OUT/fold-close ${BURST:-2}
mark end
