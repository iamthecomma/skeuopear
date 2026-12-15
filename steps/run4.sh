#!/bin/bash
# FINAL set then the Spaces probe, one nested KWin. Never edit tools/ or steps/ while a run is going (bash reads scripts lazily).
S=$(dirname "$(realpath "$0")"); BASE=$OUT
mark() { echo "$(date +%s.%N) $*" >> $BASE/marks.txt; }
part() { mark "start $1"; mkdir -p $BASE/$1; OUT=$BASE/$1 bash $S/$1.sh > $BASE/$1/steps.log 2>&1; mark "end $1"; }
part final
for e in r1g_open r1g_genie r1g_zoom; do $KW unload $e; done
part spaces
