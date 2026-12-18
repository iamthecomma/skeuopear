# KEEP1: "Keep in Dock" wherever an app is right-clicked + a Launchpad tile dragged onto the Dock (a copy).
# Sourced by run.sh (nested KWin, fresh config). Part 1: Launchpad (real pointer drag; right-click menu).
# NESTED_PART=plasma (go.sh passes it on) adds Kickoff (plasmashell nested, top bar = Kickoff + the bridge) and Dolphin (the plugin).
pos() { grep "macdock-pos $1 " "$OUT/macdock.log" | tail -1 | awk '{print $4, $5}'; }
indock() { python3 "$HERE/db.py" org.skeuopear.macdock /Launchpad org.skeuopear.macdock.Launchpad.isInDock "$1" 2>&1 | tail -1; }
FD="python3 $REPO/tests/tools/fakedrag.py"; FC="python3 $REPO/tests/tools/fakeclick.py"; FT="python3 $REPO/tests/tools/faketype.py"
D=$XDG_DATA_HOME
mkdir -p "$D/plasma/plasmoids/org.kde.plasma.expandingiconstaskmanager" "$D/locale/en_US@skeuopear/LC_MESSAGES" \
         "$XDG_CACHE_HOME/plugins/kf6/kfileitemaction" "$APPHOME/Applications"
cp -r "$REPO/shell/dock/kickoff-bridge/metadata.json" "$REPO/shell/dock/kickoff-bridge/contents" \
      "$D/plasma/plasmoids/org.kde.plasma.expandingiconstaskmanager/"
cp "$REPO/shell/dock/build/libkicker.mo" "$D/locale/en_US@skeuopear/LC_MESSAGES/"
cp "$REPO/shell/dock/build/macdockfileitemaction.so" "$XDG_CACHE_HOME/plugins/kf6/kfileitemaction/"
for a in org.kde.kcharselect org.kde.filelight org.kde.kfind; do cp /usr/share/applications/$a.desktop "$APPHOME/Applications/"; done
bg
dock --edge left --skin skeuopear; sleep 3
shot 01-dock
if [ "${NESTED_PART:-launchpad}" = launchpad ]; then
# ---- 4. drag a Launchpad tile onto the Dock (real pointer): kept there, Launchpad's grid unchanged
lp; sleep 5; shot 02-lp-before
before=$(grep -a "launchpad-order" "$OUT/macdock.log" | tail -1 | sed 's/.*launchpad-order //')
echo "ORDER-BEFORE $before" >> "$OUT/steps.log"
launchers=$(grep launchers "$XDG_CONFIG_HOME/macdockrc")
# the first tile of page 0 that is an app not in the Dock
read -r ti tid tx ty <<<"$(grep -a 'launchpad-tile ' "$OUT/macdock.log" | sed 's/.*launchpad-tile //' | while read -r i k x y; do
  id=${k#a:applications:}; id=${id%.desktop}; case "$k" in a:*) case ",$launchers," in *",$id,"*|*"=$id,"*) ;; *) echo "$i $id $x $y"; break;; esac;; esac; done)"
read -r kx ky <<<"$(pos org.kde.konsole)"; read -r gx gy <<<"$(pos systemsettings)"
echo "DRAG tile $ti $tid at $tx $ty -> dock between konsole ($kx $ky) and systemsettings ($gx $gy); in dock before: $(indock "$tid")" >> "$OUT/steps.log"
FAKEDRAG_HOLD=2.5 $FD "$tx" "$ty" "$kx" "$(( (ky + gy) / 2 ))" 1400 >> "$OUT/steps.log" 2>&1 & DP=$!
sleep 2.6; shot 03-over-dock; wait $DP; sleep 1.5
shot 04-lp-after-drop
echo "IN-DOCK-AFTER $tid $(indock "$tid")" >> "$OUT/steps.log"
lp; sleep 2; lp; sleep 5; shot 05-lp-reopened
after=$(grep -a "launchpad-order" "$OUT/macdock.log" | tail -1 | sed 's/.*launchpad-order //')
echo "ORDER-AFTER $after" >> "$OUT/steps.log"
[ "$before" = "$after" ] && echo "ORDER identical" >> "$OUT/steps.log" || echo "ORDER CHANGED" >> "$OUT/steps.log"
# ---- 2. Launchpad right-click: Keep in Dock, then again to take it out. A tile of page 0 not in the Dock whose app has no
# actions of its own, so the menu is: Keep in Dock, Remove from Launchpad (DOWN RET = the first item)
launchers=$(grep launchers "$XDG_CONFIG_HOME/macdockrc")
read -r ci cid cx cy <<<"$(grep -a 'launchpad-tile ' "$OUT/macdock.log" | tail -8 | sed 's/.*launchpad-tile //' | while read -r i k x y; do
  id=${k#a:applications:}; id=${id%.desktop}; case "$k" in a:*) ;; *) continue;; esac
  case "$launchers," in *"$id,"*) continue;; esac
  f=$(for d in ${XDG_DATA_DIRS//:/ }; do [ -f "$d/applications/$id.desktop" ] && echo "$d/applications/$id.desktop" && break; done)
  [ -n "$f" ] && ! grep -q '^Actions=' "$f" && { echo "$i $id $x $y"; break; }; done)"
echo "MENU tile ${ci:-none} $cid at $cx $cy; in dock before: $(indock "$cid")" >> "$OUT/steps.log"
if [ -n "${cx:-}" ]; then
  $FC "$cx" "$cy" right >> "$OUT/steps.log" 2>&1; sleep 1.2; shot 06-lp-menu
  $FT DOWN RET >> "$OUT/steps.log" 2>&1; sleep 1.5; shot 07-lp-kept
  echo "IN-DOCK-AFTER-MENU $cid $(indock "$cid")" >> "$OUT/steps.log"
  $FC "$cx" "$cy" right >> "$OUT/steps.log" 2>&1; sleep 1.2; shot 08-lp-menu-again
  $FT DOWN RET >> "$OUT/steps.log" 2>&1; sleep 1.5; shot 09-lp-removed
  echo "IN-DOCK-AFTER-UNCHECK $cid $(indock "$cid")" >> "$OUT/steps.log"
fi
lp; sleep 1.5
# ---- 5. one icon per app: pins saved as installed .desktop PATHS (an older Dock's drop, his macdockrc had Firefox so)
# must meet their windows. Restart the Dock on such a config, open Firefox + KWrite (pinned by path) + Ark (not pinned).
undock
sed -i 's|^launchers=.*|launchers=org.skeuopear.launchpad,org.kde.dolphin,org.kde.konsole,systemsettings,/usr/share/applications/org.mozilla.firefox.desktop,/usr/share/applications/org.kde.kwrite.desktop|' "$XDG_CONFIG_HOME/macdockrc"
dock --edge left --skin skeuopear; sleep 2
echo "RC-AFTER-LOAD $(grep launchers "$XDG_CONFIG_HOME/macdockrc")" >> "$OUT/steps.log"
FFP=$(mktemp -d -p "$XDG_CACHE_HOME" ff.XXXX)
firefox --new-instance --no-remote --profile "$FFP" about:blank >> "$OUT/apps.log" 2>&1 & NPIDS="$NPIDS $!"
kwrite >> "$OUT/apps.log" 2>&1 & NPIDS="$NPIDS $!"
ark >> "$OUT/apps.log" 2>&1 & NPIDS="$NPIDS $!"
sleep 25; shot 15-apps-running
kjs 'for (const w of workspace.stackingOrder) if (w.normalWindow) print("APPWIN " + w.resourceClass + " " + w.desktopFileName)'
sleep 0.5; grep -a "APPWIN " "$OUT/kwin.log" | sort -u >> "$OUT/steps.log"
n0=$(grep -c "macdock-pos" "$OUT/macdock.log"); undock; dock --edge left --skin skeuopear; sleep 3; shot 16-dock-apps
tail -n +$((n0 + 1)) "$OUT/macdock.log" | grep -a "macdock-pos" | awk '{print $3}' > "$OUT/places.txt"
for a in org.mozilla.firefox org.kde.kwrite org.kde.ark; do echo "PLACES $a $(grep -cx "$a" "$OUT/places.txt")" >> "$OUT/steps.log"; done
echo "PLACES window:* $(grep -c '^window:' "$OUT/places.txt")  all: $(tr '\n' ' ' < "$OUT/places.txt")" >> "$OUT/steps.log"
fi
if [ "${NESTED_PART:-launchpad}" = plasma ]; then
# ---- 1. Kickoff: plasmashell with our catalog's language, a top bar = Kickoff + the bridge (+ spacer)
LANGUAGE=en_US@skeuopear:en_US plasmashell --no-respawn >> "$OUT/plasma.log" 2>&1 & PS=$!; NPIDS="$NPIDS $PS"
RC=$XDG_CONFIG_HOME/plasma-org.kde.plasma.desktop-appletsrc
for i in $(seq 120); do [ -s "$RC" ] && grep -q "org.kde.panel" "$RC" && break; sleep 0.5; done; sleep 8
js() { gdbus call --session --dest org.kde.plasmashell --object-path /PlasmaShell \
         --method org.kde.PlasmaShell.evaluateScript "$1" 2>&1 | sed -e "s/^('//" -e "s/',)$//" -e 's/\\n/\n/g'; }
js 'panels().forEach(function (p) { p.remove(); }); var bar = new Panel; bar.location = "top"; bar.height = 28;
    bar.addWidget("org.kde.plasma.kickoff"); bar.addWidget("org.kde.plasma.expandingiconstaskmanager");
    bar.addWidget("org.kde.plasma.panelspacer"); bar.addWidget("org.kde.plasma.digitalclock");
    var o = []; bar.widgets().forEach(function (w) { o.push(w.type); }); print(o.join(" "));' >> "$OUT/steps.log"
sleep 6; shot 10-bar 0 0 1200 120
$FC 14 14 >> "$OUT/steps.log" 2>&1; sleep 2.5; shot 11-kickoff-open
$FT kfind >> "$OUT/steps.log" 2>&1; sleep 2.5; shot 12-kickoff-search
$FT DOWN >> "$OUT/steps.log" 2>&1; sleep 0.8; $FT MENU >> "$OUT/steps.log" 2>&1; sleep 1.5; shot 13-kickoff-menu
echo "KICKOFF in dock before: kfind $(indock org.kde.kfind)" >> "$OUT/steps.log"
# the item's place: after kfind's own actions (none) and "Add to Desktop"/"Add to Favorites" (if shown), before Edit/Hide:
# try the 1st, 2nd, 3rd item (each a harmless add) until kfind is in the Dock
for n in 1 2 3; do
  [ "$n" -gt 1 ] && { $FC 14 14 >> "$OUT/steps.log" 2>&1; sleep 2; $FT kfind >> "$OUT/steps.log" 2>&1; sleep 2; $FT DOWN; sleep 0.6; $FT MENU; sleep 1.2; }
  keys=""; for _ in $(seq $n); do keys="$keys DOWN"; done
  $FT $keys >> "$OUT/steps.log" 2>&1; sleep 0.6; shot "13-kickoff-menu-item$n"; $FT RET >> "$OUT/steps.log" 2>&1; sleep 1.5
  r=$(indock org.kde.kfind); echo "KICKOFF item $n -> in dock: $r" >> "$OUT/steps.log"
  case "$r" in *true*|1) echo "KICKOFF-KEEP item $n" >> "$OUT/steps.log"; shot 13-kickoff-kept; break;; esac
  $FT ESC ESC ESC >> "$OUT/steps.log" 2>&1; sleep 1
done
# kept → the item is gone from the menu (kicker shows nothing when hasLauncher is true): shot it
$FC 14 14 >> "$OUT/steps.log" 2>&1; sleep 2; $FT kfind; sleep 2; $FT DOWN; sleep 0.6; $FT MENU; sleep 1.2; shot 13-kickoff-menu-after
$FT ESC ESC ESC >> "$OUT/steps.log" 2>&1; sleep 1
fi
# NESTED_PART="dolphin [DX DY]": Dolphin alone; DX DY = the menu item to click, from the right-click point (shot 17)
if [ "${NESTED_PART%% *}" = plasma ] || [ "${NESTED_PART%% *}" = dolphin ]; then
read -r _ MX MY <<<"${NESTED_PART:-}"
# ---- 3. Dolphin: the Applications folder (3 copied app entries), the plugin from our build
QT_PLUGIN_PATH=$XDG_CACHE_HOME/plugins dolphin --new-window "$APPHOME/Applications" >> "$OUT/dolphin.log" 2>&1 & NPIDS="$NPIDS $!"
sleep 8
kjs 'for (const w of workspace.stackingOrder) if ((w.resourceClass || "").indexOf("dolphin") >= 0) print("DOLPHIN " + Math.round(w.frameGeometry.x) + " " + Math.round(w.frameGeometry.y) + " " + Math.round(w.frameGeometry.width) + " " + Math.round(w.frameGeometry.height))'
sleep 0.5; grep -a "DOLPHIN " "$OUT/kwin.log" | tail -1 >> "$OUT/steps.log"
shot 14-dolphin
# right-click kcharselect's icon: the 2nd of 3 in the icon view, 1st row (Dolphin at DOLPHIN x y w h, logical px)
read -r _ dx dy _ _ <<<"$(grep -a "DOLPHIN " "$OUT/steps.log" | tail -1 | sed 's/.*DOLPHIN/DOLPHIN/')"
cx=$((dx + 343)); cy=$((dy + 111))
echo "DOLPHIN in dock before: kcharselect $(indock org.kde.kcharselect); right-click $cx $cy" >> "$OUT/steps.log"
$FC "$cx" "$cy" right >> "$OUT/steps.log" 2>&1; sleep 2; shot 17-dolphin-menu
if [ -n "${MX:-}" ]; then
  $FC $((cx + MX)) $((cy + MY)) >> "$OUT/steps.log" 2>&1; sleep 2
  echo "DOLPHIN after click: kcharselect $(indock org.kde.kcharselect)" >> "$OUT/steps.log"
  $FC "$cx" "$cy" right >> "$OUT/steps.log" 2>&1; sleep 2; shot 18-dolphin-menu-kept
  $FC $((cx + MX)) $((cy + MY)) >> "$OUT/steps.log" 2>&1; sleep 2
  echo "DOLPHIN after 2nd click (Remove): kcharselect $(indock org.kde.kcharselect)" >> "$OUT/steps.log"
fi
$FT ESC >> "$OUT/steps.log" 2>&1; sleep 1
fi
grep -a "kept in the Dock\|macdock-drop\|launchpad:" "$OUT/macdock.log" >> "$OUT/steps.log"
grep -E "warning|Error|error|qml" "$OUT/macdock.log" | sort | uniq -c | sort -rn | head -30 > "$OUT/log-summary.txt"
cp "$XDG_CONFIG_HOME/macdockrc" "$OUT/macdockrc" 2>/dev/null
