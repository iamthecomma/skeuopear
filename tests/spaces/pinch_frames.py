#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""LPAD2: frame-by-frame view of a launchpad-replay.sh run.   pinch_frames.py OUTDIR [--frames]
Reads kwin.log (LPREPLAY <wall ms> <t> <op> <dir> <value> <scale>: what the script's handlers got, when) and macdock.log
(launchpad-frame <wall ms> <progress> <following> <shown> <content opacity> <content scale>: what each Launchpad frame
was about to draw). Per pinch: delay from the first finger step to the first frame, frames while the fingers moved and
until it settled, the longest gap between frames, the first frame's progress (a jump if high), lag = how far the drawn
progress trailed the fingers' own (the script's last SetProgress before that frame, mapped the same way)."""
import re, sys
d = sys.argv[1]; show = "--frames" in sys.argv
ev, fr = [], []
for l in open(f"{d}/kwin.log", errors="replace"):
    m = re.search(r"LPREPLAY (\d+) ([\d.]+) (\w) (\w+) (\S*) (\S+)", l)
    if m: ev.append((int(m.group(1)), float(m.group(2)), m.group(3), m.group(4), float(m.group(5)) if m.group(5) else None, float(m.group(6))))
sp = []   # what the Dock was told: (wall, amount) from the script's follow dumps is in macdock.log
for l in open(f"{d}/macdock.log", errors="replace"):
    m = re.search(r"launchpad-frame (\d+) ([\d.]+) (\d) (\d) ([\d.]+) ([\d.]+)", l)
    if m: fr.append((int(m.group(1)), float(m.group(2)), int(m.group(3)), int(m.group(4)), float(m.group(5)), float(m.group(6))))
    m = re.search(r"T(\d\d):(\d\d):(\d\d\.\d+) qml launchpad-dump follow amount ([\d.]+) progress ([\d.]+)", l)
    if m: sp.append((m.group(1, 2, 3), float(m.group(4)), float(m.group(5))))
# group events into pinches (gap > 400 ms)
pin = []
for e in ev:
    if not pin or e[0] - pin[-1][-1][0] > 400: pin.append([])
    pin[-1].append(e)
tot = {"n": 0, "delay": [], "jump": [], "gap": [], "moving": [], "fps": []}
for i, p in enumerate(pin):
    t0 = p[0][0]; tend = p[-1][0]
    moves = [e for e in p if e[2] == "p"]
    ends = [e for e in p if e[2] in "ac"]
    f = [x for x in fr if t0 <= x[0] <= t0 + 900]
    if not moves:
        continue
    kind = moves[0][3]
    if not f:
        print(f"pinch {i:2d} {kind:3s} scale {moves[0][5]:.2f}->{moves[-1][5]:.2f} {tend - t0:3.0f} ms: no Launchpad frame (nothing to do)")
        continue
    first = f[0]; during = [x for x in f if x[0] <= tend]
    settle = next((x for x in f if x[2] == 0), f[-1])
    act = [x for x in f if x[0] <= settle[0]]
    gaps = [b[0] - a[0] for a, b in zip(act, act[1:])] or [0]
    fps = (len(act) - 1) * 1000 / max(1, act[-1][0] - act[0][0]) if len(act) > 1 else 0
    print(f"pinch {i:2d} {kind:3s} scale {moves[0][5]:.2f}->{moves[-1][5]:.2f} fingers {tend - t0:3.0f} ms | first frame +{first[0] - t0:3d} ms "
          f"at progress {first[1]:.2f} | {len(during):2d} frames while moving, {len(act):2d} to settled (+{settle[0] - t0} ms, "
          f"{fps:4.1f} fps) | max gap {max(gaps):3d} ms | KWin progress at release {max((e[4] for e in moves), default=0):.2f}")
    if show:
        for x in act: print(f"      +{x[0] - t0:4d} progress {x[1]:.3f} following {x[2]} opacity {x[4]:.3f} scale {x[5]:.4f}")
    tot["n"] += 1; tot["delay"].append(first[0] - t0); tot["gap"].append(max(gaps)); tot["moving"].append(len(during)); tot["fps"].append(fps)
    tot["jump"].append(first[1] if kind == "in" else 1 - first[1])
if tot["n"]:
    med = lambda v: sorted(v)[len(v) // 2]
    print(f"{tot['n']} pinches with frames: first-frame delay median {med(tot['delay'])} ms (max {max(tot['delay'])}), first frame already "
          f"{med(tot['jump']) * 100:.0f} % of the way (median), frames while the fingers moved median {med(tot['moving'])}, "
          f"longest frame gap median {med(tot['gap'])} ms (max {max(tot['gap'])}), fps to settled median {med(tot['fps']):.1f}")
