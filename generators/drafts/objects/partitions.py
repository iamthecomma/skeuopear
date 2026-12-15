"""Partitions: three different objects.
a  Cheese wheel — a wheel with one wedge cut and pulled out: a whole divided into parts, the cut faces showing the inside
   (improved in round AC IC3: one rind band, holes with depth, more eyes, smoother arcs).
Designs b and c were deleted on the user's request (review pack IC0, 2026-11-25: "get rid of them").
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, inset, circle, polar, poly, f, shade, mix
from . import kit2

TITLES = {"a": "Cheese wheel"}


def _P(cx, cy, rx, ry, deg):
    a = math.radians(deg)
    return cx + rx * math.cos(a), cy + ry * math.sin(a)


def _arc(cx, cy, rx, ry, a0, a1, steps=24):
    return [_P(cx, cy, rx, ry, a0 + (a1 - a0) * i / steps) for i in range(steps + 1)]


def _ell_band(cx, cy, rx, ry, w, a0, a1, steps=48):
    """A highlight band hugging an ellipse between angles a0..a1, tapering to points (a filled shape, Q2)."""
    outer, inner = [], []
    for i in range(steps + 1):
        t = i / steps
        ang = a0 + (a1 - a0) * t
        k = w * math.sin(math.pi * t) ** 0.8
        outer.append(_P(cx, cy, rx, ry, ang))
        inner.append(_P(cx, cy, rx - k, ry - k * ry / rx, ang))
    return poly(outer + inner[::-1])


def _hole(ic, x, y, r):
    """A cheese eye with depth: a lit lower lip, the hollow dark under its top edge, lighter at its floor."""
    ry = r * 0.62
    ic.path(f"M{f(x - r)} {f(y + 1)}A{f(r)} {f(ry)} 0 1 0 {f(x + r)} {f(y + 1)}A{f(r)} {f(ry)} 0 1 0 {f(x - r)} {f(y + 1)}Z",
            fill="#fff3c0")
    ic.path(f"M{f(x - r)} {f(y)}A{f(r)} {f(ry)} 0 1 0 {f(x + r)} {f(y)}A{f(r)} {f(ry)} 0 1 0 {f(x - r)} {f(y)}Z",
            fill=ic.lin([(0, "#6a420c"), (0.5, "#b07c28"), (1, "#e8c064")], 0, y - ry, 0, y + ry))


def a() -> str:
    """Improved in round AC (IC3): rind = one filled band (no thin contour rings), filled highlight, holes with depth."""
    ic = Icon()
    ic.contact(124, 216, 114, 10, 0.55)
    cx, cy, rx, ry, h = 118, 96, 96, 40, 50
    a0, a1 = 12, 62                        # the wedge that was cut out (front right)
    paste = "#f8dc84"

    def wheel_part(dx, dy, s0, s1, remaining):
        """Draw a part of the wheel covering angles s0..s1 (the remaining wheel, or the cut wedge)."""
        C = (cx + dx, cy + dy)
        # cut faces (the radial planes), each with a rind strip at its outer end and eyes cut in half
        for ang, lit in ((s0, remaining), (s1, not remaining)):
            p = _P(C[0], C[1], rx, ry, ang)
            face = poly([C, p, (p[0], p[1] + h), (C[0], C[1] + h)])
            ic.solid(face, ic.lin([(0, shade(paste, 0.25 if lit else -0.04)), (1, shade(paste, -0.1 if lit else -0.28))],
                                  0, C[1], 0, C[1] + h + ry), "#5a3a08", 1.2)
            q = _P(C[0], C[1], rx - 9, ry - 9 * ry / rx, ang)
            ic.path(poly([q, p, (p[0], p[1] + h), (q[0], q[1] + h)]), fill=ic.lin([(0, "#e8a03a"), (1, "#b06a14")], 0, p[1], 0, p[1] + h))
            for t, dy_, r in ((0.3, 16, 5.5), (0.55, 34, 4.2), (0.72, 12, 3.6), (0.18, 38, 3.2)):
                _hole(ic, C[0] + (p[0] - C[0]) * t, C[1] + (p[1] - C[1]) * t + dy_, r)
        # outer band (only the front half shows): wax-coated rind, lit from the left
        lo, hi = max(s0, 0), min(s1, 180)
        if hi > lo:
            top = _arc(C[0], C[1], rx, ry, lo, hi, 96)
            bot = [(x, y + h) for x, y in reversed(top)]
            ic.solid(poly(top + bot), ic.lin([(0, "#f2b54e"), (0.55, "#d4851e"), (1, "#8f520c")], 0, C[1], 0, C[1] + ry + h), "#4a2a04", 1.3)
            ic.path(poly(top + bot), fill=ic.lin([(0, "#fff", 0.22), (0.35, "#fff", 0), (1, "#000", 0.28)], C[0] - rx, 0, C[0] + rx, 0))
        # top face: rind colour to the rim, then the paste inset by a band of 9 (a change of shade, no line)
        ic.solid(poly([C] + _arc(C[0], C[1], rx, ry, s0, s1, 96)), ic.lin([(0, "#f4c060"), (1, "#d88a22")], 0, C[1] - ry, 0, C[1] + ry),
                 "#4a2a04", 1.3)
        ins = 9
        inner = _arc(C[0], C[1], rx - ins, ry - ins * ry / rx, s0, s1, 96)
        ic.path(poly([C] + inner), fill=ic.rad([(0, "#fdf0b8"), (0.75, paste), (1, "#efc866")], C[0] - 24, C[1] - 12, rx, sy=ry / rx))
        return C

    wheel_part(0, 0, a1, a0 + 360, True)
    for x, y, r in ((-40, 4, 7.5), (-10, -20, 5.5), (26, -10, 6.5), (-62, -8, 4.5), (8, 14, 5), (-34, -24, 3.6),
                    (50, -22, 4), (-70, 10, 3.4)):
        _hole(ic, cx + x, cy + y, r)
    ic.path(_ell_band(cx, cy, rx, ry, 5, 186, 300), fill="#fff6d0", op=0.75)
    wheel_part(24, 20, a0, a1, False)
    return ic.svg()


DESIGNS = {"a": a}
