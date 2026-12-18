#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""MC1: side-by-side before|after clip frames at 60 fps of his real time from two MODE=video runs (time-dilated by --scale).
    clip.py REPLAY BEFORE_DIR AFTER_DIR OUTDIR [--scale 8] [--slow 1]
Each output frame takes the nearest captured frame of each run (captures are ~96/s of his time at BURST_FPS=12, scale 8;
--slow 4 repeats them, so a quarter-speed clip shows each capture ~2.5 times). A bar under each half is lit while his
fingers are on the pad. Encode: ffmpeg -framerate 60 -i OUTDIR/%05d.png -c:v libx264 -pix_fmt yuv420p clip.mp4"""
import argparse, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("replay"); ap.add_argument("before"); ap.add_argument("after"); ap.add_argument("out")
ap.add_argument("--scale", type=float, default=8); ap.add_argument("--slow", type=float, default=1)
a = ap.parse_args()


def run(d):
    t0 = float(open(f"{d}/v/t0").read()); r0 = float(open(f"{d}/replay.t0").read())
    rows = [l.split() for l in open(f"{d}/v/frames.txt")]
    return np.array([int(ms) / 1000 - (r0 - t0) for _, ms in rows]) / a.scale, [f"{d}/v/{i}.png" for i, _ in rows]


ev = [l.split() for l in open(a.replay) if l.strip() and not l.startswith("#")]
down, sb = [], None
for m, k, *_ in ev:
    if k == "SB": sb = float(m) / 1000
    elif k in ("SE", "SC"): down.append((sb, float(m) / 1000))
(tb, fb), (ta, fa) = run(a.before), run(a.after)
os.makedirs(a.out, exist_ok=True)
try: font = ImageFont.truetype("DejaVuSans-Bold.ttf", 20)
except OSError: font = ImageFont.load_default()
t, n, t_end = -0.15, 0, max(e for _, e in down) + 0.7
while t <= t_end:
    halves = []
    for ts, fs, label in ((tb, fb, "BEFORE (old: starts after lift)"), (ta, fa, "AFTER (follows the fingers)")):
        im = Image.open(fs[int(np.argmin(np.abs(ts - t)))]).convert("RGB")
        c = Image.new("RGB", (im.width, im.height + 64), (18, 18, 20)); c.paste(im, (0, 34))
        d = ImageDraw.Draw(c); d.text((12, 6), label, fill=(240, 240, 240), font=font)
        on = any(s <= t <= e for s, e in down)
        d.rectangle([12, im.height + 42, im.width - 12, im.height + 56], fill=(255, 160, 40) if on else (60, 60, 64))
        d.text((im.width - 190, 6), f"t = {max(t, 0):.2f} s" + (f"  (1/{a.slow:g} speed)" if a.slow != 1 else ""), fill=(200, 200, 200), font=font)
        halves.append(c)
    W, H = halves[0].width, halves[0].height
    f = Image.new("RGB", (2 * W + 8, H), (0, 0, 0)); f.paste(halves[0], (0, 0)); f.paste(halves[1], (W + 8, 0))
    f.save(f"{a.out}/{n:05d}.png", compress_level=1)
    n += 1; t += 1 / 60 / a.slow
print(f"{n} frames ({n / 60:.1f} s at 60 fps), {W * 2 + 8}x{H}; bar lit = fingers on the pad")
