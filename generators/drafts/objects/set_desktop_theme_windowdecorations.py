"""Settings › Window Decorations (preferences-desktop-theme-windowdecorations): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a window reduced to its frame: title bar, three lights, border.
b  Awning — a striped canvas shop awning with a scalloped edge, cranked out over a little paned window.
c  Shutters — a cream window between two open green louvred shutters, a flower box of red geraniums under the sill.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Awning", "c": "Shutters"}


def a() -> str:
    return T.tile(Icon(), T.titlebar)


def window(ic, x, y, w, h):
    ic.solid(rrect(x - 6, y - 6, w + 12, h + 12, 2), ic.lin([(0, "#fbf6e8"), (1, "#d0c8b0")], 0, y, 0, y + h), "#3a3020", 1.3)
    ic.path(rrect(x, y, w, h, 0), fill=ic.lin([(0, "#bfe0f4"), (0.5, "#5a9ad0"), (1, "#2a5a90")], x, y, x + w, y + h))
    ic.path(poly([(x, y + h * 0.6), (x + w * 0.5, y), (x + w * 0.75, y), (x, y + h * 0.92)]), fill="#fff", op=0.22)
    ic.path(f"M{x + w / 2} {y}V{y + h}M{x} {y + h / 2}H{x + w}", stroke="#f4ecd8", sw=4)
    ic.path(rrect(x - 10, y + h + 4, w + 20, 8, 2), fill="#e8e0c8", stroke="#3a3020", sw=1.2)


def b() -> str:
    ic = Icon()
    ic.contact(128, 226, 100, 8, 0.45)
    # brick wall patch behind
    ic.path(rrect(28, 40, 200, 182, 4), fill="#a85a3a")
    for r in range(13):
        y = 44 + r * 14
        for k in range(8):
            x = 30 + k * 26 - (13 if r % 2 else 0)
            if 28 <= x and x + 22 <= 228:
                ic.path(rrect(x, y, 22, 10, 1), fill="#b8684a" if (r + k) % 3 else "#9a4a2e")
    window(ic, 74, 104, 108, 96)
    # the awning: canopy sloping out (darker at the back), stripes, scalloped valance
    xs = [20 + k * 216 / 8 for k in range(9)]
    for k in range(8):
        col = "#c8282a" if k % 2 == 0 else "#f6f0e0"
        top0, top1 = 58 + k * 0, 58
        ic.path(poly([(40 + k * 22, 40), (40 + (k + 1) * 22, 40), (xs[k + 1], 96), (xs[k], 96)]),
                fill=ic.lin([(0, shade(col, -0.35)), (1, col)], 0, 40, 0, 96))
    ic.path(poly([(40, 40), (216, 40), (236, 96), (20, 96)]), stroke="#2a1010", sw=1.4, extra=' stroke-linejoin="round"')
    for k in range(8):
        col = "#c8282a" if k % 2 == 0 else "#f6f0e0"
        x0, x1 = xs[k], xs[k + 1]
        ic.solid(f"M{f(x0)} 96H{f(x1)}V108A{f((x1 - x0) / 2)} {f((x1 - x0) / 2.2)} 0 0 1 {f(x0)} 108Z",
                 ic.lin([(0, col), (1, shade(col, -0.2))], 0, 96, 0, 120), "#2a1010", 1.1)
    # the arms from the wall to the front bar
    for x in (30, 226):
        ic.path(f"M{x} 150L{x} 98", stroke="#2a2c30", sw=3.4)
    ic.path("M232 140l6 -6", stroke="#2a2c30", sw=3)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 110, 8, 0.45)
    ic.path(rrect(48, 34, 160, 178, 2), fill="#e8dcc4")
    window(ic, 80, 52, 96, 124)
    # shutters: louvred panels on hinges, opened flat to each side
    for x0 in (20, 188):
        ic.solid(rrect(x0, 40, 48, 150, 3), ic.lin([(0, "#3a8a5a"), (1, "#1e5a38")], x0, 0, x0 + 48, 0), "#0a2014", 1.3)
        ic.path(rrect(x0 + 6, 46, 36, 138, 1), fill="#16482c")
        for k in range(16):
            y = 50 + k * 8.2
            ic.path(rrect(x0 + 7, y, 34, 5.4, 1), fill=ic.lin([(0, "#5aaa78"), (1, "#2a7048")], 0, y, 0, y + 5.4))
        ic.path(f"M{x0 + 6} 113H{x0 + 42}", stroke="#0a2014", sw=4)
        for y in (60, 168):
            ic.path(rrect(x0 + (44 if x0 < 100 else -4), y, 8, 8, 1), fill="#2a2c30")
    # flower box with geraniums
    ic.solid(rrect(64, 190, 128, 26, 3), ic.lin([(0, "#b07a4a"), (1, "#5a3014")], 0, 190, 0, 216), "#1a0c04", 1.3)
    for k in range(5):
        ic.path(f"M{68 + k * 26} 196V214", stroke="#5a3014", sw=1, op=0.6)
    for k in range(9):
        x = 72 + k * 14
        ic.solid(ellipse(x, 186, 9, 6), "#3a8a3a", "#0a200a", 1)
    for k in range(6):
        x, y = 76 + k * 21, 172 + (k % 2) * 6
        ic.path(f"M{x} {y + 6}V{y + 16}", stroke="#2a5a2a", sw=1.6)
        for j in range(5):
            import math
            a = j * 1.256
            ic.solid(circle(x + 4.4 * math.cos(a), y + 4.4 * math.sin(a), 3.6), "#e8302a", "#5a0a08", 0.7)
        ic.path(circle(x, y, 2), fill="#ffd060")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
