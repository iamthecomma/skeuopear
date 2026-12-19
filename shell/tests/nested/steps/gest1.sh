# GEST1: Mac Features' Mission Control popup (Trackpad page) in the nested KWin: a real click opens it, DOWN/UP + RET picks
# four/three fingers; skeuopearrc [Gestures] MissionControlFingers follows (rc.log), then a gesture replay is up to
# tests/missioncontrol (MC1 already proves the readers: MissionControlFingers=4 -> 3-finger swipes ignored).
FX=$REPO/shell/features/build/bin/skeuopear-features
FC="python3 $REPO/tests/tools/fakeclick.py"; FT="python3 $REPO/tests/tools/faketype.py"
RC=$XDG_CONFIG_HOME/skeuopearrc
rcdump() { echo "== $1" >> "$OUT/rc.log"; grep -A4 '^\[Gestures\]' "$RC" >> "$OUT/rc.log" 2>/dev/null || echo "(no [Gestures])" >> "$OUT/rc.log"; }
fpos() { grep "features-pos $1 " "$OUT/features.log" | tail -1 | awk -v ox="$FOX" -v oy="$FOY" '{print $3 + ox, $4 + oy}'; }
fclick() { local p; p=$(fpos "$1"); [ -z "$p" ] && { echo "NO POS $1" >> "$OUT/steps.log"; return 1; }; $FC $p >> "$OUT/steps.log" 2>&1; sleep "${2:-1.2}"; }
bg
SKEUOPEAR_FEATURES_DUMP=1 "$FX" --section trackpad >> "$OUT/features.log" 2>&1 & NPIDS="$NPIDS $!"; sleep 5
kjs 'for (const w of workspace.stackingOrder) if (w.caption.indexOf("Mac Features") >= 0) { w.frameGeometry = {x: 320, y: 140, width: w.frameGeometry.width, height: w.frameGeometry.height}; }'
sleep 1
kjs 'for (const w of workspace.stackingOrder) if (w.caption.indexOf("Mac Features") >= 0) print("FXGEO " + Math.round(w.clientGeometry.x) + " " + Math.round(w.clientGeometry.y))'
sleep 0.5; read -r FOX FOY <<<"$(grep -a "FXGEO " "$OUT/kwin.log" | tail -1 | sed 's/.*FXGEO //')"
echo "features client origin $FOX $FOY" >> "$OUT/steps.log"
rcdump start; shot 01-trackpad-three
fclick Gestures/MissionControlFingers 1; shot 02-popup-open; $FT DOWN RET >> "$OUT/steps.log" 2>&1; sleep 1
rcdump after-four; shot 03-four
fclick Gestures/MissionControlFingers 1; $FT UP RET >> "$OUT/steps.log" 2>&1; sleep 1
rcdump after-three; shot 04-three-again
# someone else writes the key (Dock menu / kwriteconfig6 --notify): the popup follows live
kwriteconfig6 --file skeuopearrc --group Gestures --key MissionControlFingers --notify 4; sleep 1.5; rcdump external-four; shot 05-external-four
grep "skeuopear-features: skeuopearrc" "$OUT/features.log" >> "$OUT/steps.log"
