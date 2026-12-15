#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""sidebyside.py LEFTDIR RIGHTDIR OUTDIR name...  → OUTDIR/<name>.png: left | right with captions (dir names)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
L, R, OUT, names = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
os.makedirs(OUT, exist_ok=True)
try:
    font = ImageFont.truetype(os.path.expanduser('~/.cache/R1E/fonts/Ubuntu-Bold.ttf'), 18)
except OSError:
    font = ImageFont.load_default()
for n in names:
    a, b = Image.open(f'{L}/{n}.png').convert('RGB'), Image.open(f'{R}/{n}.png').convert('RGB')
    pad, cap = 24, 34
    W = a.width + b.width + 3 * pad; H = max(a.height, b.height) + cap + 2 * pad
    im = Image.new('RGB', (W, H), (18, 18, 18)); d = ImageDraw.Draw(im)
    for x, img, label in ((pad, a, os.path.basename(L.rstrip('/'))), (2 * pad + a.width, b, os.path.basename(R.rstrip('/')))):
        d.text((x, pad // 2), label, fill=(230, 230, 230), font=font); im.paste(img, (x, pad + cap - 8))
    im.save(f'{OUT}/{n}.png')
    print(f'{OUT}/{n}.png', im.size)
