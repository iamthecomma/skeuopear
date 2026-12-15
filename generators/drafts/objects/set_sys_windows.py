"""Settings › Window Management (preferences-system-windows): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with two windows overlapping, the front one active.
b  Stained-glass panel — a leaded window of overlapping coloured panes in an oak frame, light glowing through.
c  Glazier's rack — an A-frame wooden rack holding sheets of glass on edge, a glass cutter and putty knife at its foot.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Stained-glass panel", "c": "Glazier's rack"}


def a() -> str:
    return T.tile(Icon(), T.windows_overlap)


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 100, 6, 0.45)
    ic.solid(rrect(30, 14, 196, 218, 6), ic.lin([(0, "#b07a4a"), (1, "#5a3014")], 30, 14, 226, 232), "#1a0c04", 1.4)
    x0, y0, x1, y1 = 44, 28, 212, 218
    ic.path(rrect(x0, y0, x1 - x0, y1 - y0, 0), fill="#2a2a2a")
    # overlapping rectangles of colour: each pane, then the lead came around it
    panes = ((44, 28, 100, 90, "#2a6ad8"), (120, 28, 92, 70, "#e8b030"), (44, 118, 70, 100, "#d83a2a"),
             (114, 98, 98, 64, "#3aa86a"), (88, 70, 76, 74, "#a84ab8"), (114, 162, 98, 56, "#2aa8b8"), (44, 28, 44, 40, "#f0e0a0"))
    for (x, y, w, h, col) in panes:
        ic.path(rrect(x, y, w, h, 0), fill=ic.rad([(0, shade(col, 0.55)), (0.6, col), (1, shade(col, -0.3))], x + w * 0.35, y + h * 0.35, max(w, h) * 0.8))
    for (x, y, w, h, col) in panes:
        ic.path(rrect(x, y, w, h, 0), stroke="#141414", sw=4.4)
        ic.path(rrect(x + 1.4, y + 1.4, w - 2.8, h - 2.8, 0), stroke="#5a5a5a", sw=0.8, op=0.7)
    # little glints of light on the glass
    for (x, y) in ((62, 46), (140, 44), (100, 86), (130, 116)):
        ic.path(ellipse(x, y, 6, 3), fill="#fff", op=0.45)
    ic.path("M32 15.5H224", stroke="#e0a878", sw=1.2)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 228, 118, 8, 0.45)
    wood = lambda x0, x1: ic.lin([(0, "#d8a070"), (0.5, "#9a6230"), (1, "#5a3014")], x0, 0, x1, 0)
    # back leg of the A-frame
    ic.solid(poly([(122, 28), (134, 28), (206, 220), (192, 220)]), wood(150, 210), "#1a0c04", 1.2)
    # glass sheets leaning against the frame: pale green-blue edges, light streaks
    for k in range(5):
        x = 54 + k * 14
        top = 40 + k * 10
        sheet = poly([(x, 214), (x + 62, top), (x + 76, top + 4), (x + 18, 216)])
        ic.path(sheet, fill=ic.lin([(0, "#e8f8ff", 0.45), (1, "#a8d8e0", 0.25)], x, top, x + 76, 216))
        ic.path(f"M{x} 214L{x + 62} {top}", stroke="#5ab8a8", sw=3.4)
        ic.path(f"M{x} 214L{x + 62} {top}", stroke="#c8f0e8", sw=1.2)
        ic.path(f"M{x + 30} 150L{x + 44} 112", stroke="#fff", sw=2.4, op=0.6, extra=' stroke-linecap="round"')
    # front leg, crossbar and feet
    ic.solid(poly([(122, 28), (134, 28), (66, 220), (52, 220)]), wood(52, 134), "#1a0c04", 1.3)
    ic.solid(rrect(36, 212, 186, 14, 3), ic.lin([(0, "#c08050"), (1, "#5a3014")], 0, 212, 0, 226), "#1a0c04", 1.3)
    ic.solid(rrect(84, 126, 92, 9, 2), ic.lin([(0, "#c08050"), (1, "#5a3014")], 0, 126, 0, 135), "#1a0c04", 1.1)
    ic.solid(rrect(118, 22, 20, 12, 3), "#5a3014", "#1a0c04", 1)
    # glass cutter lying on the base, and a putty knife
    ic.solid(poly([(170, 206), (226, 196), (228, 202), (172, 212)]), ic.lin([(0, "#e8eaee"), (1, "#5a5f66")], 0, 196, 0, 212), "#14161a", 1)
    ic.solid(circle(230, 199, 4), "#c8ccd2", "#14161a", 0.8)
    ic.solid(rrect(150, 202, 22, 12, 4), "#c8382a", "#2a0402", 1)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
