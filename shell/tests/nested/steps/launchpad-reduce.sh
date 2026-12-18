# MOTION1: Launchpad open with Reduce Motion off (icons fade in from 115 %) and on (fade only, 150 ms, scale 1):
# skeuopearrc [Motion] ReduceMotion is read at every opening, so it is flipped between two openings with no restart.
# bursts capture the middle 720x360 (logical, run with SCALE=1) so the 2015 gets enough frames per 150 ms
bg
dock --edge left --skin skeuopear; sleep 4
( sleep 0.25; lp ) & python3 "$HERE/kw.py" burst "$OUT/off-open" 0.8 ${AREA:-360 200 720 360}; sleep 2; shot off-final
lp; sleep 1.5
kwriteconfig6 --file skeuopearrc --group Motion --key ReduceMotion true
( sleep 0.25; lp ) & python3 "$HERE/kw.py" burst "$OUT/on-open" 0.8 ${AREA:-360 200 720 360}; sleep 2; shot on-final
( sleep 0.25; lp ) & python3 "$HERE/kw.py" burst "$OUT/on-close" 0.8 ${AREA:-360 200 720 360}; sleep 1.5; shot on-closed
undock
grep -a "launchpad-dump open" "$OUT/macdock.log" > "$OUT/log-summary.txt"
