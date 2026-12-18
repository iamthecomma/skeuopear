#!/bin/bash
# SPACES2 nested check: skeuopear_spaces rubber band at the ends (C++ effect, test seam /SkeuopearSpaces).
# Run (effect built by tests/devbuild/local.sh spaces into $B):
#   WHO=SPACES2 NOGS= DESKTOPS=2 EFFECTS="slide skeuopear_spaces" SKEUOPEAR_SPACES_TEST=1 \
#     QT_PLUGIN_PATH=$B/spaces/prefix/lib64/qt6/plugins tests/motion/tools/nested.sh tests/spaces/rubber.sh OUT
# Evidence: "R<n>" lines (effect state + current desktop) in kwin.log + screenshots r<n>.png. The nested KWin has no
# touchpad: the seam calls the same onProgress/onRelease the gesture callbacks call (KWin's recognizer is not tested).
set -x
sp() { gdbus call --session --dest org.kde.KWin --object-path /SkeuopearSpaces --method org.skeuopear.SpacesTest.$1 "${@:2}"; }
st() { echo "$1 $(sp state) $($KW js "print('desk='+workspace.currentDesktop.name+' n='+workspace.desktops.length)" 2>&1 | tail -1)"; sleep 0.3; }
$WIN one 600 400 & sleep 3
st R0-start; $KW shot $OUT/r0.png
# A: first desktop, fingers right = toward the left, where there is no desktop -> pulled right
for p in 0.1 0.2 0.3 0.4 0.5; do sp testProgress false $p >/dev/null; sleep 0.03; done
st R1-first-fingers-right-0.5; $KW shot $OUT/r1.png
sp testRelease >/dev/null; $KW burst $OUT/b1 0.6; st R2-released; $KW shot $OUT/r2.png
# B: first desktop, fingers left = a desktop exists -> KWin's switch, effect stays out
for p in 0.1 0.3 0.5; do sp testProgress true $p >/dev/null; sleep 0.03; done
st R3-first-fingers-left-is-kwins; sp testRelease >/dev/null; sleep 0.3
# C: last desktop, fingers left -> pulled left; full progress = 0.147 screen
$KW js "workspace.currentDesktop = workspace.desktops[workspace.desktops.length-1]"; sleep 1.5
$WIN two 500 300 & sleep 3
for p in 0.2 0.6 1.0; do sp testProgress true $p >/dev/null; sleep 0.03; done
st R4-last-fingers-left-1.0; $KW shot $OUT/r4.png
sp testRelease >/dev/null; sleep 0.6; st R5-released; $KW shot $OUT/r5.png
# D: switch off in skeuopearrc -> ignored
printf '[Gestures]\nSpacesRubberBand=false\n' > $HOME/.config/skeuopearrc
sp testProgress true 0.5 >/dev/null; st R6-switch-off; sp testRelease >/dev/null; rm $HOME/.config/skeuopearrc
sp testProgress true 0.5 >/dev/null; st R7-switch-back-on; sp testRelease >/dev/null; sleep 0.6
[ -n "${MORE:-}" ] && . "$MORE"
true
