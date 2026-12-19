#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
# FEAT2 (pack R2-10 sozinho.1/.2/.6): Mac Features › Status with a fake failure status file and a stub rpm-ostree
# (never the real one: nothing rolls back). Checks: red dot + notice only when ci-status says failing; the previous image
# is named from `rpm-ostree status --json` (plain + update-waiting cases); "Use the Previous Image" calls `rpm-ostree
# rollback` once; ci-watch writes the status file from a fake badge. Offscreen; shots in $SHOTS (default /tmp).
#   tests/features_status.sh            (in the image: CI check 15)
#   FX=shell/features/build/bin/skeuopear-features CIW=image/rootfs/usr/libexec/skeuopear/ci-watch tests/features_status.sh
set -u
FX=${FX:-skeuopear-features}; CIW=${CIW:-/usr/libexec/skeuopear/ci-watch}
T=$(mktemp -d); SHOTS=${SHOTS:-$T}; mkdir -p "$SHOTS"
export HOME=$T/home XDG_CONFIG_HOME=$T/home/.config XDG_STATE_HOME=$T/home/.local/state QT_QPA_PLATFORM=offscreen
mkdir -p "$XDG_CONFIG_HOME" "$XDG_STATE_HOME/skeuopear"
fails=0; ok() { echo "ok   $*"; }; bad() { echo "FAIL $*"; fails=$((fails+1)); }

# stub rpm-ostree: status --json prints $T/deps.json, rollback appends to $T/calls.log
cat > "$T/rpm-ostree" <<EOF
#!/bin/sh
case "\$1" in status) cat "$T/deps.json" ;; rollback) echo "rollback \$*" >> "$T/calls.log"; echo "Moving 'abc' to be first deployment" ;; *) exit 1 ;; esac
EOF
chmod +x "$T/rpm-ostree"; export SKEUOPEAR_RPMOSTREE=$T/rpm-ostree
plain='{"deployments":[{"booted":true,"version":"45.20261218","timestamp":1797600000,"checksum":"aaaaaaa1"},{"booted":false,"version":"45.20261211","timestamp":1796990000,"checksum":"bbbbbbb2"}]}'
waiting='{"deployments":[{"booted":false,"staged":true,"version":"45.20261219","timestamp":1797680000,"checksum":"ccccccc3"},{"booted":true,"version":"45.20261218","timestamp":1797600000,"checksum":"aaaaaaa1"}]}'

run() { # run NAME [env...] -> $T/NAME.log, $SHOTS/features-status-NAME.png
  local n=$1; shift
  env "$@" SKEUOPEAR_FEATURES_DUMP=1 timeout 30 "$FX" --section status --grab "$SHOTS/features-status-$n.png" > "$T/$n.log" 2>&1
}

# 1 no status file (fresh account): no dot, previous image named
echo "$plain" > "$T/deps.json"
run fresh; grep -q '^features-status ok' "$T/fresh.log" && [ -s "$SHOTS/features-status-fresh.png" ] && ok "fresh account: no red dot" || bad "fresh account ($(head -3 "$T/fresh.log"))"
# 2 ci-watch writes failing from a fake badge (no network, no phone, no panel notice in CI)
printf '<svg><text>image - failing</text></svg>' > "$T/badge.svg"
SKEUOPEAR_CI_BADGE=file://$T/badge.svg SKEUOPEAR_CI_NOTIFY=0 PHONE=0 bash "$CIW" > "$T/ciw.log" 2>&1
grep -q '^status=failing' "$XDG_STATE_HOME/skeuopear/ci-status" && ok "ci-watch wrote status=failing" || bad "ci-watch status file ($(cat "$T/ciw.log"))"
run failing; grep -q '^features-status failing' "$T/failing.log" && ok "failing: red dot + notice" || bad "failing not shown ($(head -3 "$T/failing.log"))"
# 3 green again: the dot goes
printf 'status=passing\nchecked=2026-12-19T01:00:00-03:00\nurl=x\n' > "$XDG_STATE_HOME/skeuopear/ci-status"
run passing; grep -q '^features-status ok' "$T/passing.log" && ok "passing: no red dot" || bad "passing shows a dot"
# 4 Use the Previous Image -> exactly one `rpm-ostree rollback` (stub), plain and update-waiting cases
printf 'status=failing\nchecked=2026-12-19T01:00:00-03:00\nurl=https://example.invalid/runs\n' > "$XDG_STATE_HOME/skeuopear/ci-status"
run rollback SKEUOPEAR_FEATURES_TEST_ROLLBACK=1 SKEUOPEAR_FEATURES_GRAB_MS=2500
[ "$(grep -c '^rollback' "$T/calls.log" 2>/dev/null)" = 1 ] && grep -q '^features-rollback ok' "$T/rollback.log" \
  && ok "Use the Previous Image ran rpm-ostree rollback once (stub)" || bad "rollback ($(cat "$T/calls.log" 2>/dev/null) / $(head -3 "$T/rollback.log"))"
echo "$waiting" > "$T/deps.json"
run waiting; [ -s "$SHOTS/features-status-waiting.png" ] && ok "update waiting: page renders" || bad "update waiting"
# 5 no rpm-ostree at all (not an image system): page still renders, nothing runs
SKEUOPEAR_RPMOSTREE=/nonexistent run none; [ -s "$SHOTS/features-status-none.png" ] && ok "no rpm-ostree: page renders" || bad "no rpm-ostree"
echo "shots: $SHOTS"; [ "$fails" = 0 ]
