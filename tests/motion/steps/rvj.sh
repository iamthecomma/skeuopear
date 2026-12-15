#!/bin/bash
# RVJ: r2z's max/restore bursts (Dolphin, Konsole) + what R2Z did not exercise: a maximise reversed mid-animation
# (both ways), maximise from a quick-tiled window and back, and Firefox (client-side decoration, slow to redraw).
#   run: QT_PLUGIN_PATH=<plugins dir> EFFECTS="skeuopear_zoom skeuopear_maximise" tools/nested.sh steps/rvj.sh OUT
set -x
mark() { echo "$(python3 -c 'import time; print(time.time())') $1" >> $OUT/marks.txt; }
$KW loaded
sed -n '/^\[Colors:/,$p' /usr/share/color-schemes/BreezeDark.colors >> $HOME/.config/kdeglobals
act() { $KW js "const w = workspace.windowList().find(w => w.resourceClass == \"$CLS\"); workspace.activeWindow = w; $1"; }
step() { # name js [delay]
  mark $NAME-$1; ( sleep ${3:-0.3}; act "$2" ) & $KW burst $OUT/$NAME-$1 ${BURST:-2}; sleep 0.8; $KW shot $OUT/$NAME-$1-end.png
}
run() { # name resourceClass command...
  NAME=$1; CLS=$2; shift 2
  "$@" > $OUT/$NAME.log 2>&1 & APP=$!; sleep ${START:-6}
  act "w.frameGeometry = {x: 240, y: 150, width: 640, height: 420};"
  sleep 1.5; $KW shot $OUT/$NAME-before.png
  for i in 1 2; do step max$i 'w.setMaximize(true, true);'; step restore$i 'w.setMaximize(false, false);'; done
  if [ "${EXTRA:-1}" = 1 ]; then
    # reversal mid-way: restore 60 ms after maximise (and maximise 60 ms into a restore)
    mark $NAME-rev1; ( sleep 0.3; act 'w.setMaximize(true, true);'; sleep 0.06; act 'w.setMaximize(false, false);' ) & $KW burst $OUT/$NAME-rev1 ${BURST:-2}; sleep 0.8
    act 'w.setMaximize(true, true);'; sleep 1
    mark $NAME-rev2; ( sleep 0.3; act 'w.setMaximize(false, false);'; sleep 0.06; act 'w.setMaximize(true, true);' ) & $KW burst $OUT/$NAME-rev2 ${BURST:-2}; sleep 0.8
    act 'w.setMaximize(false, false);'; sleep 1
    act "w.frameGeometry = {x: 240, y: 150, width: 640, height: 420};"; sleep 1
    step tile 'workspace.slotWindowQuickTileLeft();'
    step tilemax 'w.setMaximize(true, true);'
    step tilerestore 'w.setMaximize(false, false);'
  fi
  mark $NAME-end
  kill $APP; sleep 1
}
A=" ${APPS:-dolphin konsole firefox} "
[[ $A == *" dolphin "* ]] && run dolphin org.kde.dolphin dolphin --new-window "$HOME"
[[ $A == *" konsole "* ]] && run konsole org.kde.konsole konsole --separate -e bash -c "ls -C /usr/share | head -30; exec bash"
if [[ $A == *" firefox "* ]]; then
  printf '<html><body style="background:#202124;color:#e8e8e8;font:20px sans-serif">%s</body></html>' \
    "$(for i in $(seq 40); do echo "<p>Skeuopear line $i: the quick brown fox jumps over the lazy dog</p>"; done)" > $OUT/ff.html
  mkdir -p $OUT/ffprof
  printf 'user_pref("browser.shell.checkDefaultBrowser", false);\nuser_pref("browser.aboutwelcome.enabled", false);\nuser_pref("datareporting.policy.dataSubmissionEnabled", false);\nuser_pref("browser.startup.homepage_override.mstone", "ignore");\nuser_pref("trailhead.firstrun.didSeeAboutWelcome", true);\n' > $OUT/ffprof/user.js
  START=15 run firefox firefox env MOZ_ENABLE_WAYLAND=1 firefox --no-remote --new-instance --profile $OUT/ffprof file://$OUT/ff.html
fi
mark end
