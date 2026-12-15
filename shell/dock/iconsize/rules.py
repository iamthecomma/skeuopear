#!/usr/bin/env python3
"""Icon-size rules (round SKEUOPEAR R1L2, 2026-12-15): one scale factor per icon from its footprint (measure.py).

Every rule is  s = T / size(f)  and then two limits that are the same for all rules:
  * box: the scaled bbox never leaves the box (s <= 1 / max(w, h)) — nothing is cut;
  * clamp 0.75..1.40: a broken measurement (empty icon, a stray pixel) can never blow an icon up or shrink it to nothing.
T is not a knob: it is set so the MEDIAN icon of the set comes out at the same optical size for every rule
(median sqrt(solid) * s = REF), so rules are compared at equal overall size.
"""
from __future__ import annotations
import math
import numpy as np

REF = 0.72            # median optical size: sqrt(solid area) of the median icon after scaling (box = 1)
CLAMP = (0.75, 1.40)


def _sizes(f, rule, alpha=0.5, cap=1.0):
    w, h, sil, sol = f["w"], f["h"], max(f["sil"], 1e-4), max(f.get("solid", f["sil"]), 1e-4)
    bb = math.sqrt(max(w * h, 1e-4))
    if rule == "A":   return h                                   # D3 'a': same visible height
    if rule == "B":   return max(w, h)                           # fit the longest side (classic "fit in box")
    if rule == "C":   return bb                                  # same bbox area (both axes, shape-blind)
    if rule == "D":   return math.sqrt(sil)                      # same silhouette area = optical weight (D2 'optical')
    if rule == "E":   return math.sqrt(sol)                      # same SOLID area (gaps the eye bridges closed) + cap
    if rule == "G":   return bb ** 0.5 * math.sqrt(sol) ** 0.5          # F rounded: equal blend, cap 0.90
    if rule == "F":   return bb ** alpha * math.sqrt(sol) ** (1 - alpha)   # blend bbox / solid area (fitted) + cap
    raise KeyError(rule)


RULES = {
    "A": "Same visible height (D3 option a)",
    "B": "Fit the longest side",
    "C": "Same bounding-box area (√w·h)",
    "D": "Same silhouette area (optical weight, D2)",
    "E": "Same solid area (gaps closed) + cap",
    "F": "Blend box area × solid area + cap (fitted)",
    "G": "Equal blend box × solid area + cap 0.90",
}
CAPS = {"E": 0.90, "F": 0.90, "G": 0.90}          # longest visible side, fraction of the box (Material keyline circle = 0.917)


def scales(fps: list[dict], rule: str, alpha: float = 0.5, cap: float | None = None) -> np.ndarray:
    cap = CAPS.get(rule, 1.0) if cap is None else cap
    size = np.array([_sizes(f, rule, alpha) for f in fps])
    opt = np.array([math.sqrt(max(f.get("solid", f["sil"]), 1e-4)) for f in fps])
    longest = np.array([max(f["w"], f["h"], 1e-3) for f in fps])

    def apply(T):
        s = T / size
        s = np.minimum(s, cap / longest)
        s = np.minimum(s, 1.0 / longest)
        return np.clip(s, *CLAMP)
    lo, hi = 0.05, 3.0                                         # T so the median optical size = REF (bisection)
    for _ in range(60):
        mid = (lo + hi) / 2
        if np.median(opt * apply(mid)) < REF:
            lo = mid
        else:
            hi = mid
    return apply((lo + hi) / 2)


def after(fps, s):
    W = np.array([f["w"] for f in fps]) * s
    H = np.array([f["h"] for f in fps]) * s
    A = np.array([math.sqrt(f.get("solid", f["sil"])) for f in fps]) * s     # optical size = solid area (gaps closed)
    return W, H, A


def cv(x):
    return float(np.std(x) / np.mean(x))


def score(fps, s) -> dict:
    """'Coherent in both axes' + 'optical weight' as numbers: spread (coefficient of variation) of visible height, visible
    width and optical size (sqrt silhouette) across the set; score = RMS of the three (lower = more even)."""
    W, H, A = after(fps, s)
    c = dict(cvH=cv(H), cvW=cv(W), cvA=cv(A))
    c["score"] = math.sqrt((c["cvH"] ** 2 + c["cvW"] ** 2 + c["cvA"] ** 2) / 3)
    c["maxmin_long"] = float(np.max(np.maximum(W, H)) / np.min(np.maximum(W, H)))
    # worst single icon: its largest deviation from the set's median on any of the three (as a fraction, 0.2 = 20 %)
    dev = np.maximum.reduce([np.abs(np.log(X / np.median(X))) for X in (H, W, A)])
    c["worst"] = float(np.exp(dev.max()) - 1)
    c["worst_i"] = int(dev.argmax())
    return c
