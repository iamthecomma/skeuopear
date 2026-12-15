# R2D (review 2, R2-7): the Dock's one padding model on all three edges, with the Trash ring showing; Pearluminium too
bg
for e in left right bottom; do
  SKEUOPEAR_FAKE_DELETE=0.62 dock --edge $e --skin skeuopear; shot ring-$e; undock
done
SKEUOPEAR_FAKE_DELETE=0.62 dock --edge left --skin pearluminium; shot pear-left; undock
grep -E "macdock-pos|warning|Error|error" "$OUT/macdock.log" | sort | uniq -c | sort -rn | head -40 > "$OUT/log-summary.txt"
