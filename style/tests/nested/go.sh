#!/bin/bash
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# R1E: run variants in a half's heavy slice (SLICE=claude-photo-heavy.slice when the caller runs on the photo lane), holding the nested lease. go.sh <tag> <variant>... (skeuopear breeze)
set -u
tag=$1; shift; HERE=$(cd "$(dirname "$0")" && pwd); WHO=${WHO:-R1E2}
source "$(dirname "$0")/../../../tests/lib/heavy-lock.sh"; heavy_lock "${SLICE:-claude-work-heavy.slice}"  # one heavy job per half, before the lease (M12 21:21)
python3 ~/.claude/plans/_shared/lease.py nested take --who "$WHO" --wait 3000 || exit 1
for v in "$@"; do
  o=$HOME/.cache/R1E/runs/$tag/$v; rm -rf "$o"
  systemd-run --user --wait --pipe --quiet --collect --setenv=HEAVY_RUN_LOCKED=1 --unit "r1e-$tag-$v" --slice="${SLICE:-claude-work-heavy.slice}" \
    -p OOMScoreAdjust=900 -p RuntimeMaxSec=600 -- "$HERE/run.sh" "$v" "$o"
  echo "$v rc=$? -> $o"
done
python3 ~/.claude/plans/_shared/lease.py nested give --who "$WHO"
