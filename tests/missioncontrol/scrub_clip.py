#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""MC2: before|after side-by-side frames at 30 fps real time from two scrub.sh VIDEO runs (kw.py burst dirs, frames.txt = ms).
    scrub_clip.py BEFORE_DIR AFTER_DIR OUTDIR "title"   then: ffmpeg -framerate 30 -i OUTDIR/%04d.png ... clip.mp4"""
import sys, os
from PIL import Image, ImageDraw
bd, ad, od, title = sys.argv[1:5]; os.makedirs(od, exist_ok=True)
def load(d):
    fr = [l.split() for l in open(f"{d}/frames.txt") if l.strip()]
    return [(int(ms), f"{d}/{n}.png") for n, ms in fr if os.path.exists(f"{d}/{n}.png")]
B, A = load(bd), load(ad)
T = min(B[-1][0], A[-1][0])
def at(fr, t):
    best = fr[0][1]
    for ms, p in fr:
        if ms <= t: best = p
        else: break
    return best
cache = {}
def img(p):
    if p not in cache:
        cache.clear(); cache[p] = Image.open(p).convert("RGB").resize((640, 400))
    return cache[p]
for i, t in enumerate(range(0, T, 33)):
    out = Image.new("RGB", (1290, 440), (20, 20, 22)); d = ImageDraw.Draw(out)
    out.paste(img(at(B, t)), (0, 40)); out.paste(img(at(A, t)), (650, 40))
    d.text((8, 4), f"{title}   t = {t} ms (real speed, nested KWin, made-up gesture)", fill=(230, 230, 230))
    d.text((8, 22), "BEFORE (installed image 2026-12-18 14:09Z)", fill=(255, 170, 60)); d.text((658, 22), "AFTER (MC2)", fill=(90, 200, 120))
    out.save(f"{od}/{i:04d}.png")
print(f"{i + 1} frames, {T} ms")
