dock
pause 8
cp /proc/$DOCKPID/smaps "$OUT/smaps.txt"
cat /proc/$DOCKPID/smaps_rollup > "$OUT/rollup.txt"
