# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# own-scope.sh — every test entry point that starts a private D-Bus (dbus-run-session), KWin, kded6 or apps calls
#   source "<repo>/tests/lib/own-scope.sh"; own_scope "$@"
# as its first command. The rest of the script then runs inside its own transient systemd user scope
# (skeuo-test-<script>-<pid>.scope, in the caller's slice, e.g. a memory half's heavy slice) and that scope is
# stopped when the script ends, however it ends (exit, error, Ctrl-C, TERM). Why: daemons that the private bus
# activates (kded6, ksecretd, kactivitymanagerd, xdg-desktop-portal*) outlive dbus-run-session and piled up in the
# calling session's scope, one set per run. Stopping the scope kills only what this run started: the unit name is
# made here, never looked up (SAFETY S2). SKEUO_TEST_MAXSEC (default 1800) caps a hung run.
own_scope() {
  [ -n "${SKEUO_TEST_SCOPE:-}" ] && return 0
  local slice rc   # unit stays global: the EXIT trap reads it
  slice=$(sed -n 's#^0::.*/\([^/]*\.slice\)/[^/]*$#\1#p' /proc/self/cgroup)
  unit="skeuo-test-$(basename "$0" .sh)-$$"
  trap 'systemctl --user stop "$unit.scope" 2>/dev/null || true' EXIT  # scope may already be gone (rc 5); never let set -e turn that into the exit code
  trap 'exit 130' INT
  trap 'exit 143' TERM HUP
  SKEUO_TEST_SCOPE=$unit systemd-run --user --scope --quiet --collect --unit="$unit" ${slice:+--slice="$slice"} \
    -p RuntimeMaxSec="${SKEUO_TEST_MAXSEC:-1800}" -- /bin/bash "$0" "$@"
  rc=$?
  exit "$rc"   # EXIT trap stops the scope: every leftover of this run goes with it
}
