#!/bin/bash
# Check 11 (BUGS P2-3 b, FRZ2): on the IMAGE ITSELF, the drop-ins that cut the 40-45 s shutdown waits are in place and
# parse: plasmalogin.service (system) and plasma-plasmashell.service (user) end up with TimeoutStopSec=5s.
# No systemd runs in the container, so the effective setting is read offline (systemd-analyze cat-config: unit + its
# drop-ins in load order, last TimeoutStopSec/TimeoutSec wins) and the units are checked with systemd-analyze verify.
set -u; bad=0
want=5s
check() {  # $1 = system|user, $2 = unit
  local scope=$1 unit=$2 cat last
  cat=$(systemd-analyze cat-config "systemd/$scope/$unit" 2>&1)
  echo "== $scope $unit"; echo "$cat" | grep -E '^# /|^Timeout(Stop)?Sec='
  echo "$cat" | grep -q "^# /usr/lib/systemd/$scope/$unit.d/50-skeuopear-stop.conf" || { echo "MISSING drop-in"; bad=1; }
  last=$(echo "$cat" | grep -E '^Timeout(Stop)?Sec=' | tail -1 | cut -d= -f2)
  [ "$last" = "$want" ] && echo "effective stop timeout: $last" || { echo "effective stop timeout: ${last:-unset} (want $want)"; bad=1; }
  local v; [ "$scope" = user ] && v=--user || v=--system
  out=$(systemd-analyze verify $v --root=/ "/usr/lib/systemd/$scope/$unit" 2>&1)
  if echo "$out" | grep -iE "$unit.*(unknown|invalid|failed to parse)|50-skeuopear-stop" ; then echo "VERIFY complains"; bad=1; else echo "verify: no complaint about $unit or the drop-in"; fi
}
check system plasmalogin.service
check user plasma-plasmashell.service
exit $bad
