"""Settings › Activities (preferences-desktop-activities): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with three stacked cards.
b  Letter trays — three stacked wire-and-wood desk trays, each holding a different kind of work.
c  Hat rack — a bentwood coat stand with three hats hanging on it: a straw sun hat, a hard hat and a bowler.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Letter trays", "c": "Hat rack"}


def a() -> str:
    return T.tile(Icon(), T.cards3)


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 112, 8, 0.55)
    oak = lambda y0, y1: ic.lin([(0, "#e0b070"), (0.5, "#b07a40"), (1, "#6a4020")], 0, y0, 0, y1)
    # three trays, top to bottom drawn bottom first; each: back lip, contents, front lip
    contents = (("paper", "#f8f4ea"), ("folder", "#e8b84a"), ("cards", "#58a8e0"))
    for k in (2, 1, 0):
        y = 40 + k * 62
        # side posts
        for x in (24, 228):
            ic.solid(rrect(x - 4, y + 6, 8, 60, 2), ic.lin([(0, "#e8eaee"), (1, "#5a5f66")], x - 4, 0, x + 4, 0), "#14161a", 0.9)
        ic.solid(poly([(30, y + 6), (226, y + 6), (240, y + 30), (16, y + 30)]), oak(y + 6, y + 30), "#2a1606", 1.1)
        kind, col = contents[k]
        if kind == "paper":
            for j in range(4):
                ic.solid(poly([(44 + j * 2, y - 8 + j * 4), (196 + j * 2, y - 12 + j * 4), (204 + j * 2, y + 24), (40 + j * 2, y + 24)]),
                         ic.lin([(0, "#ffffff"), (1, "#e4ddd0")], 0, y - 12, 0, y + 24), "#6a6258", 0.9)
            for j in range(3):
                ic.path(f"M60 {y + 2 + j * 6}H{150 - j * 20}", stroke="#8a8e96", sw=1.4)
        elif kind == "folder":
            ic.solid(poly([(40, y - 2), (110, y - 2), (118, y - 12), (160, y - 12), (166, y - 2), (210, y - 2), (214, y + 24), (36, y + 24)]),
                     ic.lin([(0, "#f8d880"), (1, "#c8902a")], 0, y - 12, 0, y + 24), "#5a3a04", 1.1)
            ic.solid(poly([(48, y + 4), (206, y + 2), (208, y + 24), (44, y + 24)]), ic.lin([(0, "#f0c860"), (1, "#b07a1a")], 0, y, 0, y + 24), "#5a3a04", 1)
        else:
            for j, c2 in enumerate(("#58a8e0", "#f06a5a", "#7ad06a")):
                ic.solid(rrect(50 + j * 50, y - 6 + j * 2, 56, 30, 3), ic.lin([(0, shade(c2, 0.3)), (1, shade(c2, -0.2))], 0, y - 6, 0, y + 24), shade(c2, -0.6), 1)
        # front lip with a little label holder
        ic.solid(poly([(14, y + 30), (242, y + 30), (238, y + 46), (18, y + 46)]), oak(y + 30, y + 46), "#2a1606", 1.2)
        ic.path(f"M18 {y + 31.5}H238", stroke="#f8d8a0", sw=1.2, op=0.8)
        ic.solid(rrect(110, y + 33, 36, 10, 2), ic.lin([(0, "#fff0b0"), (1, "#8a6a10")], 0, y + 33, 0, y + 43), "#3a2a04", 0.8)
        ic.path(rrect(113, y + 35, 30, 6, 1), fill="#f8f0da")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 240, 70, 7, 0.55)
    wood = lambda x0, x1: ic.lin([(0, "#c88a52"), (0.4, "#8a5428"), (1, "#4a260e")], x0, 0, x1, 0)
    # feet
    for sgn in (-1, 1):
        ic.solid(f"M{128 + sgn * 6} 200C{128 + sgn * 30} 206 {128 + sgn * 56} 220 {128 + sgn * 62} 236L{128 + sgn * 54} 240C{128 + sgn * 46} 226 {128 + sgn * 26} 214 {128 + sgn * 4} 212Z",
                 wood(60, 196), "#1e0e04", 1.2)
    # pole
    ic.solid(rrect(120, 34, 16, 186, 7), wood(120, 136), "#1e0e04", 1.3)
    ic.solid(circle(128, 30, 11), ic.rad([(0, "#e8b070"), (1, "#4a260e")], 124, 26, 13), "#1e0e04", 1.2)
    # bentwood hooks
    for (sgn, y) in ((-1, 52), (1, 64), (-1, 104), (1, 116)):
        d = f"M128 {y}C{128 + sgn * 30} {y - 4} {128 + sgn * 44} {y + 4} {128 + sgn * 40} {y + 22}"
        ic.path(d, stroke="#1e0e04", sw=9, extra=' stroke-linecap="round"')
        ic.path(d, stroke="#a8683a", sw=6, extra=' stroke-linecap="round"')
    # straw sun hat (left top)
    ic.solid(ellipse(72, 86, 54, 13), ic.lin([(0, "#f8e0a0"), (1, "#c89a48")], 0, 74, 0, 100), "#4a3008", 1.2)
    ic.solid("M46 84C46 58 60 48 72 48C84 48 98 58 98 84Z", ic.lin([(0, "#f8e4a8"), (1, "#c8984a")], 46, 0, 98, 0), "#4a3008", 1.2)
    ic.solid("M47 76H97V84H47Z", "#c8382a", "#4a0a04", 0.9)
    for k in range(4):
        ic.path(f"M{54 + k * 10} 60L{50 + k * 10} 74", stroke="#b8883a", sw=1, op=0.7)
    # yellow hard hat (right)
    ic.solid(ellipse(186, 108, 46, 10), ic.lin([(0, "#ffe060"), (1, "#c89a0a")], 0, 98, 0, 118), "#4a3a04", 1.2)
    ic.solid("M150 106C150 78 166 64 186 64C206 64 222 78 222 106Z", ic.lin([(0, "#fff0a0"), (0.4, "#f6c21e"), (1, "#a87a08")], 150, 0, 222, 0), "#4a3a04", 1.3)
    ic.path("M180 66C182 80 182 92 180 106M192 66C190 80 190 92 192 106", stroke="#c89a0a", sw=2)
    ic.path("M160 86C164 74 172 68 182 67", stroke="#fff", sw=2.4, op=0.7, extra=' stroke-linecap="round"')
    # black bowler (left lower)
    ic.solid(ellipse(80, 144, 40, 9), ic.lin([(0, "#4a4d54"), (1, "#0a0b0c")], 0, 135, 0, 153), "#000", 1.2)
    ic.solid("M54 142C54 118 64 104 80 104C96 104 106 118 106 142Z", ic.rad([(0, "#5a5e66"), (0.5, "#26282c"), (1, "#0a0b0c")], 70, 114, 34), "#000", 1.2)
    ic.solid("M55 134H105V142H55Z", "#5a3a2a", "#1a0a04", 0.8)
    ic.path("M64 122C66 112 72 108 78 107", stroke="#fff", sw=2, op=0.5, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
