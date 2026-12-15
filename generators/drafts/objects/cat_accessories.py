"""Menu category Accessories: three different objects.
a  Patch — the embroidered merit-badge patch (the matching menu set, catkit.py) with a pair of scissors stitched on.
b  Pocket knife — a red pocket knife with its blade, saw and bottle opener fanned out of the handle.
c  Pencil cup — a blue-glazed cup full of pencils, a ruler, a pen and the loops of a pair of scissors.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import catkit as K

TITLES = {"a": "Patch", "b": "Pocket knife", "c": "Pencil cup"}
RED = "#c8302a"
STEEL = [(0, "#f4f5f7"), (0.5, "#c3c7cc"), (1, "#6a6f76")]


def a() -> str:
    return K.patch(Icon(), "#2a6a4a", "#d8b060", K.scissors)


def b() -> str:
    ic = Icon()
    ic.contact(128, 214, 104, 7, 0.55)
    # tools fanned from the left pivot: saw, opener, then the main blade
    px, py = 70, 160
    with ic.group(transform=f"rotate(-58 {px} {py})"):
        d = f"M{px} {py - 8}H{px + 130}L{px + 140} {py}L{px + 130} {py + 8}H{px}Z"
        ic.solid(d, ic.lin(STEEL, 0, py - 8, 0, py + 8), "#1d1f22", 1.1)
        for k in range(14):
            x = px + 30 + k * 7.6
            ic.path(poly([(x, py + 8), (x + 4, py + 13), (x + 7.6, py + 8)]), fill="#9aa0a7")
    with ic.group(transform=f"rotate(-32 {px} {py})"):
        ic.solid(f"M{px} {py - 7}H{px + 96}Q{px + 108} {py - 7} {px + 108} {py + 2}L{px + 96} {py + 8}H{px}Z", ic.lin(STEEL, 0, py - 7, 0, py + 8), "#1d1f22", 1.1)
        ic.path(f"M{px + 86} {py - 2}h10v5h-10Z", fill="#1d1f22")
    with ic.group(transform=f"rotate(-12 {px} {py})"):
        blade = f"M{px} {py - 9}H{px + 120}Q{px + 160} {py - 9} {px + 176} {py + 6}Q{px + 140} {py + 12} {px + 110} {py + 10}H{px}Z"
        ic.solid(blade, ic.lin([(0, "#ffffff"), (0.45, "#d9dce0"), (1, "#7b8087")], 0, py - 9, 0, py + 12), "#1d1f22", 1.2)
        ic.path(f"M{px + 20} {py + 4}H{px + 150}", stroke="#9aa0a7", sw=1)
        ic.path(f"M{px + 16} {py - 4}h12", stroke="#5a5f66", sw=2.2, extra=' stroke-linecap="round"')
    # red handle with steel bolsters and two rivets
    H = f"M28 150Q28 140 40 140H198Q216 140 216 158Q216 176 198 176H40Q28 176 28 166Z"
    ic.solid(H, ic.lin([(0, shade(RED, 0.4)), (0.5, RED), (1, shade(RED, -0.45))], 0, 140, 0, 176), "#2a0604", 1.4)
    for x in (30, 200):
        ic.path(rrect(x, 141, 14, 34, 6), fill=ic.lin(STEEL, x, 0, x + 14, 0))
    for x in (px, 180):
        ic.path(circle(x, 158, 4), fill=ic.rad([(0, "#ffffff"), (1, "#7b8087")], x - 1, 156, 5))
    ic.path("M46 143.4H194", stroke="#ffb0a0", sw=1.4, op=0.8)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 230, 70, 7, 0.6)
    # tools standing in the cup (drawn first, the cup's front covers their feet)
    items = [(-36, -24, "#f2c14a", "pencil"), (-14, -8, "#e3e6e9", "ruler"), (8, -16, "#3b6fd8", "pen"), (26, 10, "#3fbf5a", "pencil"), (44, 22, "#d8352a", "scissors")]
    for dx, ang, col, kind in items:
        x = 128 + dx
        with ic.group(transform=f"rotate({ang} {x} 160)"):
            if kind == "pencil":
                ic.solid(rrect(x - 6, 30, 12, 140, 1), ic.lin([(0, shade(col, 0.3)), (1, shade(col, -0.3))], x - 6, 0, x + 6, 0), shade(col, -0.6), 1)
                ic.solid(poly([(x - 6, 30), (x + 6, 30), (x, 10)]), "#f2d8a8", "#5a4020", 0.9)
                ic.path(poly([(x - 2, 18), (x + 2, 18), (x, 10)]), fill="#2a2c30")
            elif kind == "ruler":
                ic.solid(rrect(x - 8, 20, 16, 150, 1), "#f4efe2", "#5a5040", 1)
                for k in range(14):
                    ic.path(f"M{x - 8} {26 + k * 6}h{5 if k % 2 else 8}", stroke="#5a5040", sw=1)
            elif kind == "pen":
                ic.solid(rrect(x - 6, 26, 12, 150, 6), ic.lin([(0, shade(col, 0.4)), (1, shade(col, -0.4))], x - 6, 0, x + 6, 0), shade(col, -0.6), 1)
                ic.path(rrect(x + 3, 30, 3, 40, 1.5), fill="#e3e6e9")
            else:
                for sx in (-10, 10):
                    ic.solid(ring(x + sx, 70, 12, 6), col, shade(col, -0.6), 1, extra=' fill-rule="evenodd"')
                ic.solid(rrect(x - 4, 80, 8, 90, 2), ic.lin(STEEL, x - 4, 0, x + 4, 0), "#1d1f22", 1)
    # glazed cup
    BLUE = "#2a5aa8"
    ic.solid("M62 120H194L186 222Q184 230 176 230H80Q72 230 70 222Z", ic.lin([(0, shade(BLUE, -0.3)), (0.3, shade(BLUE, 0.4)), (0.6, BLUE), (1, shade(BLUE, -0.5))], 62, 0, 194, 0), "#06142a", 1.4)
    ic.path(ellipse(128, 120, 66, 10), fill="#0b1a3a")
    ic.path(ellipse(128, 120, 66, 10), stroke=shade(BLUE, 0.5), sw=2)
    for k in range(5):
        ic.path(f"M{74 + k * 2} {150 + k * 14}H{182 - k * 2}", stroke=shade(BLUE, 0.15), sw=1.4, op=0.7)
    ic.path("M78 130L84 214", stroke="#fff", sw=4, op=0.4, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
