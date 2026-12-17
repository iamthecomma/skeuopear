#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""R3D: before/after sheet of the user's 5 Dolphin pins. sheet.py BEFORE.png AFTER.png SCALE OUT.png
Top: both windows (half size) with numbered spots; below, per pin, before | after crops zoomed 4x (nearest)."""
import sys
from PIL import Image, ImageDraw
b, a, s, out = Image.open(sys.argv[1]).convert("RGB"), Image.open(sys.argv[2]).convert("RGB"), int(sys.argv[3]), sys.argv[4]
# pin spots (1x px, window contents) and crop boxes (x, y, w, h at 1x)
PINS = {1: ((923, 15), (900, 0, 98, 31)), 2: ((246, 15), (234, 0, 100, 31)), 3: ((68, 15), (0, 0, 236, 31)),
        4: ((15, 140), (0, 60, 150, 130)), 5: ((205, 85), (155, 38, 100, 100))}
def mark(im):
    im = im.copy(); d = ImageDraw.Draw(im)
    for n, ((x, y), _) in PINS.items():
        d.ellipse((x * s - 9 * s, y * s - 9 * s, x * s + 9 * s, y * s + 9 * s), outline=(255, 60, 40), width=2 * s)
        d.text((x * s + 10 * s, y * s - 14 * s), str(n), fill=(255, 60, 40))
    return im.resize((im.width // (2 * s), im.height // (2 * s)), Image.LANCZOS)
top = [mark(b), mark(a)]
rows = []
for n, (_, (x, y, w, h)) in PINS.items():
    z = 4 if n in (1, 2, 3) else 2
    cb, ca = (im.crop((x * s, y * s, (x + w) * s, (y + h) * s)) for im in (b, a))
    cb, ca = (c.resize((w * z, h * z), Image.NEAREST) for c in (cb, ca))
    rows.append((n, z, cb, ca))
W = max(top[0].width * 2 + 30, max(r[2].width * 2 + 30 for r in rows))
H = top[0].height + 40 + sum(r[2].height + 30 for r in rows)
sheet = Image.new("RGB", (W, H), (30, 30, 30)); d = ImageDraw.Draw(sheet)
d.text((10, 4), f"BEFORE (run2) | AFTER (r3d) — {s}x", fill=(230, 230, 230))
sheet.paste(top[0], (10, 20)); sheet.paste(top[1], (20 + top[0].width, 20))
y = top[0].height + 40
for n, z, cb, ca in rows:
    d.text((10, y - 14), f"pin {n}  ({z}x zoom of {s}x pixels): before | after", fill=(255, 120, 90))
    sheet.paste(cb, (10, y)); sheet.paste(ca, (20 + cb.width, y)); y += cb.height + 30
sheet.save(out); print(out, sheet.size)
