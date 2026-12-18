#!/bin/bash
# SPOT1: STEPS for tests/motion/tools/nested.sh (NESTED KWin only, own bus + HOME). Spotlight opens as just the field,
# grows in when results arrive, shrinks back when the query is cleared; Reduce Motion = no growth frames.
#   WHO=SPOT1 tests/motion/tools/nested.sh shell/spotlight/tests/grow_steps.sh OUTDIR    env BIN= (default: shell/spotlight/build)
# Output: OUTDIR/{1-empty,2-typed,3-cleared,4-reduce-typed}.png, bursts OUTDIR/grow*/ (frames.txt), result.txt.
H="$(dirname "$(realpath "$0")")"; REPO="$H/../../.."; I="python3 $REPO/tests/tiler/input.py"
BIN="${BIN:-$REPO/shell/spotlight/build/bin/skeuopear-search}"; R="$OUT/result.txt"; : > "$R"
toggle() { gdbus call --session -d org.skeuopear.Search -o /Search -m org.skeuopear.Search.Toggle >/dev/null; }
typeword() { for k in 37 24 49 31 24 38 18; do $I key $k; sleep 0.05; done; }   # k o n s o l e
clear() { $I key 29 30; sleep 0.1; $I key 14; }                                    # Ctrl+A, Backspace
"$BIN" > "$OUT/search.log" 2>&1 & SP=$!
for i in $(seq 40); do gdbus introspect --session -d org.skeuopear.Search -o /Search >/dev/null 2>&1 && break; sleep 0.25; done
sleep 1
toggle; sleep 1.2; $KW shot "$OUT/1-empty.png"; $I key 42; sleep 0.5   # warm-up key (Shift): the first fake key is slow
$KW burst "$OUT/grow" 2.5 & B=$!; sleep 0.15; typeword; wait $B
sleep 2.5; $KW shot "$OUT/2-typed.png"
$KW burst "$OUT/shrink" 0.8 & B=$!; sleep 0.15; clear; wait $B
sleep 0.5; $KW shot "$OUT/3-cleared.png"
toggle; sleep 0.5
mkdir -p "$HOME/.config"; printf '[Motion]\nReduceMotion=true\n' > "$HOME/.config/skeuopearrc"
toggle; sleep 1
$KW burst "$OUT/grow-reduce" 1.2 & B=$!; sleep 0.15; typeword; wait $B
sleep 2.5; $KW shot "$OUT/4-reduce-typed.png"
toggle; sleep 0.3
echo "done" >> "$R"; kill "$SP" 2>/dev/null   # only the pid this script started (S2)
