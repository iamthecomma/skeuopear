# R1I dock pictures: edges (left/right/bottom), icon rule G off/on, Trash ring, Dock above Launchpad, Launchpad fly-out
bg
for e in left right bottom; do
  dock --edge $e --skin mountainlion; sleep 6; shot edge-$e; undock
done
SKEUOPEAR_ICON_RULE=off dock --edge left --skin mountainlion; sleep 6; shot rule-off; undock
SKEUOPEAR_FAKE_DELETE=0.62 dock --edge left --skin mountainlion; sleep 6; shot rule-g-ring; undock
dock --edge left --skin mountainlion; sleep 6
lp; python3 "$HERE/kw.py" burst "$OUT/flyout" 1.2; sleep 1; shot launchpad-open
lp; sleep 1.5; shot launchpad-closed; undock
dock --edge bottom --skin mountainlion; sleep 6; lp; sleep 1.5; shot launchpad-bottom; lp; sleep 1; undock
grep -E "macdock-pos|warning|Error|error" "$OUT/macdock.log" | sort | uniq -c | sort -rn | head -30 > "$OUT/log-summary.txt"
