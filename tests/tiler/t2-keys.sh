# keyboard: swap, divider, layouts, float/glue, main slot, per-desktop on/off
D=$K/dump.sh; I="python3 $K/input.py"; S="python3 $K/kw.py shot"
C=("#4aa3ff" "#ff8a3d" "#7ad36b" "#e05f9a")
for i in 1 2 3 4; do
  python3 $K/testwin.py W$i 500 380 "${C[$i-1]}" &
  for t in $(seq 60); do sleep 0.25; grep -q "relayout.* n=$i " $KWIN_LOG && break; done
done
sleep 1; bash $D start; $S $OUT/k0-start.png
echo "== swap right (W4 active)" >> $KWIN_LOG; $I key 125 56 42 106; sleep 0.8; bash $D swapR; $S $OUT/k1-swap.png
echo "== divider right x2" >> $KWIN_LOG; $I key 125 29 56 106; sleep 0.4; $I key 125 29 56 106; sleep 0.8; bash $D divR; $S $OUT/k2-divider.png
echo "== divider up" >> $KWIN_LOG; $I key 125 29 56 103; sleep 0.8; bash $D divU
echo "== next layout (dwindle)" >> $KWIN_LOG; $I key 125 42 38; sleep 0.8; bash $D dwindle; $S $OUT/k3-dwindle.png
echo "== next layout (columns)" >> $KWIN_LOG; $I key 125 42 38; sleep 0.8; bash $D columns; $S $OUT/k4-columns.png
echo "== to main (W4 active)" >> $KWIN_LOG; $I key 125 42 28; sleep 0.8; bash $D main; $S $OUT/k5-main.png
echo "== next layout (grid-spiral)" >> $KWIN_LOG; $I key 125 42 38; sleep 0.8; bash $D grid
echo "== float active" >> $KWIN_LOG; $I key 125 42 33; sleep 0.8; bash $D float; $S $OUT/k6-float.png
echo "== glue active" >> $KWIN_LOG; $I key 125 42 33; sleep 0.8; bash $D glue
echo "== desktop 1 OFF" >> $KWIN_LOG; $I key 125 42 20; sleep 0.8; bash $D d1off; $S $OUT/k7-d1off.png
python3 $K/kw.py js 'var r = workspace.rootTile(workspace.activeScreen, workspace.currentDesktop); print("ROOT d1 " + r.tiles.length + " " + r.tiles.map(function(t){return Math.round(t.relativeGeometry.width*100);}).join("/"));'
echo "== desktop 1 ON" >> $KWIN_LOG; $I key 125 42 20; sleep 0.8; bash $D d1on
echo "== desktop 2: create, switch, OFF, open W5" >> $KWIN_LOG
python3 $K/kw.py js 'workspace.createDesktop(1, "Two"); workspace.currentDesktop = workspace.desktops[1]; print("DESK now " + workspace.currentDesktop.name);'
sleep 0.5; $I key 125 42 20; sleep 0.5
python3 $K/testwin.py W5 500 380 "#f2d04b" &
sleep 5; bash $D d2-W5; $S $OUT/k8-d2off.png
echo "== desktop 2 ON" >> $KWIN_LOG; $I key 125 42 20; sleep 0.8; bash $D d2on; $S $OUT/k9-d2on.png
python3 $K/kw.py js 'workspace.currentDesktop = workspace.desktops[0];'; sleep 0.8; bash $D back-d1; $S $OUT/k10-d1.png
