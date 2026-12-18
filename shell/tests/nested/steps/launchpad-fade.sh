# BUGW10 C2a: Launchpad fade-in (D4 A) open/close bursts, Dock left (his), stack, search click keeps Dock above
# slow-motion proof: build with fadeDuration x10 (+ backdrop 2000/1900, closeTimer 4200) and bursts of 3.6 s
stack() { kjs 'print("STACK " + workspace.stackingOrder.map(w => (w.resourceClass || "?") + ":" + (w.caption || "") + ":L" + w.layer).join(" | "))'; }
bg
dock --edge left --skin skeuopear; sleep 4
shot desktop-before
lp; python3 "$HERE/kw.py" burst "$OUT/open1" 0.8; sleep 2; shot launchpad-open; stack
lp; python3 "$HERE/kw.py" burst "$OUT/close1" 0.8; sleep 1.5; shot launchpad-closed
lp; python3 "$HERE/kw.py" burst "$OUT/open2" 0.8; sleep 2; shot launchpad-open2; stack
lp; sleep 1.5; shot launchpad-closed2; undock
grep -E "launchpad-dump|KWin|warning|Error|error" "$OUT/macdock.log" | sort | uniq -c | sort -rn | head -30 > "$OUT/log-summary.txt"
grep -a "STACK" "$OUT/kwin.log" >> "$OUT/log-summary.txt"
