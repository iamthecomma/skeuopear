# start-up (frames from before the Dock exists: it must appear in place, no jump), cost at rest, popup, menu
frames 20-startup 3 0 0 120 800
pause 0.4
dock
capwait
pause 3
# memory and CPU at rest: 10 s of the Dock doing nothing
read -r _ _ _ _ _ _ _ _ _ _ _ _ _ u1 s1 _ < /proc/$DOCKPID/stat
pause 10
read -r _ _ _ _ _ _ _ _ _ _ _ _ _ u2 s2 _ < /proc/$DOCKPID/stat
echo "rest: cpu_ticks_10s=$(( (u2+s2) - (u1+s1) )) rss_kb=$(awk '/VmRSS/ {print $2}' /proc/$DOCKPID/status) pss_kb=$(awk '/^Pss:/ {s+=$2} END {print s}' /proc/$DOCKPID/smaps_rollup)" >> "$OUT/measure.txt"
on click org.kde.konsole
pause 3
# while one app is starting (the light breathing): CPU over 3 s
on click macdock-test-slow
read -r _ _ _ _ _ _ _ _ _ _ _ _ _ u1 s1 _ < /proc/$DOCKPID/stat
pause 3
read -r _ _ _ _ _ _ _ _ _ _ _ _ _ u2 s2 _ < /proc/$DOCKPID/stat
echo "breathing: cpu_ticks_3s=$(( (u2+s2) - (u1+s1) ))" >> "$OUT/measure.txt"
pause 7
on click stack
pause 1
shot 21-stack
ptr click 900 400
pause 1
on rclick org.kde.konsole
pause 1
shot 22-menu
