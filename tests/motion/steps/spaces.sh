#!/bin/bash
# Spaces probe: QML effect loads? Fake 3-finger TOUCH swipes (nested only) -> progress log, frames, desktop changes.
set -x
mark() { echo "$(date +%s.%N) $*" >> $OUT/marks.txt; }
$KW loaded
$KW load skeuopear_spaces; sleep 1; $KW loaded
$WIN one 600 400 & sleep 3
$KW js 'const w = workspace.windowList().find(w => w.caption.startsWith("one")); w.frameGeometry = {x: 200, y: 150, width: 900, height: 500}; workspace.activeWindow = w;'; sleep 0.5
D='console.info("desk", workspace.desktops.indexOf(workspace.currentDesktop));'
$KW js "$D"
FI="python3 $T/fakeinput.py"
mark slow-short;  $FI swipe 3 800 400 -120 0 400; sleep 1; $KW js "$D"      # 120 px, slow: below 0.5 -> stays
mark slow-long;   ( $FI swipe 3 800 400 -400 0 900 ) & $KW burst $OUT/swipe-long 1.6; sleep 0.5; $KW js "$D"
mark flick;       ( $FI swipe 3 800 400 -90 0 70 ) & $KW burst $OUT/flick 1.0; sleep 0.5; $KW js "$D"   # short fast flick
mark back;        $FI swipe 3 400 400 400 0 600; sleep 1; $KW js "$D"
# stock Slide desktop switch (for R1H): skeuopear_spaces unloaded, slide loaded, scripted switches
$KW unload skeuopear_spaces; $KW load slide; sleep 0.5
mark slide-switch; ( sleep 0.3; $KW js 'workspace.currentDesktop = workspace.desktops[1];' ) & $KW burst $OUT/slide 1.6
mark slide-switch2; $KW js 'workspace.currentDesktop = workspace.desktops[0];'; sleep 1.5
mark end
