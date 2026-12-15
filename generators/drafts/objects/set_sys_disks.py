"""Settings › Disks & Cameras / partitions (preferences-system-disks): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a platter split into coloured partitions, the head arm over it.
b  Floppy disks — three 3.5-inch floppies fanned out, each a different colour, steel shutters and paper labels.
c  Layer cake — a round three-layer cake on its plate, one slice cut and set beside it: the layers are the partitions.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Floppy disks", "c": "Layer cake"}


def a() -> str:
    return T.tile(Icon(), T.platter)


def floppy(ic, col):
    ic.solid("M0 0H112L124 12V124H0Z", ic.lin([(0, shade(col, 0.3)), (1, shade(col, -0.35))], 0, 0, 124, 124), "#0a0a0c", 1.3)
    ic.path("M2 1.5H110", stroke="#fff", sw=1.2, op=0.6)
    # shutter: steel plate with its window
    ic.solid(rrect(30, 0, 62, 40, 2), ic.lin([(0, "#f0f2f4"), (0.5, "#a8adb4"), (1, "#6a6e76")], 30, 0, 92, 0), "#2a2c30", 1)
    ic.path(rrect(70, 6, 14, 28, 1), fill="#1a1c20")
    # label
    ic.solid(rrect(16, 56, 92, 64, 3), "#fbfaf4", "#3a3428", 1)
    ic.path(rrect(16, 56, 92, 10, 3), fill=shade(col, 0.1))
    for k in range(3):
        ic.path(f"M24 {78 + k * 12}H{100 - k * 14}", stroke="#8a8478", sw=1.6)
    ic.path("M30 84c6 -6 10 2 16 -2c6 -4 10 2 18 -2", stroke="#1a2a8a", sw=1.6)
    ic.path(rrect(4, 112, 8, 8, 1), fill="#0a0a0c")


def b() -> str:
    ic = Icon()
    ic.contact(128, 222, 112, 10, 0.5)
    for col, tr in (("#2a5ab8", "translate(18 46) rotate(-14)"), ("#e8b030", "translate(76 30) rotate(4)"), ("#c8382a", "translate(110 72) rotate(18)")):
        with ic.group(transform=tr):
            floppy(ic, col)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 220, 118, 12, 0.5)
    ic.solid(ellipse(124, 194, 112, 28), ic.lin([(0, "#ffffff"), (1, "#c8ccd2")], 0, 166, 0, 222), "#2a2c30", 1.3)
    cx, rx, ry, top, h = 104, 80, 22, 96, 84
    layers = (("#ff8aa8", "#c84a6a"), ("#fbefd8", "#d8c4a0"), ("#7a3a1a", "#3a1806"))
    lh = h / 3
    for k, (c1, c2) in enumerate(layers):
        y0 = top + k * lh
        y1 = y0 + lh
        ic.path(f"M{cx - rx} {f(y0)}A{rx} {ry} 0 0 0 {cx + rx} {f(y0)}V{f(y1)}A{rx} {ry} 0 0 1 {cx - rx} {f(y1)}Z",
                fill=ic.lin([(0, shade(c1, -0.15)), (0.3, shade(c1, 0.15)), (1, c2)], cx - rx, 0, cx + rx, 0))
        if k < 2:
            ic.path(f"M{cx - rx} {f(y1)}A{rx} {ry} 0 0 0 {cx + rx} {f(y1)}", stroke="#fffaf0", sw=4)
    ic.path(f"M{cx - rx} {top}V{top + h}A{rx} {ry} 0 0 0 {cx + rx} {top + h}V{top}", stroke="#3a1a10", sw=1.3)
    # icing top, piped rosettes round the rim, a cherry
    ic.solid(ellipse(cx, top, rx, ry), ic.lin([(0, "#ffffff"), (1, "#f0e0e8")], 0, top - ry, 0, top + ry), "#5a3a4a", 1.2)
    import math
    for k in range(12):
        a = math.radians(k * 30)
        x, y = cx + rx * 0.84 * math.cos(a), top + ry * 0.84 * math.sin(a)
        ic.solid(circle(x, y, 5.4), ic.rad([(0, "#ffffff"), (1, "#e8c8d8")], x - 2, y - 2, 6), "#5a3a4a", 0.8)
    ic.solid(circle(cx, top - 8, 8), ic.rad([(0, "#ff7a7a"), (1, "#a8101a")], cx - 3, top - 11, 9), "#3a0406", 1)
    ic.path(f"M{cx + 2} {top - 15}Q{cx + 8} {top - 30} {cx + 18} {top - 32}", stroke="#2a4a1a", sw=2)
    # the cut: two lines on the icing where the slice came out, and the dark gap's face
    ic.path(poly([(cx, top), (cx + rx * 0.98, top + 4), (cx + rx * 0.98, top + h + 4), (cx + 30, top + h + ry * 0.9), (cx + 30, top + ry * 0.9)]), fill="#2a0c06", op=0.0)
    # the slice on the plate, standing in front-right, its cut face showing the three layers
    sx, sy = 194, 140
    for k, (c1, c2) in enumerate(layers):
        y0 = sy + k * 16
        ic.solid(poly([(sx - 34, y0), (sx + 12, y0 + 12), (sx + 12, y0 + 28), (sx - 34, y0 + 16)]), ic.lin([(0, shade(c1, 0.2)), (1, c1)], sx - 34, 0, sx + 12, 0), "#2a1006", 1)
        if k < 2:
            ic.path(f"M{sx - 34} {y0 + 16}L{sx + 12} {y0 + 28}", stroke="#fffaf0", sw=3)
    ic.solid(poly([(sx + 12, sy + 12), (sx + 38, sy - 4), (sx + 38, sy + 44), (sx + 12, sy + 60)]), ic.lin([(0, "#e86a8a"), (1, "#5a2a14")], 0, sy, 0, sy + 60), "#1a0804", 1)
    ic.solid(poly([(sx - 34, sy), (sx + 12, sy + 12), (sx + 38, sy - 4), (sx - 6, sy - 12)]), "#fbf4f8", "#5a3a4a", 1)
    ic.solid(circle(sx + 4, sy - 2, 4.4), "#f4dce8", "#5a3a4a", 0.7)
    # a cake slice server beside it
    ic.solid(poly([(40, 214), (120, 206), (124, 212), (44, 220)]), ic.lin([(0, "#f0f2f4"), (1, "#8a9098")], 0, 206, 0, 220), "#2a2c30", 1)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
