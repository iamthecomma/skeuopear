"""Date & Time (preferences-system-time) — redone in round AC (IC3, 2026-11-25): "improve and be creative, all three
look the same". No pocket watch (Recent Files), hourglass (Temporary folder), stopwatch (KRunner) or time card (logs):
a  Station clock — a green cast-iron platform clock hanging from its scrolled wall bracket, white face, heavy black
   hour bars and spade hands.
b  Sundial — a bronze dial on a limestone baluster in the garden, its thin pierced fin casting the hour's shadow
   across the ring.
c  Cuckoo clock — a carved Black Forest house: steep roof edged with leaves, the cuckoo out of its door, a bone-white
   dial, the pendulum and two pine-cone weights hanging on their chains.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse, round_poly
from . import kit2
from . import placekit as PK

TITLES = {"a": "Station clock", "b": "Sundial", "c": "Cuckoo clock"}
RIM = "#15181b"


def _hand(ic, cx, cy, deg, length, width, colour, tail=14):
    """A spade hand: a filled tapered blade with a rounded tail (true geometry, no strokes)."""
    a = math.radians(deg)
    ux, uy = math.cos(a), math.sin(a)
    px, py = -uy, ux
    pts = [(cx - ux * tail + px * width * 0.5, cy - uy * tail + py * width * 0.5),
           (cx + ux * length * 0.72 + px * width * 0.5, cy + uy * length * 0.72 + py * width * 0.5),
           (cx + ux * length, cy + uy * length),
           (cx + ux * length * 0.72 - px * width * 0.5, cy + uy * length * 0.72 - py * width * 0.5),
           (cx - ux * tail - px * width * 0.5, cy - uy * tail - py * width * 0.5)]
    ic.path(poly(pts), fill=colour, stroke=colour, sw=1.0, extra=' stroke-linejoin="round"')


def a() -> str:
    ic = Icon()
    ic.contact(140, 236, 80, 6, 0.4)
    iron = "#2e5a3a"
    # wall plate and the scrolled bracket arm
    ic.solid(rrect(6, 18, 22, 92, 6), ic.lin([(0, "#4a8058"), (1, "#1e3a26")], 6, 0, 28, 0), RIM, 1.2)
    for y in (30, 98):
        ic.path(circle(17, y, 4.4), fill=RIM)
        ic.path(circle(17, y, 3.2), fill="#c8b060")
    kit2.rod(ic, "M28 40H170", core=10, rim=1.6, dark=RIM, body=iron, light="#7ab088")
    kit2.rod(ic, "M28 96C60 96 66 46 104 42", core=6, rim=1.5, dark=RIM, body=iron, light="#7ab088", cap="butt")
    kit2.rod(ic, "M60 80C58 68 72 64 76 72", core=5, rim=1.5, dark=RIM, body=iron, light="#7ab088")
    ic.path(circle(174, 40, 9), fill=RIM)
    ic.path(circle(174, 40, 7.6), fill=ic.rad([(0, "#f0d870"), (1, "#7a5a10")], 171, 37, 10))
    # the neck the clock hangs from
    ic.solid(rrect(130, 44, 24, 18, 4), ic.lin([(0, "#4a8058"), (1, "#1e3a26")], 130, 0, 154, 0), RIM, 1.1)
    # the clock: the drum's depth showing at the right, then the front bezel and face
    cx, cy, r = 142, 146, 82
    ic.path(circle(cx + 8, cy + 2, r + 2.4), fill=RIM)
    ic.path(circle(cx + 8, cy + 2, r), fill="#1a3422")
    face = kit2.round_rim(ic, cx, cy, r, band=12, lit="#7ab088", mid="#3a6a48", shade_="#16301e")
    ic.path(circle(cx, cy, face), fill=ic.rad([(0, "#ffffff"), (0.8, "#f2f0ea"), (1, "#d8d4ca")], cx - 16, cy - 20, face * 1.2))
    for k in range(12):
        a0 = math.radians(k * 30 - 90)
        L, w = (16, 7) if k % 3 == 0 else (12, 5)
        x0, y0 = cx + (face - 6) * math.cos(a0), cy + (face - 6) * math.sin(a0)
        x1, y1 = cx + (face - 6 - L) * math.cos(a0), cy + (face - 6 - L) * math.sin(a0)
        px, py = -math.sin(a0) * w / 2, math.cos(a0) * w / 2
        ic.path(poly([(x0 + px, y0 + py), (x1 + px, y1 + py), (x1 - px, y1 - py), (x0 - px, y0 - py)]), fill="#141414")
    _hand(ic, cx, cy, -90 + 10 * 30 + 10 * 0.5, 38, 9, "#141414")      # 10:10
    _hand(ic, cx, cy, -90 + 10 * 6, 54, 7, "#141414")
    ic.path(circle(cx, cy, 6), fill="#141414")
    ic.path(circle(cx - 1, cy - 1, 2.4), fill="#8a8a8a")
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 234, 92, 8, 0.55)
    stone = lambda y0, y1: ic.lin([(0, "#f0e6cc"), (0.45, "#d4c6a0"), (1, "#8a7a58")], 70, y0, 186, y1)
    # plinth, baluster and capital (limestone)
    ic.solid(rrect(52, 206, 152, 24, 4), stone(206, 230), RIM, 1.2)
    ic.solid(rrect(66, 194, 124, 16, 3), stone(194, 210), RIM, 1.1)
    shaft = "M92 194C92 172 82 160 96 140C106 126 112 118 108 104H148C144 118 150 126 160 140C174 160 164 172 164 194Z"
    ic.solid(shaft, ic.lin([(0, "#a89878"), (0.3, "#f4ead2"), (0.6, "#d4c6a0"), (1, "#7a6a4a")], 82, 0, 174, 0), RIM, 1.2)
    ic.solid(rrect(70, 92, 116, 16, 3), stone(92, 108), RIM, 1.1)
    # the dial: a bronze disc seen from above-front (ellipse), its edge thickness, then the ring and face
    cx, cy, rx, ry = 128, 78, 104, 34
    ic.solid(f"M{cx - rx} {cy}V{cy + 8}A{rx} {ry} 0 0 0 {cx + rx} {cy + 8}V{cy}Z", ic.lin([(0, "#5a3a14"), (1, "#2a1a08")], 0, cy, 0, cy + 42), RIM, 1.2)
    ic.solid(ellipse(cx, cy, rx, ry), ic.lin([(0, "#e8c070"), (0.5, "#b08038"), (1, "#6a4818")], cx - rx, cy - ry, cx + rx, cy + ry), RIM, 1.2)
    ic.path(ellipse(cx, cy + 1, rx - 16, ry - 7), fill=ic.lin([(0, "#7aa090"), (1, "#a0c0a8")], 0, cy - ry, 0, cy + ry))
    # hour marks on the ring: short filled wedges in perspective
    for k in range(13):
        a0 = math.radians(180 + k * 15)
        a0b = math.radians(180 - k * 15) if False else a0
        x0, y0 = cx + (rx - 3) * math.cos(a0b), cy + (ry - 1) * math.sin(a0b)
        x1, y1 = cx + (rx - 13) * math.cos(a0b), cy + (ry - 5) * math.sin(a0b)
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#3a2408", sw=3.2, extra=' stroke-linecap="round"')
    for k in range(1, 12):
        a0 = math.radians(k * 15)
        x0, y0 = cx + (rx - 3) * math.cos(a0), cy + (ry - 1) * math.sin(a0)
        x1, y1 = cx + (rx - 13) * math.cos(a0), cy + (ry - 5) * math.sin(a0)
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#3a2408", sw=3.2, extra=' stroke-linecap="round"')
    # the gnomon's shadow falling to the front right (a long dark wedge), then the fin: a thin bronze plate with a
    # pierced roundel, its sloping edge (the style) lit
    ic.path(poly([(126, 82), (206, 98), (200, 106), (122, 86)]), fill=mix("#1a2a20", "#90b09c", 0.7))
    fin = PK.D(PK.polygon([(0, 100), (78, 100), (74, 0)], 1.5), PK.disc(52, 66, 12))
    ic.path(PK.to_d(fin, 108, 50, 64, 0, 0), fill=RIM, stroke=RIM, sw=2.4, extra=PK.EO + ' stroke-linejoin="round"')
    ic.path(PK.to_d(fin, 108, 50, 64, 0, 0), fill=ic.lin([(0, "#b88a50"), (0.6, "#7a5228"), (1, "#3e2810")], 80, 20, 140, 82),
            extra=PK.EO)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 244, 70, 5, 0.35)
    wood = lambda x0, x1: ic.lin([(0, "#8a5428"), (0.4, "#6a3c1a"), (1, "#3a1e0a")], x0, 0, x1, 0)
    # chains and pine-cone weights (plumb), the pendulum between them
    for x in (96, 160):
        kit2.level_line(ic, x, 150, x, 194, "#c8a040", 2.4)
        cone = "M{x} 192C{a} 192 {b} 204 {b} 216C{b} 232 {x} 244 {x} 244C{x} 244 {c} 232 {c} 216C{c} 204 {d} 192 {x} 192Z"
        ic.solid(cone.format(x=x, a=x + 6, b=x + 12, c=x - 12, d=x - 6), ic.lin([(0, "#8a5a28"), (1, "#3a2410")], x - 12, 0, x + 12, 0), RIM, 1.0)
        for k in range(4):
            y = 202 + k * 9
            ic.path(ellipse(x, y, 9 - k * 0.8, 3), fill="#2a1808")
            ic.path(ellipse(x, y - 1.2, 8 - k * 0.8, 2.2), fill="#b07a40")
    kit2.level_line(ic, 128, 150, 128, 200, "#7a5a2a", 2.4)
    ic.solid("M128 194C140 200 142 214 128 226C114 214 116 200 128 194Z", ic.lin([(0, "#c89850"), (1, "#5a3a10")], 116, 0, 140, 0), RIM, 1.0)
    # the house: body, then the steep roof with leaf trim
    ic.solid(rrect(62, 70, 132, 88, 6), wood(62, 194), RIM, 1.3)
    roof = poly([(128, 8), (222, 82), (210, 92), (128, 30), (46, 92), (34, 82)])
    ic.solid(roof, ic.lin([(0, "#a86a30"), (1, "#4a2810")], 0, 8, 0, 92), RIM, 1.3)
    ic.solid(poly([(128, 30), (196, 82), (60, 82)]), "#3a2210", RIM, 0.8)
    for side in (-1, 1):
        for k in range(5):
            t = 0.16 + k * 0.18
            x, y = 128 + side * t * 92, 14 + t * 72
            ic.solid(ellipse(x, y + 8, 9, 6), ic.lin([(0, "#6a9a3a"), (1, "#2a4a14")], 0, y + 2, 0, y + 14), RIM, 0.8)
    # the cuckoo's door (open) and the bird on its perch
    ic.solid(rrect(112, 48, 32, 30, 14), "#1a0e06", RIM, 0.9)
    ic.solid(rrect(144, 50, 10, 28, 3), wood(144, 154), RIM, 0.7)
    ic.solid(ellipse(126, 62, 13, 10), ic.lin([(0, "#d8b070"), (1, "#7a5420")], 113, 52, 139, 72), RIM, 0.9)
    ic.solid(ellipse(118, 56, 7, 7), ic.lin([(0, "#d8b070"), (1, "#7a5420")], 111, 49, 125, 63), RIM, 0.8)
    ic.path(poly([(111, 55), (101, 58), (111, 59)]), fill="#f0b030", stroke=RIM, sw=0.8)
    ic.path(circle(117, 55, 1.6), fill=RIM)
    # the dial: bone-white numerals on a dark carved disc, white hands
    cx, cy = 128, 118
    face = kit2.round_rim(ic, cx, cy, 34, band=8, lit="#c89058", mid="#8a5428", shade_="#3a1e0a")
    ic.path(circle(cx, cy, face), fill=ic.rad([(0, "#3a2414"), (1, "#1a0e06")], cx - 6, cy - 6, face))
    for k in range(12):
        a0 = math.radians(k * 30 - 90)
        x, y = cx + (face - 5) * math.cos(a0), cy + (face - 5) * math.sin(a0)
        ic.path(circle(x, y, 2.6 if k % 3 else 3.4), fill="#f4ecd8")
    _hand(ic, cx, cy, -90 + 2 * 30 + 15, 15, 5, "#f4ecd8", tail=5)
    _hand(ic, cx, cy, -90 + 0 * 6, 22, 4, "#f4ecd8", tail=5)
    ic.path(circle(cx, cy, 3), fill="#c8a040")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
