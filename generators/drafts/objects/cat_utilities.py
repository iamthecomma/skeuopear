"""Menu category Utilities: three different objects.
a  Patch — the embroidered merit-badge patch (catkit.py) with a wrench stitched on.
b  Toolbox — a red steel cantilever toolbox with its folding handle and latches, a screwdriver and pliers peeking out.
c  Tape measure — a chunky yellow tape measure with a black grip band, its marked steel blade pulled out and hooked.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import catkit as K

TITLES = {"a": "Patch", "b": "Toolbox", "c": "Tape measure"}


def a() -> str:
    return K.patch(Icon(), "#8a2a1e", "#d8b060", K.wrench)


def b() -> str:
    ic = Icon()
    ic.contact(128, 222, 118, 9, 0.6)
    red = lambda y0, y1: ic.lin([(0, "#f06a58"), (0.2, "#d0281e"), (0.8, "#8a1008"), (1, "#5a0804")], 0, y0, 0, y1)
    chrome = lambda x0, x1: ic.lin([(0, "#ffffff"), (0.4, "#b8bcc2"), (1, "#4a4d54")], x0, 0, x1, 0)
    # tools peeking out of the lid (behind it): screwdriver and pliers
    with ic.group(transform="rotate(-18 92 86)"):
        ic.solid(rrect(88, 30, 8, 56, 2), chrome(88, 96), "#1e2024", 1)
        ic.solid(rrect(80, 70, 24, 40, 8), ic.lin([(0, "#f8d860"), (0.5, "#e8a818"), (1, "#8a5a04")], 80, 0, 104, 0), "#3a2402", 1.2)
    with ic.group(transform="rotate(16 170 90)"):
        for sx in (-1, 1):
            ic.solid(poly([(170 + sx * 3, 40), (170 + sx * 9, 70), (170 + sx * 14, 110), (170 + sx * 6, 110), (170 + sx * 2, 72)]), chrome(160, 180), "#1e2024", 1)
        ic.solid(circle(170, 70, 5), chrome(165, 175), "#1e2024", 1)
        for sx in (-1, 1):
            ic.solid(rrect(170 + sx * 10 - 5, 92, 10, 24, 4), "#2f6ad8", "#0a1a4a", 1)
    # handle: bent steel rod with a black grip
    ic.path("M60 104V78C60 66 66 60 78 60H178C190 60 196 66 196 78V104", stroke="#1e2024", sw=11, extra=' stroke-linejoin="round"')
    ic.path("M60 104V78C60 66 66 60 78 60H178C190 60 196 66 196 78V104", stroke="#c9ccd1", sw=7, extra=' stroke-linejoin="round"')
    ic.path("M62 102V78C62 68 68 62 78 62H120", stroke="#fff", sw=1.6, op=0.7)
    ic.solid(rrect(98, 52, 60, 18, 8), ic.lin([(0, "#4a4d54"), (1, "#0e0f11")], 0, 52, 0, 70), "#000", 1.2)
    # lid (trapezoid) and body
    ic.solid(poly([(28, 136), (40, 100), (216, 100), (228, 136)]), red(100, 136), "#2a0402", 1.4)
    ic.path("M42 102H214", stroke="#ffb0a0", sw=1.6, op=0.8)
    ic.solid(rrect(20, 136, 216, 78, 5), red(136, 214), "#2a0402", 1.4)
    ic.path("M24 138H232", stroke="#ffb0a0", sw=1.4, op=0.7)
    # pressed ribs and the lid seam
    for k in range(3):
        y = 160 + k * 16
        ic.path(rrect(40, y, 176, 5, 2.5), fill="#6a0a04", op=0.7)
        ic.path(f"M42 {y + 5.5}H214", stroke="#ff8a78", sw=1, op=0.6)
    ic.path("M20 136H236", stroke="#2a0402", sw=2)
    # latches
    for x in (54, 202):
        ic.solid(rrect(x - 11, 126, 22, 26, 3), chrome(x - 11, x + 11), "#1e2024", 1.1)
        ic.path(f"M{x - 6} 132H{x + 6}", stroke="#4a4d54", sw=1.6)
        ic.solid(circle(x, 145, 3), "#4a4d54", "#1e2024", 0.6)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 222, 116, 9, 0.6)
    cx, cy, R = 104, 124, 84
    # blade first (it comes out from under the case, bottom right), a flat steel strip with marks
    by0, by1 = 186, 206
    ic.solid(poly([(150, by0), (238, by0), (238, by1), (150, by1)]), ic.lin([(0, "#fff8c8"), (0.5, "#f2d84a"), (1, "#a88a10")], 0, by0, 0, by1), "#3a2e04", 1.2)
    for k in range(18):
        x = 156 + k * 4.6
        ic.path(f"M{f(x)} {by0}V{by0 + (10 if k % 5 == 0 else 5)}", stroke="#1d1f22", sw=1)
    for k, x in enumerate((168, 191, 214)):
        ic.path(rrect(x - 3, by0 + 12, 6, 6, 1), fill="#d8352a" if k == 1 else "#1d1f22")
    # hook at the end
    ic.solid(poly([(236, by0 - 8), (246, by0 - 8), (246, by1 + 2), (236, by1 + 2)]), ic.lin([(0, "#f4f6f8"), (1, "#5a5f66")], 236, 0, 246, 0), "#1e2024", 1.1)
    # the case: rounded square body in safety yellow
    case = rrect(cx - R, cy - R + 8, 2 * R, 2 * R - 8, 44)
    ic.solid(case, ic.lin([(0, "#fff08a"), (0.3, "#f6c21e"), (0.85, "#b88a0a"), (1, "#7a5a04")], cx - R, cy - R, cx + R, cy + R), "#2a2002", 1.5)
    ic.path(f"M{cx - R + 40} {cy - R + 10}H{cx + R - 40}", stroke="#fffbe0", sw=1.8, op=0.9)
    # black rubber grip band round the rim (a ring segment on the right side and bottom)
    ic.solid(rrect(cx - R + 10, cy - R + 18, 2 * R - 20, 2 * R - 28, 36), ic.lin([(0, "#4a4d54"), (1, "#0e0f11")], 0, cy - R, 0, cy + R), "#000", 1.1)
    ic.solid(circle(cx, cy + 4, R - 30), ic.rad([(0, "#fff08a"), (0.6, "#f6c21e"), (1, "#a8780a")], cx - 20, cy - 20, R), "#2a2002", 1.2)
    # center badge and screw
    ic.solid(circle(cx, cy + 4, 22), ic.lin([(0, "#f4f6f8"), (0.5, "#b8bcc2"), (1, "#5a5f66")], 0, cy - 18, 0, cy + 26), "#1e2024", 1.2)
    ic.solid(circle(cx, cy + 4, 7), ic.rad([(0, "#fff"), (1, "#5a5f66")], cx - 2, cy + 2, 8), "#1e2024", 1)
    ic.path(f"M{cx - 5} {cy + 4}H{cx + 5}", stroke="#1e2024", sw=1.6)
    # lock button on top and the blade mouth bottom right
    ic.solid(rrect(cx - 12, cy - R - 2, 40, 16, 5), ic.lin([(0, "#d8352a"), (1, "#6a0a04")], 0, cy - R - 2, 0, cy - R + 14), "#2a0402", 1.1)
    ic.solid(rrect(cx + R - 30, by0 - 6, 30, by1 - by0 + 12, 4), ic.lin([(0, "#4a4d54"), (1, "#0e0f11")], 0, by0 - 6, 0, by1 + 6), "#000", 1.1)
    # belt clip hinted on the left edge
    ic.solid(rrect(cx - R - 6, cy - 30, 10, 70, 4), ic.lin([(0, "#f4f6f8"), (1, "#5a5f66")], cx - R - 6, 0, cx - R + 4, 0), "#1e2024", 1)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
