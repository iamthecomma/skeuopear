#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""MC2: judge a tests/missioncontrol/scrub.sh run.
    scrub_report.py KWIN_LOG CASES_DIR OUTPREFIX [--label after]
-> OUTPREFIX.txt (cases expect/got, Mission Control start latency on his STEP 3, frame gaps during desktop swipes),
   OUTPREFIX-<case>.png (finger vs picture over time, both directions) for mcA (Overview factor) and sw5 (Slide position).
Picture: Mission Control = Overview's partial factor at each painted frame; desktop swipe = where Slide drew the window
"one" ((x0 - x) / screen width). Finger = the replay file's own deltas (/200 = KWin's whole gesture)."""
import re, sys, statistics as st
from PIL import Image, ImageDraw

log, cases_dir, pre = sys.argv[1:4]
label = sys.argv[5] if len(sys.argv) > 5 else ""
lines = open(log, errors="replace").read().splitlines()
cases = [l.split(" ", 2) for l in open(f"{cases_dir}/cases.txt").read().splitlines() if l.strip()]
out = []

def block(name):
    b = next((i for i, l in enumerate(lines) if l.startswith(f"C {name} begin")), None)
    e = next((i for i, l in enumerate(lines) if l.startswith(f"C {name} end")), None)
    return (b, e) if b is not None and e is not None else (None, None)

def finger(name):
    """(ms since the first update, progress toward the first move's direction; 1 = KWin's 200 units)"""
    t0, c, sign, pts = None, 0.0, 0, []
    for l in open(f"{cases_dir}/{name}.replay"):
        ms, kind, _, dx, dy = l.split()
        if kind != "SU":
            continue
        t0 = float(ms) if t0 is None else t0
        v = float(dx) if name.startswith("sw") else float(dy)
        sign = sign or (1 if v > 0 else -1)
        c += v
        pts.append((float(ms) - t0, c * sign / 200))
    return pts

out.append(f"# MC2 scrub report {label}: {log}")
out.append("## cases (made-up gestures, scrub_cases.py)")
ok = 0
for name, expect, what in cases:
    b, e = block(name)
    if b is None:
        out.append(f"{name}: NOT RUN"); continue
    seg = lines[b:e + 6]
    got, why = "?", ""
    if name.startswith("mc"):
        got = re.search(r"overview=(\w+)", lines[e]).group(1)
        rel = [l for l in lines[b:e] if "release (" in l]
        why = rel[-1].split("release ", 1)[1] if rel else "no release line"
    elif name.startswith("sw"):
        d = [l for l in seg if "js: DESK=" in l]
        got = d[0].split("=")[1] if d else "?"
        rel = [l for l in lines[b:e] if "release toward desktop" in l]
        why = rel[-1].split("release ", 1)[1] if rel else "no flick line (old effect)"
    else:
        rel = [l for l in lines[b:e] if "pinch in open ->" in l]
        got = re.search(r"-> (\w+)", rel[-1]).group(1) if rel else "none"
        why = rel[-1].split("-> ", 1)[1] if rel else ""
    ok += got == expect
    out.append(f"{name}: expect {expect} got {got} {'OK' if got == expect else 'DIFFERENT'} | {what} | {why}")
out.append(f"-> {ok}/{len(cases)} as expected")

out.append("## Mission Control opening cases: first finger update -> first frame with the Overview on screen")
for name in ("mcA", "mcD", "mcH"):
    b, e = block(name)
    if b is None:
        continue
    f = [float(m.group(1)) for l in lines[b:e] for m in [re.search(r"TRACE frame ms=([\d.]+) gap=[\d.]+ overview=(?:1|true)", l)] if m]
    dur = max(t for t, _ in finger(name))
    out.append(f"{name}: {f[0]:.0f} ms (fingers moved for {dur:.0f} ms)" if f else f"{name}: no Overview frame within 3 s of the first update (fingers moved {dur:.0f} ms)")
# start latency on his STEP 3
b, e = block("step3")
lat, blocked = [], []
if b is not None:
    seg = lines[b:e]
    for i, l in enumerate(seg):
        if "swipe up -> open Overview" in l or ("TRACE first-update" in l and label == "before"):
            pass
    # each swipe's trace: first-update ... first-overview-frame (only swipes that started from a closed Overview count)
    cur, opening = None, False
    for l in seg:
        if "TRACE first-update" in l:
            cur, opening = "pending", False
        elif "swipe up -> open Overview" in l:
            opening = True
        elif "Cycle Overview" in l or "toggle" in l.lower():
            opening = True
        m = re.search(r"TRACE first-overview-frame ms=([\d.]+)", l)
        if m and cur == "pending":
            cur = None
            lat.append(float(m.group(1)))
        m = re.search(r"TRACE drive-blocked ms=([\d.]+)", l)
        if m and float(m.group(1)) > 10:
            blocked.append(float(m.group(1)))
    # opens = latencies above 20 ms are scene builds (an Overview already on screen answers in < 10 ms)
    opens = [x for x in lat if x > 20]
    out.append("## Mission Control start: first finger update -> first frame with the Overview (his STEP 3, 34 swipes)")
    if opens:
        out.append(f"swipes that built the Overview: n={len(opens)} median {st.median(opens):.0f} ms, min {min(opens):.0f}, max {max(opens):.0f}"
                   f"  (all first frames n={len(lat)}: {', '.join(f'{x:.0f}' for x in lat)})")
    if blocked:
        out.append(f"of which KWin building the Overview's QML scene inside the first update: n={len(blocked)} median {st.median(blocked):.0f} ms, max {max(blocked):.0f}")

# frame gaps during desktop swipes (Mission Control trace frames, any swipe)
out.append("## frame gaps while a desktop swipe moves (swipe + 500 ms); dropped = gap > 25 ms (1.5 frames at 60 Hz)")
allg = []
for name, _, _ in cases:
    if not name.startswith("sw"):
        continue
    b, e = block(name)
    if b is None:
        continue
    dur = max(t for t, _ in finger(name)) + 500
    g = [float(m.group(2)) for l in lines[b:e] for m in [re.search(r"TRACE frame ms=([\d.]+) gap=([\d.]+)", l)] if m and float(m.group(1)) <= dur and float(m.group(2)) > 0]
    allg += g
    if g:
        out.append(f"{name}: frames {len(g) + 1}, gap median {st.median(g):.1f} ms, max {max(g):.1f}, dropped {sum(x > 25 for x in g)}")
if allg:
    q = sorted(allg)
    out.append(f"all: {len(allg)} gaps, median {st.median(allg):.1f}, p95 {q[int(.95 * (len(q) - 1))]:.1f}, max {max(allg):.1f}, dropped {sum(x > 25 for x in allg)}")

def plot(name, pic, title):
    W, H, m = 900, 420, 50
    fing = finger(name)
    if not pic or not fing:
        return
    T = max(max(t for t, _ in fing), max(t for t, _ in pic))
    im = Image.new("RGB", (W, H), (30, 30, 32)); d = ImageDraw.Draw(im)
    X = lambda t: m + (W - 2 * m) * t / T
    Y = lambda p: H - m - (H - 2 * m) * p
    for v in (0, .25, .5, .75, 1):
        d.line([(m, Y(v)), (W - m, Y(v))], fill=(70, 70, 74)); d.text((8, Y(v) - 6), f"{v:.2f}", fill=(160, 160, 160))
    d.line([(X(t), Y(p)) for t, p in fing], fill=(90, 170, 255), width=2)
    for t, p in pic:
        d.ellipse([X(t) - 2, Y(p) - 2, X(t) + 2, Y(p) + 2], fill=(255, 170, 60))
    d.text((m, 10), f"{title} [{label}]  blue = fingers (KWin progress)  orange = picture at each painted frame  x: {T:.0f} ms", fill=(230, 230, 230))
    im.save(f"{pre}-{name}.png")

b, e = block("mcA")
if b is not None:
    pic = [(float(m.group(1)), float(m.group(2))) for l in lines[b:e] for m in [re.search(r"TRACE frame ms=([\d.]+) gap=[\d.]+ overview=\w+ f=([-\d.e]+)", l)] if m and float(m.group(2)) >= 0]
    plot("mcA", pic, "Mission Control slow scrub up/back/up")
b, e = block("sw5")
if b is not None:
    raw = [(float(m.group(1)) - 8, float(m.group(2)), float(m.group(3))) for l in lines[b:e] for m in [re.search(r"TRACE slide ms=([\d.]+) x=([-\d.]+) width=(\d+)", l)] if m]
    if raw:
        x0 = raw[0][1]
        plot("sw5", [(t, (x - x0) / w) for t, x, w in raw], "Desktop swipe slow scrub left/back/left (desktop 1 -> 2)")
open(f"{pre}.txt", "w").write("\n".join(out) + "\n")
print("\n".join(out))
