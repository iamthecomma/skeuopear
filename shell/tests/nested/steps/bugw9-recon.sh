# BUGW9 recon: plasmashell (Folder View desktop) + Dock, where do the icons sit?
python3 - "$APPHOME/Desktop" <<'PY'
import sys, os
d = sys.argv[1]
for n in ("Axiom Transportes", "Projects", "Photos"): os.makedirs(os.path.join(d, n), exist_ok=True)
open(os.path.join(d, "Notes.txt"), "w").write("notes\n")
PY
printf 'XDG_DESKTOP_DIR="%s/Desktop"\n' "$APPHOME" > "$XDG_CONFIG_HOME/user-dirs.dirs"
plasmashell --no-respawn >> "$OUT/plasma.log" 2>&1 & NPIDS="$NPIDS $!"; sleep 20
shot 00-plasma
dock --edge left --skin skeuopear; sleep 2
shot 01-plasma-dock
kjs 'print("STACK " + workspace.stackingOrder.map(w => (w.resourceClass || "?") + ":" + (w.caption || "") + ":L" + w.layer + ":" + w.frameGeometry.x + "," + w.frameGeometry.y + "," + w.frameGeometry.width + "x" + w.frameGeometry.height).join(" | "))'
grep -a STACK "$OUT/kwin.log" > "$OUT/stack.txt"
