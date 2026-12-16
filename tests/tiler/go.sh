#!/bin/bash
# go.sh TAG DRIVER — hold the nested lease (SESSION-RULES §6), run one nested KWin + DRIVER in the work half's heavy slice.
# HEAVY_SLICE = heavy slice of your memory half (default claude-work-heavy.slice).
# Output (screenshots, kwin.log) in $TILER_CACHE/runs/TAG (default ~/.cache/skeuopear-tiler-tests). WHO = lease holder id.
K=$(cd "$(dirname "$0")" && pwd); C=${TILER_CACHE:-$HOME/.cache/skeuopear-tiler-tests}; WHO=${WHO:-R1J}
tag=$1; drv=$(realpath "$2"); o=$C/runs/$tag; rm -rf "$o"; mkdir -p "$C/runs"
source "$(dirname "$0")/../../tests/lib/heavy-lock.sh"; heavy_lock "${HEAVY_SLICE:-claude-work-heavy.slice}"  # one heavy job per half, before the lease (M12 21:21)
python3 ~/.claude/plans/_shared/lease.py nested take --who "$WHO" || exit 1
systemd-run --user --wait --pipe --quiet --collect --setenv=HEAVY_RUN_LOCKED=1 --unit "tiler-$tag-$$" --slice="${HEAVY_SLICE:-claude-work-heavy.slice}" \
  -p OOMScoreAdjust=900 -p RuntimeMaxSec=600 --setenv=TILER_ON="${TILER_ON:-true}" --setenv=KWINRC_EXTRA="${KWINRC_EXTRA:-}" \
  --setenv=TILER_CACHE="$C" -- "$K/run.sh" "$drv" "$o"
echo "rc=$? -> $o"
python3 ~/.claude/plans/_shared/lease.py nested give --who "$WHO"
