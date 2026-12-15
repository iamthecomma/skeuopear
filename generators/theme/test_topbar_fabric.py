#!/usr/bin/env python3
"""Guard for topbar_fabric.py (round SKEUOPEAR R1L2, 2026-12-15): the knobs the lab drives stay seamless, deterministic,
in range, near the reference tone, and each knob really changes the cloth.

    python3 generators/theme/test_topbar_fabric.py        exit 0 clean, 1 a failure (each named)
"""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import topbar_fabric as TF                                  # noqa: E402

fails = []


def check(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name + (f"  ({detail})" if detail and not cond else ""))
    if not cond:
        fails.append(name)


D = TF.Fabric()
# 1. seamless: the wrap step is no bigger than the steps the weave has inside the tile (8 sizes x @1x/@2x x 2 seeds)
worst = max(TF.seam_error(TF.fabric_tile(TF.Fabric(weave_scale=w, seed=s), sc))
            for w in (0.8, 1.1, 1.4, 1.9, 2.3, 3.0, 3.7, 4.0) for sc in (1, 2) for s in (1, 7))
check("seam <= 1.10 x largest inner step", worst <= 1.10, f"{worst:.2f}")
# negative control: the same tile with a left-to-right ramp (not periodic) must fail the seam check
t = TF.fabric_tile(D, 2)
ramp = t + np.linspace(0, 12, t.shape[1])[None, :, None]
check("negative control: ramped tile fails the seam check", TF.seam_error(ramp) > 1.10, f"{TF.seam_error(ramp):.2f}")
# 2. deterministic per seed, different across seeds
check("same seed = same cloth", np.array_equal(TF.fabric_tile(D), TF.fabric_tile(TF.Fabric())))
check("other seed = other cloth", not np.array_equal(TF.fabric_tile(D), TF.fabric_tile(TF.Fabric(seed=8))))
# 3. defaults sit on the reference tone (#1c2028 = 28,32,40) and stay subtle (D2: std ~3-4 at @2x)
st = TF.stats(t)
check("default mean within 2 levels of the tone", max(abs(a - b) for a, b in zip(st["mean_rgb"], (28, 32, 40))) <= 2, st)
check("default @2x std 2-5", 2 <= st["std"] <= 5, st)
# 4. each knob moves the cloth; contrast raises the spread monotonically
for k, lo, hi in (("weave_scale", 0.9, 3.4), ("grain", 0, 1), ("contrast", 0.15, 1), ("highlight", 0, 1), ("streaks", 0, 1)):
    a = TF.bar(TF.Fabric.from_dict({k: lo}), 200, scale=2); b = TF.bar(TF.Fabric.from_dict({k: hi}), 200, scale=2)
    check(f"knob {k} changes the bar", np.abs(a - b).mean() > 0.5, f"{np.abs(a - b).mean():.2f}")
stds = [TF.stats(TF.fabric_tile(TF.Fabric(contrast=c), 2))["std"] for c in (0.15, 0.45, 0.75, 1.0)]
check("contrast raises the spread", all(x < y for x, y in zip(stds, stds[1:])), stds)
# 5. out-of-range values are clamped, unknown knobs refused
check("weave_scale clamped", TF.Fabric.from_dict({"weave_scale": 99}).weave_scale == 4.0)
try:
    TF.Fabric.from_dict({"wave": 1}); check("unknown knob refused", False)
except KeyError:
    check("unknown knob refused", True)
# 6. @2x tile is twice the size and the same look (mean within 1 level)
m1, m2 = TF.stats(TF.fabric_tile(D, 1))["mean_rgb"], st["mean_rgb"]
check("@2x size", TF.fabric_tile(D, 2).shape[:2] == (2 * TF.TILE, 2 * TF.TILE))
check("@1x/@2x same mean", max(abs(a - b) for a, b in zip(m1, m2)) <= 1.0, (m1, m2))
sys.exit(1 if fails else 0)
