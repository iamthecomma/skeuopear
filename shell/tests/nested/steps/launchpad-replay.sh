# LPAD2: his recorded thumb+3-finger pinches (status/RUN1/trackpad-MacbookPro.log STEP 4, libinput 1.32 on the 2015)
# replayed with their real timing into a test copy of the KWin script skeuopear-overview-gesture: tests/spaces/pinch_replay.py
# turns the log into exactly what KWin 6.8's pinch recognizer gives the script's PinchGestureHandlers (progress =
# |scale-1|/0.2, direction cancels, activated/cancelled at release) and a Timer inside KWin fires the script's own handler
# code (onProgressChanged -> pinchMove, onActivated/onCancelled -> pinchEnd) with it, so the D-Bus path to the Dock is the
# real one. Why not real input: a nested KWin has no touchpad, KWin's fake-input/EIS have no pinch, and a uinput touchpad
# would be grabbed by the live desktop (SAFETY S9).
# Env: REPLAY = the --qml file of pinch_replay.py (required), BIN = macdock binary (default the tree's build),
#      CAST=1 = record the nested output through KWin's screencast (PipeWire) to $OUT/cast.mkv (raw, half size).
# (the region is cut to a multiple of 4: an odd stream width (823) decoded skewed, a stride mismatch)
# Evidence: $OUT/macdock.log (launchpad-frame per frame, launchpad-dump follow/finish, scene graph frame times),
#           $OUT/kwin.log (LPREPLAY t ... per fired event, the script's Commit/Cancel lines).
L=$OUT/macdock.log
bg
export QT_MESSAGE_PATTERN="%{time yyyy-MM-ddTHH:mm:ss.zzz} %{category} %{message}"
QSG_RENDER_TIMING=1 QT_LOGGING_RULES="qt.scenegraph.renderloop=true;qt.scenegraph.time.renderloop=true;js.debug=true;qml.debug=true" MACDOCK_DUMP=1 "${BIN:-$REPO/shell/dock/build/macdock}" >>"$L" 2>&1 &
NPIDS="$NPIDS $!"
for _ in $(seq 120); do grep -q "macdock-pos" "$L" 2>/dev/null && break; sleep 0.5; done; sleep 3

D=$XDG_DATA_HOME/kwin/scripts; mkdir -p "$D"; T=$D/skeuopear-overview-gesture-lp
cp -r "$REPO/kwin/scripts/skeuopear-overview-gesture" "$T"
sed -i 's/"skeuopear-overview-gesture"/"skeuopear-overview-gesture-lp"/' "$T/metadata.json"
python3 - "$T/contents/ui/main.qml" "$REPLAY" <<'PY'
import sys; p = sys.argv[1]; s = open(p).read()
s = s.replace('"skeuopear-overview-gesture: "', '"skeuopear-overview-gesture-lp: "')
t = open(sys.argv[2]).read() + '''    property int lpI: 0
    property real lpT0: 0
    Timer { id: lpTimer; onTriggered: root.lpStep() }
    function lpStep() {
        while (lpI < lpReplay.length && lpReplay[lpI][0] <= Date.now() - lpT0 + 1) {
            const e = lpReplay[lpI++], h = e[2] === "in" ? pinchInHandler : pinchOutHandler;
            console.info("LPREPLAY " + Date.now() + " " + e.join(" "));
            if (e[1] === "p") root.pinchMove(e[2], e[3]);      // what onProgressChanged runs
            else if (e[1] === "a") h.activated();
            else h.cancelled();
        }
        if (lpI < lpReplay.length) {
            lpTimer.interval = Math.max(1, Math.round(lpReplay[lpI][0] - (Date.now() - lpT0)));
            lpTimer.start();
        } else console.info("LPREPLAY done " + Date.now());
    }
    ShortcutHandler { name: "LP replay"; text: name
        onActivated: { root.lpI = 0; root.lpT0 = Date.now() + 100; lpTimer.interval = 100; lpTimer.start(); } }
'''
i = s.rindex("    Component.onCompleted"); open(p, "w").write(s[:i] + t + s[i:])
PY
g() { gdbus call --session --dest org.kde.KWin --object-path "$1" --method "${@:2}"; }
id=$(g /Scripting org.kde.kwin.Scripting.loadDeclarativeScript "$T/contents/ui/main.qml" skeuopear-overview-gesture-lp | tr -dc 0-9)
g /Scripting/Script$id org.kde.kwin.Script.run >/dev/null; sleep 2
CASTPID=""
if [ -n "${CAST:-}" ]; then
  python3 "$REPO/tests/motion/tools/screencast.py" 0 0 "$((W / 32 * 32))" "$((H / 32 * 32))" 0.5 > "$OUT/cast-node.txt" 2>&1 & CASTPID=$!; NPIDS="$NPIDS $!"
  for _ in $(seq 50); do grep -q "^node" "$OUT/cast-node.txt" && break; sleep 0.1; done
  node=$(awk '/^node/{print $2}' "$OUT/cast-node.txt")
  gst-launch-1.0 -e pipewiresrc path="$node" do-timestamp=true ! videoconvert ! video/x-raw,format=I420 ! \
    matroskamux ! filesink location="$OUT/cast.mkv" > "$OUT/gst.log" 2>&1 & GSTPID=$!
  sleep 2
fi
echo "LPAD2-MARK replay $(date +%s.%N)" >> "$L"
gdbus call --session --dest org.kde.kglobalaccel --object-path /component/kwin --method org.kde.kglobalaccel.Component.invokeShortcut "LP replay" >/dev/null
for _ in $(seq 120); do grep -q "LPREPLAY done" "$KWIN_LOG" && break; sleep 0.5; done; sleep 2
echo "LPAD2-MARK end $(date +%s.%N)" >> "$L"
if [ -n "$CASTPID" ]; then kill -INT $GSTPID; wait $GSTPID; kill $CASTPID; fi
grep -c "LPREPLAY" "$KWIN_LOG"
