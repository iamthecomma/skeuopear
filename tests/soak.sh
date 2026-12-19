#!/bin/bash
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# Nested soak (R2T, RUN 2 gate G4): a FRESH user's desktop under the image's defaults (KWin virtual output + plasmashell
# + the session units Dock / desktop icons / Spotlight, started as in nested_shell.sh), then for MINUTES (default 30) the
# same cycle again and again: open test windows (PySide6, plus Dolphin and Konsole in turns), maximise / restore, full
# screen / back, minimise / restore, switch desktops, tiler on/off per desktop (Meta+Shift+T over kglobalaccel) with 7
# windows (6 tiled + 1 floating), Launchpad open/close (Dock D-Bus), Spotlight open + query + close, close everything.
# Watched every cycle: each program still alive (KWin, plasmashell, Dock, desktop, Spotlight; a death = crash), RSS of
# each (mem.csv), windows left over after closing. At the end: script/effect errors in the KWin and plasmashell logs.
#   run as the test user inside the image:  soak.sh OUTDIR [MINUTES]
#   on a host (podman, one nested lease, inside the caller's heavy slice):
#     heavy-run bash -c 'lease.py nested take --who ID && podman --cgroup-manager=cgroupfs run --rm --init --pids-limit=8192 \
#       --device /dev/dri --group-add keep-groups \   # REQUIRED: without a render node KWin runs QPainter and its screenshot plugin
#                                                    # segfaults (RenderDevice::eglContext null, stock 6.8.4; GATE1 2026-12-18) \
#       --security-opt label=disable -v REPO:/repo:ro -v OUT:/out localhost/skeuopear-test:latest bash -c \
#       "python3 /repo/tests/fresh_user.py >/dev/null; mkdir -p /out/soak; chown skeutest /out/soak; \
#        runuser -u skeutest -- env HOME=/home/skeutest /repo/tests/soak.sh /out/soak 30"; lease.py nested give --who ID'
# Report: soak.txt (one line per cycle + verdict), mem.csv, kwin.log, plasmashell.log, unit logs, a few screenshots.
# Exit 1 = a program died, a script/effect error was logged, or windows were left over.
set -u
OUT=${1:?outdir}; MIN=${2:-30}; mkdir -p "$OUT"
export XDG_RUNTIME_DIR=$(mktemp -d); chmod 700 "$XDG_RUNTIME_DIR"
exec timeout -k 10 $(( MIN * 60 + 600 )) dbus-run-session -- bash -s "$OUT" "$MIN" <<'INNER'
OUT=$1; MIN=$2; SOCK=skeusoak-$$; fail=0; W=${SHELL_W:-1280}; H=${SHELL_H:-800}
unset DISPLAY XAUTHORITY
export SHELL=$(getent passwd "$(id -un)" | cut -d: -f7)   # a login sets it; Konsole's profile falls back to it
export XDG_CURRENT_DESKTOP=KDE XDG_SESSION_DESKTOP=KDE KDE_FULL_SESSION=true KDE_SESSION_VERSION=6 XDG_SESSION_TYPE=wayland
dbus-update-activation-environment WAYLAND_DISPLAY="$SOCK" XDG_CURRENT_DESKTOP=KDE XDG_SESSION_DESKTOP=KDE KDE_FULL_SESSION=true KDE_SESSION_VERSION=6 2>/dev/null
KWIN=/usr/libexec/skeuopear-test/kwin_wayland; [ -x "$KWIN" ] || KWIN=$(command -v kwin_wayland)
export QT_FORCE_STDERR_LOGGING=1 LP_NUM_THREADS=2
note() { echo "$(date +%H:%M:%S) $1" | tee -a "$OUT/soak.txt"; }
: > "$OUT/soak.txt"
# no Bluetooth daemon in a container: bluedevil's kded module would ask for org.bluez.obex ~60 times a second (see run.sh)
mkdir -p "$HOME/.config"; printf '[Module-bluedevil]\nautoload=false\n' >> "$HOME/.config/kded6rc"
# no PAM login in a container either: without pam_kwallet, kwalletd's "create a new wallet" wizard opens, takes focus
# and the cycle-1 full-screen window is no longer active (top bar + Dock stayed above it, R2T2). Same stand-in as
# tests/nested_shell.sh.
kwriteconfig6 --file kwalletrc --group Wallet --key Enabled false
QT_LOGGING_RULES="kwin_scripting.debug=true;js.debug=true;qml.debug=true" KWIN_EFFECTS_FORCE_ANIMATIONS=1 KWIN_WAYLAND_NO_PERMISSION_CHECKS=1 \
  "$KWIN" --virtual --width "$W" --height "$H" --no-lockscreen --socket "$SOCK" >"$OUT/kwin.log" 2>&1 &
KW=$!
for i in $(seq 60); do gdbus introspect --session --dest org.kde.KWin --object-path /KWin >/dev/null 2>&1 && break; sleep 0.5; done
gdbus introspect --session --dest org.kde.KWin --object-path /KWin >/dev/null 2>&1 || { note "FAIL KWin did not start"; exit 1; }
export WAYLAND_DISPLAY=$SOCK QT_QPA_PLATFORM=wayland
plasmashell --no-respawn >"$OUT/plasmashell.log" 2>&1 &
PS=$!
for i in $(seq 120); do grep -qs "org.kde.panel" "$HOME/.config/plasma-org.kde.plasma.desktop-appletsrc" && break; sleep 0.5; done
sleep 4
mkdir -p "$HOME"/{Desktop,Documents,Downloads}; for f in Notes.txt Report.pdf Photo.png; do : > "$HOME/$f"; done
declare -A PID
for u in skeuopear-dock skeuopear-desktop skeuopear-search; do
  f=/usr/lib/systemd/user/$u.service
  cond=$(sed -n 's/^ExecCondition=//p' "$f"); exe=$(sed -n 's/^ExecStart=//p' "$f")
  if $cond; then $exe >"$OUT/$u.log" 2>&1 & PID[$u]=$!; note "unit $u started (pid $!)"
  else note "FAIL unit $u: gate closed ($cond)"; fail=1; fi
done
PID[kwin]=$KW; PID[plasmashell]=$PS
sleep 6
# ---- helpers ----
js() {   # run a KWin script snippet (nested KWin only: this bus is private)
  local f; f=$(mktemp --suffix=.js); printf '%s\n' "$1" > "$f"; local n="soak$RANDOM$RANDOM"
  local id; id=$(gdbus call --session --dest org.kde.KWin --object-path /Scripting --method org.kde.kwin.Scripting.loadScript "$f" "$n" 2>/dev/null | tr -dc '0-9')
  [ -n "$id" ] && gdbus call --session --dest org.kde.KWin --object-path "/Scripting/Script$id" --method org.kde.kwin.Script.run >/dev/null 2>&1
  sleep 0.3; gdbus call --session --dest org.kde.KWin --object-path /Scripting --method org.kde.kwin.Scripting.unloadScript "$n" >/dev/null 2>&1
  rm -f "$f"
}
SOAKWIN='function soakWins(){ return workspace.windowList().filter(function(w){ return w.normalWindow && /^SOAK|dolphin|konsole/i.test((w.caption||"")+" "+(w.resourceClass||"")); }); }'
shortcut() { gdbus call --session --dest org.kde.kglobalaccel --object-path /component/kwin --method org.kde.kglobalaccel.Component.invokeShortcut "$1" >/dev/null 2>&1; }
lp() { gdbus call --session --dest org.skeuopear.macdock --object-path /Launchpad --method org.skeuopear.macdock.Launchpad.toggle >/dev/null 2>&1; }
spot() { gdbus call --session --dest org.skeuopear.Search --object-path /Search --method "org.skeuopear.Search.$1" ${2:+"$2"} >/dev/null 2>&1; }
shot() { timeout 20 spectacle -b -n -f -o "$OUT/$1" >>"$OUT/spectacle.log" 2>&1 || true; }
# RSS + swap (MB): under memory pressure pages move to swap and RSS alone would look like a fall
rss() { local p=$1; [ -r /proc/$p/status ] && awk '/^Vm(RSS|Swap)/{s+=$2} END{print int(s/1024)}' /proc/$p/status || echo 0; }
total_rss() { local s=0 f; for f in /proc/[0-9]*/status; do [ -O "$f" ] && s=$(( s + $(awk '/^Vm(RSS|Swap)/{t+=$2} END{print t+0}' "$f" 2>/dev/null || echo 0) )); done; echo $(( s / 1024 )); }
alive() { local bad=""; for k in "${!PID[@]}"; do kill -0 "${PID[$k]}" 2>/dev/null || bad+=" $k"; done; echo "$bad"; }
echo "cycle,secs,total_mb,kwin_mb,plasmashell_mb,dock_mb,desktop_mb,search_mb,windows_left" > "$OUT/mem.csv"
memrow() { echo "$1,$2,$(total_rss),$(rss "${PID[kwin]}"),$(rss "${PID[plasmashell]}"),$(rss "${PID[skeuopear-dock]:-0}"),$(rss "${PID[skeuopear-desktop]:-0}"),$(rss "${PID[skeuopear-search]:-0}"),$3" >> "$OUT/mem.csv"; }
countwins() {   # windows we opened that are still mapped (counted from our own children: no KWin round trip needed)
  local n=0; for p in "${APPS[@]:-}"; do [ -n "$p" ] && kill -0 "$p" 2>/dev/null && n=$((n+1)); done; echo $n; }
js 'workspace.createDesktop(1, "Two"); workspace.createDesktop(2, "Three");'
memrow 0 0 0
T0=$SECONDS; c=0; crashed=""; leftover_total=0
while [ $(( SECONDS - T0 )) -lt $(( MIN * 60 )) ]; do
  c=$((c+1)); APPS=(); d=$(( (c - 1) % 3 ))
  js "workspace.currentDesktop = workspace.desktops[$d];"; sleep 0.8
  tile=$(( c % 2 ))   # odd cycles: tiler on for this desktop, 7 windows (7th floats); even: floating, 4 windows
  [ $tile = 1 ] && { shortcut "Skeuopear Tiler: On/off for this desktop"; sleep 0.5; }
  n=$([ $tile = 1 ] && echo 7 || echo 4)
  for k in $(seq "$n"); do
    python3 /repo/tests/tiler/testwin.py "SOAK-$c-$k" 420 300 "#$(printf '%02x%02x%02x' $((k*30)) $((200-k*20)) $((c*7%255)))" >/dev/null 2>&1 & APPS+=($!)
    sleep 0.6
  done
  case $(( c % 3 )) in
    0) dolphin --new-window "$HOME" >>"$OUT/dolphin.log" 2>&1 & APPS+=($!) ;;
    1) konsole >>"$OUT/konsole.log" 2>&1 & APPS+=($!) ;;
  esac
  sleep 3
  [ $c -le 2 ] && shot "cycle$c-open.png"
  js "$SOAKWIN soakWins().forEach(function(w){ w.setMaximize(true, true); });"; sleep 1.5
  js "$SOAKWIN soakWins().forEach(function(w){ w.setMaximize(false, false); });"; sleep 1.5
  js "$SOAKWIN var a = soakWins(); if (a.length) { workspace.activeWindow = a[0]; a[0].fullScreen = true; }"; sleep 1.5
  [ $c -le 2 ] && shot "cycle$c-fullscreen.png"
  js "$SOAKWIN soakWins().forEach(function(w){ w.fullScreen = false; });"; sleep 1.2
  js "$SOAKWIN soakWins().slice(0, 2).forEach(function(w){ w.minimized = true; });"; sleep 1.2
  js "$SOAKWIN soakWins().forEach(function(w){ w.minimized = false; });"; sleep 1.2
  js "workspace.currentDesktop = workspace.desktops[$(( (d + 1) % 3 ))];"; sleep 1
  js "workspace.currentDesktop = workspace.desktops[$d];"; sleep 1
  lp; sleep 2; [ $c = 1 ] && shot "cycle1-launchpad.png"; lp; sleep 1.2
  spot Toggle; sleep 1; spot Query "Konsole"; sleep 1.5; [ $c = 1 ] && shot "cycle1-spotlight.png"; spot Toggle; sleep 1
  [ $tile = 1 ] && { shortcut "Skeuopear Tiler: On/off for this desktop"; sleep 0.5; }
  js "$SOAKWIN soakWins().forEach(function(w){ w.closeWindow(); });"; sleep 3
  left=$(countwins)
  for p in "${APPS[@]}"; do kill "$p" 2>/dev/null; done; sleep 0.5; for p in "${APPS[@]}"; do kill -9 "$p" 2>/dev/null; done
  wait "${APPS[@]}" 2>/dev/null
  leftover_total=$(( leftover_total + left ))
  memrow "$c" $(( SECONDS - T0 )) "$left"
  dead=$(alive)
  note "cycle $c desktop $((d+1)) tiler $([ $tile = 1 ] && echo on || echo off) windows $n(+app) left-open-after-close $left · dead:${dead:- none}"
  if [ -n "$dead" ]; then crashed+="$dead@cycle$c "; for k in $dead; do unset "PID[$k]"; done; fail=1; fi
  kill -0 "$KW" 2>/dev/null || { note "FAIL KWin died: soak stops"; break; }
done
shot end.png
pat='(TypeError|ReferenceError|SyntaxError|is not a function|is not defined|Error during|script error|Script error|qml: .*[Ee]rror|\.qml:[0-9]+:.*[Ee]rror|\.js:[0-9]+)'
grep -E "$pat" "$OUT/plasmashell.log" > "$OUT/plasmashell-errors.txt"
grep -E "$pat" "$OUT/kwin.log" | grep -v "/tmp/tmp\.[A-Za-z0-9]*\.js" > "$OUT/kwin-errors.txt"; grep -E "$pat" "$OUT/kwin.log" | grep "/tmp/tmp\.[A-Za-z0-9]*\.js" > "$OUT/driver-errors.txt"   # errors in our own driver snippets: kept apart
grep -i -E 'effect.*(fail|error)|(fail|error).*effect' "$OUT/kwin.log" > "$OUT/kwin-effect-errors.txt"
grep -h -i -E 'segmentation|core dumped|aborted|crash' "$OUT"/*.log > "$OUT/crash-lines.txt" 2>/dev/null
note "cycles $c in $(( SECONDS - T0 )) s · crashed:${crashed:- none} · windows left after close (sum): $leftover_total"
note "plasmashell script errors $(wc -l < "$OUT/plasmashell-errors.txt") · KWin script errors $(wc -l < "$OUT/kwin-errors.txt") · KWin effect errors $(wc -l < "$OUT/kwin-effect-errors.txt") · crash lines $(wc -l < "$OUT/crash-lines.txt")"
python3 - "$OUT/mem.csv" <<'PY' | tee -a "$OUT/soak.txt"
import csv, sys
r = list(csv.DictReader(open(sys.argv[1])))
if len(r) > 3:
    a, b = r[1], r[-1]   # row 1 = after the first full cycle (warm), not the bare desktop
    for k in ("total_mb", "kwin_mb", "plasmashell_mb", "dock_mb", "desktop_mb", "search_mb"):
        print(f"RAM {k}: after cycle 1 {a[k]} · end {b[k]} · delta {int(b[k]) - int(a[k]):+d} MB")
PY
[ -s "$OUT/plasmashell-errors.txt" ] || [ -s "$OUT/kwin-errors.txt" ] || [ -s "$OUT/kwin-effect-errors.txt" ] && fail=1
[ "$leftover_total" -gt 0 ] && fail=1
kill "${PID[@]}" 2>/dev/null; sleep 2; kill -9 "${PID[@]}" 2>/dev/null
note "result: $([ $fail = 0 ] && echo ok || echo FAIL)"
exit $fail
INNER
