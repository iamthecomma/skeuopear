#!/usr/bin/env python3
"""RVG stretch check: per frame, the text lines drawn by testwin.py ("fin" / "W×H", 26 pt bold, #e8e8e8) are found as
bands of near-white neutral pixels >= 16 px tall (exact text colour, see lines()) (title-bar text is smaller); line 1 ("fin") height and width must stay
at the static value (scale 1). A stretched frame shows a taller/wider line 1.  glyphs.py OUTDIR [step ...]"""
import os, sys
import numpy as np
from PIL import Image

def lines(path):
    # glyph cores only: exactly the text colour #e8e8e8 (±2); the light title bar (239-241), the frame edge (~199) and
    # antialiased glyph edges are left out, so the measure is the same at every window size
    a = np.asarray(Image.open(path).convert("RGB")).astype(int)
    m = (np.abs(a - 232) <= 2).all(axis=2)
    ys = np.flatnonzero(m.any(axis=1))
    bands, cur = [], None
    for y in ys:
        if cur and y - cur[1] <= 2: cur[1] = y
        else:
            if cur: bands.append(cur)
            cur = [y, y]
    if cur: bands.append(cur)
    res = []
    for y0, y1 in bands:
        if y1 - y0 + 1 < 16: continue
        xs = np.flatnonzero(m[y0:y1 + 1].any(axis=0))
        if xs[-1] - xs[0] + 1 > 300: continue        # title-bar blends while the frame moves (not text; "fin" is ~44 px)
        res.append((int(y1 - y0 + 1), int(xs[-1] - xs[0] + 1), int(y0), int(xs[0])))
    return res

out = sys.argv[1]; steps = sys.argv[2:] or ["max", "restore", "fs", "unfs", "tile", "untile", "latemax", "laterestore"]
ref = lines(f"{out}/static.png"); print("static lines (h, w, y):", ref)
h0, w0 = ref[0][0], ref[0][1]
for s in steps:
    d = f"{out}/{s}"
    if not os.path.isdir(d): print(s, "MISSING"); continue
    fr = sorted(f for f in os.listdir(d) if f.endswith(".png"))
    got = [(f[:4], lines(f"{d}/{f}")) for f in fr]
    seen = [(n, L[0]) for n, L in got if L]
    end = seen[-1][1] if seen else None
    moving = [(n, l) for n, l in seen if (l[2], l[3]) != (end[2], end[3])]       # text not yet at its final place
    big = [(n, l[0], l[1]) for n, l in seen if l[0] > h0 + 2 or l[1] > w0 + 3]    # taller/wider = stretched
    small = [(n, l[0], l[1]) for n, l in seen if l[0] < h0 - 2 or l[1] < w0 - 3]  # cut by the reveal (not scaled)
    print(f"{s}: frames {len(fr)} · line 1 found {len(seen)} · while moving {len(moving)} · h {sorted({l[0] for _n, l in seen})} "
          f"w {sorted({l[1] for _n, l in seen})} · bigger {len(big)} {big[:4]} · cut {len(small)} {small[:3]}")
