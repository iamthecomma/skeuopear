"""Menu category Science: three different objects (education-science already has the microscope and the magnet).
a  Patch — the embroidered merit-badge patch (catkit.py) with an atom stitched on.
b  Molecule model — a ball-and-stick model in glossy plastic: black carbons, white hydrogens, a red oxygen, wooden sticks.
c  Test-tube rack — a wooden rack holding four glass tubes of coloured liquids, one tilted, with rubber stoppers.
   (round 2, SKEUOPEAR SR2, 2026-12-01: all upright (−8° tilt FAIL), tubes stand in holes of the shelf top, bubbles, graduation ticks, level grain, dowel ends)
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, poly, shade, f
from .shapes import ellipse
from .kit2 import level_line
from . import catkit as K

TITLES = {"a": "Patch", "b": "Molecule model", "c": "Test-tube rack"}


def a() -> str:
    return K.patch(Icon(), "#1a1a3a", "#d8b060", K.atom)


def _ball(ic, x, y, r, col):
    ic.path(circle(x, y, r + 1.4), fill=shade(col, -0.7) if col != "#2a2c30" else "#000")
    ic.path(circle(x, y, r), fill=ic.rad([(0, "#ffffff"), (0.25, shade(col, 0.35)), (0.75, col), (1, shade(col, -0.55))], x - r * 0.38, y - r * 0.42, r * 1.35))
    ic.path(ellipse(x - r * 0.36, y - r * 0.42, r * 0.28, r * 0.18), fill="#fff", op=0.9)


def _stick(ic, x0, y0, x1, y1, w=7):
    ang = math.atan2(y1 - y0, x1 - x0)
    nx, ny = -math.sin(ang) * w / 2, math.cos(ang) * w / 2
    d = poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)])
    ic.solid(d, ic.lin([(0, "#f0d0a0"), (0.5, "#c8945a"), (1, "#7a4a20")], x0 - nx, y0 - ny, x0 + nx, y0 + ny), "#3a2208", 0.9)


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 96, 8, 0.55)
    # ethanol-like: C - C - O, hydrogens round them; depth from size (back atoms smaller, drawn first)
    C1, C2, O = (86, 140, 30, "#2a2c30"), (150, 112, 30, "#2a2c30"), (206, 150, 27, "#d8352a")
    H = [(40, 104, 17, "#f4f4f2"), (60, 196, 19, "#f4f4f2"), (104, 78, 14, "#f4f4f2"),  # on C1 (one behind)
         (156, 54, 17, "#f4f4f2"), (186, 76, 13, "#f4f4f2"), (128, 172, 19, "#f4f4f2"),  # on C2
         (226, 198, 16, "#f4f4f2")]
    bonds = [(C1, C2), (C2, O), (C1, H[0]), (C1, H[1]), (C1, H[2]), (C2, H[3]), (C2, H[4]), (C2, H[5]), (O, H[6])]
    atoms = [C1, C2, O] + H
    # sticks first (they run into the balls), then balls back to front (small = far)
    g = ic.group(transform="translate(128 130) scale(1.06) translate(-134 -126)")
    g.__enter__()
    for a_, b_ in bonds:
        _stick(ic, a_[0], a_[1], b_[0], b_[1], 8 if min(a_[2], b_[2]) > 16 else 6)
    for x, y, r, col in sorted(atoms, key=lambda t: t[2]):
        _ball(ic, x, y, r, col)
    g.__exit__()
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 118, 9, 0.6)
    wood = lambda y0, y1: ic.lin([(0, "#e0b070"), (1, "#8a5428")], 0, y0, 0, y1)
    xs = (52, 100, 148, 196)
    liquids = ("#3fbf5a", "#2f7ad8", "#e8743a", "#d84a8a")
    levels = (120, 150, 104, 136)
    tops = (44, 58, 50, 44)
    # back rail and the two end posts
    ic.solid(rrect(14, 92, 228, 12, 3), wood(92, 104), "#2a1606", 1.1)
    for x in (14, 228):
        ic.solid(rrect(x, 86, 14, 132, 3), ic.lin([(0, "#e0b070"), (1, "#7a4a22")], x, 0, x + 14, 0), "#2a1606", 1.2)
    # the front shelf's top face with a dark hole round each tube (the tubes stand IN the shelf)
    ic.solid(rrect(8, 132, 240, 10, 3), ic.lin([(0, "#f0c890"), (1, "#c08a50")], 0, 132, 0, 142), "#2a1606", 1.0)
    for x in xs:
        ic.path(ellipse(x, 137, 18.5, 4.2), fill="#2a1606")
    # tubes: glass, liquid, meniscus, a highlight, graduation ticks, stopper
    for i, (x, col, lvl, top) in enumerate(zip(xs, liquids, levels, tops)):
        tube = f"M{x - 15} {top}H{x + 15}V188A15 15 0 0 1 {x - 15} 188Z"
        ic.solid(tube, ic.lin([(0, "#e8f4f8"), (0.3, "#ffffff"), (0.7, "#c0d8e0"), (1, "#7a9aa4")], x - 15, 0, x + 15, 0), "#1e3a44", 1.3)
        liq = f"M{x - 12} {lvl}H{x + 12}V188A12 12 0 0 1 {x - 12} 188Z"
        ic.path(liq, fill=ic.lin([(0, shade(col, -0.2)), (0.35, shade(col, 0.35)), (1, shade(col, -0.45))], x - 12, 0, x + 12, 0))
        ic.path(ellipse(x, lvl, 12, 3.4), fill=shade(col, 0.45))
        if i in (0, 3):                                   # a few rising bubbles
            for (bx, by, br) in ((x + 3, lvl + 14, 3.2), (x - 2, lvl + 26, 2.4), (x + 5, lvl + 34, 2.0)):
                ic.path(circle(bx, by, br), fill=shade(col, 0.6))
        for k in range(4):                                # graduation ticks on the right of the glass
            level_line(ic, x + 6, top + 22 + k * 12, x + 12, top + 22 + k * 12, "#7f9ca6", 1.0)
        ic.path(f"M{x - 9} {top + 8}V{lvl - 6}", stroke="#fff", sw=3, op=0.7, extra=' stroke-linecap="round"')
        ic.solid(rrect(x - 13, top - 14, 26, 18, 4), ic.lin([(0, "#e8743a"), (1, "#7a2a08")], 0, top - 14, 0, top + 4) if i % 2 == 0
                 else ic.lin([(0, "#5a5e66"), (1, "#1a1b1d")], 0, top - 14, 0, top + 4), "#1e0a02", 1)
        level_line(ic, x - 9, top - 11, x + 7, top - 11, "#f4b088" if i % 2 == 0 else "#9a9ea6", 1.4)
    # front shelf in front of the tubes, the base, dowel ends where the shelves meet the posts
    ic.solid(rrect(6, 140, 244, 18, 3), wood(140, 158), "#2a1606", 1.3)
    level_line(ic, 10, 142, 246, 142, "#f4d29a", 1.2)
    ic.solid(rrect(6, 206, 244, 18, 3), wood(206, 224), "#2a1606", 1.3)
    level_line(ic, 10, 208, 246, 208, "#f4d29a", 1.2)
    for (y0, n) in ((146, 3), (212, 3)):                  # wood grain: level, low contrast
        for j in range(n):
            level_line(ic, 24 + j * 30, y0 + j * 4, 120 + j * 40, y0 + j * 4, "#b88048", 1.0)
    for x in (21, 235):
        for y in (149, 215):
            ic.path(circle(x, y, 4.2), fill=ic.lin([(0, "#7a4a22"), (1, "#c89a60")], x - 4, y - 4, x + 4, y + 4))
    return ic.svg()


class _nogroup:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


DESIGNS = {"a": a, "b": b, "c": c}
