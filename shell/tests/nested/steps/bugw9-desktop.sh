# BUGW9 L14: desktop icons under the Dock's 609 px surface: Folder View (his account) and skeuopear-desktop, clicked,
# selected and dragged with the Dock running, before and after a Launchpad open/close.
# Coordinates come from the person running the test after looking at the first shot of each phase:
# the script waits (<= 240 s) for $OUT/coordsA.sh / coordsC.sh (sets I1X I1Y I2X I2Y I3X I3Y).
stack() { kjs 'print("STACK " + workspace.stackingOrder.map(w => (w.resourceClass || "?") + ":" + (w.caption || "") + ":L" + w.layer + ":" + w.frameGeometry.x + "," + w.frameGeometry.y + "," + w.frameGeometry.width + "x" + w.frameGeometry.height).join(" | "))'; }
click() { echo "CLICK $*" >> "$OUT/steps.log"; python3 "$REPO/tests/tools/fakeclick.py" "$1" "$2" >> "$OUT/steps.log" 2>&1; sleep 1; }
drag() { echo "DRAG $*" >> "$OUT/steps.log"; python3 "$REPO/tests/tools/fakedrag.py" "$1" "$2" "$3" "$4" 900 >> "$OUT/steps.log" 2>&1; sleep 1.5; }
waitfor() { for _ in $(seq 240); do [ -e "$OUT/$1" ] && break; sleep 1; done; . "$OUT/$1"; }
python3 - "$APPHOME/Desktop" <<'PY'
import sys, os
d = sys.argv[1]
for n in ("Axiom Transportes", "Projects", "Photos"): os.makedirs(os.path.join(d, n), exist_ok=True)
open(os.path.join(d, "Notes.txt"), "w").write("notes\n")
PY
printf 'XDG_DESKTOP_DIR="%s/Desktop"\n' "$APPHOME" > "$XDG_CONFIG_HOME/user-dirs.dirs"
RC=$XDG_CONFIG_HOME/plasma-org.kde.plasma.desktop-appletsrc
# first start writes the layout (Skeuopear: plain desktop); switch the desktop to Folder View as on his account
plasmashell --no-respawn >> "$OUT/plasma.log" 2>&1 & PS=$!; sleep 15; kill $PS; wait $PS 2>/dev/null; sleep 1
sed -i 's/^plugin=org.kde.desktopcontainment$/plugin=org.kde.plasma.folder/' "$RC"; grep -c "org.kde.plasma.folder" "$RC" >> "$OUT/steps.log"
plasmashell --no-respawn >> "$OUT/plasma.log" 2>&1 & PS=$!; NPIDS="$NPIDS $PS"; sleep 15
dock --edge left --skin skeuopear; sleep 2
# ---- A: his installed image (before DUP1): skeuopear-desktop ALSO runs over Folder View
"$REPO/shell/desktop/build/skeuopear-desktop" --dir "$APPHOME/Desktop" >> "$OUT/desktop.log" 2>&1 & SD=$!; NPIDS="$NPIDS $SD"; sleep 6
shot A0-folder-dock-sdesktop; stack
waitfor coordsA.sh
click $I1X $I1Y; shot A1-click-icon1
drag $I2X $I2Y 330 520; shot A2-drag-icon2
# ---- B: run2 (DUP1: skeuopear-desktop does not run while Folder View is the desktop), Dock running
kill $SD; wait $SD 2>/dev/null; sleep 1; click 900 600
click $I1X $I1Y; shot B1-click-icon1
drag $I2X $I2Y 330 520; shot B2-drag-icon2
lp; sleep 2.5; shot B3-lp-open; lp; sleep 2.5; stack
click $I3X $I3Y; shot B4-after-lp-click-icon3
drag $I3X $I3Y 450 330; shot B5-after-lp-drag-icon3
click 250 700; drag 120 650 400 800; shot B6-after-lp-rubberband
# ---- C: Skeuopear desktop (plain containment + skeuopear-desktop), Dock running
kill $PS; wait $PS 2>/dev/null; sleep 1
sed -i 's/^plugin=org.kde.plasma.folder$/plugin=org.kde.desktopcontainment/' "$RC"
plasmashell --no-respawn >> "$OUT/plasma.log" 2>&1 & PS=$!; NPIDS="$NPIDS $PS"; sleep 15
"$REPO/shell/desktop/build/skeuopear-desktop" --dir "$APPHOME/Desktop" >> "$OUT/desktop.log" 2>&1 & SD=$!; NPIDS="$NPIDS $SD"; sleep 6
shot C0-sdesktop; stack
waitfor coordsC.sh
drag $I1X $I1Y 300 400; shot C1-drag-icon1-left
click 700 700; click 300 400; shot C2-click-icon1-left
lp; sleep 2.5; lp; sleep 2.5
click 700 700; click 300 400; shot C3-after-lp-click
drag 300 400 200 620; shot C4-after-lp-drag
grep -a STACK "$OUT/kwin.log" > "$OUT/stack.txt"
