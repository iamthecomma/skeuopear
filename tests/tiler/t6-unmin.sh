D=$K/dump.sh; S="python3 $K/kw.py shot"
C=("#4aa3ff" "#ff8a3d" "#7ad36b")
for i in 1 2 3; do
  python3 $K/testwin.py W$i 500 380 "${C[$i-1]}" &
  for t in $(seq 60); do sleep 0.25; grep -q "relayout.* n=$i " $KWIN_LOG && break; done
done
sleep 1
python3 $K/kw.py js 'workspace.stackingOrder.forEach(function(w){ if (w.caption.indexOf("W2")==0) w.minimized = true; });'; sleep 1.5
python3 $K/kw.py js 'workspace.windowList().forEach(function(w){ if (w.caption.indexOf("W2")==0) w.minimized = false; });'
for t in 0.3 1 2 4; do sleep $t; $S $OUT/u-$t.png; done; bash $D end
python3 $K/kw.py loaded > $OUT/effects.txt
