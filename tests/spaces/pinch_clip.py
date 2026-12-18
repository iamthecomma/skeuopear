#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""LPAD2: side-by-side BEFORE | AFTER clip of the Launchpad pinch replay (two CAST=1 runs of steps/launchpad-replay.sh).
    pinch_clip.py PINCHES.replay BEFORE_RUN AFTER_RUN OUTDIR [--from S] [--to S] [--slow 1]
A run dir holds cast.mkv (variable frame rate: KWin only sends damaged frames), pts.txt (one pts per frame, s), kwin.log
(LPREPLAY <epoch ms> <replay ms> ... per fired event) and macdock.log (launchpad-frame <epoch ms> <progress> ...).
Time base: replay time (ms of his recording). Video -> epoch: the first video frame that changes after the replay starts
is the compositor frame showing the Launchpad's first drawn frame (first launchpad-frame with progress > 0 in macdock.log),
so latency inside the Dock/script stays visible (the anchor is the Dock's own frame, not the input event).
Each output frame (60 fps of --slow-dilated replay time) takes the newest captured frame at or before that time (what was on
screen). A bar under each half is lit while his fingers are on the pad; the number is his finger scale.
Encode: ffmpeg -framerate 60 -i OUTDIR/%05d.png -c:v libx264 -pix_fmt yuv420p -r 60 clip.mp4"""
import argparse, os, re, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("replay"); ap.add_argument("before"); ap.add_argument("after"); ap.add_argument("out")
ap.add_argument("--from", dest="t_from", type=float, default=None, help="replay s to start (default: 0.3 s before 1st pinch)")
ap.add_argument("--to", dest="t_to", type=float, default=None, help="replay s to stop (default: 0.8 s after last pinch)")
ap.add_argument("--slow", type=float, default=1)
a = ap.parse_args()

# his pinches: PB .. PE/PC, finger scale per PU
pinches, scale_at, cur = [], [], None
for l in open(a.replay):
    f = l.split()
    if not f or f[0].startswith("#"): continue
    t, k = float(f[0]) / 1000, f[1]
    if k == "PB": cur = t
    elif k in ("PE", "PC") and cur is not None: pinches.append((cur, t)); cur = None
    elif k == "PU": scale_at.append((t, float(f[3])))


def run(d):
    ev = [re.search(r"LPREPLAY (\d+) ([\d.]+) ", l) for l in open(f"{d}/kwin.log")]
    base = float(np.median([int(m[1]) / 1000 - float(m[2]) / 1000 for m in ev if m]))  # epoch of replay t=0
    lp = [re.search(r"launchpad-frame (\d+) ([\d.]+)", l) for l in open(f"{d}/macdock.log")]
    first = min(int(m[1]) / 1000 for m in lp if m and float(m[2]) > 0 and int(m[1]) / 1000 > base)
    pts = np.array([float(x) for x in open(f"{d}/pts.txt") if x.strip()])
    fdir = f"{d}/frames"
    if not os.path.isdir(fdir) or len(os.listdir(fdir)) != len(pts):
        os.makedirs(fdir, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{d}/cast.mkv", "-fps_mode", "passthrough", f"{fdir}/%05d.png"],
                       check=True)
    files = [f"{fdir}/{i + 1:05d}.png" for i in range(len(pts))]
    # first frame after the replay starts that differs from the one before it (video pts of replay start unknown: use the
    # frame shown just before the Dock's first Launchpad frame as baseline -> first changed frame after it)
    def small(p): return np.asarray(Image.open(p).convert("L").resize((128, 80)), dtype=np.float32)
    # candidate: frames whose pts gap to the previous is long (idle) then change; scan for the first big change
    prev = small(files[0]); anchor = None
    for i in range(1, len(files)):
        cur_ = small(files[i])
        if np.abs(cur_ - prev).mean() > 1.5 and pts[i] > 0.5: anchor = i; break
        prev = cur_
    off = first - base - pts[anchor]  # replay s = pts + off
    print(f"{d}: replay base {base:.3f}, Dock 1st frame at replay {first - base:.3f} s, video anchor frame {anchor} pts {pts[anchor]:.3f}")
    return pts + off, files


(tb, fb), (ta, fa) = run(a.before), run(a.after)
t0 = a.t_from if a.t_from is not None else pinches[0][0] - 0.3
t1 = a.t_to if a.t_to is not None else pinches[-1][1] + 0.8
os.makedirs(a.out, exist_ok=True)
try: font = ImageFont.truetype("DejaVuSans-Bold.ttf", 18)
except OSError: font = ImageFont.load_default()
sa = np.array(scale_at)
t, n = t0, 0
while t <= t1:
    on = any(s <= t <= e for s, e in pinches)
    sc = sa[np.searchsorted(sa[:, 0], t, side="right") - 1, 1] if on and t >= sa[0, 0] else None
    halves = []
    for ts, fs, label in ((tb, fb, "BEFORE"), (ta, fa, "AFTER")):
        i = max(int(np.searchsorted(ts, t, side="right")) - 1, 0)
        im = Image.open(fs[i]).convert("RGB")
        c = Image.new("RGB", (im.width, im.height + 60), (18, 18, 20)); c.paste(im, (0, 30))
        d = ImageDraw.Draw(c); d.text((10, 5), label, fill=(240, 240, 240), font=font)
        d.text((im.width - 230, 5), f"t = {t - t0:5.2f} s" + (f"  (1/{a.slow:g} speed)" if a.slow != 1 else ""),
               fill=(200, 200, 200), font=font)
        d.rectangle([10, im.height + 38, im.width - 110, im.height + 52], fill=(255, 160, 40) if on else (60, 60, 64))
        if sc is not None: d.text((im.width - 100, im.height + 34), f"x{sc:.2f}", fill=(255, 190, 90), font=font)
        halves.append(c)
    W, H = halves[0].width, halves[0].height
    fr = Image.new("RGB", (2 * W + 8, H), (0, 0, 0)); fr.paste(halves[0], (0, 0)); fr.paste(halves[1], (W + 8, 0))
    fr.save(f"{a.out}/{n:05d}.png", compress_level=1)
    n += 1; t += 1 / 60 / a.slow
print(f"{n} frames ({n / 60:.1f} s at 60 fps), {2 * W + 8}x{H}; replay {t0:.2f}-{t1:.2f} s; bar lit = fingers on the pad")
