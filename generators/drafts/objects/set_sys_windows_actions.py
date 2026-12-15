"""Settings › Window Actions (preferences-system-windows-actions): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a small window and four arrows: move it, resize it.
b  Squeegee — a window cleaner's brass squeegee with its rubber blade, drawn halfway down a soapy pane, a clean stripe behind.
c  Casement crank — the bronze crank handle of a casement window, its folding arm turned, the sash pushed open.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Squeegee", "c": "Casement crank"}


def a() -> str:
    return T.tile(Icon(), T.window_move)


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 110, 6, 0.4)
    # the pane in a white frame: soapy film with bubbles, a clean diagonal stripe where the squeegee passed
    ic.solid(rrect(20, 16, 216, 216, 4), ic.lin([(0, "#ffffff"), (1, "#c8c4b8")], 20, 16, 236, 232), "#2a2820", 1.4)
    ic.path(rrect(32, 28, 192, 192, 0), fill=ic.lin([(0, "#bfe0f4"), (0.5, "#5a9ad0"), (1, "#2a5a90")], 32, 28, 224, 220))
    soap = "M32 28H224V220H32Z M98 28H178V132H98Z"
    ic.path(soap, fill="#f4f8fc", op=0.55, extra=' fill-rule="evenodd"')
    for k in range(26):
        x, y = 40 + (k * 53) % 176, 36 + (k * 37) % 176
        if not (94 < x < 182 and y < 136):
            ic.path(circle(x, y, 2 + k % 4), stroke="#fff", sw=1.2, op=0.8)
    ic.path("M100 34L116 34L104 120", fill="#fff", op=0.35)
    # drips under the blade
    for x in (104, 132, 160):
        ic.path(f"M{x} 140q-3 8 0 14q3 -6 0 -14Z", fill="#e8f4fc", op=0.9)
    # squeegee: brass channel, black rubber edge, wooden handle down to the lower right
    ic.solid(rrect(90, 128, 96, 12, 3), ic.lin([(0, "#fff0b0"), (0.5, "#c8a040"), (1, "#6a4a08")], 0, 128, 0, 140), "#2a1a04", 1.2)
    ic.path(rrect(92, 138, 92, 4, 1), fill="#1a1a1a")
    ic.solid(poly([(130, 140), (146, 140), (152, 152), (124, 152)]), ic.lin([(0, "#fff0b0"), (1, "#6a4a08")], 124, 0, 152, 0), "#2a1a04", 1)
    ic.solid(poly([(130, 150), (146, 150), (176, 228), (160, 232)]), ic.lin([(0, "#e8b070"), (0.5, "#a86a30"), (1, "#5a3010")], 130, 0, 176, 0), "#1a0c04", 1.2)
    ic.path("M30 17.5H226", stroke="#fff", sw=1.2)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 112, 8, 0.45)
    # sill and frame corner (painted white wood) — a casement opening outward at the top right
    ic.solid(rrect(14, 30, 228, 190, 4), ic.lin([(0, "#ffffff"), (1, "#c8c4b8")], 14, 30, 242, 220), "#2a2820", 1.4)
    ic.path(rrect(30, 46, 196, 130, 0), fill=ic.lin([(0, "#bfe0f4"), (1, "#5a9ad0")], 30, 46, 226, 176))
    # the open sash, swung out: a narrowing trapezoid
    ic.solid(poly([(130, 46), (226, 30), (226, 192), (130, 176)]), ic.lin([(0, "#f4f2ec"), (1, "#a8a49a")], 130, 0, 226, 0), "#2a2820", 1.3)
    ic.path(poly([(142, 56), (214, 46), (214, 178), (142, 166)]), fill=ic.lin([(0, "#d8eef8"), (1, "#7ab0d8")], 142, 46, 214, 178))
    ic.path("M150 70L170 66L156 120Z", fill="#fff", op=0.4)
    # sill board
    ic.solid(rrect(8, 176, 240, 26, 3), ic.lin([(0, "#ffffff"), (1, "#b8b4a8")], 0, 176, 0, 202), "#2a2820", 1.4)
    # operator box on the sill, the folding arm to the sash
    ic.solid(rrect(72, 166, 56, 18, 4), ic.lin([(0, "#c8905a"), (1, "#5a3014")], 0, 166, 0, 184), "#1a0c04", 1.2)
    ic.path("M118 170L150 150L176 158", stroke="#1a0c04", sw=7, extra=' stroke-linecap="round" stroke-linejoin="round"')
    ic.path("M118 170L150 150L176 158", stroke="#b8804a", sw=4.4, extra=' stroke-linecap="round" stroke-linejoin="round"')
    # the crank: hub, folding handle and knob, turning (motion arc)
    hx, hy = 92, 188
    ic.solid(circle(hx, hy, 11), ic.rad([(0, "#e8b878"), (1, "#5a3014")], hx - 3, hy - 3, 12), "#1a0c04", 1.2)
    ic.solid(poly([(hx - 5, hy + 2), (hx + 5, hy - 2), (hx + 40, hy + 26), (hx + 32, hy + 32)]), ic.lin([(0, "#e8b878"), (1, "#6a3a14")], hx, 0, hx + 40, 0), "#1a0c04", 1.2)
    ic.solid(rrect(hx + 26, hy + 22, 18, 22, 7), ic.lin([(0, "#3a3d44"), (1, "#0a0b0c")], hx + 26, 0, hx + 44, 0), "#000", 1.1)
    ic.path(f"M{hx - 30} {hy + 24}A36 36 0 0 0 {hx + 10} {hy + 38}", stroke="#f0c040", sw=3, extra=' stroke-linecap="round"')
    ic.path(poly([(hx + 6, hy + 32), (hx + 18, hy + 38), (hx + 6, hy + 44)]), fill="#f0c040")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
