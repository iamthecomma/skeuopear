#!/usr/bin/env python3
"""Top-bar fabric: a code-drawn linen for the menu bar, from a few named numbers (round SKEUOPEAR R1L2, 2026-12-15).

Why: pack D2 (2026-12-15 02:55) — the user liked none of the three linens and will "choose later in the Atelier by
experimenting". So the texture is not a picture but six knobs he can move live; the lab (status/RUN1/R1L2-LAB-SPEC.md)
drives exactly these, and whatever he saves becomes `texture.topbar_fabric` in design/tokens.json (RUN 2; plasma.py's
topbar() then tiles fabric_tile() instead of its grain). Nothing here is chosen yet: DEFAULTS = the reference look
measured by D2 (mean #1c2028, flat, std ~3-4 levels).

Knobs (all plain numbers, so a slider maps 1:1):
  tone         base colour (hex)                          the bar's average colour; the reference is #1c2028
  weave_scale  thread width in px at @1x (0.8-4.0)        small = fine linen, big = canvas; @2x doubles it (same look)
  grain        fine speckle 0-1                           the dust/fibre noise on top of the threads
  contrast     thread relief 0-1                          how much each thread's bump and its neighbours differ
  highlight    light 0-1                                  thread sheen + the bar's top bevel line + soft top-to-bottom fall-off
  streaks      linen fibres 0-1                           long light/dark streaks both ways (the Lion/iOS linen look); 0 = plain cloth
  seed         int                                        same seed = same cloth

Model: a plain weave on a grid of `weave_scale` px. Warp threads run down, weft across; at each crossing the one on
top shows its rounded profile (bright ridge, darker flanks). Each thread has its own tone and slubs (a stretch a bit
thicker/lighter). Everything is periodic over the tile (whole number of thread pairs, FFT noise), so tiles join with no
seam at any size. Supersampled 4x and box-filtered, so sub-pixel threads (1.2 px) stay smooth, not moire.

numpy + PIL only (no Qt, no Atelier) so the build and the lab can both call it:
    python3 topbar_fabric.py OUT.png [--json '{"weave_scale": 1.6}'] [--bar 900] [--scale 2]
"""
from __future__ import annotations
import argparse, json
from dataclasses import dataclass, asdict, fields
import numpy as np

TILE = 128          # @1x tile size in px (the Plasma panel tiles it; @2x tile = 256)
SS = 4              # supersampling per axis


@dataclass
class Fabric:
    tone: str = "#1c2028"
    weave_scale: float = 1.4
    grain: float = 0.35
    contrast: float = 0.45
    highlight: float = 0.35
    streaks: float = 0.4
    seed: int = 7

    RANGES = {"weave_scale": (0.8, 4.0), "grain": (0, 1), "contrast": (0, 1), "highlight": (0, 1), "streaks": (0, 1)}

    @classmethod
    def from_dict(cls, d: dict) -> "Fabric":
        names = {f.name for f in fields(cls)}
        bad = set(d) - names
        if bad:
            raise KeyError(f"unknown fabric knob(s): {sorted(bad)}")
        f = cls(**d)
        for k, (lo, hi) in cls.RANGES.items():
            setattr(f, k, float(min(hi, max(lo, getattr(f, k)))))
        return f

    def to_dict(self) -> dict:
        return asdict(self)


def _hex(c: str) -> np.ndarray:
    c = c.lstrip("#")
    return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], float)


def _periodic_noise(n: int, rng, fx: float, fy: float) -> np.ndarray:
    """Seamless noise on an n x n grid: white noise low-passed in frequency space with cut-offs fx (across x) and fy
    (across y), in cycles per tile. Anisotropic cut-offs give streaks. Unit std."""
    w = rng.standard_normal((n, n))
    ky = np.fft.fftfreq(n)[:, None] * n
    kx = np.fft.fftfreq(n)[None, :] * n
    filt = np.exp(-((kx / max(fx, 1e-3)) ** 2 + (ky / max(fy, 1e-3)) ** 2))
    out = np.real(np.fft.ifft2(np.fft.fft2(w) * filt))
    return out / (out.std() + 1e-9)


def fabric_tile(p: Fabric, scale: int = 1, tile: int = TILE, ss: int = SS) -> np.ndarray:
    """RGB float array (tile*scale)^2, 0-255, seamless. ss = supersampling (SS for saved/built tiles; 2 = draft for live
    slider drags in the lab, ~3x faster, same look within ~1 level)."""
    N = tile * scale
    t_req = p.weave_scale * scale
    k = max(2, int(round(N / t_req / 2)) * 2)          # threads per tile: even, so over/under repeats across the seam
    t = N / k                                           # actual thread width (shown to the lab as the real value)
    rng = np.random.default_rng(p.seed)
    M = N * ss
    c = (np.arange(M) + 0.5) / ss                       # pixel-centre coordinates in tile px
    i = np.floor(c / t).astype(int) % k                 # thread index
    u = (c / t) % 1.0                                   # position across the thread 0..1
    # per-thread tone and slubs (periodic: indexed mod k; slubs vary along the thread with period N)
    tone_w = rng.normal(0, 1, k); tone_f = rng.normal(0, 1, k)
    slub_w = _periodic_noise(N, rng, 1.5, 6)            # along y for warp (column) threads
    slub_f = _periodic_noise(N, rng, 6, 1.5).T          # along x for weft (row) threads
    ys = (np.arange(M) // ss)
    xs = (np.arange(M) // ss)
    X_i, Y_i = np.meshgrid(i, i)                        # X_i = warp index (column), Y_i = weft index (row)
    U, V = np.meshgrid(u, u)
    warp_top = (X_i + Y_i) % 2 == 0
    prof_w = np.sin(np.pi * U) ** 0.8                   # rounded thread profile across its width
    prof_f = np.sin(np.pi * V) ** 0.8
    # along the float a thread dips where it goes under (ends of the crossing): taper by the other coordinate
    taper_w = 0.75 + 0.25 * np.sin(np.pi * V)
    taper_f = 0.75 + 0.25 * np.sin(np.pi * U)
    h = np.where(warp_top, prof_w * taper_w, prof_f * taper_f)
    ttone = np.where(warp_top, tone_w[X_i], tone_f[Y_i])
    slub = np.where(warp_top, slub_w[ys][:, xs], slub_f[ys][:, xs])
    # light from the top-left: brightness from height + its slope (cheap emboss), sheen on the ridge
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2     # wrap-around slope: the tile edge is no edge
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2
    light = -(gx + gy) * ss * 0.5
    L = (p.contrast * (0.55 * (h - 0.6) + 0.35 * light)
         + 0.10 * p.contrast * ttone + 0.08 * p.contrast * np.clip(slub, 0, None)
         + 0.25 * p.highlight * np.clip(h - 0.85, 0, None) / 0.15)
    # box-filter the supersampled field down to pixels
    L = L.reshape(N, ss, N, ss).mean(axis=(1, 3))
    # linen fibres: long streaks both ways (anisotropic periodic noise), then grain
    if p.streaks > 0:
        s = 0.6 * _periodic_noise(N, rng, 40 * scale, 2 * scale) + 0.4 * _periodic_noise(N, rng, 2 * scale, 40 * scale)
        L = L + p.streaks * 0.10 * s
    if p.grain > 0:
        L = L + p.grain * 0.06 * rng.standard_normal((N, N))
    base = _hex(p.tone)
    # L is a relative lightness change; ~ +-0.1 -> +-~4 levels on #1c2028 at the defaults (D2's reference std 3-4)
    gain = 38.0
    rgb = base[None, None, :] + gain * L[..., None] * (0.6 + 0.4 * base[None, None, :] / max(base.max(), 1))
    return np.clip(rgb, 0, 255)


def bar(p: Fabric, width: int, height: int = 22, scale: int = 1, ss: int = SS) -> np.ndarray:
    """The menu bar background (no text): tiled fabric + top bevel line + soft fall-off + bottom hairline. RGB 0-255."""
    tile = fabric_tile(p, scale, ss=ss)
    W, H = width * scale, height * scale
    reps = (H // tile.shape[0] + 1, W // tile.shape[1] + 1)
    img = np.tile(tile, (reps[0], reps[1], 1))[:H, :W].copy()
    y = (np.arange(H) + 0.5) / H
    img *= (1.0 + p.highlight * 0.10 * (0.5 - y))[:, None, None]            # lighter at the top, darker at the bottom
    img[:scale] = img[:scale] * (1 - 0.5 * p.highlight) + 255 * 0.5 * p.highlight * 0.35   # top bevel line
    img[-scale:] = img[-scale:] * 0.35                                       # hairline under the bar
    return np.clip(img, 0, 255)


def save_png(arr: np.ndarray, path: str):
    from PIL import Image
    Image.fromarray(arr.round().astype(np.uint8), "RGB").save(path)


def stats(arr: np.ndarray) -> dict:
    lum = arr.mean(axis=2)
    return {"mean_rgb": [round(float(v), 1) for v in arr.reshape(-1, 3).mean(0)], "std": round(float(lum.std()), 2)}


def seam_error(tile: np.ndarray) -> float:
    """Seam step / the largest step inside the tile, worst of x and y (<= 1.0 = the wrap is as smooth as
    the steps the weave has anyway; the seam always lands on a thread boundary, so the mean step is the wrong yardstick)."""
    worst = 0.0
    for a in (tile, tile.transpose(1, 0, 2)):
        steps = np.abs(np.diff(a, axis=1)).mean(axis=(0, 2))
        seam = np.abs(a[:, 0] - a[:, -1]).mean()
        worst = max(worst, float(seam / steps.max()))
    return worst


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--json", default="{}")
    ap.add_argument("--bar", type=int, default=0, help="render a bar this wide (px @1x) instead of a tile")
    ap.add_argument("--scale", type=int, default=1)
    a = ap.parse_args()
    f = Fabric.from_dict(json.loads(a.json))
    arr = bar(f, a.bar, scale=a.scale) if a.bar else fabric_tile(f, a.scale)
    save_png(arr, a.out)
    print(json.dumps({"knobs": f.to_dict(), **stats(arr)}))
