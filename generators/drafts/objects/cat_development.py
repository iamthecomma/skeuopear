"""Menu category Development: three different objects.
a  Patch — the embroidered merit-badge patch (catkit.py) with a microchip stitched on.
b  Breadboard — a white prototyping board: rows of holes, red and blue rails, jumper wires, a chip and a lit LED.
c  Rubber duck — the programmer's yellow rubber duck, sitting and listening (you explain the bug to it).
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, shade, f
from .shapes import ellipse
from . import catkit as K

TITLES = {"a": "Patch", "b": "Breadboard", "c": "Rubber duck"}
YELLOW = "#f6c83a"


def a() -> str:
    return K.patch(Icon(), "#2a3a6a", "#d8b060", K.chip)


def b() -> str:
    ic = Icon()
    ic.contact(128, 216, 118, 7, 0.55)
    X, Y, W, H = 10, 40, 236, 170
    ic.solid(rrect(X, Y, W, H, 8), ic.lin([(0, "#fbfaf6"), (1, "#d9d6cc")], 0, Y, 0, Y + H), "#5a5648", 1.4)
    for yy, col in ((Y + 10, "#d8352a"), (Y + 20, "#3b6fd8"), (Y + H - 22, "#d8352a"), (Y + H - 12, "#3b6fd8")):
        ic.path(f"M{X + 10} {yy}H{X + W - 10}", stroke=col, sw=1.4)
    ic.path(rrect(X + 8, Y + H / 2 - 3, W - 16, 6, 3), fill="#c9c6bc")
    for r in range(10):
        for c in range(26):
            y = Y + 32 + r * 11 + (14 if r >= 5 else 0)
            ic.path(rrect(X + 14 + c * 8.4, y, 3.6, 3.6, 0.6), fill="#5a5648")
    # chip across the middle channel
    ic.solid(rrect(104, Y + 70, 64, 30, 2), ic.lin([(0, "#3a3d42"), (1, "#121315")], 0, Y + 70, 0, Y + 100), "#000", 1)
    ic.path(circle(110, Y + 85, 2.4), fill="#5a5f66")
    # jumper wires: arcs in colours
    for (x0, y0, x1, y1, col) in ((40, 64, 104, 100, "#3fbf5a"), (70, 160, 150, 160, "#f2c14a"), (176, 76, 212, 150, "#d8352a"), (40, 140, 98, 120, "#3b6fd8")):
        d = f"M{x0} {y0}C{x0} {min(y0, y1) - 30} {x1} {min(y0, y1) - 30} {x1} {y1}"
        ic.path(d, stroke=shade(col, -0.5), sw=6, extra=' stroke-linecap="round"')
        ic.path(d, stroke=col, sw=4, extra=' stroke-linecap="round"')
    # LED lit, with its glow
    ic.path(circle(198, 74, 22), fill=ic.rad([(0, "#ff4a2a", 0.55), (1, "#ff4a2a", 0)], 198, 74, 22))
    ic.solid(f"M190 80V66A8 8 0 0 1 206 66V80Z", ic.rad([(0, "#ffd0c0"), (0.5, "#ff4a2a"), (1, "#a8180c")], 196, 64, 12), "#4a0804", 1)
    ic.path(rrect(188, 79, 20, 3, 1), fill="#c8281e")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(124, 222, 92, 9, 0.6)
    body = ("M30 150C30 112 64 104 104 112C122 116 140 120 160 112C190 100 214 110 222 132C232 160 206 214 132 214C70 214 30 196 30 150Z")
    ic.solid(body, ic.rad([(0, "#fff2a8"), (0.55, YELLOW), (1, shade(YELLOW, -0.45))], 96, 130, 140), "#5a3a04", 1.4)
    # wing
    ic.path("M92 150C110 134 150 136 166 156C150 176 112 178 92 150Z", fill=shade(YELLOW, -0.2))
    ic.path("M100 152C116 142 146 144 158 156", stroke="#fff2a8", sw=2, op=0.8)
    # tail flick
    ic.solid("M30 150C20 130 24 112 36 104C40 122 44 132 52 138Z", ic.lin([(0, shade(YELLOW, 0.3)), (1, YELLOW)], 0, 104, 0, 150), "#5a3a04", 1.2)
    # head
    ic.solid(circle(168, 82, 46), ic.rad([(0, "#fff6c0"), (0.6, YELLOW), (1, shade(YELLOW, -0.4))], 152, 62, 60), "#5a3a04", 1.4)
    # beak
    ic.solid("M204 82C222 76 244 80 246 90C242 100 222 104 206 98Z", ic.lin([(0, "#ffb04a"), (1, "#e06a12")], 0, 76, 0, 104), "#5a2a04", 1.2)
    ic.path("M206 91C222 92 236 92 245 90", stroke="#a8480a", sw=1.4)
    # eye
    ic.path(ellipse(184, 70, 8, 10), fill="#1d1f22")
    ic.path(circle(181, 66, 3), fill="#ffffff")
    ic.path("M134 56C140 44 156 38 170 40", stroke="#fff", sw=5, op=0.7, extra=' stroke-linecap="round"')
    ic.path("M48 150C52 130 70 118 92 116", stroke="#fff", sw=5, op=0.5, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
