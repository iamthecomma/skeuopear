#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""R3D: measure the user's Dolphin pins on a real Dolphin dump (minimal.sh, window contents only, SkeuopearDark).
    measure.py dolphin.png SCALE [--json OUT]
Toolbar faces are found from the pixels: on the row 3.5*SCALE px down, outlines are dark (< 35); a face is the span
between two outlines; a span of joined segments is cut as the style draws it: ends 44 px, middles 47. Face = outline to outline
(rows 1..28 at 1x). Ink = pixels > 40 brighter than the face at the same row (its gradient). Reported in 1x px:
glyph box w x h, its centre minus the face centre (dx, dy), and the glyph's share of the face height.
Path box: the face run that starts after the view-mode group; gap = first ink column of the drop-down arrow minus the
face's left outline. Folder: the bounding box of the 'Archive' item's art (saturated blue) in the icon view."""
import json, sys
from PIL import Image
f, s = sys.argv[1], int(sys.argv[2])
im = Image.open(f).convert("RGB"); W, H = im.size
v = lambda x, y: im.getpixel((x, y))[0]
top, bot = 1 * s, 29 * s - 1          # face rows incl. outline: 1..28 at 1x
probe = 7 * s                          # below the rounded corners, above the glyphs
# outline columns (dark) on the probe row; a face = the span between two outlines wider than 20 px (gaps between
# buttons are 6 px). A span of several joined segments is cut every 44 px (the style's segment width).
dark = [x for x in range(W) if v(x, probe) < 35]
faces = []
for x0, x1 in zip(dark, dark[1:]):
    w = x1 - x0
    if w <= 20 * s:
        continue
    if w > 200 * s:
        faces.append(("path", x0, x1)); continue
    # n joined segments: the two ends 44 px (3 px of their button stay free), middles 47 (the whole button)
    n = max(1, round((w + 3 * s) / (47 * s)))
    widths = [44] if n == 1 else [44] + [47] * (n - 2) + [44]
    a = x0
    for i, ww in enumerate(widths):
        b = a + ww * s if i < n - 1 else x1
        faces.append(("button", a, b))
        a = b
out = {"file": f, "scale": s, "buttons": [], "path": None}
for kind, a, b in faces:
    xa, xb = int(round(a)) + 2 * s, int(round(b)) - 2 * s
    ink = [(x, y) for y in range(top + 2 * s, bot - 1 * s) for x in range(xa, xb)
           if v(x, y) - v(int(a) + 2 * s, y) > 40]
    if not ink:
        continue
    if kind == "path":
        # the arrow = ink in the first 40 px
        arrow = [p for p in ink if p[0] < a + 40 * s]
        out["path"] = {"face_left": a / s, "arrow_left": min(p[0] for p in arrow) / s,
                       "gap": (min(p[0] for p in arrow) - a - 1) / s if arrow else None}
        continue
    xs, ys = [p[0] for p in ink], [p[1] for p in ink]
    gx0, gx1, gy0, gy1 = min(xs), max(xs) + 1, min(ys), max(ys) + 1
    fcx, fcy = (a + b) / 2 + 0.5, (top + bot + 1) / 2     # pixel-edge centre, outline column a to outline column b
    out["buttons"].append({"face_x": [round(a / s, 2), round(b / s, 2)], "glyph": [(gx1 - gx0) / s, (gy1 - gy0) / s],
                           "dx": ((gx0 + gx1) / 2 - fcx) / s, "dy": ((gy0 + gy1) / 2 - fcy) / s,
                           "height_share": round((gy1 - gy0) / (bot + 1 - top), 2)})
# folder art: saturated blue pixels in the first icon cell (x 150..250, y 35..130 at 1x)
blue = [(x, y) for y in range(35 * s, 130 * s) for x in range(155 * s, 250 * s)
        if (lambda p: p[2] > 150 and p[2] - p[0] > 60)(im.getpixel((x, y)))]
if blue:
    out["folder"] = {"w": (max(p[0] for p in blue) + 1 - min(p[0] for p in blue)) / s,
                     "h": (max(p[1] for p in blue) + 1 - min(p[1] for p in blue)) / s}
if "--json" in sys.argv:
    open(sys.argv[sys.argv.index("--json") + 1], "w").write(json.dumps(out, indent=1))
names = ["back", "forward", "icons", "compact", "details", "search", "new tab", "menu"]
print(f"{f} @{s}x")
for n, b in zip(names, out["buttons"]):
    print(f"  {n:8s} face x {b['face_x'][0]:6.1f}..{b['face_x'][1]:6.1f}  glyph {b['glyph'][0]:4.1f}x{b['glyph'][1]:<4.1f} "
          f"(={b['height_share']:.0%} of face h)  centre dx {b['dx']:+.2f} dy {b['dy']:+.2f}")
print(f"  path box: arrow gap to face edge {out['path']['gap']} px" if out["path"] else "  path box: not found")
print(f"  folder art {out.get('folder')}")
