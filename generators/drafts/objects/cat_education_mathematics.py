"""Menu category Mathematics: three different objects.
a  Patch — the embroidered merit-badge patch (catkit.py) with a protractor and compasses stitched on.
b  Graph pad — a pad of green squared paper with a plotted curve and its axes, a yellow pencil lying across it.
c  Tangram — the seven wooden tangram pieces in bright paint, laid out as a square with one piece lifted aside.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, poly, shade, f
from .shapes import ellipse
from . import catkit as K

TITLES = {"a": "Patch", "b": "Graph pad", "c": "Tangram"}


def a() -> str:
    return K.patch(Icon(), "#2a4a3a", "#d8b060", K.compass_tool)


def b() -> str:
    ic = Icon()
    ic.contact(128, 230, 100, 7, 0.55)
    X, Y, W, H = 34, 22, 188, 204
    ic.solid(rrect(X + 4, Y + 4, W, H, 3), "#d8dccc", "#5a5e50", 1)
    ic.solid(rrect(X, Y, W, H, 3), "#f6f8ee", "#5a5e50", 1.2)
    for k in range(1, 19):
        ic.path(f"M{X + k * 10.4} {Y + 14}V{Y + H - 4}", stroke="#a8d0b0" if k % 5 else "#78b088", sw=0.8 if k % 5 else 1.2)
    for k in range(1, 19):
        ic.path(f"M{X + 4} {Y + 14 + k * 10.4}H{X + W - 4}", stroke="#a8d0b0" if k % 5 else "#78b088", sw=0.8 if k % 5 else 1.2)
    ic.path(rrect(X, Y, W, 14, 3), fill="#2a5aa8")
    for k in range(9):
        ic.path(circle(X + 16 + k * 20, Y + 7, 3), fill="#0b1a3a")
    ox, oy = X + 30, Y + 150
    ic.path(f"M{ox} {Y + 26}V{Y + H - 10}M{X + 10} {oy}H{X + W - 10}", stroke="#2a2c30", sw=1.8)
    pts = []
    for k in range(41):
        t = -1 + k / 20
        pts.append(f"{f(ox + 74 + t * 72)} {f(oy - 110 + 110 * t * t)}")
    ic.path("M" + " L".join(pts), stroke="#d8352a", sw=3, extra=' stroke-linejoin="round" stroke-linecap="round"')
    with ic.group(transform="rotate(-38 160 190)"):
        ic.solid(rrect(96, 184, 140, 13, 1), ic.lin([(0, "#ffd84a"), (1, "#c8961e")], 0, 184, 0, 197), "#4a3404", 1)
        ic.solid(poly([(96, 184), (96, 197), (78, 190.5)]), "#f2d8a8", "#5a4020", 0.9)
        ic.path(poly([(84, 188.5), (84, 192.5), (78, 190.5)]), fill="#2a2c30")
        ic.path(rrect(226, 184, 12, 13, 1), fill="#e8a0a0")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(120, 226, 100, 7, 0.55)
    S, X, Y = 176, 26, 40
    P = lambda u, v: (X + u * S, Y + v * S)
    pieces = [([(0, 0), (1, 0), (0.5, 0.5)], "#d8352a"), ([(0, 0), (0.5, 0.5), (0, 1)], "#3b6fd8"),
              ([(1, 0), (1, 0.5), (0.75, 0.25)], "#f2c14a"), ([(0.5, 0.5), (0.75, 0.25), (0.75, 0.75)], "#e8743a"),
              ([(0.75, 0.25), (1, 0.5), (1, 1), (0.75, 0.75)], "#8a5ad8"), ([(0.5, 0.5), (0.75, 0.75), (0.5, 1), (0.25, 0.75)], "#3fbf5a")]
    for pts, col in pieces:
        q = [P(u, v) for u, v in pts]
        ic.path(poly([(x + 1.5, y + 4) for x, y in q]), fill=shade(col, -0.6))
        ic.solid(poly(q), ic.lin([(0, shade(col, 0.35)), (1, shade(col, -0.25))], X, Y, X + S, Y + S), shade(col, -0.65), 1.2)
    # the last triangle lifted out and turned, casting a shadow
    q = [P(0, 1), P(0.25, 0.75), P(0.5, 1)]
    ic.path(poly(q), fill="#1a1a1a", op=0.5)
    with ic.group(transform=f"translate(170 30) rotate(24 {X + 0.25 * S} {Y + 0.9 * S})"):
        ic.path(poly([(x + 3, y + 8) for x, y in q]), fill="#000", op=0.3)
        ic.solid(poly(q), ic.lin([(0, "#7ad8f6"), (1, "#2a8ab8")], X, Y + 0.75 * S, X, Y + S), "#06283a", 1.2)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
