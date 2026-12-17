# R3F (rule decided by R1C8): at most 6 tiled per desktop. 6 tiled, W2 minimised (leaves the grid: 5), W7 opens and is
# tiled (6), W2 comes back -> it must FLOAT on top (never 7 tiled). Control: W3 minimised (5 tiled) and back -> tiled
# again in its place (6). Verdict lines "T8 ..." in kwin.log and $OUT/t8-result.txt.
S="python3 $K/kw.py shot"
# own dump: like dump.sh, flag M = minimised (dump.sh shows those as F)
dump() { python3 $K/kw.py js 'print("DUMP '"$1"' " + workspace.stackingOrder.filter(function(w){return w.normalWindow;}).map(function(w){ var g=w.frameGeometry; return w.caption.replace(/ .*/,"")+"="+[g.x,g.y,g.width,g.height].map(Math.round).join(",")+(w.minimized?"M":(w.tile?"T":"F")); }).join(" "));'; }
C=("#4aa3ff" "#ff8a3d" "#7ad36b" "#e05f9a" "#f2d04b" "#9b7bff" "#3fd0c9")
waitlog() { for t in $(seq 60); do sleep 0.25; grep -q "$1" "$KWIN_LOG" && return 0; done; echo "TIMEOUT waiting for: $1" >> "$KWIN_LOG"; return 1; }
mini() { python3 $K/kw.py js 'workspace.windowList().forEach(function(w){ if (w.caption.indexOf("'"$1"'")==0) w.minimized = '"$2"'; });'; }
for i in 1 2 3 4 5 6; do
  python3 $K/testwin.py W$i 500 380 "${C[$i-1]}" & waitlog "relayout.* n=$i "
done
sleep 1; dump six; $S $OUT/t8-0-six.png
echo "== minimise W2" >> $KWIN_LOG; mini W2 true; waitlog "relayout.* n=5 "; sleep 0.5
echo "== open W7 (5 tiled: must tile)" >> $KWIN_LOG
python3 $K/testwin.py W7 500 380 "${C[6]}" & waitlog "relayout.* n=6 .*W7"
sleep 1; dump w7; $S $OUT/t8-1-w7.png
echo "== unminimise W2 (6 tiled: must float on top)" >> $KWIN_LOG; mini W2 false
waitlog "back from minimised, floats on top"; sleep 1; dump back; $S $OUT/t8-2-back.png
echo "== control: minimise W3, unminimise (5 tiled: must tile again)" >> $KWIN_LOG
mini W3 true; sleep 1.5; mini W3 false; sleep 1.5; dump control; $S $OUT/t8-3-control.png
python3 - "$KWIN_LOG" > $OUT/t8-result.txt <<'PY'
import re, sys
log = open(sys.argv[1], errors="replace").read()
def dump(label):
    m = re.findall(r"DUMP " + label + r" (.*)", log)
    if not m: return None
    return {p.split("=")[0]: p for p in m[-1].split()}
res = []
for label, want_t, want_f, want_m in (("six", 6, [], []), ("w7", 6, [], ["W2"]), ("back", 6, ["W2"], []), ("control", 6, ["W2"], [])):
    d = dump(label)
    if d is None: res.append(f"T8 FAIL {label}: no dump"); continue
    tiled, fl, mn = (sorted(k for k, v in d.items() if v.endswith(c)) for c in "TFM")
    ok = len(tiled) == want_t and fl == want_f and mn == want_m
    res.append(f"T8 {'ok' if ok else 'FAIL'} {label}: tiled {len(tiled)} {tiled} floating {fl} minimised {mn} (want {want_t}, {want_f}, {want_m})")
d = re.findall(r"DUMP back (.*)", log)
top = d[-1].split()[-1].split("=")[0] if d else None    # stackingOrder: last = on top
res.append(f"T8 {'ok' if top == 'W2' else 'FAIL'} back: on top {top} (want W2)")
res.append("T8 RESULT " + ("PASS" if all(" ok " in r for r in res) else "FAIL"))
print("\n".join(res))
PY
cat $OUT/t8-result.txt >> $KWIN_LOG
