"""Headphones: three different objects.
a  Studio headphones — black over-ear cans: a padded leather headband, brushed silver sliders and yokes, deep leather cushions.
b  Foam on-ears — a thin double steel band, small graphite housings and bright orange foam pads, a coiled cord below.
c  On the stand — cream headphones hanging over a walnut stand with a round foot, the cups resting either side of the post.
   (round 2, SKEUOPEAR SR, the user: "looks weird": the cups faced the viewer like two eyes; hanging on a stand they are
   seen edge-on, cushions turned towards the post (Q8). Dashed hairline stitching dropped, cord resting on the foot.)
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring_sector, poly, shade, f
from .shapes import ellipse
from .kit2 import rod, crescent, level_line

TITLES = {"a": "Studio headphones", "b": "Foam on-ears", "c": "On the stand"}
WALNUT = "#6e4126"


def band(ic: Icon, cx, cy, ro, ri, fill, rim, a0=180, a1=360):
    ic.solid(ring_sector(cx, cy, ro, ri, a0, a1), fill, rim, 1.3)


def cup(ic: Icon, cx, cy, rx, ry, side, shell=("#4a4d52", "#121315"), cushion="#2a2b2f", face=None):
    """An over-ear cup seen from the front: the shell and its outer face, the cushion on the side facing the head."""
    ic.solid(ellipse(cx + side * rx * 0.55, cy, rx * 0.62, ry * 0.94), ic.lin([(0, shade(cushion, 0.35)), (1, shade(cushion, -0.4))], 0, cy - ry, 0, cy + ry), "#050506", 1.2)
    for k in range(4):
        yy = cy - ry * 0.6 + k * ry * 0.4
        ic.path(f"M{f(cx + side * rx * 0.3)} {f(yy)}Q{f(cx + side * rx * 1.05)} {f(yy + 3)} {f(cx + side * rx * 0.9)} {f(yy + 1)}", stroke=shade(cushion, -0.5), sw=1)
    ic.solid(ellipse(cx, cy, rx, ry), ic.lin([(0, shell[0]), (1, shell[1])], cx - rx, cy - ry, cx + rx, cy + ry), "#050506", 1.3)
    if face:
        ic.path(ellipse(cx - side * 2, cy, rx * 0.66, ry * 0.7), fill=face)
    ic.path(f"M{f(cx - rx * 0.6)} {f(cy - ry * 0.7)}A{f(rx)} {f(ry)} 0 0 1 {f(cx + rx * 0.3)} {f(cy - ry * 0.95)}", stroke="#fff", sw=1.2, op=0.45)


def a() -> str:
    ic = Icon()
    ic.contact(128, 226, 104, 7, 0.55)
    # headband: steel spring under a padded leather arch, stitched along its middle
    band(ic, 128, 128, 98, 90, ic.lin([(0, "#eef0f2"), (1, "#8f949b")], 0, 30, 0, 128), "#1d1f22")
    band(ic, 128, 128, 90, 74, ic.lin([(0, "#3a3d42"), (1, "#0d0e10")], 0, 38, 0, 128), "#050506")
    ic.path(f"M{f(128 - 82)} 128A82 82 0 0 1 {f(128 + 82)} 128", stroke="#5a5f66", sw=1, extra=' stroke-dasharray="4 3"')
    ic.solid(f"M{128 - 90} 128H{128 - 74}V136H{128 - 90}ZM{128 + 74} 128H{128 + 90}V136H{128 + 74}Z", "#000", "#000", 0.1)
    # sliders and yokes
    for s in (-1, 1):
        x = 128 + s * 82
        ic.solid(rrect(x - 5, 124, 10, 38, 2), ic.lin([(0, "#7b8087"), (0.4, "#f4f5f7"), (1, "#8f949b")], x - 5, 0, x + 5, 0), "#1d1f22", 1)
        for k in range(5):
            ic.path(f"M{x - 3} {130 + k * 6}H{x + 3}", stroke="#5a5f66", sw=0.8)
    for s in (-1, 1):
        cx = 128 + s * 82
        ic.solid(f"M{cx - 30} 166Q{cx - 30} 154 {cx - 18} 154H{cx + 18}Q{cx + 30} 154 {cx + 30} 166V176H{cx + 24}V168Q{cx + 24} 160 {cx + 16} 160H{cx - 16}Q{cx - 24} 160 {cx - 24} 168V176H{cx - 30}Z",
                 ic.lin([(0, "#f4f5f7"), (1, "#7b8087")], 0, 154, 0, 176), "#1d1f22", 1)
        cup(ic, cx, 180, 28, 40, -s, shell=("#6a6f76", "#18191c"), face=ic.lin([(0, "#2a2c30"), (1, "#3a3d42")], 0, 140, 0, 220))
        ic.path(ellipse(cx + s * 2, 180, 10, 14), fill="#8f949b")
        ic.path(ellipse(cx + s * 2, 180, 8, 12), fill=ic.rad([(0, "#f4f5f7"), (1, "#9aa0a7")], cx - 3, 174, 14))
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 228, 90, 6, 0.5)
    # two thin steel bands
    for ro in (94, 86):
        band(ic, 128, 118, ro, ro - 4, ic.lin([(0, "#f4f5f7"), (1, "#8f949b")], 0, 118 - ro, 0, 118), "#25272b")
    # coiled cord from the left housing
    pts = []
    for k in range(9):
        y = 168 + k * 6
        ic.path(ellipse(40 + k * 1.5, y, 8, 3.4), stroke="#0b0c0e", sw=3.4)
        ic.path(ellipse(40 + k * 1.5, y, 8, 3.4), stroke="#6a6f76", sw=1.6)
    ic.path("M54 222Q70 230 86 226", stroke="#1d1f22", sw=2.4, extra=' stroke-linecap="round"')
    ic.solid(rrect(84, 220, 22, 9, 2.5), ic.lin([(0, "#e3e6e9"), (1, "#7b8087")], 0, 220, 0, 229), "#1d1f22", 0.9)
    for s in (-1, 1):
        cx = 128 + s * 88
        # graphite housing on a short stem
        ic.solid(rrect(cx - 4, 116, 8, 24, 2), ic.lin([(0, "#7b8087"), (0.4, "#f4f5f7"), (1, "#7b8087")], cx - 4, 0, cx + 4, 0), "#1d1f22", 0.9)
        ic.solid(ellipse(cx, 160, 16, 28), ic.lin([(0, "#5a5f66"), (1, "#1d1f22")], cx - 16, 132, cx + 16, 188), "#050506", 1.2)
        ic.path(ellipse(cx - s * 1, 160, 9, 18), fill="#2a2c30")
        for k in range(5):
            ic.path(f"M{f(cx - 6)} {f(150 + k * 5)}H{f(cx + 4)}", stroke="#5a5f66", sw=1.1)
        # orange foam pad: a soft disc facing the head, its pores drawn as small darker dots
        px = cx - s * 20
        ic.solid(ellipse(px, 160, 16, 36), ic.rad([(0, "#ffb15a"), (0.7, "#f07a1e"), (1, "#b8520c")], px - s * 4, 148, 40), "#5a2a06", 1.1)
        import random
        rnd = random.Random(7 + s)
        for k in range(60):
            dx, dy = rnd.uniform(-13, 13), rnd.uniform(-32, 32)
            if (dx / 13) ** 2 + (dy / 32) ** 2 < 0.9:
                ic.path(circle(px + dx, 160 + dy, rnd.uniform(0.7, 1.3)), fill=rnd.choice(("#c85e12", "#d96a16", "#ffc07a")))
        ic.path(f"M{f(px - 8)} 132Q{f(px)} 126 {f(px + 8)} 134", stroke="#ffe2b8", sw=1.4, op=0.8, extra=' stroke-linecap="round"')
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 228, 92, 8, 0.6)
    CREAM, LEATHER = "#efe3c8", "#8a5a34"
    # walnut stand: round foot, turned post, curved saddle on top
    ic.solid(ellipse(128, 220, 64, 11), ic.lin([(0, shade(WALNUT, 0.3)), (1, shade(WALNUT, -0.35))], 0, 209, 0, 231), "#2a1608", 1.2)
    ic.path(ellipse(128, 217, 59, 7), fill=ic.lin([(0, shade(WALNUT, 0.25)), (1, WALNUT)], 0, 210, 0, 224))
    ic.solid(rrect(118, 62, 20, 156, 4), ic.lin([(0, shade(WALNUT, -0.3)), (0.35, shade(WALNUT, 0.3)), (1, shade(WALNUT, -0.45))], 118, 0, 138, 0), "#2a1608", 1.2)
    for x in (124, 130):
        level_line(ic, x, 70, x, 212, shade(WALNUT, -0.1), 1.0)
    ic.solid("M84 58Q128 38 172 58L168 70Q128 54 88 70Z", ic.lin([(0, shade(WALNUT, 0.35)), (1, shade(WALNUT, -0.2))], 0, 44, 0, 70), "#2a1608", 1.2)
    # the cord: from the left cup down, lying across the foot
    rod(ic, "M62 196C58 214 70 222 104 222", core=4.4, rim=1.6, dark="#14100c", body="#3a3330", light="#8a807a")
    # headband over the saddle: leather pad on a steel spring
    ic.solid(ring_sector(128, 100, 64, 52, 180, 360), ic.lin([(0, shade(LEATHER, 0.35)), (1, shade(LEATHER, -0.3))], 0, 36, 0, 100), "#2a1608", 1.2)
    crescent(ic, 128, 100, 63, 4.5, 205, 300, "#ffe9c8", 0.45)
    for s_ in (-1, 1):
        cx = 128 + s_ * 58
        # slider out of the band, into the yoke on the cup's top
        ic.solid(rrect(cx - 5, 96, 10, 34, 2), ic.lin([(0, "#7b8087"), (0.4, "#f4f5f7"), (1, "#7b8087")], cx - 5, 0, cx + 5, 0), "#1d1f22", 1.0)
        for y in (104, 110, 116):
            level_line(ic, cx - 3, y, cx + 3, y, "#5a5f66", 1.0)
        # the cup edge-on: cream shell outside, leather cushion inside facing the post
        sx = cx - 13 if s_ < 0 else cx - 9
        ic.solid(rrect(sx, 126, 22, 74, 10), ic.lin([(0, shade(CREAM, 0.35)), (0.5, CREAM), (1, shade(CREAM, -0.35))], sx, 0, sx + 22, 0), "#3a2a18", 1.2)
        ic.path(rrect(sx + 5, 134, 5, 58, 2.5), fill="#ffffff", op=0.4)
        kx = sx + 20 if s_ < 0 else sx - 16
        ic.solid(rrect(kx, 132, 18, 62, 8), ic.lin([(0, shade(LEATHER, 0.3)), (1, shade(LEATHER, -0.4))], 0, 132, 0, 194), "#2a1608", 1.0)
        for y in range(142, 190, 9):
            level_line(ic, kx + 4, y, kx + 14, y, shade(LEATHER, -0.3), 1.0)
        ic.path(rrect(cx - 7, 122, 14, 8, 3), fill=ic.lin([(0, "#f4f5f7"), (1, "#7b8087")], 0, 122, 0, 130))
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
