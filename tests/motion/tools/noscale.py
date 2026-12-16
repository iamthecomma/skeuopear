#!/usr/bin/env python3
"""No-stretch measure (R2Z): does any frame of a maximise/restore burst show the window's text at a scale other than 1?
    noscale.py RUNDIR APP X Y W H [--frame FX FY]
  Reference = a text crop of RUNDIR/APP-before.png (X Y W H relative to the window frame, frame top-left FX FY, default
  240 150 = steps/r2z.sh). For every frame of RUNDIR/APP-{max,restore}{1,2}/ from the first moving frame to the last one,
  the reference is resized by each test scale and matched over the whole frame (normalised cross-correlation, FFT);
  the best scale and its score are reported. Contents at scale 1 => best scale 1.00 in every frame; a stretch shows as
  a best scale away from 1 (or a low score at 1 with a higher one elsewhere). Writes RUNDIR/noscale-APP.json."""
import json, os, sys
import numpy as np
from PIL import Image, ImageChops

SCALES = [0.80, 0.90, 0.95, 0.98, 1.00, 1.02, 1.05, 1.10, 1.20, 1.35, 1.50, 1.75, 2.00]


def gray(im):
    return np.asarray(im.convert("L"), dtype=np.float64)


def ncc_max(img, tpl):
    """max normalised cross-correlation of tpl over img (valid positions), and where."""
    H, W = img.shape; h, w = tpl.shape
    t = tpl - tpl.mean(); tn = np.sqrt((t * t).sum())
    if tn < 1e-6:
        return 0.0, (0, 0)
    F = np.fft.rfft2(img, s=(H, W)); T = np.fft.rfft2(t[::-1, ::-1], s=(H, W))
    corr = np.fft.irfft2(F * T, s=(H, W))[h - 1:, w - 1:]          # valid part: top-left positions
    S = np.pad(img, ((1, 0), (1, 0))).cumsum(0).cumsum(1); S2 = np.pad(img * img, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    box = lambda A: A[h:, w:] - A[:-h, w:] - A[h:, :-w] + A[:-h, :-w]
    n = h * w; s1 = box(S); s2 = box(S2)
    var = np.maximum(s2 - s1 * s1 / n, 1e-6)
    r = corr / (np.sqrt(var) * tn)
    r[var < 1.0] = 0.0                                             # flat areas
    i = np.unravel_index(np.argmax(r), r.shape)
    return float(r[i]), (int(i[1]), int(i[0]))


def main():
    run, app = sys.argv[1], sys.argv[2]
    x, y, w, h = map(int, sys.argv[3:7])
    fx, fy = (int(sys.argv[8]), int(sys.argv[9])) if "--frame" in sys.argv else (240, 150)
    ref = Image.open(f"{run}/{app}-before.png").convert("RGB").crop((fx + x, fy + y, fx + x + w, fy + y + h))
    tpls = {s: gray(ref.resize((max(4, round(w * s)), max(4, round(h * s))), Image.LANCZOS)) for s in SCALES}
    out = {"crop": [x, y, w, h], "scales": SCALES, "bursts": {}}
    for b in os.environ.get("BURSTS", "max1 restore1 max2 restore2").split():  # RVJ: BURSTS env adds rev1 tilemax …
        d = f"{run}/{app}-{b}"
        if not os.path.isdir(d):
            continue
        fs = sorted(f for f in os.listdir(d) if f.endswith(".png"))
        ims = [Image.open(f"{d}/{f}").convert("RGB") for f in fs]
        mv = [i for i in range(1, len(ims)) if ImageChops.difference(ims[i], ims[i - 1]).getbbox()]
        if not mv:
            continue
        rows = []
        for i in range(max(0, mv[0] - 1), mv[-1] + 1):
            g = gray(ims[i])
            sc = {s: ncc_max(g, t) for s, t in tpls.items()}
            best = max(sc, key=lambda s: sc[s][0])
            rows.append({"frame": fs[i], "best": best, "score": round(sc[best][0], 4), "at1": round(sc[1.0][0], 4),
                         "pos1": sc[1.0][1], "next": round(max(v[0] for s, v in sc.items() if s != 1.0), 4)})
        out["bursts"][b] = rows
        bad = [r for r in rows if r["best"] != 1.0]
        print(f"{app}-{b}: {len(rows)} frames, best scale 1.00 in {len(rows) - len(bad)}/{len(rows)}; "
              f"score at 1: min {min(r['at1'] for r in rows):.3f} median {sorted(r['at1'] for r in rows)[len(rows) // 2]:.3f}; "
              f"best other scale max {max(r['next'] for r in rows):.3f}" + (f"; NOT 1: {[(r['frame'], r['best']) for r in bad]}" if bad else ""))
    json.dump(out, open(f"{run}/noscale-{app}.json", "w"), indent=1)


main()
