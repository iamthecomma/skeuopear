# BUGW9 diagnosis: which window takes a click right of the Dock's slab (inside its 609 px surface)?
stack() { kjs 'print("STACK " + workspace.stackingOrder.map(w => (w.resourceClass || "?") + ":" + (w.caption || "") + ":L" + w.layer + ":" + w.frameGeometry.x + "," + w.frameGeometry.y + "," + w.frameGeometry.width + "x" + w.frameGeometry.height).join(" | "))'; }
click() { echo "CLICK $1 $2 ($3)" >> "$OUT/probe.log"; python3 "$REPO/tests/tools/fakeclick.py" "$1" "$2"; sleep 0.8; }
bg
python3 "$HERE/probe.py" >> "$OUT/probe.log" 2>&1 & NPIDS="$NPIDS $!"; sleep 3
dock --edge left --skin skeuopear; sleep 3
shot 01-dock; stack
click 150 300 "right of slab, top"; click 400 600 "right of slab, low"; click 590 450 "edge of surface"; click 700 450 "outside surface"
lp; sleep 2.5; shot 02-lp; lp; sleep 2.5; shot 03-lp-closed; stack
click 150 300 "after lp: right of slab"; click 400 600 "after lp: low"; click 700 450 "after lp: outside"
grep -a "STACK" "$OUT/kwin.log" > "$OUT/stack.txt"
