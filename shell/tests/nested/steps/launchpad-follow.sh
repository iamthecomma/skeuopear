# LPAD1: Launchpad follows the pinch. The real Dock, driven two ways in a nested KWin (pinches cannot be faked there):
#  A. straight over D-Bus (SetProgress/Commit/Cancel): frames at 0.25/0.5/0.75 opening and closing, cancel and commit
#  B. through the KWin script skeuopear-overview-gesture (a test copy whose shortcuts call its pinch handlers' own
#     functions with the progress a pinch would report: tests/spaces/pinch.sh pattern)
# Run: WHO=LPAD1 SCALE=1 shell/tests/nested/go.sh shell/tests/nested/steps/launchpad-follow.sh OUT
# Evidence: shots, "launchpad-dump follow|finishFollow|followFinished" lines (macdock.log), script log lines (kwin.log),
# STACK lines, "LP<n>" lines in steps.log.
sp() { gdbus call --session --dest org.skeuopear.macdock --object-path /Launchpad --method "org.skeuopear.macdock.Launchpad.$1" ${2:-} >/dev/null; }
up() { kjs 'print("LPUP " + workspace.stackingOrder.filter(w => w.resourceClass === "macdock" && w.output && w.frameGeometry.width >= w.output.geometry.width).length)'; sleep 0.3; grep -a "LPUP" "$OUT/kwin.log" | tail -1 | sed 's/.*LPUP/LPUP/'; }
log() { echo "$*" >> "$OUT/steps.log"; echo "$*"; }
bg
dock --edge left --skin skeuopear; sleep 4
shot desktop-before
# ---- A: D-Bus ----
sp SetProgress 0.25; sleep 1.2; shot a-open-025
sp SetProgress 0.5;  sleep 0.8; shot a-open-050
sp SetProgress 0.75; sleep 0.8; shot a-open-075
sp SetProgress 0.3;  sleep 0.5
( sleep 0.1; sp Cancel ) & python3 "$HERE/kw.py" burst "$OUT/a-cancel-open" 0.6 ${AREA:-360 200 720 360}; sleep 1
shot a-cancelled; log "LP1 open cancelled from 0.3 -> closed: $(up)"
sp SetProgress 0.2; sleep 0.8; sp SetProgress 0.5; sleep 0.5
( sleep 0.1; sp Commit ) & python3 "$HERE/kw.py" burst "$OUT/a-commit-open" 0.6 ${AREA:-360 200 720 360}; sleep 1
shot a-committed-open; log "LP2 open committed from 0.5 -> open: $(up)"
sp SetProgress 0.25; sleep 0.8; shot a-close-025
sp SetProgress 0.5;  sleep 0.8; shot a-close-050
sp SetProgress 0.75; sleep 0.8; shot a-close-075
sp SetProgress 0.4;  sleep 0.5; sp Cancel; sleep 1; shot a-close-cancelled; log "LP3 close cancelled from 0.4 -> open: $(up)"
sp SetProgress 0.6;  sleep 0.5
( sleep 0.1; sp Commit ) & python3 "$HERE/kw.py" burst "$OUT/a-commit-close" 0.6 ${AREA:-360 200 720 360}; sleep 1
shot a-committed-closed; log "LP4 close committed from 0.6 -> closed: $(up)"
# the toggle while a pinch is half way finishes it (open from closed side; a click/Escape = dismiss = finish closed)
sp SetProgress 0.4; sleep 0.5; lp; sleep 1; log "LP5 toggle at open 0.4 -> dismiss = closed: $(up)"
# a timed (Dock/shortcut) open still works after all this, and the spread right after it is refused until it settled
lp; sleep 1.2; shot a-timed-open; log "LP6 timed open: $(up)"; lp; sleep 1; log "LP7 timed close: $(up)"

# ---- B: the KWin script ----
D=$XDG_DATA_HOME/kwin/scripts; mkdir -p "$D"; T=$D/skeuopear-overview-gesture-lp
cp -r "$REPO/kwin/scripts/skeuopear-overview-gesture" "$T"
sed -i 's/"skeuopear-overview-gesture"/"skeuopear-overview-gesture-lp"/' "$T/metadata.json"
python3 - "$T/contents/ui/main.qml" <<'PY'
import sys; p = sys.argv[1]; s = open(p).read()
s = s.replace('"skeuopear-overview-gesture: "', '"skeuopear-overview-gesture-lp: "')
t = '''    ShortcutHandler { name: "LP in 0.2"; text: name; onActivated: root.pinchMove("in", 0.2) }
    ShortcutHandler { name: "LP in 0.5"; text: name; onActivated: root.pinchMove("in", 0.5) }
    ShortcutHandler { name: "LP in release"; text: name; onActivated: pinchInHandler.cancelled() }
    ShortcutHandler { name: "LP in full"; text: name; onActivated: { root.pinchMove("in", 1.0); pinchInHandler.activated(); } }
    ShortcutHandler { name: "LP out 0.3"; text: name; onActivated: root.pinchMove("out", 0.3) }
    ShortcutHandler { name: "LP out 0.7"; text: name; onActivated: root.pinchMove("out", 0.7) }
    ShortcutHandler { name: "LP out release"; text: name; onActivated: pinchOutHandler.cancelled() }
    ShortcutHandler { name: "LP cross"; text: name; onActivated: { root.pinchMove("in", 0.2); pinchInHandler.cancelled();
        root.pinchMove("out", 0.6); pinchOutHandler.cancelled(); } }
'''
i = s.rindex("    Component.onCompleted"); open(p, "w").write(s[:i] + t + s[i:])
PY
g() { gdbus call --session --dest org.kde.KWin --object-path "$1" --method "${@:2}"; }
id=$(g /Scripting org.kde.kwin.Scripting.loadDeclarativeScript "$T/contents/ui/main.qml" skeuopear-overview-gesture-lp | tr -dc 0-9)
g /Scripting/Script$id org.kde.kwin.Script.run >/dev/null; sleep 2
k() { gdbus call --session --dest org.kde.kglobalaccel --object-path /component/kwin --method org.kde.kglobalaccel.Component.invokeShortcut "LP $1" >/dev/null; sleep ${2:-0.8}; }
k "in 0.2"; k "in 0.5"; shot b-in-050; k "in release" 1.2; shot b-in-released; log "LP8 script pinch in 0.5 released (>= 0.35) -> open: $(up)"
k "in 0.2"; k "in release" 1.2; log "LP9 script pinch in while up -> nothing, still open: $(up)"
k "out 0.3"; shot b-out-030; k "out release" 1.2; log "LP10 script spread 0.3 released (< 0.50) -> cancel, open: $(up)"
k "out 0.3"; k "out 0.7"; shot b-out-070; k "out release" 1.2; log "LP11 script spread 0.7 released -> closed: $(up)"
k "in 0.2"; k "in release" 1.2; log "LP12 script pinch in 0.2 released (< 0.35) -> cancel, closed: $(up)"
k "out 0.7"; k "out release" 1.2; log "LP13 script spread with Launchpad closed -> nothing: $(up)"
k "cross" 1.5; log "LP14 script in 0.2 then KWin flips to out 0.6 -> the second pinch is ignored, closed: $(up)"
k "in full" 1.2; log "LP15 script full pinch (activated) -> open: $(up)"
sed 's/^PinchLaunchpad=true/PinchLaunchpad=false/' "$REPO/style/data/xdg/skeuopearrc" > "$XDG_CONFIG_HOME/skeuopearrc"
k "out 0.7"; k "out release" 1.2; log "LP16 switch off: spread does nothing, open: $(up)"
rm -f "$XDG_CONFIG_HOME/skeuopearrc"
k "out 0.7"; k "out release" 1.2; log "LP17 switch on again: spread closes: $(up)"
# ---- C: Reduce Motion (MOTION1): the pinch is a plain fade, scale stays 1 ----
kwriteconfig6 --file skeuopearrc --group Motion --key ReduceMotion true
sp SetProgress 0.5; sleep 0.8; shot c-reduce-050; sp Commit; sleep 1; log "LP18 Reduce Motion pinch 0.5 committed -> open (dump: scale 1.000): $(up)"
sp SetProgress 0.5; sleep 0.8; sp Commit; sleep 1; log "LP19 Reduce Motion spread committed -> closed: $(up)"
rm -f "$XDG_CONFIG_HOME/skeuopearrc"
undock
grep -a "launchpad-dump \(follow\|finishFollow\|followFinished\|open\|startZoom\)" "$OUT/macdock.log" > "$OUT/log-summary.txt"
grep -a "skeuopear-overview-gesture-lp:" "$OUT/kwin.log" >> "$OUT/log-summary.txt"
grep -aiE "warning|error" "$OUT/macdock.log" | sort | uniq -c | sort -rn | head -20 >> "$OUT/log-summary.txt"
true
