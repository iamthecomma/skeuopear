# glass under the dragged window; minimise/unminimise; modal dialog floats; close = close ranks
D=$K/dump.sh; I="python3 $K/input.py"; S="python3 $K/kw.py shot"
C=("#4aa3ff" "#ff8a3d" "#7ad36b")
for i in 1 2 3; do
  python3 $K/testwin.py W$i 500 380 "${C[$i-1]}" & eval "P$i=$!"
  for t in $(seq 60); do sleep 0.25; grep -q "relayout.* n=$i " $KWIN_LOG && break; done
done
sleep 1; bash $D start
echo "== drag W2 to W1 middle (glass under W2?)" >> $KWIN_LOG
DRAG_SHOT="$S $OUT/m1-glass-under.png" $I drag 1000 14 360 450 30; sleep 0.8; bash $D glued
echo "== minimise W1" >> $KWIN_LOG
python3 $K/kw.py js 'workspace.stackingOrder.forEach(function(w){ if (w.caption.indexOf("W1")==0) w.minimized = true; });'; sleep 0.8; bash $D min; $S $OUT/m2-min.png
echo "== unminimise W1" >> $KWIN_LOG
python3 $K/kw.py js 'workspace.windowList().forEach(function(w){ if (w.caption.indexOf("W1")==0) w.minimized = false; });'; sleep 0.8; bash $D unmin
echo "== modal dialog from W3" >> $KWIN_LOG
kill -USR2 $P3; sleep 1.5; bash $D dialog; $S $OUT/m3-dialog.png
python3 $K/kw.py js 'print("DLG " + workspace.stackingOrder.map(function(w){ return w.caption + ":normal=" + w.normalWindow + ",transient=" + w.transient + ",tile=" + (w.tile?1:0); }).join(" | "));'
kill -USR2 $P3; sleep 0.5
echo "== close W2" >> $KWIN_LOG
python3 $K/kw.py js 'workspace.stackingOrder.forEach(function(w){ if (w.caption.indexOf("W2")==0) w.closeWindow(); });'; sleep 1; bash $D closed; $S $OUT/m4-closed.png
