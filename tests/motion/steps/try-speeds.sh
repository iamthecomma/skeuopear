#!/bin/bash
# Driver for try-desk.sh in TRY_VIRTUAL=1 mode: the panel's own code paths switch the global speed, then maximise /
# restore / minimise / restore a test window at each speed; skeuopear_zoom logs its duration ("dur N").
P="python3 $T/trypanel.py"; KW="python3 $T/kw.py"; OUT=${TRY_OUT:-$(dirname "$TRY_LOG")}
sleep 3
python3 $T/testwin.py fin 600 400 & sleep 2.5
$KW js 'const w = workspace.windowList().find(w => w.caption.startsWith("fin")); w.frameGeometry = {x: 300, y: 300, width: 600, height: 400}; workspace.activeWindow = w;'
sleep 1; $KW shot $OUT/try-panel.png; $P --act maximize; sleep 1.2; $KW shot $OUT/try-max.png; $P --act maximize; sleep 1
for s in 0.5 0.75 1 1.25 1.5; do
  echo "== SPEED $s"; $P --speed $s; sleep 0.8
  $P --act maximize; sleep 1.5; $P --act maximize; sleep 1.5
  $P --act minimize; sleep 1.5; $P --act restore; sleep 1.5
  $P --act fullscreen; sleep 1.5; $P --act fullscreen; sleep 1.5
done
$P --speed 1; $P --act desk2; sleep 1.2; $P --act desk1; sleep 1.2
python3 $T/testwin.py second 500 350 & sleep 2; $P --act close; sleep 1.5
$KW shot $OUT/try-end.png
