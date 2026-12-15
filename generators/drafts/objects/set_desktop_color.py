"""Settings › Colors · Color Management (preferences-desktop-color): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a twelve-segment colour wheel.
b  Swatch deck — a paint-chip fan deck held by its brass rivet, strips fanned out from red through to violet.
c  Prism — a glass prism on its stand: a white ray goes in and the spectrum lands on a little white card beside it.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Swatch deck", "c": "Prism"}
SPECTRUM = ("#d83a2a", "#e8742a", "#f2c030", "#5ab84a", "#2a8ad0", "#3a4ab8", "#8a4ab8")


def a() -> str:
    return T.tile(Icon(), T.rgb)


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 96, 8, 0.55)
    px, py = 70, 206
    n = 9
    cols = ("#d83a2a", "#e8682a", "#f0a030", "#f0d030", "#8ac83a", "#3aa84a", "#2a8ad0", "#3a4ab8", "#8a4ab8")
    for k in range(n):
        ang = -100 + k * 10.5
        with ic.group(transform=f"rotate({f(ang + 90)} {px} {py})"):
            x0, w, L = px - 22, 44, 184
            ic.solid(rrect(x0, py - L, w, L, 4), "#fbf8f0", "#5a5048", 1.0)
            col = cols[k]
            for j in range(4):  # four chips per strip, light to dark
                ic.path(rrect(x0 + 4, py - L + 6 + j * 34, w - 8, 30, 2), fill=shade(col, 0.55 - j * 0.3))
            ic.path(rrect(x0 + 6, py - 36, w - 12, 4, 2), fill="#8a8e96")
    ic.solid(circle(px, py - 14, 9), ic.rad([(0, "#fff4c0"), (0.5, "#d8a838"), (1, "#6a4a0a")], px - 3, py - 17, 11), "#3a2a04", 1.2)
    ic.path(circle(px, py - 14, 3), fill="#5a3e08")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 220, 110, 8, 0.55)
    # incoming white ray from the left
    ic.path("M0 134L96 112L98 122L0 142Z", fill="#ffffff", op=0.9)
    # spectrum fanning out to the right, red on top
    x0, y0 = 150, 118
    for k, col in enumerate(SPECTRUM):
        a0, a1 = -18 + k * 7.5, -18 + (k + 1) * 7.5
        L = 74
        p1 = (x0 + L * math.cos(math.radians(a0)), y0 + L * math.sin(math.radians(a0)))
        p2 = (x0 + L * math.cos(math.radians(a1)), y0 + L * math.sin(math.radians(a1)))
        ic.path(poly([(x0, y0 + k * 1.6), p1, p2, (x0, y0 + (k + 1) * 1.6)]), fill=col)
    # the card the spectrum lands on (a strip of colour bands on it)
    ic.solid(poly([(222, 60), (246, 52), (246, 196), (222, 200)]), ic.lin([(0, "#ffffff"), (1, "#d8d4ca")], 222, 0, 246, 0), "#4a4d54", 1.2)
    for k, col in enumerate(SPECTRUM):
        ic.path(poly([(222, 88 + k * 8), (246, 84 + k * 8.6), (246, 84 + (k + 1) * 8.6), (222, 88 + (k + 1) * 8)]), fill=col)
    ic.solid(rrect(214, 196, 40, 8, 2), "#3a3d42", "#000", 1)
    # base
    ic.solid(rrect(46, 196, 164, 18, 4), ic.lin([(0, "#4a4d54"), (1, "#0e0f11")], 0, 196, 0, 214), "#000", 1.3)
    ic.path("M52 198H204", stroke="#8a8e96", sw=1.2, op=0.8)
    # the prism: a triangle of glass with a darker right face and bright edges
    ic.solid(poly([(128, 34), (204, 196), (52, 196)]), ic.lin([(0, "#e8f6fc"), (0.5, "#a8d0e0"), (1, "#5a8aa0")], 52, 0, 204, 0), "#1e3a48", 1.4)
    ic.path(poly([(128, 34), (204, 196), (150, 196)]), fill="#1e4a60", op=0.3)
    ic.path(poly([(128, 50), (68, 186), (84, 186)]), fill="#ffffff", op=0.55)
    ic.path("M126 40L58 192", stroke="#fff", sw=2, op=0.8)
    # the ray inside the glass, bending
    ic.path(poly([(96, 112), (150, 116), (150, 126), (98, 122)]), fill="#ffffff", op=0.7)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
