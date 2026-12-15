#!/bin/bash
# Final motion set (DECIDED "RUN 1 motion — FINAL" + review 2): open/close C = stock scale (kwin/data/xdg/kwinrc), maximise B, full screen A, Genie A, Spaces A (stock Slide + gap).
# Run with KWINRC_EXTRA='[Effect-slide]\nHorizontalGap=56\nSlideBackground=true'. NOSHOT=1 = frame-time pass (no captures).
set -x
mark() { echo "$(date +%s.%N) $*" >> $OUT/marks.txt; }
$KW load scale; $KW load skeuopear_genie; $KW load skeuopear_zoom; $KW load slide; $KW loaded
$WIN back 700 450 & BG=$!; sleep 2.5
$KW js 'const b = workspace.windowList().find(w => w.caption.startsWith("back")); b.frameGeometry = {x: 520, y: 260, width: 700, height: 450};'
mark open; $WIN fin 600 400 & APP=$!; $KW burst $OUT/open ${BURST:-1.4}
J='const w = workspace.windowList().find(w => w.caption.startsWith("fin")); workspace.activeWindow = w;'
$KW js "$J w.frameGeometry = {x: 120, y: 110, width: 600, height: 400};"; sleep 1.2
step() { name=$1; shift; mark $name; ( sleep 0.3; $KW js "$J $*" ) & $KW burst $OUT/$name ${BURST:-1.8}; sleep 0.6; $KW shot $OUT/$name-end.png; }
step max     'w.setMaximize(true, true);'
step restore 'w.setMaximize(false, false);'
step fs      'w.fullScreen = true;'
step unfs    'w.fullScreen = false;'
step min     'w.minimized = true;'
step unmin   'w.minimized = false;'
mark space1; ( sleep 0.3; $KW js 'workspace.currentDesktop = workspace.desktops[1];' ) & $KW burst $OUT/space ${BURST:-1.8}
mark space2; $KW js 'workspace.currentDesktop = workspace.desktops[0];'; sleep 1.5
mark close; ( sleep 0.3; kill $APP ) & $KW burst $OUT/close ${BURST:-1.4}
mark end; kill $BG
