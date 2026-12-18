#!/bin/bash
# FILES1: STEPS for tests/motion/tools/nested.sh (NESTED KWin only, own bus + HOME). Real Dolphin, two windows on one
# folder; keys by fake input. Needs SHARE (dir prepended to XDG_DATA_DIRS: service menu, dolphinui.rc, notifyrc,
# D-Bus service -> BIN) and BIN (built skeuopear-delete). Verdicts in $OUT/result.txt, shots in $OUT.
#   SHARE=... BIN=... WHO=FILES1 tests/motion/tools/nested.sh shell/delete-helper/tests/dolphin_nested_steps.sh OUTDIR
H="$(dirname "$(realpath "$0")")"; REPO="$H/../../.."; I="python3 $REPO/tests/tiler/input.py"
R="$OUT/result.txt"; : > "$R"; say() { echo "$*" | tee -a "$R"; }
export XDG_DATA_DIRS="$SHARE:${XDG_DATA_DIRS:-/usr/local/share:/usr/share}" PATH="$(dirname "$BIN"):$PATH"
export PULSE_SERVER=unix:/nonexistent   # the sound fires (log line) but never reaches his speakers
"$BIN" --sound-watch 2> "$OUT/watch.log" &
D="$HOME/Work"; mkdir -p "$D/big"
echo a > "$D/a.txt"; echo b > "$D/b.txt"
python3 -c "import os,sys; [open(os.path.join(sys.argv[1], f'f{i:05d}'), 'w').write('x') for i in range(40000)]" "$D/big"
printf '[General]\nShowFullPath=true\n[DetailsMode]\nPreviewSize=16\n' > "$HOME/.config/dolphinrc"
dolphin --new-window "$D" > "$OUT/dolphin2.log" 2>&1 & sleep 4
dolphin --new-window --select "$D/a.txt" > "$OUT/dolphin1.log" 2>&1 & sleep 4
$KW js 'var ws = workspace.windowList().filter(w => w.resourceClass == "org.kde.dolphin"); for (var i = 0; i < ws.length; i++) ws[i].frameGeometry = {x: 20 + i * 640, y: 40, width: 610, height: 520}; print("DOLPHINS " + ws.length)' >/dev/null
sleep 1; $KW shot "$OUT/0-start.png"; say "dolphin windows: $(grep -o 'DOLPHINS [0-9]*' "$OUT/kwin.log" | tail -1)"
# 1. Del = Dolphin's own Move to Trash: no dialog, gone from the OTHER window at once
$I key 111; sleep 0.6; $KW shot "$OUT/1-del-0.6s.png"
say "after Del: a.txt on disk=$([ -e "$D/a.txt" ] && echo yes || echo no) in Trash=$(ls "$HOME/.local/share/Trash/files" 2>/dev/null | tr '\n' ' ')"
# 2. Undo (Ctrl+Z)
$I key 29 44; sleep 1.2; $KW shot "$OUT/2-undo.png"
say "after Ctrl+Z: a.txt on disk=$([ -e "$D/a.txt" ] && echo yes || echo no)"
# 3. Shift+Del on big/ (40000 files) = Delete Immediately… through the helper: one confirm, then background
$I key 48; $I key 23; $I key 34; sleep 1.2   # type-ahead "big" selects big/ in the active window
$I key 42 111; sleep 1.5; $KW shot "$OUT/3-confirm.png"
$KW js 'print("ACTIVE " + workspace.activeWindow.resourceClass + " | " + workspace.activeWindow.caption)' >/dev/null; sleep 0.3
say "confirm window: $(grep 'ACTIVE ' "$OUT/kwin.log" | tail -1 | sed 's/.*ACTIVE //')"
$I key 42 15; sleep 0.3; $I key 57; t0=$(date +%s.%N); sleep 0.4   # Shift+Tab to Delete (Cancel is the default), Space
$KW shot "$OUT/4-after-confirm.png"
say "0.4 s after confirm: big/ on disk=$([ -e "$D/big" ] && echo "yes ($(ls "$D/big" | wc -l) files left)" || echo no)"
# 4. quit every Dolphin window mid-delete; the helper must finish
$KW js 'workspace.windowList().filter(w => w.resourceClass == "org.kde.dolphin").forEach(w => w.closeWindow()); print("CLOSED")' >/dev/null
sleep 0.5; say "dolphin processes after close: $(pgrep -c -x -P $$ dolphin) ; big/ $([ -e "$D/big" ] && echo "still there ($(ls "$D/big" 2>/dev/null | wc -l) left)" || echo gone)"
for i in $(seq 60); do [ -e "$D/big" ] || break; sleep 0.5; done
say "end: big/ on disk=$([ -e "$D/big" ] && echo yes || echo no) after $(echo "$(date +%s.%N) - $t0" | bc) s"
say "helper log: $(grep 'skeuopear-delete:' "$OUT/kwin.log" | tr '\n' ' ')"
say "sound watcher: $(tr '\n' ' ' < "$OUT/watch.log")"
