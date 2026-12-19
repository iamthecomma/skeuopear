#!/usr/bin/bash
# tools/install.sh + tools/revert.sh decisions on fixture `rpm-ostree status --json` (no root, no rpm-ostree, --dry-run).
set -u
here=$(dirname "$(readlink -f "$0")"); tools=$here/../../tools
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
F=fedora:fedora/45/x86_64/kinoite; S=ostree-unverified-registry:ghcr.io/iamthecomma/skeuopear@sha256:abc
export SKEUOPEAR_OSTREE_REMOTES=fedora  # fixtures: the recorded remote exists (missing-remote case below)
dep() { # booted staged ref checksum  (ref starting with ostree- = container)
  local origin=null cref=null
  case $3 in ostree-*) cref="\"$3\"";; *) origin="\"$3\"";; esac
  printf '{"booted":%s,"staged":%s,"origin":%s,"container-image-reference":%s,"checksum":"%s","requested-packages":["ffmpeg"],"requested-base-removals":["ffmpeg-free"]}' "$1" "$2" "$origin" "$cref" "$4"; }
fx() { echo "{\"deployments\":[$(IFS=,; echo "$*")],\"transaction\":null}" > "$tmp/$name.json"; }
pass=0; fail=0
check() { # name tool expect-regex [extra args]
  local out; out=$(SKEUOPEAR_STATUS_JSON=$tmp/$1.json SKEUOPEAR_STATE_DIR=$tmp/state "$tools/$2.sh" --dry-run "${@:4}" 2>&1)
  if grep -qE -- "$3" <<<"$out"; then pass=$((pass+1)); echo "PASS $1 $2"; else fail=$((fail+1)); echo "FAIL $1 $2: wanted /$3/ got:"; sed 's/^/    /' <<<"$out"; fi; }
name=orig;     fx "$(dep true false $F aaa111)" "$(dep false false $F bbb222)"
name=staged;   fx "$(dep false true $S sss000)" "$(dep true false $F aaa111)" "$(dep false false $F bbb222)"
name=on;       fx "$(dep true false $S sss000)" "$(dep false false $F aaa111)"
name=gone;     fx "$(dep true false $S sss000)" "$(dep false false ${S}0 sss999)"
name=onstaged; fx "$(dep false true ${S}1 sss111)" "$(dep true false $S sss000)" "$(dep false false $F aaa111)"
name=rolledbk; fx "$(dep false false $F aaa111)" "$(dep true false $S sss000)"
name=wrongrb;  fx "$(dep true false $S sss000)" "$(dep false false $F ccc333)"
check orig install '^\$ rpm-ostree rebase ostree-unverified-registry:ghcr.io/iamthecomma/skeuopear@sha256:0{64}$'
check orig install 'rebase ostree-unverified-registry:ghcr.io/x/skeuopear:dev-run2$' --image ghcr.io/x/skeuopear:dev-run2 --follow
check orig revert 'nothing to revert'
check staged revert '^\$ rpm-ostree cleanup -p$'
check on revert '^\$ rpm-ostree rollback$'
check gone revert 'no record'
check onstaged revert '^\$ rpm-ostree cleanup -p$'
check onstaged revert '^\$ rpm-ostree rollback$'
check rolledbk revert '^Already reverted: the next boot starts fedora'
# with a record (a real install run writes it; dry-run does not): write one, then the "gone" + "wrong rollback" cases rebase back
mkdir -p "$tmp/state"; echo "{\"origin\":\"$F\",\"checksum\":\"aaa111\",\"requested-packages\":[\"ffmpeg\"]}" > "$tmp/state/pre-install.json"
check gone revert "^\\\$ rpm-ostree rebase $F\$"
check wrongrb revert "^\\\$ rpm-ostree rebase $F\$"
# the recorded ostree remote is not configured (2015, INST2 2026-12-18): rebase to Fedora's Kinoite container image instead
SKEUOPEAR_OSTREE_REMOTES= check gone revert '^\$ rpm-ostree rebase ostree-unverified-registry:quay.io/fedora/fedora-kinoite:45$'
check on revert '^\$ rpm-ostree rollback$'
check on install "already installed|rpm-ostree rebase" --image "${S#ostree-unverified-registry:}"
# --no-prompt refuses a password action (test hook: SKEUOPEAR_TEST_AUTH=password) — run without --dry-run on a fixture
out=$(SKEUOPEAR_TEST_AUTH=password SKEUOPEAR_STATUS_JSON=$tmp/orig.json SKEUOPEAR_STATE_DIR=$tmp/state2 "$tools/install.sh" --no-prompt 2>&1); rc=$?
if [ $rc = 4 ] && grep -q 'password dialog' <<<"$out" && [ -s "$tmp/state2/pre-install.json" ]; then pass=$((pass+1)); echo "PASS no-prompt refuses (exit 4, original recorded)"; else fail=$((fail+1)); echo "FAIL no-prompt: rc=$rc $out"; fi
echo "deploy tests: $pass passed, $fail failed"; [ $fail = 0 ]
