# R2D: a skin folder from outside the repo (src/skinoverlay.h): picked by --skin, recolours the slab, brings a Launchpad
# close box, renames an older install's Launchpad id in macdockrc once. Everything here is made by the test itself.
S=$(mktemp -d -p "$XDG_CACHE_HOME"); mkdir -p "$S/dock/art"
python3 -c "
from PIL import Image, ImageDraw; im=Image.new('RGBA',(52,52)); d=ImageDraw.Draw(im); d.ellipse((2,2,50,50),fill=(200,40,40,255)); im.save('$S/dock/art/x.png')"
cat > "$S/dock/dock.json" <<J
{"name": "testskin", "base": "skeuopear", "colors": {"slabTop": "#e03050a0", "slabMid": "#c03050a0", "slabBottom": "#a03050a0"},
 "art": {"closeBox": "art/x.png"}, "renamedIds": {"org.example.oldlaunchpad": "org.skeuopear.launchpad"}, "launchpadShare": "testskin/lp.conf"}
J
sed -i 's/^launchers=org.skeuopear.launchpad,/launchers=org.example.oldlaunchpad,/' "$XDG_CONFIG_HOME/macdockrc"
grep launchers "$XDG_CONFIG_HOME/macdockrc" > "$OUT/macdockrc-before.txt"
bg
SKEUOPEAR_SKIN=$S dock --edge left --skin testskin; shot testskin-left
grep launchers "$XDG_CONFIG_HOME/macdockrc" > "$OUT/macdockrc-after.txt"
undock
# Launchpad in jiggle mode: the skin folder's close box (a red disc) on every app
printf '{"steps":[{"after":3000,"do":"open"},{"after":1500,"do":"edit"}]}' > "$S/lp-test.json"
SKEUOPEAR_SKIN=$S MACDOCK_LAUNCHPAD_TEST="$S/lp-test.json" dock --edge left --skin testskin; sleep 4; shot testskin-launchpad-edit; undock
ls -la "$XDG_CONFIG_HOME/testskin/" > "$OUT/share.txt" 2>&1
grep -E "renamed|macdock-pos|warning|Error|error" "$OUT/macdock.log" | sort | uniq -c | sort -rn | head -40 > "$OUT/log-summary.txt"
