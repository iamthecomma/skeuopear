"""Settings › X Server / display server info (xorg): three different objects.
   (round 2, SKEUOPEAR SR4, 2026-12-01, the user: "Redo all three" — the thick-and-thin X tile, the railway crossbuck
   and the 45-rpm spindle adapter are rejected and kept in history; never reuse them.)
a  Tile — the cloisonné enamel tile (setkit.py) with a display on its stand, a bold X filling the screen.
b  Camp stool — a folding X-stool: two beech legs crossed on a brass pivot, a striped canvas seat slung between them.
c  Noughts and crosses — a walnut game board with carved grooves, red X pieces and cream O rings, the last X just
   being set down to finish a diagonal.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, mix, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Camp stool", "c": "Noughts and crosses"}
RIM = "#1e1208"


def a() -> str:
    return T.tile(Icon(), T.screen_x)


def _bar(x0, y0, x1, y1, w):
    """A straight flat bar of width w from (x0, y0) to (x1, y1), as a polygon."""
    l = math.hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / l * w / 2, (x1 - x0) / l * w / 2
    return poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)])


def _sling(x, ye, yc):
    """y on the seat's edge curve (a cubic from (62, ye) through controls at yc to (194, ye)) above x."""
    lo, hi = 0.0, 1.0
    for _ in range(30):
        t = (lo + hi) / 2
        bx = (1 - t) ** 3 * 62 + 3 * (1 - t) ** 2 * t * 96 + 3 * (1 - t) * t * t * 160 + t ** 3 * 194
        lo, hi = (t, hi) if bx < x else (lo, t)
    return (1 - t) ** 3 * ye + 3 * (1 - t) ** 2 * t * yc + 3 * (1 - t) * t * t * yc + t ** 3 * ye


def b() -> str:
    ic = Icon()
    ic.contact(128, 228, 96, 8, 0.55)
    beech = lambda x0, x1, k=0: ic.lin([(0, shade("#e8b878", k)), (0.5, shade("#c88a48", k)), (1, shade("#7a4a1e", k))], x0, 0, x1, 0)
    # the back leg (top left to bottom right) in shade, then the front leg over it
    ic.solid(_bar(70, 80, 200, 222, 21), beech(60, 210, -0.25), RIM, 1.3)
    ic.solid(_bar(186, 80, 56, 222, 21), beech(50, 200), RIM, 1.3)
    ic.path("M181 84L53 224", stroke="#ffe0b0", sw=2.4, op=0.7)
    for x in (56, 200):
        ic.solid(rrect(x - 11, 218, 22, 10, 4), "#1a1a1c", RIM, 1)
    ic.solid(circle(128, 150, 9), ic.rad([(0, "#fff4c0"), (0.6, "#d8a838"), (1, "#6a4a08")], 125, 147, 10), RIM, 1.2)
    ic.path(circle(128, 150, 3), fill="#5a3e06")
    # the seat: two dowel ends and a canvas sling between them, red and cream stripes
    seat = "M62 68C96 90 160 90 194 68L194 86C160 110 96 110 62 86Z"
    ic.solid(seat, "#f4ecd8", RIM, 1.4)
    stripes = ""
    for x in (78, 106, 134, 162):
        xs = (x, x + 7, x + 14)
        stripes += poly([(u, _sling(u, 68, 90)) for u in xs] + [(u, _sling(u, 86, 110)) for u in xs[::-1]]) + " "
    ic.path(stripes, fill="#c8382a")
    ic.path(seat, fill=ic.lin([(0, "#fff", 0.0), (0.5, "#000", 0.0), (1, "#000", 0.3)], 0, 70, 0, 108))
    for x in (62, 194):
        ic.solid(ellipse(x, 77, 12, 13), ic.rad([(0, "#f0c890"), (1, "#8a5a28")], x - 2, 74, 12), RIM, 1.2)
        ic.path(ring(x, 77, 6, 3), fill="#a87040", extra=' fill-rule="evenodd"')
    return ic.svg()


def _x_piece(ic, cx, cy, r, lift=0):
    if lift:
        ic.path(f"M{cx - r} {cy - r}L{cx + r} {cy + r}M{cx + r} {cy - r}L{cx - r} {cy + r}", stroke="#000", sw=r * 0.56, op=0.4,
                extra=' transform="translate(4 3)"')
    cy -= lift
    for sx in (-1, 1):
        ic.solid(_bar(cx - sx * r, cy - r, cx + sx * r, cy + r, r * 0.56),
                 ic.lin([(0, "#ff7a5a"), (0.5, "#d02a1a"), (1, "#7a0e08")], cx - r, cy - r, cx + r, cy + r), RIM, 1.2)
    ic.path(f"M{cx - r * 0.7} {cy - r * 0.86}L{cx + r * 0.4} {cy + r * 0.24}", stroke="#ff9a80", sw=2.4, extra=' stroke-linecap="round"')


def _o_piece(ic, cx, cy, r):
    ic.solid(ring(cx, cy, r, r * 0.56), ic.rad([(0, "#fffaf0"), (0.7, "#e8dcc0"), (1, "#a8987a")], cx - r * 0.4, cy - r * 0.4, r * 1.4),
             RIM, 1.2, extra=' fill-rule="evenodd"')
    ic.path(f"M{cx - r * 0.86} {cy - r * 0.2}A{r * 0.86} {r * 0.86} 0 0 1 {cx - r * 0.1} {cy - r * 0.86}", stroke="#ffffff", sw=2.6,
            extra=' stroke-linecap="round"')


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 98, 8, 0.6)
    x0, y0, S = 34, 30, 188
    ic.solid(rrect(x0, y0 + 10, S, S, 14), ic.lin([(0, "#4a2a12"), (1, "#24120a")], 0, y0 + S - 10, 0, y0 + S + 10), RIM, 1.5)
    ic.solid(rrect(x0, y0, S, S, 14), ic.lin([(0, "#a86a38"), (0.5, "#8a5228"), (1, "#5a3014")], x0, y0, x0 + S, y0 + S), RIM, 1.5)
    for k in range(7):
        y = y0 + 16 + k * 26
        ic.path(f"M{x0 + 8} {y}C{x0 + 60} {y + 6} {x0 + 120} {y - 6} {x0 + S - 8} {y + 3}", stroke=mix("#5a3014", "#8a5228", 0.35), sw=2.4)
    ic.path(f"M{x0 + 14} {y0 + 2.4}H{x0 + S - 14}", stroke="#e8b080", sw=1.6, op=0.8)
    # grooves
    c3 = S / 3
    for k in (1, 2):
        g = x0 + k * c3
        ic.path(rrect(g - 4, y0 + 12, 8, S - 24, 4), fill="#2a1408")
        ic.path(f"M{g + 3} {y0 + 16}V{y0 + S - 16}", stroke="#b07a48", sw=1.6)
        gy = y0 + k * c3
        ic.path(rrect(x0 + 12, gy - 4, S - 24, 8, 4), fill="#2a1408")
        ic.path(f"M{x0 + 16} {gy + 3}H{x0 + S - 16}", stroke="#b07a48", sw=1.6)
    C = lambda i, j: (x0 + (i + 0.5) * c3, y0 + (j + 0.5) * c3)
    for (i, j) in ((2, 0), (0, 2), (1, 0)):
        _o_piece(ic, *C(i, j), 22)
    for (i, j) in ((0, 0), (1, 1)):
        _x_piece(ic, *C(i, j), 19)
    _x_piece(ic, *C(2, 2), 19, lift=7)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
