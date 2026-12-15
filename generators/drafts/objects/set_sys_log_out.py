"""Settings › Log Out / power (preferences-system-log-out): three different objects.
   (round 2, SKEUOPEAR SR4, 2026-12-01, the user: "Redo all three" — the power-symbol tile, the light switch and the
   candle snuffer are rejected and kept in history; never reuse them.)
a  Tile — the cloisonné enamel tile (setkit.py) with the green exit sign: a figure running out through a doorway.
b  Umbrella stand — a hammered-copper stand by the door, a furled red umbrella and a walnut cane waiting in it.
c  CLOSED sign — a green-painted shop sign with gilt letters hanging on its cord from a brass hook.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T
from . import letters as L

TITLES = {"a": "Tile", "b": "Umbrella stand", "c": "CLOSED sign"}
RIM = "#1e1408"


def a() -> str:
    return T.tile(Icon(), T.exit_run)


def _band(x0, x1, y, h, ry):
    """The front face of a cylinder seen from a little above: top and bottom edges bow down."""
    rx = (x1 - x0) / 2
    return (f"M{f(x0)} {f(y)}A{f(rx)} {f(ry)} 0 0 0 {f(x1)} {f(y)}V{f(y + h)}"
            f"A{f(rx)} {f(ry)} 0 0 1 {f(x0)} {f(y + h)}Z")


def b() -> str:
    ic = Icon()
    ic.contact(128, 230, 74, 9, 0.55)
    x0, x1, yt, yb, ry = 80, 176, 150, 224, 12
    lc = ' stroke-linecap="round" stroke-linejoin="round"'
    # the inside of the stand (the back half of the rim, dark) goes first: things stand in it
    ic.solid(ellipse(128, yt, 48, ry), ic.lin([(0, "#2a1408"), (1, "#5a3014")], 0, yt - ry, 0, yt + ry), RIM, 1.3)
    # the cane: walnut, crook handle to the right, leaning right
    with ic.group(transform="rotate(18 140 200)"):
        ic.path("M140 210V44C140 26 168 26 168 44V52", stroke=RIM, sw=11, extra=lc)
        ic.path("M140 210V44C140 26 168 26 168 44V52", stroke="#7a4a22", sw=8, extra=lc)
        ic.path("M138 210V44C138 30 156 26 162 34", stroke="#b8804a", sw=2.4, extra=lc)
        ic.solid(rrect(134.5, 92, 11, 8, 2), ic.lin([(0, "#6a4a10"), (0.4, "#f8e098"), (1, "#8a6010")], 134, 0, 146, 0), RIM, 1)
    # the umbrella: furled red canopy, strap with a press stud, black shaft, crook handle, leaning left
    with ic.group(transform="rotate(-18 112 200)"):
        ic.path("M112 100V30C112 12 86 12 86 30V38", stroke=RIM, sw=12, extra=lc)
        ic.path("M112 100V30C112 12 86 12 86 30V38", stroke="#2a2c30", sw=9, extra=lc)
        ic.path("M114 98V30C114 18 100 14 92 22", stroke="#6a6e76", sw=2.4, extra=lc)
        canopy = "M98 210C96 160 98 104 106 76Q112 68 118 76C126 104 128 160 126 210Z"
        ic.solid(canopy, ic.lin([(0, "#6a0e10"), (0.35, "#d8343a"), (0.6, "#b81e24"), (1, "#4a0608")], 96, 0, 128, 0), RIM, 1.3)
        for (d, op) in (("M106 206C104 160 106 112 110 86", 0.5), ("M116 206C118 160 116 112 113 86", 0.5)):
            ic.path(d, stroke="#4a0608", sw=2.4, op=op)
        ic.path("M101 200C100 156 102 110 108 84", stroke="#ff9a9a", sw=2.2, op=0.6, extra=lc)
        ic.solid(rrect(97, 118, 30, 10, 3), ic.lin([(0, "#3a0406"), (1, "#8a1418")], 0, 132, 0, 142), RIM, 1)
        ic.solid(circle(120, 123, 3.4), ic.rad([(0, "#fff"), (1, "#8a8e96")], 119, 122, 4), RIM, 0.8)
        ic.solid(rrect(108, 68, 8, 8, 2), ic.lin([(0, "#8a8e96"), (0.4, "#f0f2f6"), (1, "#5a5e66")], 108, 0, 116, 0), RIM, 0.9)
    # the stand: hammered copper with two brass hoops
    cop = ic.lin([(0, "#4a1e0a"), (0.2, "#b8622e"), (0.42, "#f0a878"), (0.6, "#c8703a"), (1, "#4a1e0a")], x0, 0, x1, 0)
    ic.solid(_band(x0, x1, yt, yb - yt, ry), cop, RIM, 1.4)
    for (hx, hy) in ((96, 172), (118, 180), (142, 170), (160, 186), (104, 200), (132, 198), (154, 206)):
        ic.path(ellipse(hx, hy, 4, 2.6), fill="#fff0e0", op=0.16)
    for y in (yt + 6, yb - 18):
        ic.solid(_band(x0 - 1, x1 + 1, y, 7, ry), ic.lin([(0, "#5a400e"), (0.35, "#f8e098"), (0.6, "#c8962e"), (1, "#5a400e")], x0, 0, x1, 0), RIM, 1)
    # the near rim of the mouth in front of the canopy and cane
    ic.solid(f"M{x0 - 1} {yt}A49 {ry + 4} 0 0 0 {x1 + 1} {yt}A48 {ry} 0 0 1 {x0 - 1} {yt}Z",
             ic.lin([(0, "#8a3e18"), (0.45, "#ffd0a8"), (1, "#8a3e18")], x0, 0, x1, 0), RIM, 1.1)
    return ic.svg()


def c() -> str:
    ic = Icon()
    lc = ' stroke-linecap="round" stroke-linejoin="round"'
    # the brass cup hook screwed into the door rail
    ic.solid(circle(128, 30, 11), ic.rad([(0, "#fff4c0"), (0.6, "#d8a838"), (1, "#6a4a08")], 124, 26, 12), RIM, 1.2)
    # the cord: two runs from the hook to the sign's eyelets, twisted
    for d in ("M128 40L52 106", "M128 40L204 106"):
        ic.path(d, stroke=RIM, sw=6.4, extra=lc)
        ic.path(d, stroke="#c8a870", sw=4, extra=lc)
        ic.path(d, stroke="#7a5a30", sw=4, extra=' stroke-dasharray="3 4"')
    ic.path("M128 34V46Q128 54 120 52", stroke=RIM, sw=7, extra=lc)
    ic.path("M128 34V46Q128 54 120 52", stroke="#e8c060", sw=4, extra=lc)
    # the board: shadow on the door, green paint, a gilt line round it
    ic.path(rrect(26, 104, 204, 104, 14), fill="#000", op=0.35, extra=' transform="translate(4 7)"')
    ic.solid(rrect(26, 100, 204, 104, 14), ic.lin([(0, "#2e6a48"), (0.5, "#1e5034"), (1, "#0e3020")], 0, 100, 0, 204), RIM, 1.5)
    ic.path(rrect(36, 110, 184, 84, 8), stroke="#e8c060", sw=2.4)
    ic.path("M40 102H216", stroke="#8ad0a8", sw=1.6, op=0.7)
    for x in (52, 204):
        ic.solid(circle(x, 112, 5), ic.rad([(0, "#fff4c0"), (1, "#8a6010")], x - 1, 111, 6), RIM, 1)
        ic.path(circle(x, 112, 2), fill="#0e3020")
    ic.add(L.paths("CLOSED", 129.2, 158 + 1.6, 40, "#0a2014", maxw=164))
    ic.add(L.paths("CLOSED", 128, 158, 40, ic.lin([(0, "#fff4c0"), (0.5, "#e8c060"), (1, "#a87818")], 0, 138, 0, 178), maxw=164))
    ic.path("M56 186H200", stroke="#e8c060", sw=1.4, op=0.6)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
