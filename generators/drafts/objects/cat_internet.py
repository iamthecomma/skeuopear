"""Menu category Internet: three different objects.
a  Patch — the embroidered merit-badge patch (catkit.py) with a globe stitched on.
b  Spider web — a round web strung in the fork of a twig, its silk beaded with glossy dew drops (the original web).
c  Telegraph key — a brass morse key on a walnut base, black knob, contact screws and two wires leading off.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, poly, shade, f
from .shapes import ellipse
from . import catkit as K

TITLES = {"a": "Patch", "b": "Spider web", "c": "Telegraph key"}


def a() -> str:
    return K.patch(Icon(), "#1a2a4a", "#d8b060", K.globe)


def b() -> str:
    ic = Icon()
    # the twig: a Y fork, the web strung inside it
    bark = ic.lin([(0, "#8a6038"), (0.5, "#5a3a1e"), (1, "#3a2410")], 0, 0, 256, 256)
    ic.solid("M118 246C116 214 112 196 98 176C76 146 44 120 18 96L26 86C54 108 84 132 106 160C116 172 122 184 126 196"
             "C132 172 150 140 176 110C196 86 214 58 226 22L238 26C228 64 210 96 190 122C164 156 140 190 134 246Z", bark, "#1e1206", 1.3)
    for (x, y) in ((40, 106), (110, 210), (204, 76)):
        ic.path(f"M{x - 5} {y - 3}C{x} {y - 6} {x + 5} {y - 3} {x + 6} {y + 1}", stroke="#2a1808", sw=1.4, op=0.7)
    # leaf
    ic.solid("M226 22C236 6 250 4 254 2C252 12 246 24 232 30Z", ic.lin([(0, "#8ad05a"), (1, "#3a7a2a")], 226, 0, 254, 30), "#1e3a10", 1.1)
    # web: anchors on the twig, radials from a hub, a spiral of capture silk
    hx, hy = 128, 118
    # anchors along the fork (left branch, bottom, right branch) and on the bridge thread across its mouth
    pts = [(26, 92), (58, 120), (92, 158), (116, 200), (136, 200), (158, 156), (186, 120), (212, 72), (222, 42),
           (156, 59), (90, 76)]
    silk_dark, silk = "#4a5560", "#eef4f8"
    for x, y in pts:
        ic.path(f"M{f(hx)} {f(hy)}L{f(x)} {f(y)}", stroke=silk_dark, sw=2.4, op=0.6)
        ic.path(f"M{f(hx)} {f(hy)}L{f(x)} {f(y)}", stroke=silk, sw=1.2)
    frame = poly(pts)
    ic.path(frame, stroke=silk_dark, sw=2.6, op=0.6, extra=' stroke-linejoin="round"')
    ic.path(frame, stroke=silk, sw=1.4, extra=' stroke-linejoin="round"')
    drops = []
    for ring_k in range(1, 6):
        t = ring_k / 6.0
        ring_pts = [(hx + (x - hx) * t, hy + (y - hy) * t) for x, y in pts]
        d = poly(ring_pts)
        ic.path(d, stroke=silk_dark, sw=2.0, op=0.5, extra=' stroke-linejoin="round"')
        ic.path(d, stroke=silk, sw=1.0, extra=' stroke-linejoin="round"')
        for i, (x, y) in enumerate(ring_pts):
            nx, ny = ring_pts[(i + 1) % len(ring_pts)]
            if (i + ring_k) % 3 == 0:
                drops.append(((x + nx) / 2, (y + ny) / 2, 3.2 + (ring_k % 2) * 1.2))
    ic.path(circle(hx, hy, 5), fill="#eef4f8", stroke=silk_dark, sw=1)
    for x, y, r in drops:
        ic.path(circle(x, y + 0.6, r + 0.9), fill="#2a3a4a", op=0.55)
        ic.path(circle(x, y, r), fill=ic.rad([(0, "#ffffff"), (0.45, "#bfe4f6"), (1, "#4a8ab0")], x - r * 0.35, y - r * 0.4, r * 1.3))
        ic.path(circle(x - r * 0.35, y - r * 0.35, r * 0.32), fill="#fff")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 214, 116, 10, 0.6)
    # wires leading off the back posts
    for (x0, col) in ((176, "#b8352a"), (204, "#2a2c30")):
        ic.path(f"M{x0} 150C{x0 + 20} 120 {x0 + 50} 120 252 96", stroke=shade(col, -0.5), sw=7, extra=' stroke-linecap="round"')
        ic.path(f"M{x0} 150C{x0 + 20} 120 {x0 + 50} 120 252 96", stroke=col, sw=4.4, extra=' stroke-linecap="round"')
        ic.path(f"M{x0 + 4} 143C{x0 + 22} 122 {x0 + 48} 122 250 100", stroke="#fff", sw=1.2, op=0.35)
    # walnut base: top face + front edge
    ic.solid("M16 168L52 136H236L222 168Z", ic.lin([(0, "#b0784a"), (1, "#7a4a26")], 0, 136, 0, 168), "#2a1606", 1.4)
    ic.solid("M16 168H222V204H16Z", ic.lin([(0, "#8a5430"), (1, "#4a2a12")], 0, 168, 0, 204), "#2a1606", 1.4)
    ic.solid("M222 168L236 136V172L222 204Z", ic.lin([(0, "#6a3a1a"), (1, "#3a200a")], 0, 136, 0, 204), "#2a1606", 1.2)
    for k in range(5):
        y = 176 + k * 6
        ic.path(f"M22 {y}C70 {y - 3} 140 {y + 3} 216 {y - 1}", stroke="#3a1e08", sw=1, op=0.35)
    ic.path("M54 138H234", stroke="#e0b080", sw=1.2, op=0.6)
    brass = lambda x0, x1: ic.lin([(0, "#fff0b0"), (0.35, "#e0b040"), (0.7, "#a87a18"), (1, "#5a3e08")], x0, 0, x1, 0)
    brass_v = lambda y0, y1: ic.lin([(0, "#fff0b0"), (0.4, "#e0b040"), (1, "#6a4a0a")], 0, y0, 0, y1)
    # brass plate under the key
    ic.solid("M70 160L84 144H200L190 160Z", brass_v(144, 160), "#3a2a06", 1.2)
    # trunnion (pivot) block with its axle
    ic.solid(rrect(130, 112, 34, 38, 4), brass(130, 164), "#3a2a06", 1.2)
    ic.solid(circle(147, 122, 7), ic.rad([(0, "#fff8d0"), (1, "#8a6a10")], 144, 119, 9), "#2a1e04", 1)
    # front contact screw and its anvil
    ic.solid(rrect(80, 136, 18, 14, 2), brass(80, 98), "#3a2a06", 1.1)
    # lever: long brass arm from the knob back to the spring end, tilting a little
    lever = "M40 118L184 112C190 112 194 116 194 120C194 124 190 128 184 128L40 132Z"
    ic.solid(lever, ic.lin([(0, "#fff0b0"), (0.4, "#e0b040"), (1, "#7a5a10")], 0, 112, 0, 132), "#3a2a06", 1.3)
    ic.path("M44 120L182 114", stroke="#fffbe0", sw=1.4, op=0.8)
    # spring + tension screw at the back
    for k in range(5):
        y = 130 + k * 3.2
        ic.path(f"M174 {f(y)}C178 {f(y - 1.6)} 184 {f(y - 1.6)} 188 {f(y)}", stroke="#5a5f66", sw=2)
    ic.solid(rrect(176, 98, 10, 16, 2), brass(176, 186), "#3a2a06", 1)
    ic.solid(ellipse(181, 98, 9, 4), brass_v(94, 102), "#3a2a06", 1)
    # contact screw above the front: a knurled thumbscrew
    ic.solid(rrect(84, 102, 10, 16, 2), brass(84, 94), "#3a2a06", 1)
    ic.solid(ellipse(89, 102, 9, 4), brass_v(98, 106), "#3a2a06", 1)
    # binding posts on the back corner
    for x in (176, 204):
        ic.solid(rrect(x - 7, 134, 14, 18, 3), brass(x - 7, x + 7), "#3a2a06", 1.1)
        ic.solid(ellipse(x, 134, 9, 4), brass_v(130, 138), "#3a2a06", 1)
    # the knob: black bakelite mushroom on a short stem
    ic.solid(rrect(46, 98, 10, 24, 2), brass(46, 56), "#3a2a06", 1)
    ic.solid("M22 98C22 82 34 74 51 74C68 74 80 82 80 98C80 104 68 108 51 108C34 108 22 104 22 98Z",
             ic.rad([(0, "#6a6e76"), (0.4, "#26282c"), (1, "#0a0b0c")], 40, 80, 50), "#000", 1.3)
    ic.path("M32 88C36 80 44 78 52 78", stroke="#fff", sw=3, op=0.55, extra=' stroke-linecap="round"')
    ic.path(ellipse(51, 100, 28, 6), stroke="#3a3d42", sw=1.2, op=0.8)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
