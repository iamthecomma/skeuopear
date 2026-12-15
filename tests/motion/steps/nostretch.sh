#!/bin/bash
# RVG: "no animation stretches window contents" (RULES 2026-12-12). One test window; bursts of screenshots for
# maximise, restore, full screen, leave full screen, quick tile left, untile, and maximise with an app that draws late
# (SIGUSR1 = 300 ms per paint). Analyse with tools/glyphs.py OUT (text glyph size per frame).
# Run: SLOW=3 EFFECTS="skeuopear_genie skeuopear_zoom" tools/nested.sh steps/nostretch.sh OUTDIR
$KW load scale; $KW load skeuopear_zoom; $KW loaded
$WIN fin 600 400 & APP=$!; sleep 2.5
J='const w = workspace.windowList().find(w => w.caption.startsWith("fin")); workspace.activeWindow = w;'
$KW js "$J w.frameGeometry = {x: 200, y: 150, width: 600, height: 400};"; sleep 1.5
$KW shot $OUT/static.png
B=${BURST:-2.4}
step() { name=$1; shift; ( sleep 0.3; $KW js "$J $*" ) & $KW burst $OUT/$name $B; sleep 0.8; $KW shot $OUT/$name-end.png; }
step max     'w.setMaximize(true, true);'
step restore 'w.setMaximize(false, false);'
step fs      'w.fullScreen = true;'
step unfs    'w.fullScreen = false;'
step tile    'workspace.slotWindowQuickTileLeft();'
# untile: a 2nd quick-tile-left does NOT untile on KWin 6.8.4 (RVG: window stayed, 0 moving frames) -> scripted resize back
step untile  'w.frameGeometry = {x: 200, y: 150, width: 600, height: 400};'
kill -USR1 $APP; sleep 0.5
step latemax 'w.setMaximize(true, true);'
step laterestore 'w.setMaximize(false, false);'
kill $APP
