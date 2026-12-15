#!/bin/bash
# R1E: run variants in the work half's heavy slice, holding the nested lease. go.sh <tag> <variant>... (skeuopear breeze)
set -u
tag=$1; shift; HERE=$(cd "$(dirname "$0")" && pwd); WHO=${WHO:-R1E2}
python3 ~/.claude/plans/_shared/lease.py nested take --who "$WHO" --wait 3000 || exit 1
for v in "$@"; do
  o=$HOME/.cache/R1E/runs/$tag/$v; rm -rf "$o"
  systemd-run --user --wait --pipe --quiet --collect --unit "r1e-$tag-$v" --slice=claude-work-heavy.slice \
    -p OOMScoreAdjust=900 -p RuntimeMaxSec=600 -- "$HERE/run.sh" "$v" "$o"
  echo "$v rc=$? -> $o"
done
python3 ~/.claude/plans/_shared/lease.py nested give --who "$WHO"
