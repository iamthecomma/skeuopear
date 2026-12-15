"""Settings › Fonts (preferences-desktop-font): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a serif capital A.
b  Type sort — one big lead letterpress sort lying on its side, its face toward us with the raised mirrored letter.
c  Dip pen — a wooden dip pen with a steel nib, resting on a glass inkwell full of blue-black ink.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Type sort", "c": "Dip pen"}


def a() -> str:
    return T.tile(Icon(), T.serif_a)


def b() -> str:
    ic = Icon()
    ic.contact(120, 232, 104, 8, 0.6)
    # the sort lying on its side, its letter face toward us; the long body runs back to the upper right
    fx0, fy0, fx1, fy1, dx, dy = 34, 84, 170, 226, 54, -56
    ic.solid(poly([(fx0, fy0), (fx0 + dx, fy0 + dy), (fx1 + dx, fy0 + dy), (fx1, fy0)]), ic.lin([(0, "#e8eaee"), (1, "#9aa0a8")], 0, fy0 + dy, 0, fy0), "#0e0f11", 1.3)
    ic.solid(poly([(fx1, fy0), (fx1 + dx, fy0 + dy), (fx1 + dx, fy1 + dy), (fx1, fy1)]), ic.lin([(0, "#6a6e76"), (1, "#2a2c30")], fx1, 0, fx1 + dx, 0), "#0e0f11", 1.3)
    for t in (0.62, 0.7):  # the nick runs along the body's top
        ic.path(f"M{f(fx0 + dx * t)} {f(fy0 + dy * t)}H{f(fx1 + dx * t)}", stroke="#5a5f66", sw=2.4)
    ic.solid(rrect(fx0, fy0, fx1 - fx0, fy1 - fy0, 2), ic.lin([(0, "#b8bcc2"), (1, "#6a6e76")], fx0, fy0, fx1, fy1), "#0e0f11", 1.4)
    # the face: a mirrored R in relief (its shadow below-right, then the lit top surface)
    cx, cy, h = (fx0 + fx1) / 2, (fy0 + fy1) / 2, 104
    xs = lambda u: cx - u * h * 0.5      # mirrored: u grows to the left
    ys = lambda v: cy - h / 2 + v * h
    stem = poly([(xs(-0.5), ys(0)), (xs(-0.22), ys(0)), (xs(-0.22), ys(1)), (xs(-0.5), ys(1))])
    bowl = (f"M{f(xs(-0.22))} {f(ys(0))}H{f(xs(0.1))}A{f(h * 0.26)} {f(h * 0.26)} 0 0 0 {f(xs(0.1))} {f(ys(0.52))}H{f(xs(-0.22))}V{f(ys(0.36))}"
            f"H{f(xs(0.08))}A{f(h * 0.1)} {f(h * 0.1)} 0 0 1 {f(xs(0.08))} {f(ys(0.16))}H{f(xs(-0.22))}Z")
    leg = poly([(xs(0.0), ys(0.5)), (xs(0.28), ys(0.5)), (xs(0.62), ys(1)), (xs(0.34), ys(1))])
    for d in (stem, bowl, leg):
        ic.path(d, fill="#1e2024", extra=' transform="translate(4 5)"')
    for d in (stem, bowl, leg):
        ic.path(d, fill=ic.lin([(0, "#ffffff"), (1, "#c9ccd1")], 0, ys(0), 0, ys(1)), stroke="#3a3d42", sw=1)
    ic.path(f"M{fx0 + 4} {fy0 + 3}H{fx1 - 4}", stroke="#f4f6f8", sw=1.4, op=0.8)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 234, 92, 8, 0.6)
    cx = 120
    # inkwell: a squat square glass bottle with a dark ink fill and a brass collar
    glass = lambda x0, x1: ic.lin([(0, "#d8eef4"), (0.3, "#ffffff"), (0.7, "#a8c8d4"), (1, "#5a8a9a")], x0, 0, x1, 0)
    ic.solid(rrect(cx - 72, 128, 144, 102, 14), glass(cx - 72, cx + 72), "#1e3a44", 1.4)
    ic.path(rrect(cx - 62, 150, 124, 72, 8), fill=ic.lin([(0, "#2a3a8a"), (1, "#0a0f2a")], 0, 150, 0, 222))
    ic.path(ellipse(cx, 150, 62, 6), fill="#4a5ab8")
    ic.path(f"M{cx - 60} 140V218", stroke="#fff", sw=5, op=0.7, extra=' stroke-linecap="round"')
    ic.solid(rrect(cx - 34, 108, 68, 24, 5), ic.lin([(0, "#fff0b0"), (0.4, "#d8a838"), (1, "#6a4a0a")], cx - 34, 0, cx + 34, 0), "#3a2a04", 1.3)
    ic.path(ellipse(cx, 110, 28, 6), fill="#0a0f2a")
    # the pen: leaning into the well, holder from top right, nib dipped
    with ic.group(transform="rotate(32 120 110)"):
        x = 114
        ic.solid(rrect(x, -10, 14, 96, 6), ic.lin([(0, "#c88a52"), (0.4, "#8a4a22"), (1, "#3a1a08")], x, 0, x + 14, 0), "#1e0a02", 1.2)
        ic.solid(rrect(x - 1, 84, 16, 14, 2), ic.lin([(0, "#fff0b0"), (0.5, "#d8a838"), (1, "#6a4a0a")], x - 1, 0, x + 15, 0), "#3a2a04", 1.1)
        ic.solid(poly([(x, 98), (x + 14, 98), (x + 10, 120), (x + 7, 132), (x + 4, 120)]), ic.lin([(0, "#ffffff"), (0.5, "#a8adb4"), (1, "#4a4d54")], x, 0, x + 14, 0), "#14161a", 1.1)
        ic.path(f"M{x + 7} 106V128", stroke="#14161a", sw=1)
        ic.path(circle(x + 7, 108, 2), fill="#14161a")
        ic.path(poly([(x + 3, 116), (x + 11, 116), (x + 7, 132)]), fill="#1a2a7a")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
