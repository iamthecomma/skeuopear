#!/bin/bash
# run1.sh NAME MODE DELAY  -> runs repro.sh in its own scope (name made here), stops the scope after
cd "$(dirname "$0")"; u=boot1-repro-$1-$$
slice=$(sed -n 's#^0::.*/\([^/]*\.slice\)/[^/]*$#\1#p' /proc/self/cgroup)
systemd-run --user --scope --quiet --collect --unit=$u ${slice:+--slice=$slice} -E FIXHELPER="${FIXHELPER:-}" -E UPD="${UPD:-}" -E XSCRIPT="${XSCRIPT:-}" -E RENUM="${RENUM:-}" -- ./repro.sh "$PWD/r-$1" "$2" "${3:-0.5}" >"r-$1.out" 2>&1 </dev/null &
w=$!; for i in $(seq 70); do [ -s "r-$1/result.txt" ] && break; sleep 2; done; sleep 1
systemctl --user stop $u.scope 2>/dev/null; wait $w 2>/dev/null
echo "$1 $2 $3: $(cat r-$1/result.txt 2>/dev/null || echo no-result) | $(grep -c . r-$1/windows.txt 2>/dev/null) windows | $(cat r-$1/shell-js.txt 2>/dev/null | head -c 300)"
