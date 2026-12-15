"""Appearance (preferences-desktop-theme) — redone in round AC (IC3, 2026-11-25): the user said "the first one looks nice,
but the three are almost the same, be creative, and A has rough edges" (the palette a is kept in the style library; paint
has a palette already). Three ways to choose a look:
a  Thread rack — a walnut rack of cotton reels in a rainbow of colours, two rows on their pegs.
b  Pencil tin — an open tin of coloured pencils, sharpened tips fanned out in a spectrum.
c  Make-up compact — a round gold compact opened: the mirror in the lid, a palette of six eyeshadow colours below.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse, bolt
from . import kit2

TITLES = {"a": "Thread rack", "b": "Pencil tin", "c": "Make-up compact"}
RIM = "#15181b"
RAINBOW = ("#e0403a", "#f08a2a", "#f0c830", "#5ab84a", "#2aa0c8", "#3a5ad0", "#8a4ac8", "#d8489a")


def _reel(ic, cx, top, w, h, col):
    """A cotton reel: wooden flanges top and bottom, the wound thread between (with level winding lines)."""
    ic.solid(rrect(cx - w / 2 + 3, top + 6, w - 6, h - 12, 2), ic.lin([(0, shade(col, -0.35)), (0.35, shade(col, 0.3)), (1, shade(col, -0.45))],
             cx - w / 2, 0, cx + w / 2, 0), RIM, 1.0)
    for y in range(int(top + 9), int(top + h - 8), 3):
        ic.path(rrect(cx - w / 2 + 4, y, w - 8, 1.2, 0), fill=shade(col, -0.2))
    for y in (top, top + h - 7):
        ic.solid(rrect(cx - w / 2, y, w, 7, 2), ic.lin([(0, "#8a5a32"), (0.35, "#e8c08a"), (1, "#6a4020")], cx - w / 2, 0, cx + w / 2, 0), RIM, 0.9)


def a() -> str:
    ic = Icon()
    ic.contact(128, 230, 110, 8, 0.5)
    # the rack: a walnut board with two shelves
    ic.solid(rrect(16, 22, 224, 206, 8), ic.lin([(0, "#8a5428"), (1, "#4a2a12")], 0, 22, 0, 228), RIM, 1.3)
    ic.path(rrect(22, 26, 212, 6, 3), fill="#c89058", op=0.8)
    for sy in (118, 214):
        ic.solid(rrect(20, sy, 216, 10, 2), ic.lin([(0, "#c89058"), (1, "#6a4020")], 0, sy, 0, sy + 10), RIM, 1.0)
    for row, (top, cols) in enumerate(((40, RAINBOW[:4] + ("#3a3d41",)), (136, RAINBOW[4:] + ("#f2f0ea",)))):
        for i, col in enumerate(cols):
            _reel(ic, 44 + i * 42, top, 34, 78, col)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 230, 108, 8, 0.5)
    # pencils fanned from inside the tin, each a hexagon body (three facets) with a sharpened tip
    cx, cy = 128, 214
    for i, col in enumerate(RAINBOW[:7]):
        rot = -48 + i * 16                       # 0 or clearly tilted (≥ 18°), never a few degrees (Q5)
        with ic.group(transform=f"rotate({rot} {cx} {cy})" if rot else None):
            x, top, L, w = cx, cy - 156, 118, 16
            ic.solid(rrect(x - w / 2, top + 36, w, L, 1), col, RIM, 1.0)
            ic.path(rrect(x - w / 2, top + 36, w / 3, L, 0), fill=shade(col, 0.3))
            ic.path(rrect(x + w / 6, top + 36, w / 3, L, 0), fill=shade(col, -0.3))
            ic.solid(poly([(x - w / 2, top + 37), (x + w / 2, top + 37), (x, top + 4)]), "#f0d8b0", RIM, 1.0)
            ic.path(poly([(x - 3.6, top + 16), (x + 3.6, top + 16), (x, top + 4)]), fill=col)
    # the tin: a flat open box in front, painted with a printed band (level)
    ic.solid(rrect(30, 150, 196, 76, 8), ic.lin([(0, "#2a5a9a"), (0.5, "#1c3f70"), (1, "#0f2242")], 0, 150, 0, 226), RIM, 1.3)
    ic.path(rrect(34, 154, 188, 6, 3), fill="#8ab0e0", op=0.8)
    ic.path(rrect(30, 176, 196, 26, 0), fill="#f2e8c8")
    for i, col in enumerate(RAINBOW):
        ic.path(rrect(46 + i * 21, 182, 14, 14, 3), fill=col)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 96, 8, 0.5)
    gold = lambda x0, y0, x1, y1: ic.lin([(0, "#fff1b8"), (0.4, "#e2b456"), (1, "#8a5e14")], x0, y0, x1, y1)
    # the lid, open, standing behind: a gold ring around the round mirror
    lx, ly, lr = 128, 76, 64
    face = kit2.round_rim(ic, lx, ly, lr, band=9, lit="#fff1b8", mid="#e2b456", shade_="#8a5e14", dark=RIM)
    ic.path(circle(lx, ly, face), fill=ic.lin([(0, "#e8f0f6"), (0.5, "#9fb4c8"), (1, "#5a7088")], lx - face, ly - face, lx + face, ly + face))
    ic.path(f"M{lx - 30} {ly - 32}L{lx + 8} {ly - 50}L{lx + 30} {ly - 40}L{lx - 22} {ly + 4}Z", fill="#ffffff", op=0.55)
    # the hinge between lid and base
    ic.solid(rrect(104, 134, 48, 10, 3), gold(104, 134, 104, 144), RIM, 1.0)
    # the base seen from above at an angle: a gold ellipse rim, the palette inside
    bx, by = 128, 184
    ic.path(ellipse(bx, by + 6, 104, 42), fill=RIM)
    ic.path(ellipse(bx, by + 6, 102.6, 40.6), fill=gold(24, 150, 232, 230))
    ic.path(ellipse(bx, by, 102, 38), fill=gold(26, 146, 230, 222))
    ic.path(ellipse(bx, by + 2, 88, 30), fill="#2a2a2e")
    # six pans of colour in two rows (ellipses: lying flat)
    pans = ("#d8a8b8", "#b0703a", "#e8c8a0", "#6a4a8a", "#3a6a8a", "#c8487a")
    for i, col in enumerate(pans):
        row, k = divmod(i, 3)
        px, py = bx - 50 + k * 50, by - 10 + row * 22
        ic.path(ellipse(px, py, 22, 9), fill="#111")
        ic.path(ellipse(px, py, 20.6, 7.8), fill=ic.lin([(0, shade(col, 0.35)), (1, shade(col, -0.2))], px - 20, py - 8, px + 20, py + 8))
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
