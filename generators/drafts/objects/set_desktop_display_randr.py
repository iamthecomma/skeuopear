"""Settings › Display Configuration (preferences-desktop-display-randr): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with two screens side by side on one shelf.
b  Triptych mirror — a folding three-panel dressing mirror in a walnut frame, the side wings angled in, its silvered glass catching long light streaks.
c  Video wall — four small cream-cased TVs stacked two by two, one picture spread across all four screens.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Triptych mirror", "c": "Video wall"}


def a() -> str:
    return T.tile(Icon(), T.two_screens)


def b() -> str:
    ic = Icon()
    ic.contact(128, 226, 116, 8, 0.55)
    wal = lambda x0, x1: ic.lin([(0, "#c88a52"), (0.5, "#8a5428"), (1, "#4a260e")], x0, 0, x1, 0)
    sky = lambda y0, y1: ic.lin([(0, "#e8eef2"), (0.45, "#a8b8c4"), (0.8, "#6a7e8c"), (1, "#c8d4dc")], 0, y0, 0, y1)
    # base
    ic.solid(rrect(14, 206, 228, 16, 4), ic.lin([(0, "#a86a38"), (1, "#4a260e")], 0, 206, 0, 222), "#1e0e04", 1.3)
    # side wings (in perspective, angled toward us)
    for sgn in (-1, 1):
        xi, xo = 128 + sgn * 54, 128 + sgn * 116
        frame = poly([(xi, 40), (xo, 58), (xo, 194), (xi, 206)])
        ic.solid(frame, wal(min(xi, xo), max(xi, xo)), "#1e0e04", 1.3)
        glass = poly([(xi + sgn * 8, 52), (xo - sgn * 8, 68), (xo - sgn * 8, 186), (xi + sgn * 8, 196)])
        ic.path(glass, fill=sky(52, 196))
        ic.path(poly([(xi + sgn * 16, 60), (xi + sgn * 26, 62), (xi + sgn * 18, 120), (xi + sgn * 10, 118)]), fill="#fff", op=0.5)
    # centre panel with arched top
    ic.solid("M70 206V64C70 40 96 22 128 22C160 22 186 40 186 64V206Z", wal(70, 186), "#1e0e04", 1.4)
    ic.path("M80 196V66C80 46 102 32 128 32C154 32 176 46 176 66V196Z", fill=sky(32, 196))
    ic.path("M150 196L176 120V160L164 196Z", fill="#fff", op=0.35)
    ic.path("M92 54C100 44 112 38 124 37L98 130L88 128Z", fill="#fff", op=0.4)
    # hinges
    for x in (70, 186):
        for y in (70, 170):
            ic.solid(rrect(x - 4, y - 8, 8, 16, 2), ic.lin([(0, "#fff0b0"), (1, "#6a4a0a")], x - 4, 0, x + 4, 0), "#3a2a04", 0.8)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 238, 116, 8, 0.55)
    # one picture over four screens: a sunset over the sea
    def picture(x0, y0, x1, y1, X0, Y0, W, H):
        """Draw the part of the big picture (in its own frame X0,Y0,W,H) that shows in screen x0..x1, y0..y1."""
        hy = Y0 + H * 0.62   # horizon
        sx, sy, sr = X0 + W * 0.5, Y0 + H * 0.46, W * 0.2
        ic.path(rrect(x0, y0, x1 - x0, y1 - y0, 6), fill=ic.lin([(0, "#3a2a6a"), (0.45, "#e8603a"), (0.61, "#f8c060"), (0.63, "#2a5a8a"), (1, "#0a1a3a")], 0, Y0, 0, Y0 + H))
        if y0 < hy:  # sun, only the part above the horizon and inside this screen
            top = max(y0, sy - sr)
            if top < min(y1, hy):
                xa, xb = max(x0, sx - sr), min(x1, sx + sr)
                if xa < xb:
                    yb = min(y1, hy)
                    ic.path(f"M{f(xa)} {f(yb)}" + "".join(
                        f"L{f(x)} {f(max(top, sy - math.sqrt(max(0, sr * sr - (x - sx) ** 2))))}" for x in [xa + (xb - xa) * t / 16 for t in range(17)]) + f"L{f(xb)} {f(yb)}Z", fill="#fff0b0")
        if y1 > hy:
            for k in range(4):
                y = hy + 8 + k * 12
                if y0 < y < y1:
                    w = 60 - k * 12
                    ic.path(rrect(max(x0, sx - w), y, min(x1, sx + w) - max(x0, sx - w), 3, 1.5), fill="#f8c060", op=0.8)
    X0, Y0, W, H = 22, 22, 212, 172
    cells = [(0, 0), (1, 0), (0, 1), (1, 1)]
    for (cx_, cy_) in cells:
        x, y = 10 + cx_ * 120, 10 + cy_ * 104
        ic.solid(rrect(x, y, 116, 100, 10), ic.lin([(0, "#f4ecd8"), (1, "#a8987a")], x, y, x + 116, y + 100), "#2a2416", 1.4)
        sx0, sy0, sx1, sy1 = x + 10, y + 10, x + 96, y + 88
        ic.path(rrect(sx0 - 2, sy0 - 2, sx1 - sx0 + 4, sy1 - sy0 + 4, 7), fill="#14161a")
        picture(sx0, sy0, sx1, sy1, X0, Y0, W, H)
        ic.path(f"M{sx0 + 6} {sy0 + 6}H{sx0 + 40}", stroke="#fff", sw=2, op=0.35, extra=' stroke-linecap="round"')
        for k in range(2):
            ic.solid(circle(x + 106, y + 28 + k * 18, 4), ic.lin([(0, "#e8e2d0"), (1, "#6a6050")], 0, y + 24, 0, y + 32), "#2a2416", 0.8)
    ic.solid(rrect(20, 214, 216, 14, 3), ic.lin([(0, "#4a4d54"), (1, "#0e0f11")], 0, 214, 0, 228), "#000", 1.2)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
