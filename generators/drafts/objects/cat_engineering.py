"""Menu category Engineering: three different objects.
a  Patch — the embroidered merit-badge patch (catkit.py) with a gear stitched on.
b  Hard hat — a glossy safety-yellow hard hat with its raised ridge, brim and a small reflective band.
c  Spirit level — a yellow aluminium level with three vials, the middle bubble sitting dead centre between its lines.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, shade, f
from .shapes import ellipse
from . import catkit as K

TITLES = {"a": "Patch", "b": "Hard hat", "c": "Spirit level"}
YELLOW = "#f6c21e"


def a() -> str:
    return K.patch(Icon(), "#4a4d52", "#d8b060", K.gear, "#e8c870")


def b() -> str:
    ic = Icon()
    ic.contact(128, 212, 116, 9, 0.6)
    # brim: a wide flat ellipse, then the dome
    ic.solid(ellipse(128, 176, 118, 26), ic.lin([(0, shade(YELLOW, 0.2)), (1, shade(YELLOW, -0.45))], 0, 150, 0, 202), "#4a3404", 1.4)
    dome = "M30 172C30 96 74 52 128 52C182 52 226 96 226 172C200 186 56 186 30 172Z"
    ic.solid(dome, ic.rad([(0, "#fff2a8"), (0.55, YELLOW), (1, shade(YELLOW, -0.45))], 100, 80, 160), "#4a3404", 1.4)
    # ridge over the crown
    ic.solid("M114 56C116 52 140 52 142 56L146 176C134 180 122 180 110 176Z", ic.lin([(0, shade(YELLOW, -0.25)), (0.5, shade(YELLOW, 0.3)), (1, shade(YELLOW, -0.35))], 110, 0, 146, 0), "#4a3404", 1.1)
    # reflective band
    ic.path("M36 150C70 162 186 162 220 150L222 164C186 176 70 176 34 164Z", fill=ic.lin([(0, "#c9ccd1"), (0.5, "#ffffff"), (1, "#9aa0a7")], 34, 0, 222, 0))
    ic.path("M60 86C74 66 94 58 112 56", stroke="#fff", sw=6, op=0.7, extra=' stroke-linecap="round"')
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 186, 120, 7, 0.55)
    with ic.group(transform="rotate(-8 128 140)"):
        X, Y, W, H = 8, 108, 240, 56
        ic.solid(rrect(X, Y, W, H, 6), ic.lin([(0, shade(YELLOW, 0.4)), (0.5, YELLOW), (1, shade(YELLOW, -0.45))], 0, Y, 0, Y + H), "#4a3404", 1.4)
        ic.path(f"M{X + 8} {Y + 1.6}H{X + W - 8}", stroke="#fff6c8", sw=1.3)
        for x in (X + 4, X + W - 22):
            ic.solid(rrect(x, Y - 2, 18, H + 4, 4), ic.lin([(0, "#3a3d42"), (1, "#121315")], x, 0, x + 18, 0), "#000", 1.1)
        # middle vial (horizontal), end vials (vertical)
        for (vx, vy, vw, vh, bub) in ((96, Y + 14, 64, 28, (128, Y + 28)), (40, Y + 12, 24, 32, (52, Y + 22)), (192, Y + 12, 24, 32, (204, Y + 34))):
            ic.solid(rrect(vx, vy, vw, vh, 6), "#2a2c30", "#000", 1)
            ic.path(rrect(vx + 3, vy + 3, vw - 6, vh - 6, 5), fill=ic.lin([(0, "#e8ff8a"), (1, "#8ac82a")], 0, vy, 0, vy + vh))
            if vw > vh:
                ic.path(ellipse(bub[0], bub[1], 12, 7), fill="#f8ffe0")
                for lx in (bub[0] - 16, bub[0] + 16):
                    ic.path(f"M{lx} {vy + 4}V{vy + vh - 4}", stroke="#2a2c30", sw=1.6)
            else:
                ic.path(ellipse(bub[0], bub[1], 6, 8), fill="#f8ffe0")
        for k in range(16):
            ic.path(f"M{X + 26 + k * 13} {Y + H - 2}v{-4 if k % 2 else -7}", stroke="#4a3404", sw=1.2)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
