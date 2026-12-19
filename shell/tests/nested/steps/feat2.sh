# FEAT2: Mac Features › Status in the nested KWin with a fake failure status file and a stub rpm-ostree (nothing real rolls
# back; XDG_STATE_HOME points into the run's own folder, never his ~/.local/state). Real clicks: Use the Previous Image… →
# the question → Use Previous Image → the stub logs one `rollback`; then the file turns green and the dot goes (live).
FX=$REPO/shell/features/build/bin/skeuopear-features
FC="python3 $REPO/tests/tools/fakeclick.py"; FT="python3 $REPO/tests/tools/faketype.py"
export XDG_STATE_HOME=$OUT/state; mkdir -p "$XDG_STATE_HOME/skeuopear"
ST=$XDG_STATE_HOME/skeuopear/ci-status
printf 'status=failing\nchecked=%s\nurl=https://github.com/iamthecomma/skeuopear/actions\n' "$(date -Iseconds)" > "$ST"
cat > "$OUT/rpm-ostree" <<IN
#!/bin/sh
case "\$1" in
  status) echo '{"deployments":[{"booted":true,"version":"45.20261218","timestamp":1797600000,"checksum":"aaaaaaa1"},{"booted":false,"version":"45.20261211","timestamp":1796990000,"checksum":"bbbbbbb2"}]}' ;;
  rollback) echo "rollback \$(date +%T)" >> "$OUT/rpm-ostree-calls.log" ;;
esac
IN
chmod +x "$OUT/rpm-ostree"; export SKEUOPEAR_RPMOSTREE=$OUT/rpm-ostree
fpos() { grep "features-pos $1 " "$OUT/features.log" | tail -1 | awk -v ox="$FOX" -v oy="$FOY" '{print $3 + ox, $4 + oy}'; }
fclick() { local p; p=$(fpos "$1"); [ -z "$p" ] && { echo "NO POS $1" >> "$OUT/steps.log"; return 1; }; $FC $p >> "$OUT/steps.log" 2>&1; sleep "${2:-1.2}"; }
bg
SKEUOPEAR_FEATURES_DUMP=1 "$FX" --section status >> "$OUT/features.log" 2>&1 & NPIDS="$NPIDS $!"; sleep 5
kjs 'for (const w of workspace.stackingOrder) if (w.caption.indexOf("Mac Features") >= 0) { w.frameGeometry = {x: 320, y: 140, width: w.frameGeometry.width, height: w.frameGeometry.height}; }'
sleep 1
kjs 'for (const w of workspace.stackingOrder) if (w.caption.indexOf("Mac Features") >= 0) print("FXGEO " + Math.round(w.clientGeometry.x) + " " + Math.round(w.clientGeometry.y))'
sleep 0.5; read -r FOX FOY <<<"$(grep -a "FXGEO " "$OUT/kwin.log" | tail -1 | sed 's/.*FXGEO //')"
echo "features client origin $FOX $FOY" >> "$OUT/steps.log"
shot 01-failing
fclick usePrevious 2; shot 02-question
$FT RET >> "$OUT/steps.log" 2>&1; sleep 0.5   # default button is Cancel: RET must NOT roll back
echo "after RET (Cancel): $(cat "$OUT/rpm-ostree-calls.log" 2>/dev/null | wc -l) rollback calls" >> "$OUT/steps.log"
fclick usePrevious 2; $FT TAB RET >> "$OUT/steps.log" 2>&1; sleep 2   # Tab moves to Use Previous Image
echo "after Use Previous Image: $(cat "$OUT/rpm-ostree-calls.log" 2>/dev/null | wc -l) rollback calls" >> "$OUT/steps.log"
shot 03-done
printf 'status=passing\nchecked=%s\nurl=x\n' "$(date -Iseconds)" > "$ST.new" && mv "$ST.new" "$ST"; sleep 2
shot 04-green-live
grep "features-status\|features-rollback" "$OUT/features.log" >> "$OUT/steps.log"
