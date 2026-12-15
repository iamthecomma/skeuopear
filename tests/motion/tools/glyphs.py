#!/usr/bin/env python3
"""RVG stretch check: per frame, the text lines drawn by testwin.py ("fin" / "W×H", 26 pt bold, #e8e8e8) are found as
bands of near-white neutral pixels >= 16 px tall (title-bar text is smaller); line 1 ("fin") height and width must stay
at the static value (scale 1). A stretched frame shows a taller/wider line 1.  glyphs.py OUTDIR [step ...]"""
import os, sys
from PIL import Image

def lines(path):
    im = Image.open(path).convert("RGB"); W, H = im.size; px = im.load()
    rows = {}
    for y in range(H):
        xs = [x for x in range(W) for r, g, b in [px[x, y]] if r > 120 and abs(r - g) < 14 and abs(g - b) < 14]
        if xs: rows[y] = (min(xs), max(xs))
    bands, cur = [], None
    for y in range(H + 3):
        if y in rows:
            if cur and y - cur[1] <= 2: cur = [cur[0], y, min(cur[2], rows[y][0]), max(cur[3], rows[y][1])]
            else:
                if cur: bands.append(cur)
                cur = [y, y, rows[y][0], rows[y][1]]
    if cur: bands.append(cur)
    return [(b[1] - b[0] + 1, b[3] - b[2] + 1, b[0]) for b in bands if b[1] - b[0] + 1 >= 16]

out = sys.argv[1]; steps = sys.argv[2:] or ["max", "restore", "fs", "unfs", "tile", "untile", "latemax", "laterestore"]
ref = lines(f"{out}/static.png"); print("static lines (h, w, y):", ref)
h0, w0 = ref[0][0], ref[0][1]
for s in steps:
    d = f"{out}/{s}"
    if not os.path.isdir(d): print(s, "MISSING"); continue
    fr = sorted(f for f in os.listdir(d) if f.endswith(".png"))
    seen, bad, none, prev = [], [], 0, None
    for f in fr:
        L = lines(f"{d}/{f}")
        if not L: none += 1; continue
        h, w, y = L[0]
        seen.append((f[:4], h, w))
        if abs(h - h0) > 2 or abs(w - w0) > 3: bad.append((f[:4], h, w))
    moving = len({(h, w) for _f, h, w in seen})
    print(f"{s}: frames {len(fr)} · with text {len(seen)} · no text {none} · line1 h {sorted({h for _f,h,w in seen})} "
          f"w {sorted({w for _f,h,w in seen})} · off-size {len(bad)} {bad[:6]}")
