#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""MC1: progress-vs-finger plot from two MODE=video runs of tests/missioncontrol/steps.sh (before = old script, after = ours).
    plot.py REPLAY BEFORE_DIR AFTER_DIR OUT_PREFIX [--scale 8]
Visual progress of a frame = its projection between the closed-desktop frame (mean of the after run's frames before the replay
starts) and the open-Overview frame (mean of the 5 after frames farthest from it), on 160x100 greys: 0 = desktop, 1 = Overview.
It is a proxy (windows move and fade at once, so it is not linear in KWin's own progress). Finger progress = cumulative dy of
the swipe / 200 (KWin's swipe distance), from the state the swipe started in; drawn only while the fingers are down.
Time axis = his real time (run time / scale). Frame times are lined up with the replay by wall clock (v/t0, replay.t0).
Writes OUT_PREFIX.png, OUT_PREFIX.csv and prints the numbers."""
import argparse, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("replay"); ap.add_argument("before"); ap.add_argument("after"); ap.add_argument("out")
ap.add_argument("--scale", type=float, default=8)
a = ap.parse_args()


def frames(d):
    t0 = float(open(f"{d}/v/t0").read()); r0 = float(open(f"{d}/replay.t0").read())
    rows = [l.split() for l in open(f"{d}/v/frames.txt")]
    ts = np.array([int(ms) / 1000 - (r0 - t0) for _, ms in rows]) / a.scale  # his time, 0 = replay start
    ims = np.stack([np.asarray(Image.open(f"{d}/v/{i}.png").convert("L").resize((160, 100), Image.BILINEAR), float)
                    for i, _ in rows])
    return ts, ims


ev = [l.split() for l in open(a.replay) if l.strip() and not l.startswith("#")]
ev = [(float(m) / 1000, k, float(dy)) for m, k, _f, _dx, dy in ev]
swipes, cur = [], None
for t, k, dy in ev:
    if k == "SB": cur = [t, None, [(t, 0.0)]]
    elif k == "SU": cur[2].append((t, cur[2][-1][1] + dy))
    elif k in ("SE", "SC"): cur[1] = t; swipes.append(cur)

ta, ia = frames(a.after); tb, ib = frames(a.before)
f0 = ia[ta < -0.1 / a.scale].mean(0)
dist = ((ia - f0) ** 2).sum((1, 2)); f1 = ia[np.argsort(dist)[-5:]].mean(0)
axis = (f1 - f0).ravel(); nn = axis @ axis
vis = lambda ims: ((ims - f0).reshape(len(ims), -1) @ axis) / nn
pa, pb = vis(ia), vis(ib)

def at(ts, p, t): return float(np.interp(t, ts, p))

# finger target (the after mapping: up opens from closed, down closes from open), start state read from the after run
fing = []
for sb, se, pts in swipes:
    start = 1 if at(ta, pa, sb - 0.002) > 0.5 else 0
    for t, cum in pts:
        q = min(max(-cum / 200 if start == 0 else cum / 200, 0), 1)
        fing.append((t, q if start == 0 else 1 - q))
    fing.append((se, np.nan))
ft = np.array([t for t, _ in fing]); fq = np.array([q for _, q in fing])

# numbers: while fingers are down, |after visual - finger|; lag = shift of finger curve that best fits the after visual
down = np.zeros_like(ta, bool)
for sb, se, _ in swipes: down |= (ta >= sb) & (ta <= se)
fa = np.interp(ta, ft[~np.isnan(fq)], fq[~np.isnan(fq)])
err = np.abs(pa - fa)[down]
lags = np.arange(0, 0.101, 0.004)
lagerr = [np.nanmean(np.abs(pa[down] - np.interp(ta[down] - L, ft[~np.isnan(fq)], fq[~np.isnan(fq)]))) for L in lags]
best = lags[int(np.argmin(lagerr))]
out = []
out.append(f"after: frames {len(ta)} ({len(ta) / (ta[-1] - ta[0]):.0f}/s his time), fingers-down frames {down.sum()}, "
           f"|visual-finger| median {np.median(err):.3f} p90 {np.percentile(err, 90):.3f}, best-fit lag {best * 1000:.0f} ms")
for n, (sb, se, pts) in enumerate(swipes):
    m = (ta >= sb) & (ta <= se); mb = (tb >= sb) & (tb <= se)
    ra = at(ta, pa, se + 0.6); rb = at(tb, pb, se + 0.6)
    # before: time from lift to the visual crossing halfway between its value at lift and its value 0.6 s later
    vb0 = at(tb, pb, se); half = (vb0 + rb) / 2
    after_lift = (tb > se) & (tb < se + 0.6)
    cross = next((t - se for t, v in zip(tb[after_lift], pb[after_lift]) if abs(v - vb0) >= abs(half - vb0) and abs(rb - vb0) > 0.2), None)
    out.append(f"swipe {n}: {sb:.3f}-{se:.3f} s, finger end {fq[~np.isnan(fq)][np.searchsorted(ft[~np.isnan(fq)], se) - 1]:.2f}; "
               f"after: visual range while down {pa[m].min():.2f}..{pa[m].max():.2f}, 0.6 s after lift {ra:.2f}; "
               f"before: while down {pb[mb].min():.2f}..{pb[mb].max():.2f}, 0.6 s after lift {rb:.2f}"
               + (f", halfway {cross * 1000:.0f} ms after lift" if cross is not None else ""))
print("\n".join(out))
with open(a.out + ".txt", "w") as fh: fh.write("\n".join(out) + "\n")
with open(a.out + ".csv", "w") as fh:
    fh.write("run,t_s,visual\n")
    fh.writelines(f"after,{t:.4f},{v:.4f}\n" for t, v in zip(ta, pa)); fh.writelines(f"before,{t:.4f},{v:.4f}\n" for t, v in zip(tb, pb))

# plot (PIL: no matplotlib here)
W, H, L, R, T, B = 1600, 860, 70, 20, 40, 40
img = Image.new("RGB", (W, H), (28, 28, 30)); d = ImageDraw.Draw(img)
try: font = ImageFont.truetype("DejaVuSans.ttf", 15)
except OSError: font = ImageFont.load_default()
t_lo, t_hi = -0.05, max(se for _, se, _ in swipes) + 0.6
ph = (H - T - B) // 2 - 30
for k, (name, ts, p) in enumerate((("BEFORE: old script (Overview starts after the fingers lift)", tb, pb),
                                   ("AFTER: skeuopear_missioncontrol (Overview follows the fingers)", ta, pa))):
    y0 = T + k * (ph + 60); x = lambda t: L + (t - t_lo) / (t_hi - t_lo) * (W - L - R); y = lambda v: y0 + ph - v * ph
    d.text((L, y0 - 25), name, fill=(235, 235, 235), font=font)
    for sb, se, _ in swipes: d.rectangle([x(sb), y0, x(se), y0 + ph], fill=(48, 48, 58))
    for v in (0, 0.5, 1):
        d.line([L, y(v), W - R, y(v)], fill=(80, 80, 80)); d.text((8, y(v) - 8), f"{v:.1f}", fill=(200, 200, 200), font=font)
    for s in np.arange(0, t_hi, 0.5):
        d.line([x(s), y0 + ph, x(s), y0 + ph + 5], fill=(200, 200, 200)); d.text((x(s) - 10, y0 + ph + 8), f"{s:.1f}s", fill=(200, 200, 200), font=font)
    seg = []
    for t, q in fing:
        if np.isnan(q):
            if len(seg) > 1: d.line(seg, fill=(255, 160, 40), width=3)
            seg = []
        else: seg.append((x(t), y(q)))
    m = (ts >= t_lo) & (ts <= t_hi)
    d.line([(x(t), y(v)) for t, v in zip(ts[m], p[m])], fill=(90, 170, 255), width=2)
d.text((L, H - 22), "orange = fingers (swipe distance / 200, while down; shaded = fingers on the pad)   blue = what the screen shows "
       "(frame projected between desktop 0 and open Overview 1)   time = his real time", fill=(220, 220, 220), font=font)
img.save(a.out + ".png")
