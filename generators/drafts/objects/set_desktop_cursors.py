"""Settings › Pointers (preferences-desktop-cursors): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with the pointer arrow.
b  Weather vane — a copper arrow vane on a rooftop spindle, the compass letters' cross arms below it, aged to verdigris.
c  Dart — a dart sunk into the bullseye of a sisal dartboard with its wire spider and coloured rings.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, ring_sector, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Weather vane", "c": "Dart"}


def a() -> str:
    return T.tile(Icon(), T.arrow_ptr)


def b() -> str:
    ic = Icon()
    ic.contact(128, 240, 60, 6, 0.5)
    cop = lambda y0, y1: ic.lin([(0, "#f8c090"), (0.35, "#d0844a"), (1, "#7a3e18")], 0, y0, 0, y1)
    verd = "#4aa890"
    # mast
    ic.solid(rrect(123, 70, 10, 166, 3), ic.lin([(0, "#3a3d42"), (0.4, "#8a8e96"), (1, "#14161a")], 123, 0, 133, 0), "#000", 1.1)
    # cross arms with the four balls (no letters, so it reads in any language)
    ic.path("M44 176H212M128 150V202", stroke="#000", sw=7, extra=' stroke-linecap="round"')
    ic.path("M44 176H212", stroke="#5a5f66", sw=4, extra=' stroke-linecap="round"')
    ic.path(ellipse(128, 176, 84, 14), stroke="#2a2c30", sw=2.4, op=0.6)
    for (x, y) in ((44, 176), (212, 176), (96, 186), (160, 166)):
        ic.solid(circle(x, y, 7), ic.rad([(0, "#ffe0b0"), (1, "#7a3e18")], x - 2, y - 2, 8), "#2a1006", 1)
    # the arrow: long shaft, pointed head (left), a fletched tail (right)
    y = 74
    ic.solid(rrect(52, y - 4, 150, 8, 3), cop(y - 4, y + 4), "#2a1006", 1.2)
    ic.solid(poly([(16, y), (64, y - 24), (56, y), (64, y + 24)]), cop(y - 24, y + 24), "#2a1006", 1.4)
    ic.solid(poly([(170, y - 4), (196, y - 40), (240, y - 40), (214, y - 4), (214, y + 4), (240, y + 40), (196, y + 40), (170, y + 4)]),
             cop(y - 40, y + 40), "#2a1006", 1.4)
    for k in range(4):
        ic.path(f"M{186 + k * 10} {y - 6}L{208 + k * 10} {y - 36}M{186 + k * 10} {y + 6}L{208 + k * 10} {y + 36}", stroke="#7a3e18", sw=1.4, op=0.8)
    # verdigris patches
    for (x, yy, rx, ry) in ((44, y + 6, 8, 4), (212, y - 24, 10, 5), (110, y + 2, 12, 2.4), (226, y + 28, 7, 4)):
        ic.path(ellipse(x, yy, rx, ry), fill=verd, op=0.85)
    ic.solid(circle(128, y, 8), ic.rad([(0, "#ffe0b0"), (1, "#7a3e18")], 126, y - 3, 9), "#2a1006", 1.1)
    ic.path(f"M24 {y - 2}L60 {y - 20}", stroke="#ffe8d0", sw=1.6, op=0.8)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 238, 92, 8, 0.55)
    cx, cy, R = 120, 136, 100
    # board: black ring, then 20 alternating segments with doubles and trebles
    ic.solid(circle(cx, cy, R), ic.rad([(0, "#3a3d42"), (1, "#0a0b0c")], cx - 30, cy - 30, R * 1.3), "#000", 1.5)
    for k in range(20):
        a0, a1 = k * 18 - 99, k * 18 - 81
        dark = k % 2 == 0
        ic.path(ring_sector(cx, cy, 78, 12, a0, a1), fill="#1d1f22" if dark else "#f2e4c0")
        ic.path(ring_sector(cx, cy, 78, 70, a0, a1), fill="#c8382a" if dark else "#2a8a4a")
        ic.path(ring_sector(cx, cy, 48, 42, a0, a1), fill="#c8382a" if dark else "#2a8a4a")
    # wire spider
    for k in range(20):
        a = math.radians(k * 18 - 99)
        ic.path(f"M{f(cx + 12 * math.cos(a))} {f(cy + 12 * math.sin(a))}L{f(cx + 78 * math.cos(a))} {f(cy + 78 * math.sin(a))}", stroke="#c9ccd1", sw=1)
    for r in (78, 70, 48, 42, 12):
        ic.path(circle(cx, cy, r), stroke="#c9ccd1", sw=1.1)
    ic.path(circle(cx, cy, 12), fill="#2a8a4a")
    ic.path(circle(cx, cy, 5), fill="#c8382a")
    # the dart: point in the bull, barrel and flight sticking out toward the top right
    tx, ty = cx + 2, cy - 2
    ic.path(f"M{tx} {ty}L{tx + 26} {ty - 22}", stroke="#14161a", sw=4.4, extra=' stroke-linecap="round"')
    ic.path(f"M{tx} {ty}L{tx + 26} {ty - 22}", stroke="#d8dbe0", sw=2.4, extra=' stroke-linecap="round"')
    with ic.group(transform=f"rotate(-40 {tx + 26} {ty - 22})"):
        x, y = tx + 26, ty - 22
        ic.solid(rrect(x, y - 7, 46, 14, 5), ic.lin([(0, "#f4f6f8"), (0.5, "#8a8e96"), (1, "#3a3d42")], 0, y - 7, 0, y + 7), "#14161a", 1.2)
        for k in range(6):
            ic.path(f"M{x + 6 + k * 6} {y - 6}V{y + 6}", stroke="#3a3d42", sw=1.2)
        ic.solid(rrect(x + 46, y - 3, 22, 6, 2), "#2a2c30", "#000", 0.9)
        ic.solid(poly([(x + 64, y), (x + 84, y - 26), (x + 106, y - 26), (x + 92, y)]), ic.lin([(0, "#ff8a78"), (1, "#a81a08")], 0, y - 26, 0, y), "#2a0402", 1.1)
        ic.solid(poly([(x + 64, y), (x + 84, y + 26), (x + 106, y + 26), (x + 92, y)]), ic.lin([(0, "#a81a08"), (1, "#5a0804")], 0, y, 0, y + 26), "#2a0402", 1.1)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
