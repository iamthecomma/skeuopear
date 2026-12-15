#!/bin/bash
# Everything in ONE nested run (one lease): genie, zoom, lift/sheet/fold, spaces. Effects loaded per part.
mark() { echo "$(date +%s.%N) $*" >> $OUT/marks.txt; }
S=$(dirname "$(realpath "$0")"); BASE=$OUT
part() { mark "start $1"; mkdir -p $BASE/$1; OUT=$BASE/$1 bash $S/$1.sh > $BASE/$1/steps.log 2>&1; OUT=$BASE; mark "end $1"; }
$KW load skeuopear_genie; part genie; $KW unload skeuopear_genie
$KW load skeuopear_zoom;  part zoom;  $KW unload skeuopear_zoom
part new
part spaces
$KW loaded
