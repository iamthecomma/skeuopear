#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""MC1: libinput debug-events log -> replay file for skeuopear_missioncontrol's test seam (replay(file)).
    replay.py LOG [--from N --to M] [--swipes 2,3,...] [--gap MS] [--synthetic] > out.replay
Each output line "MS KIND FINGERS DX DY": SB/SU/SE/SC swipe begin/update/end/cancel, PB/PU/PE pinch (PU: DX = scale).
Times are the log's own (+s.sss) relative to the first kept gesture; --gap squeezes pauses between kept gestures to MS.
--swipes keeps only those swipe numbers (0-based, in log order). --synthetic appends two MADE-UP swipes built from the
log's own update cadence (8 ms, 3 fingers): 'slow-half' (up to 0.45 of KWin's 200-unit swipe in 600 ms, rest, lift) and
'reverse' (up to 0.8, back down to 0.2, lift) -- labelled in the output, not his data.
Also prints, on stderr, one line per kept swipe: index, updates, duration, total dy, KWin progress (|dy|/200)."""
import re, sys, argparse

ap = argparse.ArgumentParser()
ap.add_argument("log"); ap.add_argument("--from", dest="lo", type=int, default=1); ap.add_argument("--to", dest="hi", type=int, default=10**9)
ap.add_argument("--swipes", default=""); ap.add_argument("--gap", type=float, default=0); ap.add_argument("--synthetic", action="store_true")
a = ap.parse_args()
keep = {int(x) for x in a.swipes.split(",") if x != ""}
rx = re.compile(r"GESTURE_(SWIPE|PINCH)_(BEGIN|UPDATE|END)\s+(?:\d+\s+)?\+([\d.]+)s\s+(\d+)(.*)")
gestures, cur = [], None
for i, line in enumerate(open(a.log, errors="replace"), 1):
    if i < a.lo or i > a.hi: continue
    m = rx.search(line)
    if not m: continue
    typ, k, t, f, rest = m.group(1), m.group(2), float(m.group(3)) * 1000, int(m.group(4)), m.group(5)
    if k == "BEGIN": cur = {"typ": typ, "f": f, "ev": [(t, "B", 0, 0)]}
    elif cur is None: continue
    elif k == "UPDATE":
        if typ == "SWIPE":
            d = re.match(r"\s*([-\d.]+)/\s*([-\d.]+)", rest); cur["ev"].append((t, "U", float(d.group(1)), float(d.group(2))))
        else:
            d = re.search(r"\s([\d.]+)\s+@", rest) or re.search(r"([\d.]+)\s*$", rest)
            cur["ev"].append((t, "U", float(d.group(1)), 0))
    else:
        cur["ev"].append((t, "C" if "cancelled" in rest else "E", 0, 0)); gestures.append(cur); cur = None
out, clock, n_sw = [], 0.0, -1
for g in gestures:
    if g["typ"] == "SWIPE": n_sw += 1
    if keep and (g["typ"] != "SWIPE" or n_sw not in keep): continue
    t0 = g["ev"][0][0]
    if out and a.gap: clock = out[-1][0] + a.gap
    elif out: clock = out[-1][0] + (t0 - last_end)
    for t, k, dx, dy in g["ev"]:
        out.append((clock + t - t0, ("S" if g["typ"] == "SWIPE" else "P") + k, g["f"], dx, dy))
    last_end = g["ev"][-1][0]
    if g["typ"] == "SWIPE":
        dy = sum(e[3] for e in g["ev"]); dur = g["ev"][-1][0] - t0
        print(f"swipe {n_sw}: {len(g['ev'])-2} updates {dur:.0f} ms dy {dy:.1f} progress {abs(dy)/200:.2f}", file=sys.stderr)
def synth(name, targets):
    # targets: list of (ms_duration, progress_to); 200 units = progress 1; up = negative dy
    global out
    start = (out[-1][0] + (a.gap or 800)) if out else 0
    print(f"# synthetic {name} (made up, not his data)")
    rows = [(start, "SB", 3, 0, 0)]; t, p = start, 0.0
    for dur, to in targets:
        steps = max(1, int(dur / 8))
        for s in range(steps):
            t += 8
            if to is None: continue          # rest: libinput sends nothing while the fingers are still
            rows.append((t, "SU", 3, 0, -(to - p) * 200 / steps))
        if to is not None: p = to
    rows.append((t + 8, "SE", 3, 0, 0)); out += rows
    print(f"synthetic {name}: ends at progress {p:.2f}", file=sys.stderr)
for r in out: print(f"{r[0]:.1f} {r[1]} {r[2]} {r[3]:.3f} {r[4]:.3f}")
if a.synthetic:
    pre = len(out)
    synth("slow-half", [(600, 0.45), (300, None)])
    synth("reverse", [(250, 0.8), (300, 0.2)])
    for r in out[pre:]: print(f"{r[0]:.1f} {r[1]} {r[2]} {r[3]:.3f} {r[4]:.3f}")
