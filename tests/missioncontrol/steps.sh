#!/bin/bash
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# MC1 nested check: skeuopear_missioncontrol (3-finger Overview following the fingers). Recorded libinput swipes go through
# the effect's seam into input()->pointer()->processSwipeGesture* = KWin's input path after libinput (filters, gesture
# recogniser, every registered gesture: ours, KWin's 3-finger desktop rows, the script). libinput itself is not run.
# Run (effect built by tests/devbuild/local.sh missioncontrol into $B; replay files by tests/missioncontrol/replay.py):
#   WHO=MC1 NOGS= SKEUOPEAR_MC_TEST=1 QT_PLUGIN_PATH=$B/missioncontrol/prefix/lib64/qt6/plugins:/usr/lib64/qt6/plugins \
#   EFFECTS=skeuopear_missioncontrol MODE=func REPLAY=step3.replay tests/motion/tools/nested.sh tests/missioncontrol/steps.sh OUT
#   MODE=video REPLAY=clip.replay SLOW=8 SKEUOPEAR_MC_TIMESCALE=8 [SKEUOPEAR_MC_TEST_PASSIVE=1 SCRIPT_DIR=<old script>] ...
# Evidence: "M<n>" lines in kwin.log (Overview states over the seam), the effect's own log lines, video frames.
set -x
R=$(realpath "$T/../../.."); D=$HOME/.local/share/kwin/scripts; mkdir -p "$D"
cp -r "${SCRIPT_DIR:-$R/kwin/scripts/skeuopear-overview-gesture}" "$D/skeuopear-overview-gesture"
g() { gdbus call --session --dest org.kde.KWin --object-path "$1" --method "${@:2}"; }
mc() { g /SkeuopearMissionControl org.skeuopear.MissionControlTest.$1 "${@:2}"; }
st() { echo "$1 $(mc state) active=$(g /Effects org.freedesktop.DBus.Properties.Get org.kde.kwin.Effects activeEffects | tr -d '\n ')"; }
id=$(g /Scripting org.kde.kwin.Scripting.loadDeclarativeScript "$D/skeuopear-overview-gesture/contents/ui/main.qml" skeuopear-overview-gesture | tr -dc 0-9)
g /Scripting/Script$id org.kde.kwin.Script.run; sleep 1
echo "M- effect loaded: $(g /Effects org.kde.kwin.Effects.isEffectLoaded skeuopear_missioncontrol) overview: $(g /Effects org.kde.kwin.Effects.isEffectLoaded overview)"
$WIN one 560 380 & sleep 2; $WIN two 480 320 & sleep 3
st M0-start; $KW shot $OUT/m0.png
rp() { echo "M-replay $1: $(mc replay "$1")"; }
# back to the desktop between cases: reload KWin's Overview effect (its states start inactive)
reset() { g /Effects org.kde.kwin.Effects.unloadEffect overview >/dev/null; sleep 0.5; g /Effects org.kde.kwin.Effects.loadEffect overview >/dev/null; sleep 1; st "$1"; }
rows() { g /VirtualDesktopManager org.freedesktop.DBus.Properties.Set org.kde.KWin.VirtualDesktopManager rows "<uint32 $1>"; sleep 1
         echo "M-rows $(g /VirtualDesktopManager org.freedesktop.DBus.Properties.Get org.kde.KWin.VirtualDesktopManager rows)"; }
# F0: first Overview load takes long in software render: open + close once by shortcut so F1 is not timed on it
gdbus call --session --dest org.kde.kglobalaccel --object-path /component/kwin --method org.kde.kglobalaccel.Component.invokeShortcut Overview >/dev/null; sleep ${WARM:-2}
gdbus call --session --dest org.kde.kglobalaccel --object-path /component/kwin --method org.kde.kglobalaccel.Component.invokeShortcut Overview >/dev/null; sleep ${WARM:-2}; st M0-warm
if [ "${MODE:-func}" = video ]; then
  ( $KW burst $OUT/v "${BURST:-60}" ) 2>$OUT/burst.err & bp=$!
  sleep 1.5; date +%s.%N > $OUT/replay.t0; rp "$REPLAY"; wait $bp; st M9-end
  exit 0
fi
# F1: his whole STEP 3 (34 swipes, 38.7 s, real timing)
rp "$REPLAY"; for i in $(seq 1 42); do sleep 1; st "M1-t$i"; done
# F2: one up+down pair (his swipes 2,3) with MissionControlFingers=4 -> ours and the script step aside; KWin's 4-finger
#     gesture does not take 3 fingers -> nothing opens
reset M2-reset
printf '[Gestures]\nMissionControlFingers=4\n' > $HOME/.config/skeuopearrc
rp "$PAIR"; sleep 0.25; st M2-fingers4-mid; sleep 2.5; st M2-fingers4-end
# F3: old switch only (no MissionControlFingers): ThreeFingerOverview=false -> 4 -> aside too
reset M3-reset
printf '[Gestures]\nThreeFingerOverview=false\n' > $HOME/.config/skeuopearrc
rp "$PAIR"; sleep 0.25; st M3-old-switch-off-mid; sleep 2.5; st M3-old-switch-off-end
rm -f $HOME/.config/skeuopearrc
# F4: desktops in 2 rows -> KWin's own 3-finger up/down = row switch; ours steps aside
reset M4-reset; rows 2
rp "$PAIR"; sleep 0.3; $KW js "print('desk-mid='+workspace.currentDesktop.name)" 2>&1 | tail -1; sleep 2.2; st M4-rows2-end; $KW js "print('desk='+workspace.currentDesktop.name)" 2>&1 | tail -1
rows 1; $KW js "workspace.currentDesktop = workspace.desktops[0]"; sleep 1; reset M5-reset
# F5: a sideways 3-finger swipe (Spaces) never reaches ours (KWin locks the axis)
python3 - > $OUT/side.replay <<'PY'
print("0 SB 3 0 0"); [print(f"{8*i} SU 3 -24 1.5") for i in range(1, 13)]; print("104 SE 3 0 0")
PY
rp $OUT/side.replay; sleep 2; st M5-sideways-end; $KW js "print('desk='+workspace.currentDesktop.name)" 2>&1 | tail -1
# F6: made-up slow half swipe + reversal (replay.py --synthetic): both must spring back
reset M6-reset; rp "$SYNTH"; sleep 0.75; st M6-slow-half-resting; sleep 3; st M6-end
true
