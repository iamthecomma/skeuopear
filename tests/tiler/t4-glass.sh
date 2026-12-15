I="python3 $K/input.py"; S="python3 $K/kw.py shot"
python3 $K/testwin.py W1 500 380 "#4aa3ff" &
for t in $(seq 60); do sleep 0.25; grep -q "relayout.* n=1 " $KWIN_LOG && break; done; sleep 1
$I key 125 42 34; sleep 1; $S $OUT/g1-window.png
python3 $K/kw.py js 'print("INTERNAL " + workspace.stackingOrder.map(function(w){ return (w.internal?"I:":"") + w.caption + (w.internal? JSON.stringify(w.frameGeometry):""); }).join(" | "));'
$I key 125 42 34; sleep 0.5
$I key 125 42 24; sleep 1; $S $OUT/g2-outline.png; $I key 125 42 24
