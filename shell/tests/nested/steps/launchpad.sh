# R1I3 Launchpad only: open (fly-out burst), shot, close; Dock on the left (his) and on the bottom
bg
dock --edge left --skin mountainlion; sleep 4
lp; python3 "$HERE/kw.py" burst "$OUT/flyout" 1.2; sleep 2; shot launchpad-open
lp; sleep 1.5; shot launchpad-closed; undock
dock --edge bottom --skin mountainlion; sleep 4; lp; sleep 2; shot launchpad-bottom; lp; sleep 1; undock
grep -E "launchpad-dump|warning|Error|error" "$OUT/macdock.log" | sort | uniq -c | sort -rn | head -30 > "$OUT/log-summary.txt"
