#!/bin/bash
# R1I: run.sh in the work half's heavy slice holding the nested lease.  go.sh STEPS.sh OUTDIR   (HEAVY_SLICE = your half's heavy slice)
set -u; HERE=$(cd "$(dirname "$0")" && pwd)
source "$(dirname "$0")/../../../tests/lib/heavy-lock.sh"; heavy_lock "${HEAVY_SLICE:-claude-work-heavy.slice}"  # one heavy job per half, before the lease (M12 21:21)
python3 ~/.claude/plans/_shared/lease.py nested take --who "${WHO:-R1I2}" --wait 3000 || exit 1
systemd-run --user --wait --pipe --quiet --collect --setenv=HEAVY_RUN_LOCKED=1 --unit "r1i-nested-$$" --slice="${HEAVY_SLICE:-claude-work-heavy.slice}" \
  -p OOMScoreAdjust=900 -p RuntimeMaxSec=600 --setenv=SCALE="${SCALE:-2}" --setenv=W="${W:-1440}" --setenv=H="${H:-900}" --setenv=PW="${PW:-}" --setenv=PH="${PH:-}" --setenv=BIN="${BIN:-}" --setenv=REPLAY="${REPLAY:-}" --setenv=CAST="${CAST:-}" --setenv=ICONS="${ICONS:-breeze-dark}" \
  -- "$HERE/run.sh" "$(realpath "$1")" "$(realpath -m "$2")"; rc=$?
python3 ~/.claude/plans/_shared/lease.py nested give --who "${WHO:-R1I2}"
exit $rc
