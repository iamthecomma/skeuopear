# drag off = float, drag back = glue (glass slot mid-drag), tiny drag
D=$K/dump.sh; I="python3 $K/input.py"; S="python3 $K/kw.py shot"
C=("#4aa3ff" "#ff8a3d" "#7ad36b")
for i in 1 2 3; do
  python3 $K/testwin.py W$i 500 380 "${C[$i-1]}" &
  for t in $(seq 60); do sleep 0.25; grep -q "relayout.* n=$i " $KWIN_LOG && break; done
done
sleep 1; bash $D start; $S $OUT/d0-start.png
g() { grep -a "DUMP $1 " $KWIN_LOG | tail -1 | grep -o "$2=[0-9,]*" | cut -d= -f2; }
echo "== drag W2 off to the border (float)" >> $KWIN_LOG
DRAG_SHOT="$S $OUT/d1-mid.png" $I drag 1000 14 725 30 25; sleep 0.8; bash $D off; $S $OUT/d1-floated.png
IFS=, read x y w h <<< "$(g off W2)"
echo "== drag W2 back onto W1's slot middle (glue)" >> $KWIN_LOG
DRAG_SHOT="$S $OUT/d2-mid-glass.png" $I drag $((x+w/2)) $((y+14)) 360 450 30; sleep 0.8; bash $D back; $S $OUT/d2-glued.png
IFS=, read x y w h <<< "$(g back W3)"
echo "== tiny drag of W3 (30 px)" >> $KWIN_LOG
DRAG_SHOT="$S $OUT/d3-mid.png" $I drag $((x+w/2)) $((y+14)) $((x+w/2+30)) $((y+40)) 6; sleep 0.8; bash $D tiny; $S $OUT/d3-after.png
