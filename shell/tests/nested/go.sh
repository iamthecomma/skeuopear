#!/bin/bash
# R1I: run.sh in the work half's heavy slice holding the nested lease.  go.sh STEPS.sh OUTDIR   (HEAVY_SLICE = your half's heavy slice)
set -u; HERE=$(cd "$(dirname "$0")" && pwd)
# Locks (R1C21 13:13, DOCK2 13:12 deadlock): the nested lease FIRST, then the half's heavy lock (one heavy job per half,
# M12 21:21), and never wait on heavy while holding the lease: heavy busy for 60 s -> give the lease back, retry.
S="${HEAVY_SLICE:-claude-work-heavy.slice}"; mkdir -p "$HOME/.cache"; end=$((SECONDS + 3000))
while :; do
  python3 ~/.claude/plans/_shared/lease.py nested take --who "${WHO:-R1I2}" --wait 3000 || exit 1
  [ -n "${HEAVY_RUN_LOCKED:-}" ] && break
  exec 8>"$HOME/.cache/heavy-lock-${S%.slice}"
  flock -w 60 8 && { export HEAVY_RUN_LOCKED=1; break; }
  echo "go.sh: $S busy - nested lease given back, retrying" >&2
  python3 ~/.claude/plans/_shared/lease.py nested give --who "${WHO:-R1I2}"; exec 8>&-
  [ $SECONDS -lt $end ] || exit 1; sleep 30
done
systemd-run --user --wait --pipe --quiet --collect --setenv=HEAVY_RUN_LOCKED=1 --unit "r1i-nested-$$" --slice="${HEAVY_SLICE:-claude-work-heavy.slice}" \
  -p OOMScoreAdjust=900 -p RuntimeMaxSec=600 --setenv=SCALE="${SCALE:-2}" --setenv=NESTED_PART="${NESTED_PART:-}" --setenv=W="${W:-1440}" --setenv=H="${H:-900}" --setenv=PW="${PW:-}" --setenv=PH="${PH:-}" --setenv=BIN="${BIN:-}" --setenv=REPLAY="${REPLAY:-}" --setenv=CAST="${CAST:-}" --setenv=PERF_NOBLUR="${PERF_NOBLUR:-}" --setenv=PERF_N="${PERF_N:-}" --setenv=PERF_RESTART="${PERF_RESTART:-}" --setenv=PERF_POLICY="${PERF_POLICY:-}" --setenv=PERF_SETTLE="${PERF_SETTLE:-}" --setenv=PERF_NOSCROLL="${PERF_NOSCROLL:-}" --setenv=ICONS="${ICONS:-breeze-dark}" \
  -- "$HERE/run.sh" "$(realpath "$1")" "$(realpath -m "$2")"; rc=$?
python3 ~/.claude/plans/_shared/lease.py nested give --who "${WHO:-R1I2}"
exit $rc
