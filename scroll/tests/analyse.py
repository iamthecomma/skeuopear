#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""R1F2: summarise r1f2inject JSON runs. analyse.py <run.json>... -> one line per run + per-gesture motion.
Frame interval = time between consecutive painted frames while the content moves (paint of the target viewport for
widgets, frameSwapped / QQuickWidget paint for Qt Quick). 'moving' = content top changed since the previous frame."""
import json, sys, statistics as st

def summary(path):
    d = json.load(open(path))
    fr = d['frames']; ev = d['events']
    if len(fr) < 3:
        return f"{path}: {len(fr)} frames"
    tops = [f[1] for f in fr]; probes = [f[2] for f in fr]
    base = tops[0]
    moving = [(fr[i][0], fr[i][0] - fr[i-1][0]) for i in range(1, len(fr)) if fr[i][1] != fr[i-1][1]]
    iv = [x[1] for x in moving]
    # gestures: split events by ScrollBegin(1) / wheel bursts
    starts = [e[0] for e in ev if e[1] == 1] + [e[0] for i, e in enumerate(ev) if e[1] == 0 and (i == 0 or ev[i-1][1] != 0)]
    starts.sort()
    lines = []
    lo, hi = min(probes), max(probes)
    for gi, t0 in enumerate(starts):
        t1 = starts[gi+1] if gi + 1 < len(starts) else 1e18
        g = [f for f in fr if t0 <= f[0] < t1]
        if len(g) < 2:
            lines.append(f"  g{gi+1} t={t0:.0f}: {len(g)} frames"); continue
        mv = [g[i] for i in range(1, len(g)) if g[i][1] != g[i-1][1]]
        last_move = mv[-1][0] - t0 if mv else 0
        # overshoot: content top beyond where the probe's limits put it (top = base_offset - probe)
        off = [f[1] + f[2] for f in g]  # viewport/translate offset alone (0 when no rubber band)
        ref = st.median(off)
        over = max((abs(o - ref) for o in off), default=0)
        lines.append(f"  g{gi+1} t={t0:.0f} ms: moved {g[-1][2]-g[0][2]:+.0f} (probe units), motion lasts {last_move:.0f} ms, {len(mv)} moving frames, rubber band max {over:.0f} px")
    s = (f"{path}: style={d['style'] or 'quick'} platform={d['platform']} {d.get('refresh_hz',0):.0f} Hz; {len(fr)} frames, cpu {d['cpu_ms']:.0f} ms over {d['wall_ms']:.0f} ms;"
         f" moving-frame interval median {st.median(iv):.1f} ms p95 {sorted(iv)[int(len(iv)*0.95)-1]:.1f} max {max(iv):.1f};"
         f" >25 ms: {sum(1 for x in iv if x > 25)}/{len(iv)}; probe range {lo:.0f}..{hi:.0f}" if iv else f"{path}: no motion")
    return s + "\n" + "\n".join(lines)

for p in sys.argv[1:]:
    print(summary(p))
