#!/bin/bash
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# R1D: run variants through systemd-run (a transient service: systemd stops whatever is left when run.sh ends) in a
# half's heavy slice (SLICE, default claude-work-heavy.slice), holding the nested lease (WHO). go.sh <tag> <variant>...
# DRIVER: the script run inside (default driver.py; driver-corners.py = user corner radius checks; driver-misc.py =
# /etc/xdg frame.json cascade + no button tooltip, run with FRAME_ETC=wild-frost; MAXIMISED=1 adds a maximised window).
set -u
tag=$1; shift; HERE=$(cd "$(dirname "$0")" && pwd)
source "$(dirname "$0")/../../../tests/lib/heavy-lock.sh"; heavy_lock "${SLICE:-claude-work-heavy.slice}"  # one heavy job per half, before the lease (M12 21:21)
python3 ~/.claude/plans/_shared/lease.py nested take --who "${WHO:-R1D}" || exit 1
for v in "$@"; do
  o=${OUTROOT:-$HOME/.cache/R1D/runs}/$tag/$v
  systemd-run --user --wait --pipe --quiet --collect --setenv=HEAVY_RUN_LOCKED=1 --unit "r1d-$tag-$v" --slice="${SLICE:-claude-work-heavy.slice}" \
    -p OOMScoreAdjust=900 -p RuntimeMaxSec=600 --setenv=ONLY_GTK="${ONLY_GTK:-}" --setenv=FRAME_ETC="${FRAME_ETC:-}" --setenv=MAXIMISED="${MAXIMISED:-}" --setenv=UNMAX_ONLY="${UNMAX_ONLY:-}" --setenv=DRIVER="${DRIVER:-driver.py}" --setenv=SKEUOPEAR_FRAME_PREFIX="${SKEUOPEAR_FRAME_PREFIX:-$HOME/.cache/skeuopear-build/frame/prefix}" -- "$HERE/run.sh" "$v" "$o"
  echo "$v rc=$? -> $o"
done
python3 ~/.claude/plans/_shared/lease.py nested give --who "${WHO:-R1D}"
