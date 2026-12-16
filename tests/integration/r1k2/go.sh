#!/bin/bash
# R1K2: hold the nested lease, run each "<tag> <scenario> [VAR=val ...]" in its own systemd unit, give the lease back.
# usage: go.sh <tag> <scenario-file> [VAR=val ...]
set -u
tag=$1; scen=$(realpath "$2"); shift 2; HERE=$(cd "$(dirname "$0")" && pwd)
source "$(dirname "$0")/../../../tests/lib/heavy-lock.sh"; heavy_lock claude-work-heavy.slice  # one heavy job per half, before the lease (M12 21:21)
python3 ~/.claude/plans/_shared/lease.py nested take --who R1K2 || exit 1
envs=(); for e in "$@"; do envs+=(--setenv="$e"); done
systemd-run --user --wait --pipe --quiet --collect --setenv=HEAVY_RUN_LOCKED=1 --unit "r1k2-$tag" --slice=claude-work-heavy.slice \
  -p OOMScoreAdjust=900 -p RuntimeMaxSec=900 "${envs[@]}" -- "$HERE/nested.sh" "$HOME/.cache/R1K2/runs/$tag" "$scen"
echo "rc=$?"
python3 ~/.claude/plans/_shared/lease.py nested give --who R1K2
