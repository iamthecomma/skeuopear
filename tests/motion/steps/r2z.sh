#!/bin/bash
# R2Z: maximise + restore on Dolphin and Konsole (real apps), bursts of every painted frame; marks.txt for perf.py.
#   run: QT_PLUGIN_PATH=<dir with kwin/effects/plugins/skeuopear_maximise.so> EFFECTS="skeuopear_zoom skeuopear_maximise" \
#        tools/nested.sh steps/r2z.sh OUT          (no plugin on the path / wrong KWin -> skeuopear_zoom's B')
set -x
mark() { echo "$(python3 -c 'import time; print(time.time())') $1" >> $OUT/marks.txt; }
$KW loaded
# Dark apps: kdeglobals names BreezeDark only; the colour groups must be there for the views (Dolphin's was white)
sed -n '/^\[Colors:/,$p' /usr/share/color-schemes/BreezeDark.colors >> $HOME/.config/kdeglobals
run() { # app-name resourceClass command...
  name=$1; cls=$2; shift 2
  "$@" > $OUT/$name.log 2>&1 & APP=$!; sleep ${START:-6}
  J="const w = workspace.windowList().find(w => w.resourceClass == \"$cls\"); workspace.activeWindow = w;"
  $KW js "$J w.frameGeometry = {x: 240, y: 150, width: 640, height: 420};"
  sleep 1.5; $KW shot $OUT/$name-before.png
  for i in 1 2; do
    mark $name-max$i; ( sleep 0.3; $KW js "$J w.setMaximize(true, true);" ) & $KW burst $OUT/$name-max$i ${BURST:-2}; sleep 0.8
    $KW shot $OUT/$name-max$i-end.png
    mark $name-restore$i; ( sleep 0.3; $KW js "$J w.setMaximize(false, false);" ) & $KW burst $OUT/$name-restore$i ${BURST:-2}; sleep 0.8
    $KW shot $OUT/$name-restore$i-end.png
  done
  mark $name-end
  kill $APP; sleep 1
}
[[ " ${APPS:-dolphin konsole} " == *" dolphin "* ]] && run dolphin org.kde.dolphin dolphin --new-window "$HOME"
[[ " ${APPS:-dolphin konsole} " == *" konsole "* ]] && run konsole org.kde.konsole konsole --separate -e bash -c "ls -C /usr/share | head -30; exec bash"
mark end
