# BUGW3: C4 (Launchpad search click keeps the Dock), L11 (reorder slides), C6 (an app dragged in is kept), L7 (Trash)
stack() { kjs 'print("STACK " + workspace.stackingOrder.map(w => (w.resourceClass || "?") + ":" + (w.caption || "") + ":L" + w.layer + ":" + w.frameGeometry.width + "x" + w.frameGeometry.height).join(" | "))'; }
pos() { grep "macdock-pos $1 " "$OUT/macdock.log" | tail -1 | awk '{print $4, $5}'; }
APP=org.kde.ark
FD="python3 $REPO/tests/tools/fakedrag.py"
bg
dock --edge left --skin skeuopear; sleep 4
shot 01-dock
# ---- C4: open Launchpad, click its search field (logical 725,51), the Dock must stay on top
lp; sleep 3; shot 02-lp-open; echo "STEP lp-open" >> "$OUT/kwin.log"; stack
python3 "$REPO/tests/tools/fakeclick.py" 725 51; sleep 1.5; shot 03-lp-search-clicked; echo "STEP search-clicked" >> "$OUT/kwin.log"; stack
python3 "$REPO/tests/tools/fakeclick.py" 760 51; sleep 1.5; shot 04-lp-search-clicked2; stack
lp; sleep 1.5
# ---- L11: drag Dolphin two places down, frames while the others slide
read -r dx dy <<<"$(pos org.kde.dolphin)"; read -r kx ky <<<"$(pos org.kde.konsole)"
echo "L11 dolphin $dx $dy konsole $kx $ky" >> "$OUT/steps.log"
python3 "$HERE/kw.py" burst "$OUT/reorder" 2.0 & BP=$!
$FD "$dx" "$dy" "$dx" "$((ky + 4))" 700 >> "$OUT/steps.log" 2>&1
wait $BP; sleep 1; shot 05-reordered
# ---- C6: drag an app (not in the Dock) from a Kickoff-like source onto the Dock, between Konsole and the next
python3 "$HERE/dragsource.py" /usr/share/applications/$APP.desktop >> "$OUT/steps.log" 2>&1 & NPIDS="$NPIDS $!"; sleep 4
kjs 'for (const w of workspace.stackingOrder) if (w.caption === "dragsource") print("SRC " + Math.round(w.frameGeometry.x + w.frameGeometry.width / 2) + " " + Math.round(w.frameGeometry.y + w.frameGeometry.height / 2))'
sleep 0.5; read -r sx sy <<<"$(grep -a "SRC " "$OUT/kwin.log" | tail -1 | sed 's/.*SRC //')"
read -r kx ky <<<"$(pos org.kde.konsole)"; read -r gx gy <<<"$(pos systemsettings)"
echo "C6 src $sx $sy konsole $kx $ky next $gx $gy" >> "$OUT/steps.log"
$FD "$sx" "$sy" "$kx" "$(( (ky + gy) / 2 ))" 1200 >> "$OUT/steps.log" 2>&1
sleep 2; shot 06-dropped
# ---- C7 Dock side: "Keep in Dock" over D-Bus (for Kickoff/KRunner/Spotlight menus)
python3 "$HERE/db.py" org.skeuopear.macdock /Launchpad org.skeuopear.macdock.Launchpad.keepInDock org.kde.spectacle true >> "$OUT/steps.log" 2>&1
sleep 1.5; shot 07-kept-dbus
python3 "$HERE/db.py" org.skeuopear.macdock /Launchpad org.skeuopear.macdock.Launchpad.isInDock org.kde.spectacle >> "$OUT/steps.log" 2>&1
grep -a "STACK\|STEP" "$OUT/kwin.log" > "$OUT/stack.txt"
grep -E "kept in the Dock|warning|Error|error|qml" "$OUT/macdock.log" | sort | uniq -c | sort -rn | head -30 > "$OUT/log-summary.txt"
cp "$cfg/config/macdockrc" "$OUT/macdockrc" 2>/dev/null
