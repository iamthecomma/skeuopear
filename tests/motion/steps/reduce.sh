#!/bin/bash
# MOTION1: Reduce Motion (skeuopearrc [Motion] ReduceMotion) — every effect with the switch off, then on, then off again.
#   run: QT_PLUGIN_PATH=<dir with kwin/effects/plugins/skeuopear_maximise.so> SLOW=3 \
#        EFFECTS="skeuopear_genie skeuopear_zoom skeuopear_maximise slide" tools/nested.sh steps/reduce.sh OUT
#   SYNC= path of motion-sync (default: the repo's image/rootfs copy). Bursts: OUT/<phase>-<what>/; log lines in kwin.log.
set -x
R="$(realpath "$T/../../..")"; SYNC=${SYNC:-$R/image/rootfs/usr/libexec/skeuopear/motion-sync}
mark() { echo "$(python3 -c 'import time; print(time.time())') $1" >> $OUT/marks.txt; }
sed -n '/^\[Colors:/,$p' /usr/share/color-schemes/BreezeDark.colors >> $HOME/.config/kdeglobals
cp "$R/kwin/data/xdg/kwinrc" "$OUT/xdg-kwinrc-ref"
konsole --separate -e bash -c "ls -C /usr/share | head -30; exec bash" > $OUT/konsole.log 2>&1 & sleep ${START:-6}
$WIN two 500 300 & sleep 3
J='const w = workspace.windowList().find(w => w.resourceClass == "org.kde.konsole"); '
B=${BURST:-1.6}
phase() { p=$1
  $KW loaded > $OUT/$p-loaded.txt
  $KW js "$J workspace.activeWindow = w; w.frameGeometry = {x: 240, y: 150, width: 640, height: 420};"; sleep 1.5
  $KW shot $OUT/$p-before.png
  mark $p-max;     ( sleep 0.3; $KW js "$J w.setMaximize(true, true);" ) & $KW burst $OUT/$p-max $B; sleep 0.5
  mark $p-restore; ( sleep 0.3; $KW js "$J w.setMaximize(false, false);" ) & $KW burst $OUT/$p-restore $B; sleep 0.5
  mark $p-min;     ( sleep 0.3; $KW js "$J w.minimized = true;" ) & $KW burst $OUT/$p-min $B; sleep 0.5
  mark $p-unmin;   ( sleep 0.3; $KW js "$J w.minimized = false; workspace.activeWindow = w;" ) & $KW burst $OUT/$p-unmin $B; sleep 0.5
  mark $p-fs;      ( sleep 0.3; $KW js "$J w.fullScreen = true;" ) & $KW burst $OUT/$p-fs $B; sleep 0.5
  mark $p-unfs;    ( sleep 0.3; $KW js "$J w.fullScreen = false;" ) & $KW burst $OUT/$p-unfs $B; sleep 0.5
  mark $p-tile;    ( sleep 0.3; $KW js "$J w.frameGeometry = {x: 0, y: 0, width: 640, height: 800};" ) & $KW burst $OUT/$p-tile $B; sleep 0.5
  $KW js "$J w.frameGeometry = {x: 240, y: 150, width: 640, height: 420};"; sleep 1.5
  mark $p-desk;    ( sleep 0.3; $KW js 'workspace.currentDesktop = workspace.desktops[1];' ) & $KW burst $OUT/$p-desk $B
  $KW js 'workspace.currentDesktop = workspace.desktops[0];'; sleep 2
  mark $p-open;    ( sleep 0.3; $WIN three 400 260 ) & $KW burst $OUT/$p-open $B; sleep 1
  for k in InScale OutScale Duration; do echo "$p scale $k=$(kreadconfig6 --file kwinrc --group Effect-scale --key $k)"; done >> $OUT/values.txt
}
phase off
kwriteconfig6 --notify --file skeuopearrc --group Motion --key ReduceMotion true; python3 -I "$SYNC" > $OUT/sync-on.log 2>&1; sleep 1
cp $HOME/.config/kwinrc $OUT/kwinrc-on
phase on
kwriteconfig6 --notify --file skeuopearrc --group Motion --key ReduceMotion false; python3 -I "$SYNC" > $OUT/sync-off.log 2>&1; sleep 1
cp $HOME/.config/kwinrc $OUT/kwinrc-off
phase back
mark end
