"""Menu category Other ("Lost & Found"): three different objects.
a  Patch — the embroidered merit-badge patch (catkit.py) with an open cardboard box stitched on.
b  Button jar — a glass jar with a zinc lid, full of sewing buttons and a few marbles in every colour.
c  Junk drawer — a pulled-out wooden drawer of odds and ends: pencil, key, battery, rubber band, screw, coin.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import catkit as K

TITLES = {"a": "Patch", "b": "Button jar", "c": "Junk drawer"}


def a() -> str:
    return K.patch(Icon(), "#6a5a4a", "#d8b060", K.box)


def _button(ic, x, y, r, col, holes=4):
    ic.path(circle(x, y, r + 1), fill=shade(col, -0.6))
    ic.path(circle(x, y, r), fill=ic.rad([(0, shade(col, 0.4)), (0.7, col), (1, shade(col, -0.3))], x - r * 0.4, y - r * 0.4, r * 1.3))
    ic.path(circle(x, y, r * 0.7), stroke=shade(col, -0.35), sw=1)
    pts = [(x - r * 0.22, y - r * 0.22), (x + r * 0.22, y - r * 0.22), (x - r * 0.22, y + r * 0.22), (x + r * 0.22, y + r * 0.22)] if holes == 4 else \
          [(x - r * 0.24, y), (x + r * 0.24, y)]
    for hx, hy in pts:
        ic.path(circle(hx, hy, max(1.2, r * 0.12)), fill=shade(col, -0.65))


def _marble(ic, x, y, r, col):
    ic.path(circle(x, y, r + 1), fill=shade(col, -0.7))
    ic.path(circle(x, y, r), fill=ic.rad([(0, "#ffffff"), (0.3, shade(col, 0.3)), (1, shade(col, -0.5))], x - r * 0.35, y - r * 0.4, r * 1.3))
    ic.path(f"M{f(x - r * 0.6)} {f(y + r * 0.2)}C{f(x - r * 0.2)} {f(y - r * 0.5)} {f(x + r * 0.3)} {f(y + r * 0.6)} {f(x + r * 0.7)} {f(y - r * 0.1)}",
            stroke=shade(col, -0.5), sw=max(1.2, r * 0.22))
    ic.path(circle(x - r * 0.35, y - r * 0.4, r * 0.22), fill="#fff")


def b() -> str:
    ic = Icon()
    ic.contact(128, 234, 84, 8, 0.6)
    # glass body (the back wall, tinted), then contents, then the front glass shine
    body = "M56 70H200C212 70 218 80 216 94L212 210C211 222 202 230 190 230H66C54 230 45 222 44 210L40 94C38 80 44 70 56 70Z"
    ic.solid(body, ic.lin([(0, "#cfe6ea"), (0.5, "#9cc4cc"), (1, "#6a98a2")], 40, 0, 216, 0), "#16343a", 1.4)
    cols = ("#d8352a", "#2f7ad8", "#f2c14a", "#3fbf5a", "#e8743a", "#8a4ab8", "#f4efe2", "#2a2c30", "#58c8f2", "#d84a8a")
    # heaped contents up to y ~ 96, back rows first
    k = 0
    for row in range(7):
        y = 216 - row * 18
        n = 7 if row % 2 == 0 else 6
        for i in range(n):
            x = 68 + (i + (0.5 if row % 2 else 0)) * 20 + (k * 7 % 5) - 2
            if y < 104 and not (78 < x < 178):
                continue
            col = cols[(k * 3) % len(cols)]
            if k % 5 == 2:
                _marble(ic, x, y, 9, col)
            else:
                _button(ic, x, y, 10 + (k % 3), col, 4 if k % 2 else 2)
            k += 1
    # glass front: a vertical highlight and a darker right edge (solid sheets)
    ic.path("M56 92C54 130 54 180 58 212L66 212C62 180 62 130 64 92Z", fill="#fff", op=0.55)
    ic.path("M196 96C200 130 200 180 196 214L204 212C208 180 208 130 204 96Z", fill="#0a2a30", op=0.25)
    # neck and threaded zinc lid
    ic.solid(rrect(58, 54, 140, 20, 6), ic.lin([(0, "#d8eef0"), (1, "#8ab4bc")], 0, 54, 0, 74), "#16343a", 1.2)
    ic.solid(rrect(52, 28, 152, 32, 8), ic.lin([(0, "#f4f6f8"), (0.3, "#b8bec6"), (0.65, "#6a727c"), (1, "#c8ced6")], 0, 28, 0, 60), "#1e2024", 1.4)
    for j in range(13):
        x = 62 + j * 11
        ic.path(f"M{x} 32V56", stroke="#5a626c", sw=1.4, op=0.8)
    ic.path("M60 31H196", stroke="#fff", sw=1.6, op=0.8)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 118, 8, 0.6)
    # the drawer seen from above and in front: back wall, floor, side walls, front panel with a brass pull
    oak = lambda y0, y1: ic.lin([(0, "#d8a868"), (1, "#8a5a2a")], 0, y0, 0, y1)
    ic.solid(poly([(50, 40), (206, 40), (206, 58), (50, 58)]), oak(40, 58), "#2a1606", 1.2)
    ic.solid(poly([(50, 58), (206, 58), (236, 164), (20, 164)]), ic.lin([(0, "#8a5a2a"), (1, "#c88a4a")], 0, 58, 0, 164), "#2a1606", 1.2)
    for k in range(6):
        x0 = 60 + k * 28
        ic.path(f"M{x0} 60L{f(x0 + (x0 - 128) * 0.34)} 162", stroke="#6a3e1a", sw=1, op=0.5)
    ic.solid(poly([(36, 30), (50, 40), (50, 58), (20, 164), (10, 156)]), oak(30, 164), "#2a1606", 1.2)
    ic.solid(poly([(220, 30), (206, 40), (206, 58), (236, 164), (246, 156)]), ic.lin([(0, "#a8743a"), (1, "#5a3a1a")], 0, 30, 0, 164), "#2a1606", 1.2)
    ic.path("M37 31L50 40H206L219 31", stroke="#f0c890", sw=1.4, op=0.8)
    # the odds and ends lying on the floor
    # pencil
    with ic.group(transform="rotate(-14 104 84)"):
        ic.solid(rrect(56, 78, 96, 12, 2), ic.lin([(0, "#f8d860"), (0.5, "#e8b020"), (1, "#a8780a")], 0, 78, 0, 90), "#3a2a04", 1)
        ic.solid(poly([(152, 78), (172, 84), (152, 90)]), "#e8c890", "#3a2a04", 1)
        ic.path(poly([(166, 82.2), (172, 84), (166, 85.8)]), fill="#2a2c30")
        ic.solid(rrect(46, 78, 12, 12, 2), "#e86a8a", "#3a0a1a", 1)
        ic.solid(rrect(56, 77, 6, 14, 1), ic.lin([(0, "#f4f6f8"), (1, "#8a9098")], 0, 77, 0, 91), "#1e2024", 0.8)
    # rubber band
    ic.path(ellipse(186, 82, 22, 12), stroke="#7a1e0e", sw=5.4)
    ic.path(ellipse(186, 82, 22, 12), stroke="#d8603a", sw=3.4)
    # coin
    ic.solid(ellipse(80, 132, 18, 13), ic.rad([(0, "#fff0b8"), (0.6, "#d8a838"), (1, "#7a5a10")], 74, 126, 22), "#3a2a04", 1.1)
    ic.path(ellipse(80, 132, 12, 8.6), stroke="#8a6a18", sw=1.2)
    # battery
    with ic.group(transform="rotate(8 150 132)"):
        ic.solid(rrect(118, 122, 58, 22, 5), ic.lin([(0, "#5a5e66"), (0.35, "#2a2c30"), (1, "#0e0f11")], 0, 122, 0, 144), "#000", 1.1)
        ic.solid(rrect(150, 122, 26, 22, 5), ic.lin([(0, "#f8b060"), (0.35, "#d87a18"), (1, "#7a3a04")], 0, 122, 0, 144), "#3a1a02", 1)
        ic.solid(rrect(176, 128, 5, 10, 1.5), ic.lin([(0, "#fff"), (1, "#7a7e86")], 0, 128, 0, 138), "#1e2024", 0.8)
        ic.path("M124 126H170", stroke="#fff", sw=1.4, op=0.5)
    # key
    with ic.group(transform="rotate(-24 120 104)"):
        ic.solid(ring(100, 104, 12, 5.5), ic.lin([(0, "#fff0b8"), (1, "#8a6a18")], 88, 92, 112, 116), "#3a2a04", 1, extra=' fill-rule="evenodd"')
        ic.solid("M112 100H156V104H152V110H146V104H140V109H134V104H112Z", ic.lin([(0, "#fff0b8"), (1, "#a8801a")], 0, 100, 0, 110), "#3a2a04", 1)
    # screw
    with ic.group(transform="rotate(30 200 120)"):
        ic.solid(rrect(196, 110, 8, 30, 2), ic.lin([(0, "#f4f6f8"), (1, "#6a727c")], 196, 0, 204, 0), "#1e2024", 0.9)
        for j in range(5):
            ic.path(f"M195 {116 + j * 5}L205 {113 + j * 5}", stroke="#4a4d54", sw=1.2)
        ic.solid(ellipse(200, 109, 9, 4), ic.lin([(0, "#fff"), (1, "#7a7e86")], 0, 105, 0, 113), "#1e2024", 0.9)
    # front panel with the pull
    ic.solid(rrect(6, 156, 244, 62, 5), ic.lin([(0, "#e0b070"), (0.5, "#b07a40"), (1, "#6a4020")], 0, 156, 0, 218), "#2a1606", 1.4)
    ic.path("M12 158H244", stroke="#f8d8a0", sw=1.4, op=0.8)
    for j in range(5):
        y = 168 + j * 10
        ic.path(f"M14 {y}C70 {y - 3} 150 {y + 4} 242 {y - 1}", stroke="#6a3e1a", sw=1, op=0.35)
    ic.solid("M96 182C96 176 100 174 106 174H150C156 174 160 176 160 182V190C160 194 156 196 152 196H104C100 196 96 194 96 190Z",
             ic.lin([(0, "#fff0b8"), (0.4, "#d8a838"), (1, "#6a4a0a")], 0, 174, 0, 196), "#3a2a04", 1.2)
    ic.path("M104 186H152", stroke="#3a2a04", sw=3, op=0.7, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
