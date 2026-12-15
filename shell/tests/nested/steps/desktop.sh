# R1I item 3: desktop icons + Quick Look (dark panel, no bar); same demo Desktop as spotlight-desktop.sh
B=$REPO/shell
python3 - "$APPHOME/Desktop" <<'PY'
import sys, os
from PIL import Image, ImageDraw
d = sys.argv[1]
im = Image.new("RGB", (1200, 800)); dr = ImageDraw.Draw(im)
for y in range(800): dr.line([(0, y), (1200, y)], fill=(30 + y // 8, 60 + y // 10, 110 + y // 9))
dr.ellipse((420, 220, 780, 580), fill=(235, 150, 70)); im.save(os.path.join(d, "Sunset.png"))
open(os.path.join(d, "Notes.txt"), "w").write("Skeuopear demo notes\n- desktop icons\n- Quick Look on Space\n")
os.makedirs(os.path.join(d, "Projects"), exist_ok=True)
PY
printf '[Desktop Entry]\nType=Application\nName=Firefox\nIcon=firefox\nExec=true\n' > "$XDG_DATA_HOME/applications/firefox-demo.desktop"
bg
dock --edge left --skin mountainlion
"$B/desktop/build/skeuopear-desktop" --dir "$APPHOME/Desktop" >>"$OUT/desktop.log" 2>&1 & NPIDS="$NPIDS $!"; sleep 8; shot desktop-icons
# Quick Look: the program's own test hook selects Sunset.png and opens the panel; grab the compositor while it shows
"$B/desktop/build/skeuopear-desktop" --dir "$APPHOME/Desktop" --select Sunset.png --shot "$OUT/ql-self.png" >>"$OUT/desktop-shot.log" 2>&1 & QLP=$!; NPIDS="$NPIDS $QLP"
for t in 1 2 3 4 5 6; do sleep 1.2; shot ql-$t; done; wait $QLP 2>/dev/null
