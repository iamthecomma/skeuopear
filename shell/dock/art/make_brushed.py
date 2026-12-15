#!/usr/bin/env python3
"""Pearluminium Dock grain: art/brushed.png, a 64x64 seamless tile of horizontal brushed-metal streaks drawn in code.
Each row gets one tone (the brush stroke), each pixel a little noise on top; the signed result becomes white (light)
or black (shade) at an alpha of its size, capped at 37 so the grain stays faint over the slab. Rows are independent,
so the tile repeats without seams in both directions. Deterministic for a seed.
    make_brushed.py [OUT]      (default: art/brushed.png next to this script)
Numbers match the earlier hand-made tile it replaces (RUN 2 review RVA, 2026-12-15): signed mean 2.3, row tone std 13.3,
in-row noise std 8.6, alpha 10/50/90 % = 2/12/27.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SIZE, SEED, ROW_STD, PIXEL_STD, BIAS, CAP = 64, 210, 13.3, 8.6, 2.3, 37


def tile(size=SIZE, seed=SEED):
    rng = np.random.default_rng(seed)
    s = BIAS + rng.normal(0, ROW_STD, (size, 1)) + rng.normal(0, PIXEL_STD, (size, size))
    grey = np.where(s > 0, 255, 0).astype(np.uint8)
    alpha = np.clip(np.rint(np.abs(s)), 0, CAP).astype(np.uint8)
    return Image.fromarray(np.dstack([grey, grey, grey, alpha]), "RGBA")


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("brushed.png")
    tile().save(out, optimize=True)
    print(out)
