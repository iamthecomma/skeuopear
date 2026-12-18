#!/bin/bash
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# MC2 nested check of the video-scrub rule (common/skeuopear_flick.h) for Mission Control, desktop swipe and the Launchpad
# pinch, + Mission Control start latency and frame-time trace. Gestures go through skeuopear_missioncontrol's replay seam
# into input()->pointer()->processSwipe/PinchGesture* (KWin's input path after libinput; libinput itself is not run).
# Run (after: repo script + new effects; before: PASSIVE=1, the INSTALLED script and spaces effect):
#   WHO=MC2 NOGS= SKEUOPEAR_MC_TEST=1 QT_PLUGIN_PATH=<mc prefix>:<spaces prefix>:/usr/lib64/qt6/plugins \
#   EFFECTS="skeuopear_missioncontrol skeuopear_spaces" SCRIPTS=skeuopear-overview-gesture \
#   CASES=<dir from scrub_cases.py> STEP3=<replay.py file> tests/motion/tools/nested.sh tests/missioncontrol/scrub.sh OUT
# Evidence: "C <case> expect=<x> got=<y>" lines + the effects' "TRACE" lines in kwin.log (tests/missioncontrol/scrub_report.py).
set -x
R=$(realpath "$T/../../.."); python3 "$R/tests/spaces/fake_macdock.py" "$OUT/calls.txt" & sleep 1
g() { gdbus call --session --dest org.kde.KWin --object-path "$1" --method "${@:2}"; }
mc() { g /SkeuopearMissionControl org.skeuopear.MissionControlTest.$1 "${@:2}"; }
ov() { mc state | grep -q "'active" && echo open || echo closed; }
desk() { $KW js "print('DESK='+(workspace.desktops.indexOf(workspace.currentDesktop)+1))" >/dev/null 2>&1; }  # -> "js: DESK=n" in kwin.log
echo "M- effects: mc=$(g /Effects org.kde.kwin.Effects.isEffectLoaded skeuopear_missioncontrol) spaces=$(g /Effects org.kde.kwin.Effects.isEffectLoaded skeuopear_spaces)"
$WIN one 560 380 & sleep 2; $WIN two 480 320 & sleep 3
g /VirtualDesktopManager org.freedesktop.DBus.Properties.Set org.kde.KWin.VirtualDesktopManager rows "<uint32 1>"
g /VirtualDesktopManager org.kde.KWin.VirtualDesktopManager.createDesktop 1 two; g /VirtualDesktopManager org.kde.KWin.VirtualDesktopManager.createDesktop 2 three
sleep 1; echo "M- desktops: $(g /VirtualDesktopManager org.freedesktop.DBus.Properties.Get org.kde.KWin.VirtualDesktopManager count) rows $(g /VirtualDesktopManager org.freedesktop.DBus.Properties.Get org.kde.KWin.VirtualDesktopManager rows) on $(desk)"
# warm: first Overview load (QML compile) by shortcut, open + close
for i in 1 2; do gdbus call --session --dest org.kde.kglobalaccel --object-path /component/kwin --method org.kde.kglobalaccel.Component.invokeShortcut Overview >/dev/null; sleep 2; done
# each case: "C <name> begin" ... decision lines ... "C <name> end"; judged by tests/missioncontrol/scrub_report.py
run() { local ms; [ "$1" = sw5 ] && { $KW js "workspace.currentDesktop = workspace.desktops[0]" >/dev/null 2>&1; sleep 1; }; ms=$(awk 'END{print int($1)}' "$CASES/$1.replay"); echo "C $1 begin"; echo "M-replay $1: $(mc replay "$CASES/$1.replay")"
        sleep $(( ms / 1000 + 2 )); echo "C $1 end overview=$(ov)"; desk; sleep 0.3; }
if [ -n "${VIDEO:-}" ]; then   # clip pass only (captures force repaints: never in the measuring pass)
  for name in $VIDEO; do ms=$(awk 'END{print int($1)}' "$CASES/$name.replay")
    ( $KW burst "$OUT/v-$name" $(( ms / 1000 + 2 )) ) 2>"$OUT/burst-$name.err" & bp=$!; sleep 0.3; run $name; wait $bp; done
  exit 0
fi
while read -r name expect what; do run $name; done < "$CASES/cases.txt"
# start latency on his own STEP 3 (34 recorded swipes, real timing): back to desktop 1, Overview closed
$KW js "workspace.currentDesktop = workspace.desktops[0]"; sleep 1; [ "$(ov)" = open ] && mc replay "$CASES/mcG.replay" && sleep 3
echo "C step3 begin overview=$(ov)"; mc replay "$STEP3"; sleep 42; echo "C step3 end overview=$(ov)"
true
