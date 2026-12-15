#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Self-contained test for skeuopear-delete. Run it inside a throwaway session bus and home:
#   T=$(mktemp -d) && mkdir -p "$T/data" "$T/config" && \
#   HOME=$T XDG_DATA_HOME=$T/data XDG_CONFIG_HOME=$T/config dbus-run-session -- tests/run.sh /path/to/skeuopear-delete
# It never touches the real ~/.local/share/Trash: it refuses to run unless XDG_DATA_HOME, HOME and the
# session bus are all throwaway ones.
set -u

BIN=${1:-}
die() { echo "REFUSE: $*" >&2; exit 2; }
[[ -n $BIN && -x $BIN ]] || die "usage: $0 /path/to/skeuopear-delete"
BIN=$(realpath "$BIN")

REAL_HOME=$(getent passwd "$(id -u)" | cut -d: -f6)
REAL_HOME=$(realpath -m "$REAL_HOME")
[[ -n ${XDG_DATA_HOME:-} ]] || die "XDG_DATA_HOME is unset"
[[ -n ${XDG_CONFIG_HOME:-} ]] || die "XDG_CONFIG_HOME is unset"
mkdir -p "$XDG_DATA_HOME" "$XDG_CONFIG_HOME"
DATA=$(realpath "$XDG_DATA_HOME")
case "$DATA/" in "$REAL_HOME/.local/"*) die "XDG_DATA_HOME ($DATA) is under the real $REAL_HOME/.local" ;; esac
[[ $(realpath -m "$HOME") != "$REAL_HOME" ]] || die "HOME is the real home"
[[ -n ${DBUS_SESSION_BUS_ADDRESS:-} ]] || die "no session bus (use dbus-run-session)"
[[ $DBUS_SESSION_BUS_ADDRESS != "unix:path=${XDG_RUNTIME_DIR:-/run/user/$(id -u)}/bus" ]] \
    || die "this is the real session bus (use dbus-run-session)"

TRASH="$DATA/Trash/files"
WORK=$(mktemp -d "$DATA/skeuopear-delete-test.XXXXXX")
DAEMON_PID=""
FAKE_PID=""
FAILS=0
cleanup() {
    [[ -n $FAKE_PID ]] && kill "$FAKE_PID" 2>/dev/null
    [[ -n $DAEMON_PID ]] && kill "$DAEMON_PID" 2>/dev/null
    rm -rf "$WORK"
}
trap cleanup EXIT

now_ms() { echo $(( $(date +%s%N) / 1000000 )); }
count() { find "$1" -mindepth 1 -maxdepth 1 2>/dev/null | wc -l; }
check() { # name ok(0/1) detail
    if [[ $2 == 1 ]]; then echo "PASS $1 ($3)"; else echo "FAIL $1 ($3)"; FAILS=$((FAILS + 1)); fi
}
# wait_until TIMEOUT_MS COMMAND... -> prints elapsed ms, returns 0 if the command succeeded in time
wait_until() {
    local limit=$1 t0; shift; t0=$(now_ms)
    while (( $(now_ms) - t0 < limit )); do
        if "$@"; then echo $(( $(now_ms) - t0 )); return 0; fi
        sleep 0.05
    done
    echo "$limit"; return 1
}
make_files() { # dir
    mkdir -p "$1"
    for i in $(seq 1 3000); do printf 'file %d\n' "$i" > "$1/f$i.txt"; done
    dd if=/dev/zero of="$1/big.bin" bs=1M count=200 status=none
}
daemon_up() { kill -0 "$DAEMON_PID" 2>/dev/null && "$BIN" --status >/dev/null 2>&1; }
inactive() { "$BIN" --status 2>/dev/null | grep -q '^active=0'; }
src_empty() { [[ $(count "$SRC") -eq 0 ]]; }
in_trash() { [[ $(count "$TRASH") -ge $((TRASH_BEFORE + 3001)) ]]; }

# run_case MODE(--trash|--delete) SRC
run_case() {
    local mode=$1 name=${1#--} ms ok t0 t_client rc
    SRC=$2
    TRASH_BEFORE=$(count "$TRASH")
    # "Fake Dolphin": runs the client, records how long it blocked, then idles like a file manager.
    # exec keeps the PID, so the PID we kill is exactly the process this script started.
    bash -c 't0=$(date +%s%N); "$0" '"$mode"' -- "$1"/* >/dev/null 2>"$2.err"; rc=$?
             echo "$(( ($(date +%s%N) - t0) / 1000000 )) $rc" > "$2.tmp" && mv "$2.tmp" "$2"
             exec sleep 1000' "$BIN" "$SRC" "$WORK/client-$name" &
    FAKE_PID=$!
    t0=$(now_ms)
    wait_until 30000 test -s "$WORK/client-$name" >/dev/null
    kill "$FAKE_PID" 2>/dev/null; wait "$FAKE_PID" 2>/dev/null; FAKE_PID=""
    read -r t_client rc < "$WORK/client-$name" || { t_client=99999; rc=1; }
    check "$name: client returns < 500 ms" "$(( rc == 0 && t_client < 500 ))" "${t_client} ms, rc=$rc"

    ms=$(wait_until 120000 src_empty); ok=$?
    check "$name: source dir empty after fake Dolphin was killed" "$(( ok == 0 ))" "$(( $(now_ms) - t0 )) ms since request, $(count "$SRC") left"
    if [[ $mode == --trash ]]; then
        wait_until 120000 in_trash >/dev/null; ok=$?
        check "$name: 3001 items in throwaway Trash/files" "$(( ok == 0 ))" "$(( $(now_ms) - t0 )) ms since request, $(( $(count "$TRASH") - TRASH_BEFORE )) new"
    else
        check "$name: nothing went to the Trash" "$(( $(count "$TRASH") == TRASH_BEFORE ))" "$(( $(count "$TRASH") - TRASH_BEFORE )) new"
    fi
    ms=$(wait_until 10000 inactive); ok=$?
    check "$name: Status().active goes false" "$(( ok == 0 ))" "$("$BIN" --status 2>&1)"
    if kill -0 "$DAEMON_PID" 2>/dev/null; then check "$name: daemon still running" 1 "pid $DAEMON_PID"
    else wait "$DAEMON_PID"; check "$name: daemon still running" 0 "pid $DAEMON_PID exited with status $?"; fi
}

echo "work dir: $WORK  trash: $TRASH"
# D-Bus activation as installed (data/org.skeuopear.Delete.service), in the throwaway bus's own service folder
mkdir -p "$DATA/dbus-1/services"
printf '[D-BUS Service]\nName=org.skeuopear.Delete\nExec=%s --daemon\n' "$BIN" > "$DATA/dbus-1/services/org.skeuopear.Delete.service"
make_files "$WORK/src-trash"
make_files "$WORK/src-delete"

"$BIN" --daemon 2>"$WORK/daemon.log" &
DAEMON_PID=$!
wait_until 10000 daemon_up >/dev/null || { cat "$WORK/daemon.log" >&2; echo "FAIL daemon did not come up"; exit 1; }

run_case --trash "$WORK/src-trash"
run_case --delete "$WORK/src-delete"

kill "$DAEMON_PID" 2>/dev/null; wait "$DAEMON_PID" 2>/dev/null; DAEMON_PID=""
echo "--- daemon stderr:"; cat "$WORK/daemon.log"; echo "---"

# Idle exit (60 s in real life, shortened here).
SKEUOPEAR_DELETE_IDLE_MS=1000 "$BIN" --daemon 2>/dev/null &
DAEMON_PID=$!
gone() { ! kill -0 "$DAEMON_PID" 2>/dev/null; }
ms=$(wait_until 5000 gone); ok=$?
check "idle daemon quits by itself" "$(( ok == 0 ))" "${ms} ms with 1000 ms idle timeout"
[[ $ok == 0 ]] && DAEMON_PID=""

echo "Trash left in $DATA/Trash (throwaway)."
if (( FAILS == 0 )); then echo "ALL PASS"; else echo "$FAILS FAILED"; exit 1; fi
