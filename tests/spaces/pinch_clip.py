#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""LPAD2: side-by-side BEFORE | AFTER clip of the Launchpad pinch replay (two CAST=1 runs of steps/launchpad-replay.sh).
    pinch_clip.py PINCHES.replay BEFORE_RUN AFTER_RUN OUTDIR [--from S] [--to S] [--slow 1]
A run dir holds cast.mkv (variable frame rate: KWin only sends damaged frames), pts.txt (one pts per frame, s), kwin.log
(LPREPLAY <epoch ms> <replay ms> ... per fired event) and macdock.log (launchpad-frame <epoch ms> <progress> ...).
Time base: replay time (ms of his recording). Video pts -> replay time: the offset at which most screen changes come 0-60 ms
after a Dock Launchpad frame (launchpad-frame lines), over the whole run; so latency inside the script/Dock stays visible (the
anchor is the Dock's own frames, not the input events). A single-frame anchor was 0.2-0.27 s off (LPAD3).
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
    lp = [re.search(r"launchpad-frame (\d+) ", l) for l in open(f"{d}/macdock.log")]
    dock = np.array(sorted(int(m[1]) / 1000 - base for m in lp if m))  # Dock frames, replay s
    pts = np.array([float(x) for x in open(f"{d}/pts.txt") if x.strip()])
    fdir = f"{d}/frames"
    if not os.path.isdir(fdir) or len(os.listdir(fdir)) != len(pts):
        os.makedirs(fdir, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{d}/cast.mkv", "-fps_mode", "passthrough", f"{fdir}/%05d.png"],
                       check=True)
    files = [f"{fdir}/{i + 1:05d}.png" for i in range(len(pts))]
    def small(p): return np.asarray(Image.open(p).convert("L").resize((204, 128)), dtype=np.float32)
    sm = [small(f) for f in files]
    vt = pts[np.r_[False, [np.abs(sm[i] - sm[i - 1]).mean() > 0.3 for i in range(1, len(sm))]]]
    # video pts -> replay s: the offset where most screen changes come 0-60 ms after a Dock Launchpad frame (whole run)
    def score(off):
        v = vt + off; j = np.searchsorted(dock, v) - 1
        return np.mean((j >= 0) & (v - dock[np.clip(j, 0, None)] <= 0.06))
    offs = np.arange(-6, 6, 0.005); sc = np.array([score(o) for o in offs]); off = offs[sc.argmax()]
    print(f"{d}: {len(dock)} Dock frames, {len(vt)} screen changes, offset {off:.3f} s, {sc.max():.0%} of changes follow a Dock frame")
    t = vt + off; ta_ = pts + off; lat, mov, last, f1, fup = [], [], [], [], []
    for k, (b, e) in enumerate(pinches[1:], 1):   # pinch 1 = cold first open, left out
        nxt = pinches[k + 1][0] if k + 1 < len(pinches) else e + 1.0
        ts = t[(t >= b) & (t < nxt)]
        if not len(ts): continue
        lat.append(ts[0] - b); mov.append(((ts <= e)).sum()); last.append(ts[-1] - b)
        # how far the picture already is from its start to its end state (image distance; 0 = start, 1 = end)
        i0 = max(int(np.searchsorted(ta_, b, side="right")) - 1, 0); i1 = max(int(np.searchsorted(ta_, nxt - 0.001, side="right")) - 1, 0)
        span = np.abs(sm[i1] - sm[i0]).mean()
        if span < 3: continue   # no open/close in this pinch (cancelled)
        fr = lambda i: 1 - np.abs(sm[i] - sm[i1]).mean() / span
        f1.append(fr(int(np.searchsorted(ta_, ts[0]))))
        fup.append(fr(max(int(np.searchsorted(ta_, e, side="right")) - 1, 0)))
    print(f"  screen, {len(lat)} pinches (median): 1st change {np.median(lat) * 1000:.0f} ms after finger-down, "
          f"{np.median(mov):.0f} changed frames while the fingers move, last change {np.median(last) * 1000:.0f} ms after down; "
          f"{len(f1)} open/close: 1st changed frame already {np.median(f1):.0%} of the way, at finger-up {np.median(fup):.0%}")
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
