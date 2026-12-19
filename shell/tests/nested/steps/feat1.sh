# FEAT1: Mac Features (layout C) in the nested KWin: every page, each switch flipped by a real click, its effect where
# one can be seen here (window corners, Dock side, Dock menu, experiments' effects loaded, the key sample), the Dock's
# own menu (Position on Screen) and the Mac-style gap when an app is dragged onto the Dock. Writes only the nested config.
FX=$REPO/shell/features/build/bin/skeuopear-features
LIBEXEC=$REPO/image/rootfs/usr/libexec/skeuopear
FD="python3 $REPO/tests/tools/fakedrag.py"; FC="python3 $REPO/tests/tools/fakeclick.py"
RC=$XDG_CONFIG_HOME/skeuopearrc
pos() { grep "macdock-pos $1 " "$OUT/macdock.log" | tail -1 | awk '{print $4, $5}'; }
fpos() { grep "features-pos $1 " "$OUT/features.log" | tail -1 | awk -v ox="$FOX" -v oy="$FOY" '{print $3 + ox, $4 + oy}'; }
fclick() { local p; p=$(fpos "$1"); [ -z "$p" ] && { echo "NO POS $1" >> "$OUT/steps.log"; return 1; }; $FC $p ${2:-} >> "$OUT/steps.log" 2>&1; sleep "${3:-1.2}"; }
section() { fclick "section:$1" "" 1.5; }
rcdump() { echo "== $1" >> "$OUT/rc.log"; cat "$RC" >> "$OUT/rc.log" 2>/dev/null; }
sync_fx() { MOTION_SYNC_NO_DBUS=0 "$LIBEXEC/experiments-sync" >> "$OUT/steps.log" 2>&1; "$LIBEXEC/motion-sync" >> "$OUT/steps.log" 2>&1; }  # = skeuopear-motion.path
# the Dock menu's "Mac Features…" needs the program's .desktop in KService
cp "$REPO/shell/features/data/org.skeuopear.features.desktop" "$XDG_DATA_HOME/applications/"; kbuildsycoca6 >/dev/null 2>&1
bg
dock --skin skeuopear; sleep 3
shot 01-dock-left
# ---- Mac Features: start it, place it, read where its client area is
SKEUOPEAR_FEATURES_DUMP=1 "$FX" >> "$OUT/features.log" 2>&1 & NPIDS="$NPIDS $!"; sleep 5
kjs 'for (const w of workspace.stackingOrder) if (w.caption.indexOf("Mac Features") >= 0) { w.frameGeometry = {x: 320, y: 140, width: w.frameGeometry.width, height: w.frameGeometry.height}; }'
sleep 1
kjs 'for (const w of workspace.stackingOrder) if (w.caption.indexOf("Mac Features") >= 0) print("FXGEO " + Math.round(w.clientGeometry.x) + " " + Math.round(w.clientGeometry.y) + " " + Math.round(w.frameGeometry.width) + " " + Math.round(w.frameGeometry.height))'
sleep 0.5; read -r FOX FOY FW FH <<<"$(grep -a "FXGEO " "$OUT/kwin.log" | tail -1 | sed 's/.*FXGEO //')"
echo "features client origin $FOX $FOY frame ${FW}x$FH" >> "$OUT/steps.log"
shot 02-status
# ---- Keyboard: Mac keys off then on (the sample menu follows)
section keyboard; shot 03-keyboard-mac
fclick Keys/MacKeys; rcdump mackeys-off; shot 04-keyboard-pc
fclick Keys/MacKeys; rcdump mackeys-on
# ---- Scrolling, Trackpad: flip each, then back
section scrolling; fclick Scrolling/Momentum; rcdump momentum-off; shot 05-scrolling-momentum-off
fclick Scrolling/Momentum; fclick Input/WheelNeedsFocus; rcdump wheel-off; fclick Input/WheelNeedsFocus
# GEST1: Mission Control popup (click opens it on the current item; DOWN/UP + RET picks four/three fingers)
FT="python3 $REPO/tests/tools/faketype.py"
section trackpad; fclick Gestures/MissionControlFingers "" 1; shot 06a-trackpad-mc-popup; $FT DOWN RET >> "$OUT/steps.log" 2>&1; sleep 0.8
for k in PinchLaunchpad SpacesRubberBand; do fclick Gestures/$k "" 0.6; done
rcdump trackpad-off; shot 06-trackpad-off
fclick Gestures/MissionControlFingers "" 1; $FT UP RET >> "$OUT/steps.log" 2>&1; sleep 0.8
for k in PinchLaunchpad SpacesRubberBand; do fclick Gestures/$k "" 0.6; done; rcdump trackpad-on
# ---- Windows: corners to 12 px (top) and 0 (bottom), live on every window; Reduce Motion on/off
section windows; shot 07-windows
# drag each handle (it starts at the recipe's 4 px: min + 4/24 of the groove): top to the middle (12), bottom to 0
read -r ax ay <<<"$(fpos Frame/TopCornerRadius:min)"; read -r bx by <<<"$(fpos Frame/TopCornerRadius:max)"
$FD "$(( ax + (bx - ax) * 4 / 24 ))" "$ay" "$(( ax + (bx - ax) / 2 ))" "$ay" 600 >> "$OUT/steps.log" 2>&1
read -r ax ay <<<"$(fpos Frame/BottomCornerRadius:min)"; read -r bx by <<<"$(fpos Frame/BottomCornerRadius:max)"
$FD "$(( ax + (bx - ax) * 4 / 24 ))" "$ay" "$((ax - 20))" "$ay" 600 >> "$OUT/steps.log" 2>&1
sleep 1.5; rcdump corners; shot 08-corners-12-0
shot 08b-corner-zoom $((FOX - 12)) $((FOY - 40)) 120 80
fclick Motion/ReduceMotion; sync_fx; rcdump reduce-on; cp "$XDG_CONFIG_HOME/kwinrc" "$OUT/kwinrc.reduce-on" 2>/dev/null
shot 09-reduce-on; fclick Motion/ReduceMotion; sync_fx; rcdump reduce-off
# ---- Dock: Right then Left, the Dock moves live
section dock; shot 10-dock-page
fclick Dock/Position/right "" 3; rcdump dock-right; shot 11-dock-right
fclick Dock/Position/left "" 3; shot 12-dock-left-again
# ---- the Dock's own menu: right click on the divider (between the apps and the Downloads stack)
read -r sx sy <<<"$(pos stack)"; echo "stack $sx $sy" >> "$OUT/steps.log"
$FC "$sx" "$((sy - 29))" right >> "$OUT/steps.log" 2>&1; sleep 1.5; shot 13-dock-menu
kjs 'for (const w of workspace.stackingOrder) if (w.popupWindow) print("MENU " + Math.round(w.frameGeometry.x) + " " + Math.round(w.frameGeometry.y) + " " + Math.round(w.frameGeometry.width) + " " + Math.round(w.frameGeometry.height))'
sleep 0.5; read -r mx my mw mh <<<"$(grep -a "MENU " "$OUT/kwin.log" | tail -1 | sed 's/.*MENU //')"
echo "menu $mx $my $mw $mh" >> "$OUT/steps.log"
if [ -n "${mx:-}" ]; then
  $FC "$((mx + mw / 2))" "$((my + 14))" >> "$OUT/steps.log" 2>&1; sleep 1.2; shot 14-dock-submenu
  kjs 'for (const w of workspace.stackingOrder) if (w.popupWindow) print("MENU2 " + Math.round(w.frameGeometry.x) + " " + Math.round(w.frameGeometry.y) + " " + Math.round(w.frameGeometry.width) + " " + Math.round(w.frameGeometry.height))'
  sleep 0.5; read -r nx ny nw nh <<<"$(grep -a "MENU2 " "$OUT/kwin.log" | tail -1 | sed 's/.*MENU2 //')"
  echo "submenu $nx $ny $nw $nh" >> "$OUT/steps.log"
  # Right = the submenu's 2nd row
  $FC "$((nx + nw / 2))" "$((ny + nh * 3 / 4))" >> "$OUT/steps.log" 2>&1; sleep 3
fi
rcdump dock-menu-right; shot 15-dock-right-from-menu
section dock; shot 16-features-follows-dock-menu
fclick Dock/Position/left "" 3
# ---- Experiments: both on, effects loaded; the sheet shows on "Back to Defaults"'s question
section experiments; shot 17-experiments
fclick Experiments/FoldClose; fclick Experiments/SheetDialogs; sync_fx; rcdump experiments-on
cp "$XDG_CONFIG_HOME/kwinrc" "$OUT/kwinrc.experiments-on" 2>/dev/null
python3 "$HERE/kw.py" loaded > "$OUT/effects-loaded.txt" 2>&1
kwrite >> "$OUT/kwrite.log" 2>&1 & KW=$!; NPIDS="$NPIDS $KW"; sleep 4
kjs 'for (const w of workspace.stackingOrder) if (w.resourceClass === "kwrite") { w.frameGeometry = {x: 700, y: 300, width: 520, height: 360}; }'; sleep 1
python3 "$HERE/kw.py" burst "$OUT/fold" 1.2 & BP=$!; sleep 0.1
kjs 'for (const w of workspace.stackingOrder) if (w.resourceClass === "kwrite") w.closeWindow();'
wait $BP
python3 "$HERE/kw.py" burst "$OUT/sheet" 1.5 & BP=$!; sleep 0.1
fclick defaults "" 0.2; wait $BP; sleep 0.5; shot 18-defaults-sheet
kjs 'for (const w of workspace.stackingOrder) if (w.modal) print("MODAL " + Math.round(w.frameGeometry.x) + " " + Math.round(w.frameGeometry.y) + " " + Math.round(w.frameGeometry.width) + " " + Math.round(w.frameGeometry.height))'
sleep 0.5; read -r qx qy qw qh <<<"$(grep -a "MODAL " "$OUT/kwin.log" | tail -1 | sed 's/.*MODAL //')"
echo "modal $qx $qy $qw $qh" >> "$OUT/steps.log"
# Yes = the left of the two buttons at the dialog's bottom right
[ -n "${qx:-}" ] && { $FC "$((qx + qw - 55))" "$((qy + qh - 23))" >> "$OUT/steps.log" 2>&1; sleep 1.5; }
sync_fx; rcdump after-defaults; python3 "$HERE/kw.py" loaded > "$OUT/effects-after-defaults.txt" 2>&1
section windows; shot 19-after-defaults
# ---- Dock: an app dragged in from elsewhere opens a gap where it will land (hold 2.5 s, shot mid-drag)
APP=org.kde.ark
python3 "$HERE/dragsource.py" /usr/share/applications/$APP.desktop >> "$OUT/steps.log" 2>&1 & NPIDS="$NPIDS $!"; sleep 4
kjs 'for (const w of workspace.stackingOrder) if (w.caption === "dragsource") print("SRC " + Math.round(w.frameGeometry.x + w.frameGeometry.width / 2) + " " + Math.round(w.frameGeometry.y + w.frameGeometry.height / 2))'
sleep 0.5; read -r sx sy <<<"$(grep -a "SRC " "$OUT/kwin.log" | tail -1 | sed 's/.*SRC //')"
read -r kx ky <<<"$(pos org.kde.konsole)"; read -r gx gy <<<"$(pos systemsettings)"
echo "gap src $sx $sy konsole $kx $ky next $gx $gy" >> "$OUT/steps.log"
FAKEDRAG_HOLD=3 $FD "$sx" "$sy" "$kx" "$(( (ky + gy) / 2 ))" 1000 >> "$OUT/steps.log" 2>&1 & DP=$!
sleep 2.6; shot 20-gap-open; python3 "$HERE/kw.py" burst "$OUT/gap" 1.0
wait $DP; sleep 2; shot 21-dropped
grep -E "warning|Error|error|qml" "$OUT/macdock.log" | sort | uniq -c | sort -rn | head -30 > "$OUT/log-summary.txt"
grep -E "warning|Error|error" "$OUT/features.log" | sort | uniq -c | sort -rn | head -30 >> "$OUT/log-summary.txt"
cp "$XDG_CONFIG_HOME/macdockrc" "$OUT/macdockrc" 2>/dev/null
