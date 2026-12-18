# PERF2: Kickoff + bar popup open latency and Kickoff scroll frame times in a nested plasmashell (Skeuopear defaults from
# /etc/xdg: theme, look-and-feel). Sourced by run.sh. Open latency = trigger (epoch ms just before the D-Bus call) ->
# KWin windowAdded of the popup (its first committed frame). Scroll = plasmashell Qt Quick render-loop frame log while
# fakescroll.py replays a 125 Hz touchpad flick. N opens per target (first = cold, Loader/first creation).
N=${PERF_N:-6}; FT="python3 $REPO/tests/tools/faketype.py"; FS="python3 $REPO/tests/tools/fakescroll.py"
# PERF_NOBLUR=1: the theme with plasmarc [BlurBehindEffect]/[ContrastEffect] enabled=false, overlaid via XDG_DATA_HOME
if [ -n "${PERF_NOBLUR:-}" ]; then
  mkdir -p "$XDG_DATA_HOME/plasma/desktoptheme"; cp -r /usr/share/plasma/desktoptheme/Skeuopear "$XDG_DATA_HOME/plasma/desktoptheme/"
  sed -i '/^\[ContrastEffect\]/,/^\[/ s/^enabled=true/enabled=false/; /^\[BlurBehindEffect\]/,$ s/^enabled=true/enabled=false/' \
    "$XDG_DATA_HOME/plasma/desktoptheme/Skeuopear/plasmarc"; cat "$XDG_DATA_HOME/plasma/desktoptheme/Skeuopear/plasmarc" >> "$OUT/steps.log"
fi
cat > "$OUT/watch.js" <<'JS'
function d(w){return w.resourceClass+" | "+w.caption+" | "+Math.round(w.x)+" "+Math.round(w.y)+" "+Math.round(w.width)+" "+Math.round(w.height);}
workspace.windowAdded.connect(function(w){print("PERF2-ADD "+Date.now()+" "+d(w));});
workspace.windowRemoved.connect(function(w){print("PERF2-DEL "+Date.now()+" "+w.resourceClass);});
JS
sid=$(gdbus call --session --dest org.kde.KWin --object-path /Scripting --method org.kde.kwin.Scripting.loadScript "$OUT/watch.js" perf2watch | tr -dc 0-9)
gdbus call --session --dest org.kde.KWin --object-path /Scripting/Script$sid --method org.kde.kwin.Script.run >/dev/null
QT_LOGGING_RULES="qt.scenegraph.time.renderloop.debug=true;js.debug=true" QT_MESSAGE_PATTERN='%{time hh:mm:ss.zzz} %{category} %{message}' \
  plasmashell --no-respawn >> "$OUT/plasma.log" 2>&1 & PS=$!; NPIDS="$NPIDS $PS"
RC=$XDG_CONFIG_HOME/plasma-org.kde.plasma.desktop-appletsrc
for i in $(seq 120); do [ -s "$RC" ] && grep -q "org.kde.panel" "$RC" && break; sleep 0.5; done; sleep 8
js() { gdbus call --session --dest org.kde.plasmashell --object-path /PlasmaShell \
         --method org.kde.PlasmaShell.evaluateScript "$1" 2>&1 | sed -e "s/^('//" -e "s/',)$//" -e 's/\\n/\n/g'; }
# a bar like his (top, our clock, the tray) + the tray's popups as panel widgets so each gets a global shortcut
js 'panels().forEach(function (p) { p.remove(); }); var bar = new Panel; bar.location = "top"; bar.height = 28;
    var k = ["org.kde.plasma.kickoff","org.kde.plasma.panelspacer","org.kde.plasma.battery","org.kde.plasma.networkmanagement",
             "org.kde.plasma.volume","org.kde.plasma.notifications","org.kde.plasma.systemtray","org.skeuopear.clock"];
    var keys = ["Meta+F1","","Ctrl+Alt+Shift+F2","Ctrl+Alt+Shift+F3","Ctrl+Alt+Shift+F4","Ctrl+Alt+Shift+F5","Ctrl+Alt+Shift+F6","Ctrl+Alt+Shift+F7"];
    for (var i = 0; i < k.length; i++) { var w = bar.addWidget(k[i]); if (keys[i]) w.globalShortcut = keys[i]; print(k[i] + " id=" + w.id); }' > "$OUT/bar.txt"
cat "$OUT/bar.txt" >> "$OUT/steps.log"; sleep 6; shot 01-bar 0 0 2560 120
# PERF3: PERF_RESTART=1 restarts plasmashell so the bar is loaded at startup like a real login. libplasma (6.8
# appletquickitem.cpp) preloads fullRepresentation only on the containment's uiReadyChanged, i.e. for applets that exist
# at startup; widgets added by script afterwards (above) are never preloaded, so without a restart "cold" = no preload.
# PERF_POLICY sets PLASMA_PRELOAD_POLICY (none|aggressive; unset = libplasma default Adaptive). PERF_SETTLE s to wait
# after the bar maps (preload delays are 1-5 s at weight 50, 0 s for Kickoff). RSS = VmRSS of plasmashell.
rss() { awk '/^VmRSS/{print $2}' /proc/$PS/status 2>/dev/null; }
echo "PERF3-RSS script-bar $(rss)" >> "$OUT/steps.log"
if [ -n "${PERF_RESTART:-}" ]; then
  for i in $(seq 40); do grep -q "org.kde.plasma.networkmanagement" "$RC" && grep -q "org.skeuopear.clock" "$RC" && break; sleep 0.5; done
  kill "$PS"; for i in $(seq 100); do kill -0 "$PS" 2>/dev/null || break; sleep 0.1; done
  echo "PERF3-RC $(grep -c '^plugin=' "$RC") plugins" >> "$OUT/steps.log"; sleep 1
  t0=$(date +%s%3N); echo "PERF3-START $t0 policy=${PERF_POLICY:-default}" >> "$OUT/steps.log"
  if [ -n "${PERF_POLICY:-}" ]; then export PLASMA_PRELOAD_POLICY=$PERF_POLICY; fi
  QT_LOGGING_RULES="qt.scenegraph.time.renderloop.debug=true;js.debug=true;kf.plasma.quick.debug=true" QT_MESSAGE_PATTERN='%{time hh:mm:ss.zzz} %{category} %{message}' \
    plasmashell --no-respawn >> "$OUT/plasma.log" 2>&1 & PS=$!; NPIDS="$NPIDS $PS"
  unset PLASMA_PRELOAD_POLICY
  for i in $(seq 300); do a=$(grep -a -o "PERF2-ADD .*" "$KWIN_LOG" | grep -i plasmashell | awk -v t="$t0" '$2>=t && $(NF-1)>1000 && $NF<60 {print $2; exit}'); [ -n "$a" ] && break; sleep 0.1; done
  [ -n "$a" ] && echo "PERF3-BAR-MAPPED $((a - t0)) ms after start" >> "$OUT/steps.log"
  for s in 2 4 6 8 10 15; do sleep $(( s == 2 ? 2 : (s == 15 ? 5 : 2) )); echo "PERF3-RSS t+${s}s $(rss)" >> "$OUT/steps.log"; done
  sleep "${PERF_SETTLE:-0}"; shot 01b-bar-restarted 0 0 2560 120
fi
gdbus call --session --dest org.kde.kglobalaccel --object-path /component/plasmashell --method org.kde.kglobalaccel.Component.shortcutNames > "$OUT/shortcuts.txt" 2>&1
inv() { gdbus call --session --dest org.kde.kglobalaccel --object-path /component/plasmashell --method org.kde.kglobalaccel.Component.invokeShortcut "$1" >/dev/null 2>&1; }
open_close() {  # name action
  for n in $(seq "$N"); do
    echo "PERF2-TRIG $(date +%s%3N) $1 $n" >> "$OUT/steps.log"; inv "$2"; sleep 1.6
    [ "$n" = 1 ] && shot "02-$1"
    inv "$2"; sleep 1.2
  done; }
FC="python3 $REPO/tests/tools/fakeclick.py"
# compositor cost: GPU render-engine ns (DRM fdinfo, one count per drm-client-id) + CPU ticks of the nested kwin / plasmashell
cost() { for p in "$KWIN_PID" "$PS"; do
    g=$(for f in /proc/$p/fdinfo/*; do awk '/^drm-client-id/{c=$2} /^drm-engine-render/{r=$2} END{if(c!="")print c, r}' "$f" 2>/dev/null; done | sort -u | awk '{s+=$2} END{print s+0}')
    c=$(awk '{print $14+$15}' /proc/$p/stat); printf '%s gpu_ns=%s cpu_ticks=%s ' "$p" "$g" "$c"; done; }
# click targets (logical px, 1463 wide bar, 26 high; read off 01-bar at 2560 px): Kickoff, battery, network, volume,
# notifications, tray arrow, clock. PERF2-TRIG = button release (the applet expands on release).
click_open() {  # name x
  for n in $(seq "$N"); do
    t=$(FAKECLICK_STAMP=1 $FC "$2" 13 | sed -n 's/fakeclick-release //p'); echo "PERF2-TRIG $t $1 $n" >> "$OUT/steps.log"; sleep 1.6
    [ "$n" = 1 ] && shot "02-$1"
    $FC "$2" 13 >/dev/null; sleep 1.2
  done; }
echo "PERF2-COST popups-start $(date +%s%3N) $(cost)" >> "$OUT/steps.log"
for tgt in kickoff:22 battery:1151 network:1181 volume:1208 notifications:1240 tray:1362 clock:1413; do
  click_open "${tgt%%:*}" "${tgt##*:}"
done
echo "PERF2-COST popups-end $(date +%s%3N) $(cost)" >> "$OUT/steps.log"
echo "PERF3-RSS after-popups $(rss)" >> "$OUT/steps.log"
[ -n "${PERF_NOSCROLL:-}" ] && return 0
# ---- scroll: Kickoff search results (list) after typing "e", then the same after typing "s"
kid=$(sed -n 's/^org.kde.plasma.kickoff id=//p' "$OUT/bar.txt")
for q in e s; do
  $FC 22 13 >/dev/null; sleep 1.5; $FT "$q" >> "$OUT/steps.log" 2>&1; sleep 1.5; shot "03-search-$q"
  g=$(grep -a "PERF2-ADD" "$KWIN_LOG" | grep -i plasmashell | tail -1 | awk '{print $(NF-3), $(NF-2), $(NF-1), $NF}')
  read -r px py pw ph <<<"$g"; sx=$((px + pw * 6 / 10)); sy=$((py + ph / 2))
  echo "PERF2-COST scroll-$q-start $(date +%s%3N) $(cost)" >> "$OUT/steps.log"
  for r in 1 2 3 4 5; do
    $FS "$sx" "$sy" 60 12 8 | sed "s/^/SCROLL-$q-$r-down /" >> "$OUT/steps.log"; sleep 1.2
    $FS "$sx" "$sy" 60 -12 8 | sed "s/^/SCROLL-$q-$r-up /" >> "$OUT/steps.log"; sleep 1.2
  done
  echo "PERF2-COST scroll-$q-end $(date +%s%3N) $(cost)" >> "$OUT/steps.log"
  $FT ESC >> "$OUT/steps.log" 2>&1; sleep 1
done
gdbus call --session --dest org.kde.KWin --object-path /Effects --method org.freedesktop.DBus.Properties.Get org.kde.kwin.Effects loadedEffects >> "$OUT/steps.log" 2>&1
