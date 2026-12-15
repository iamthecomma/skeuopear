# tiler: default-off
# R2K (review 2, R2-7t): off by default · on per desktop · 1-6 grid (5th/6th halve the bottom quarters) · 7th floats on top
# · on/off + layout per desktop survive a KWin restart (saved in $XDG_CONFIG_HOME/skeuopear-tilerrc).
D=$K/dump.sh; I="python3 $K/input.py"; S="python3 $K/kw.py shot"
C=("#4aa3ff" "#ff8a3d" "#7ad36b" "#e05f9a" "#f2d04b" "#9b7bff" "#3fd0c9")
waitlog() { for t in $(seq 60); do sleep 0.25; grep -q "$1" "$KWIN_LOG" && return 0; done; echo "TIMEOUT waiting for: $1" >> "$KWIN_LOG"; return 1; }
echo "== default: off (W1 opens floating)" >> $KWIN_LOG
python3 $K/testwin.py W1 500 380 "${C[0]}" &
sleep 3; bash $D off-1; $S $OUT/r2k-0-off.png
echo "== desktop 1 ON (Meta+Shift+T)" >> $KWIN_LOG; $I key 125 42 20
waitlog "relayout.* n=1 "; sleep 0.8; bash $D on-1; $S $OUT/r2k-1.png
for i in 2 3 4 5 6 7; do
  echo "== open W$i" >> $KWIN_LOG
  python3 $K/testwin.py W$i 500 380 "${C[$i-1]}" &
  if [ $i -le 6 ]; then waitlog "relayout.* n=$i "; else waitlog "full (6 tiled): W7"; fi
  sleep 1.0; bash $D n$i; $S $OUT/r2k-$i.png
done
echo "== desktop 2: create, switch, ON, next layout x1 (dwindle), 2 windows" >> $KWIN_LOG
python3 $K/kw.py js 'workspace.createDesktop(1, "Two"); workspace.createDesktop(2, "Three"); workspace.currentDesktop = workspace.desktops[1]; print("DESK now " + workspace.currentDesktop.name + " ids " + workspace.desktops.map(function(d){return d.id;}).join(","));'
sleep 0.5; $I key 125 42 20; sleep 0.5; $I key 125 42 38; sleep 0.5
python3 $K/testwin.py V1 500 380 "#4aa3ff" & waitlog "relayout.*dwindle n=1 "
python3 $K/testwin.py V2 500 380 "#ff8a3d" & waitlog "relayout.*dwindle n=2 "
sleep 0.8; bash $D d2; $S $OUT/r2k-d2.png
echo "== saved file" >> $KWIN_LOG; cat "$XDG_CONFIG_HOME/skeuopear-tilerrc" >> $KWIN_LOG 2>&1
cp "$XDG_CONFIG_HOME/skeuopear-tilerrc" $OUT/skeuopear-tilerrc-before 2>/dev/null
grep -A3 '^\[Desktops\]' "$XDG_CONFIG_HOME/kwinrc" >> $KWIN_LOG
# ---- KWin restart (our own nested KWin only; clients die with it) ----
echo "== RESTART KWin" >> $KWIN_LOG
kill $KWIN_PID; for t in $(seq 40); do kill -0 $KWIN_PID 2>/dev/null || break; sleep 0.1; done
for p in $(jobs -p); do kill $p 2>/dev/null; done; sleep 0.5
export KWIN_LOG=$OUT/kwin-2.log
QT_LOGGING_RULES="kwin_scripting.debug=true;js.debug=true;qml.debug=true;kwin_core.debug=false" QT_FORCE_STDERR_LOGGING=1 KWIN_WAYLAND_NO_PERMISSION_CHECKS=1 kwin_wayland --virtual --width 1440 --height 900 \
  --socket "$SOCK" --no-lockscreen >"$KWIN_LOG" 2>&1 &
K2=$!
for i in $(seq 100); do [ -S "$XDG_RUNTIME_DIR/$SOCK" ] && break; sleep 0.1; done; sleep 2
python3 $K/kw.py js 'print("DESK after restart " + workspace.currentDesktop.name + " ids " + workspace.desktops.map(function(d){return d.id;}).join(","));'
python3 $K/kw.py js 'workspace.currentDesktop = workspace.desktops[0];'; sleep 0.5
echo "== d1 after restart: 3 windows, must tile (saved ON, grid)" >> $KWIN_LOG
for i in 1 2 3; do python3 $K/testwin.py W$i 500 380 "${C[$i-1]}" & waitlog "relayout.* n=$i "; done
sleep 1; bash $D r-d1; $S $OUT/r2k-restart-d1.png
python3 $K/kw.py js 'workspace.currentDesktop = workspace.desktops[1];'; sleep 0.5
echo "== d2 after restart: 3 windows, must tile dwindle" >> $KWIN_LOG
for i in 1 2 3; do python3 $K/testwin.py V$i 500 380 "${C[$i+2]}" & waitlog "relayout.*dwindle n=$i "; done
sleep 1; bash $D r-d2; $S $OUT/r2k-restart-d2.png
python3 $K/kw.py js 'workspace.currentDesktop = workspace.desktops[2];'; sleep 0.5
echo "== d3 after restart: never switched on, must float" >> $KWIN_LOG
python3 $K/testwin.py X1 500 380 "#f2d04b" & sleep 3
bash $D r-d3; $S $OUT/r2k-restart-d3.png
for p in $(jobs -p); do kill $p 2>/dev/null; done
kill $K2 2>/dev/null; sleep 0.5; kill -9 $K2 2>/dev/null
cat "$KWIN_LOG" >> $OUT/kwin.log
