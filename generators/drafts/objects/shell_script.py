"""Shell scripts (SH, BASH, ZSH) — Mountain Lion file type, redrawn in round AC (IC2, 2026-11-25): three objects.
a  Printed page — a printed session: green $ prompts, each followed by a command, the output indented under it; the
   type on a green band.
b  Recipe box — an oak recipe box, a card standing up out of it with numbered steps: a script is a recipe the machine
   follows. The type on a brass label holder.
c  Domino run — four ivory-and-green dominoes on a walnut board, the first two toppling into each other: one step sets
   off the next. The type on a brass plate.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, poly, circle, f, shade, mix
from . import doc as D
from . import letters as L
from . import kit2

TITLES = {"a": "Printed page", "b": "Recipe box", "c": "Domino run"}
GREEN = "#3fae5a"
LABEL = "SH"


def dollar(ic: Icon, x, y, h, fill):
    """A $ sign: the v2 S with a plumb bar through it (filled shapes)."""
    w = L.width("S", h)
    ic.add(L.paths("S", x + w / 2, y + h / 2, h, fill))
    ic.path(rrect(x + w / 2 - h * 0.09, y - h * 0.18, h * 0.18, h * 1.36, h * 0.06), fill=fill)


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    dk = shade(GREEN, -0.25)
    y = 30
    for cmd, outs in ((56, 2), (74, 1), (40, 3), (64, 2)):
        right = 160 if y < 60 else 198
        dollar(ic, 58, y - 1, 9, dk)
        ic.path(rrect(72, y, min(cmd, right - 72), 4.5, 1.5), fill="#2a2a33")
        y += 11
        for k in range(outs):
            right = 160 if y < 60 else 198
            ic.path(rrect(72, y, (right - 72) * (0.86 if k % 2 == 0 else 0.6), 3.5, 1.5), fill="#8a8a94")
            y += 9
        y += 6
    dollar(ic, 58, y - 1, 9, dk)
    ic.path(rrect(72, y - 1, 8, 10, 1), fill=GREEN)                        # the waiting cursor
    D.foot_label(ic, LABEL, GREEN, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 222, 104, 8, 0.55)
    oak = lambda y0, y1, k=0.0: ic.lin([(0, shade("#d8a868", k)), (0.5, shade("#b07c40", k)), (1, shade("#7a5020", k))], 0, y0, 0, y1)
    ic.solid(rrect(40, 118, 176, 30, 3), oak(118, 148, -0.35), "#2a1806", 1.2)        # the box's back wall, inside
    # cards filed behind the recipe card: level tops, coloured tabs
    for x0, top, tab in ((52, 98, "#e0a040"), (60, 90, "#4a90d8")):
        ic.solid(rrect(x0, top, 150, 60, 2), ic.lin([(0, "#fbf8f0"), (1, "#e0dacb")], 0, top, 0, top + 60), "#6f6a5c", 1.0)
        ic.solid(rrect(x0 + 100, top - 10, 34, 12, 2), tab, shade(tab, -0.5), 0.9)
    # the recipe card standing up in front of them
    ic.solid(rrect(46, 30, 164, 124, 3), ic.lin([(0, "#ffffff"), (1, "#eee9dc")], 0, 30, 0, 154), "#6f6a5c", 1.2)
    ic.path(rrect(56, 40, 82, 8, 2), fill="#2a2a33")
    ic.path("M48 56H208", stroke="#d04a3a", sw=2)
    for i in range(4):
        y = 64 + i * 18
        ic.path(f"M48 {y + 16}H208", stroke="#b8cce4", sw=1.2)
        ic.add(L.paths(str(i + 1), 62, y + 8, 12, shade(GREEN, -0.2)))
        ic.path(rrect(74, y + 5, (110, 92, 120, 70)[i], 4, 1.5), fill="#4a4a55")
    # the front wall over everything, the brass label holder with the type
    ic.solid(rrect(32, 140, 192, 78, 4), oak(140, 218), "#2a1806", 1.2)
    ic.path("M36 143H220", stroke="#f4d8a8", sw=1.6, op=0.7)
    for y in (158, 172, 204):
        ic.path(f"M36 {y}H220", stroke="#8a5a28", sw=1.2, op=0.5)
    D.plate(ic, 128, 182, 92, 32, LABEL, metal=("#fbe6a8", "#d6ac4a", "#8a6420"), ink="#3a2808", rim="#4a3208")
    return ic.svg()


W, H, T = 24, 130, 12        # domino: width seen from the side, height, ivory layer
BASE = 190
XS = (14, 80, 146, 212)
FALLING = 2                  # the first two lean on the next; the last two still stand


def _leans():
    """Angles (degrees, clockwise) so each falling domino's top corner rests on the next one's left face; the last two
    still stand. Solved from the right: the last falling one touches the upright next to it, then each on the next."""
    ang = [0.0] * len(XS)

    def corner(i, a):
        r = math.radians(a)
        return XS[i] + W + H * math.sin(r), BASE - H * math.cos(r)

    def left_face_x(i, y):
        r = math.radians(ang[i])                  # the left face of domino i, pivoting on its bottom-right corner
        px, py = XS[i] + W, BASE
        bx, by = px - W * math.cos(r), py - W * math.sin(r)        # its bottom-left corner after the turn
        return bx + (by - y) * math.tan(r)

    for i in range(FALLING - 1, -1, -1):
        lo, hi = 0.0, 80.0
        for _ in range(60):
            mid = (lo + hi) / 2
            x, y = corner(i, mid)
            if x < left_face_x(i + 1, y):
                lo = mid
            else:
                hi = mid
        ang[i] = lo
    return ang


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 112, 7, 0.5)
    ic.solid(rrect(10, BASE, 236, 40, 4), ic.lin([(0, "#8a5a32"), (0.5, "#5a3418"), (1, "#3a200c")], 0, BASE, 0, BASE + 40),
             "#1a0c04", 1.2)
    ic.path(f"M14 {BASE + 2}H242", stroke="#c89a6a", sw=1.6, op=0.7)
    D.plate(ic, 128, BASE + 21, 96, 32, LABEL, metal=("#fbe6a8", "#d6ac4a", "#8a6420"), ink="#3a2808", rim="#4a3208")
    back = shade(GREEN, -0.55)
    for i, ang in enumerate(_leans()):
        x = XS[i]
        tr = f"rotate({f(ang)} {f(x + W)} {BASE})" if ang > 0.5 else None
        with ic.group(transform=tr):
            ic.solid(rrect(x, BASE - H, W, H, 3), back, "#08140c", 1.2)
            ic.path(rrect(x, BASE - H, T, H, 3), fill=ic.lin([(0, "#fffaf0"), (1, "#d8ceb4")], x, 0, x + T, 0))
            ic.path(rrect(x + T + 2, BASE - H + 4, 4, H - 8, 2), fill=shade(GREEN, -0.25))
            ic.path(rrect(x + 2, BASE - H + 4, 3, H - 8, 1.5), fill="#ffffff", op=0.8)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
