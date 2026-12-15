# R1I3 Launchpad only: open (fly-out burst), shot, KWin stacking order, close; Dock on the left (his) and on the bottom
stack() { kjs 'print("STACK " + workspace.stackingOrder.map(w => (w.resourceClass || "?") + ":" + (w.caption || "") + ":L" + w.layer).join(" | "))'; }
bg
dock --edge left --skin mountainlion; sleep 4
lp; python3 "$HERE/kw.py" burst "$OUT/flyout" 1.2; sleep 2; shot launchpad-open; stack
lp; sleep 1.5; shot launchpad-closed; undock
dock --edge bottom --skin mountainlion; sleep 4; lp; sleep 3; shot launchpad-bottom; stack; lp; sleep 1; undock
grep -E "launchpad-dump|mapped again|warning|Error|error" "$OUT/macdock.log" | sort | uniq -c | sort -rn | head -30 > "$OUT/log-summary.txt"
grep -a "STACK" "$OUT/kwin.log" >> "$OUT/log-summary.txt"
