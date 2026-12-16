# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# heavy-lock.sh — a launcher that starts work in a memory half's heavy slice itself (systemd-run --slice=claude-*-heavy)
# must hold the same one-job-per-half lock heavy-run holds, or it runs beside a build and gets it OOM-killed (M12
# 2026-12-15 21:21: frame go.sh bypassed it, a LOJA gradle build died). Usage, BEFORE taking the nested lease (heavy-run
# jobs take the lock first and the lease second; the same order here avoids a deadlock):
#   source "<repo>/tests/lib/heavy-lock.sh"; heavy_lock "<slice>"
# Skipped when the caller already holds it (heavy-run exports HEAVY_RUN_LOCKED=1). Pass --setenv=HEAVY_RUN_LOCKED=1 to the
# unit so a heavy-run inside it does not wait on its own parent. The lock is fd 8 of this shell, released when it exits.
heavy_lock() {
  local s="${1:-claude-work-heavy.slice}"
  [ -n "${HEAVY_RUN_LOCKED:-}" ] && return 0
  mkdir -p "$HOME/.cache"
  exec 8>"$HOME/.cache/heavy-lock-${s%.slice}"
  if ! flock -n 8; then echo "heavy_lock: $s busy (one heavy job at a time per half) - waiting for it…" >&2; flock 8; fi
  export HEAVY_RUN_LOCKED=1
}
