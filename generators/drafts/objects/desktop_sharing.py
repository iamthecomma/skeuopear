"""Desktop sharing (KRDC/krfb server side: show your screen to others): three different objects.
a  Overhead projector — a putty-coloured classroom projector, a coloured transparency on its glass, the head throwing a beam.
b  Slide projector — a walnut-and-steel slide projector with a round carousel tray of slides, its lens lit.
c  Radio mast — a red-and-white lattice mast on a concrete footing, broadcasting rings of signal from its tip.
d  Film projector — (extra option, 2026-11-25) a grey-green cine projector with two big reels on their arms, film looping
   down to the gate, the lens throwing a beam.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring_sector, polar, poly, f, shade
from .shapes import ellipse

TITLES = {"a": "Overhead projector", "b": "Slide projector", "c": "Radio mast", "d": "Film projector"}


def a() -> str:
    ic = Icon()
    ic.contact(118, 226, 104, 9, 0.6)
    # beam from the head up and to the right (behind everything)
    ic.path("M150 56L250 8V120L150 76Z", fill=ic.lin([(0, "#fff6c8", 0.55), (1, "#fff6c8", 0)], 150, 0, 250, 0))
    putty = lambda y0, y1: ic.lin([(0, "#f2ecdc"), (0.5, "#d4ccb6"), (1, "#8a826c")], 0, y0, 0, y1)
    # base box: front face + top face with the glass stage
    ic.solid(poly([(16, 170), (196, 170), (196, 220), (16, 220)]), putty(170, 220), "#2a2418", 1.5)
    ic.solid(poly([(36, 142), (216, 142), (196, 170), (16, 170)]), ic.lin([(0, "#fbf8ee"), (1, "#d8d0bc")], 0, 142, 0, 170), "#2a2418", 1.3)
    ic.solid(poly([(196, 170), (216, 142), (216, 192), (196, 220)]), ic.lin([(0, "#a8a08a"), (1, "#6a6452")], 196, 0, 216, 0), "#2a2418", 1.3)
    ic.path("M20 172H192", stroke="#fff", sw=1.2, op=0.8)
    # vents on the front
    for k in range(8):
        ic.path(rrect(30 + k * 10, 186, 5, 24, 2.5), fill="#5a5444")
    ic.solid(circle(170, 196, 7), ic.rad([(0, "#5a5a5a"), (1, "#1a1a1a")], 168, 194, 8), "#000", 1)
    # glass stage with a transparency: a little chart in colour on clear film
    ic.path(poly([(52, 146), (178, 146), (166, 166), (38, 166)]), fill=ic.lin([(0, "#e8f4fa"), (1, "#a8c8d8")], 0, 146, 0, 166))
    for k, (col, h) in enumerate((("#2a62c8", 10), ("#e0382a", 14), ("#2e9a48", 8), ("#e8b81a", 12))):
        x = 70 + k * 22
        ic.path(poly([(x, 162), (x + 14, 162), (x + 14 + h * 0.35, 162 - h), (x + h * 0.35, 162 - h)]), fill=col, op=0.85)
    # arm (behind the stage at the right) and the head
    ic.solid(rrect(186, 64, 14, 86, 3), ic.lin([(0, "#3a3d42"), (0.4, "#9aa0a8"), (1, "#2a2d31")], 186, 0, 200, 0), "#141517", 1.2)
    ic.solid(poly([(118, 44), (166, 44), (176, 70), (132, 84)]), ic.lin([(0, "#3a3d42"), (1, "#16171a")], 0, 44, 0, 84), "#000", 1.3)
    ic.solid(rrect(150, 58, 46, 14, 3), ic.lin([(0, "#5a5f66"), (1, "#1a1c1f")], 0, 58, 0, 72), "#000", 1.1)
    ic.solid(ellipse(140, 86, 18, 6), ic.rad([(0, "#ffffff"), (0.6, "#bfe0f6"), (1, "#3a6a8a")], 136, 84, 20), "#000", 1)
    ic.path("M120 46H164", stroke="#8a9098", sw=1.2, op=0.9)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(124, 224, 110, 9, 0.6)
    # beam out of the lens to the left
    ic.path("M48 150L0 116V200L48 166Z", fill=ic.lin([(0, "#fff6c8", 0), (1, "#fff6c8", 0.5)], 0, 0, 48, 0))
    # body: a long box (front + top + right side)
    ic.solid(poly([(40, 138), (210, 138), (210, 212), (40, 212)]),
             ic.lin([(0, "#9a5a2a"), (0.5, "#6a3812"), (1, "#3a1c06")], 0, 138, 0, 212), "#140802", 1.5)
    ic.solid(poly([(40, 138), (70, 118), (240, 118), (210, 138)]), ic.lin([(0, "#e6e9ec"), (1, "#9aa0a8")], 0, 118, 0, 138), "#141517", 1.3)
    ic.solid(poly([(210, 138), (240, 118), (240, 192), (210, 212)]), ic.lin([(0, "#5a2e0e"), (1, "#2a1204")], 210, 0, 240, 0), "#140802", 1.3)
    ic.path("M44 140H206", stroke="#e0a870", sw=1.2, op=0.7)
    # steel band and controls along the front
    ic.path(rrect(40, 192, 170, 8, 0), fill=ic.lin([(0, "#e6e9ec"), (1, "#7a8088")], 0, 192, 0, 200))
    for x in (150, 172, 194):
        ic.solid(circle(x, 166, 6), ic.rad([(0, "#f6f8fa"), (1, "#5a6067")], x - 2, 164, 7), "#141517", 1)
    # lens barrel on the front left
    ic.solid(rrect(22, 146, 40, 28, 4), ic.lin([(0, "#f2f4f6"), (0.45, "#9aa0a8"), (1, "#3a3d42")], 0, 146, 0, 174), "#141517", 1.2)
    for x in (30, 38, 46):
        ic.path(f"M{x} 147V173", stroke="#5a6067", sw=1)
    ic.solid(ellipse(22, 160, 8, 15), ic.rad([(0, "#ffffff"), (0.4, "#fff2b0"), (1, "#c8902a")], 20, 156, 16), "#141517", 1.1)
    # carousel tray on top: a round tray seen at an angle with slide slots, the hub in the middle
    cx, cy, rx, ry = 150, 108, 78, 28
    ic.solid(f"M{cx - rx} {cy}V{cy + 12}A{rx} {ry} 0 0 0 {cx + rx} {cy + 12}V{cy}Z",
             ic.lin([(0, "#2a2d31"), (0.5, "#5a5f66"), (1, "#1a1c1f")], cx - rx, 0, cx + rx, 0), "#000", 1.3)
    ic.solid(ellipse(cx, cy, rx, ry), ic.lin([(0, "#6a6f76"), (1, "#2a2d31")], 0, cy - ry, 0, cy + ry), "#000", 1.3)
    # slides standing in the tray: white mounts around the rim
    for k in range(20):
        ang = k * 18
        x0, y0 = cx + (rx - 6) * math.cos(math.radians(ang)), cy + (ry - 3) * math.sin(math.radians(ang))
        x1, y1 = cx + (rx - 22) * math.cos(math.radians(ang)), cy + (ry - 9) * math.sin(math.radians(ang))
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#f6f4ee", sw=3.6)
    ic.solid(ellipse(cx, cy, 20, 7), ic.lin([(0, "#e6e9ec"), (1, "#7a8088")], 0, cy - 7, 0, cy + 7), "#000", 1)
    ic.path(f"M{cx - rx + 8} {cy - 8}A{rx} {ry} 0 0 1 {cx} {cy - ry + 1}", stroke="#c4cad0", sw=1.2, op=0.8)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 228, 70, 7, 0.55)
    tx, ty = 128, 54
    # broadcast rings round the tip (filled ring segments, both sides)
    for k, (ro, op) in enumerate(((28, 0.95), (46, 0.75), (64, 0.55))):
        col = "#3ab0f0"
        for a0, a1 in ((-40, 40), (140, 220)):
            ic.solid(ring_sector(tx, ty, ro, ro - 7, a0, a1), col, "#0a3a5a", 0.8)
            ic.path(ring_sector(tx, ty, ro - 1.5, ro - 4, a0 + 4, a1 - 4), fill="#bfe8ff", op=0.6)
    # lattice mast: two tapering legs, cross braces, alternating red and white sections
    top, bot = ty + 8, 210
    lw = lambda y: 6 + (y - top) / (bot - top) * 34
    secs = 6
    for s in range(secs):
        y0 = top + (bot - top) * s / secs; y1 = top + (bot - top) * (s + 1) / secs
        col = "#e0382a" if s % 2 == 0 else "#f6f4ee"
        dk = "#5a0a04" if s % 2 == 0 else "#5a5448"
        L0, L1 = tx - lw(y0), tx - lw(y1); R0, R1 = tx + lw(y0), tx + lw(y1)
        # braces: an X in each section, then a cross bar
        ic.path(f"M{f(L0)} {f(y0)}L{f(R1)} {f(y1)}M{f(R0)} {f(y0)}L{f(L1)} {f(y1)}", stroke=dk, sw=4.6, extra=' stroke-linecap="round"')
        ic.path(f"M{f(L0)} {f(y0)}L{f(R1)} {f(y1)}M{f(R0)} {f(y0)}L{f(L1)} {f(y1)}", stroke=col, sw=2.6, extra=' stroke-linecap="round"')
        ic.path(f"M{f(L1)} {f(y1)}H{f(R1)}", stroke=dk, sw=4.6, extra=' stroke-linecap="round"')
        ic.path(f"M{f(L1)} {f(y1)}H{f(R1)}", stroke=col, sw=2.6, extra=' stroke-linecap="round"')
        for side in (-1, 1):
            ic.solid(poly([(tx + side * lw(y0) - 2.6, y0), (tx + side * lw(y0) + 2.6, y0), (tx + side * lw(y1) + 2.6, y1),
                           (tx + side * lw(y1) - 2.6, y1)]), ic.lin([(0, shade(col, 0.2)), (1, shade(col, -0.25))], 0, y0, 0, y1), dk, 0.9)
    # antenna mast tip and the beacon light
    ic.solid(rrect(tx - 3, ty - 2, 6, top - ty + 4, 2), ic.lin([(0, "#9aa0a8"), (1, "#3a3d42")], tx - 3, 0, tx + 3, 0), "#141517", 1)
    ic.path(circle(tx, ty - 4, 12), fill=ic.rad([(0, "#ff6a50", 0.7), (1, "#ff2a10", 0)], tx, ty - 4, 12))
    ic.solid(circle(tx, ty - 4, 5), ic.rad([(0, "#fff0e8"), (0.4, "#ff4a2a"), (1, "#8a0a04")], tx - 1, ty - 5, 6), "#3a0402", 0.9)
    # concrete footing
    ic.solid("M74 214L86 204H170L182 214V222H74Z", ic.lin([(0, "#d8d4cc"), (1, "#7a766c")], 0, 204, 0, 222), "#2a2824", 1.3)
    ic.path("M88 205.6H168", stroke="#fff", sw=1.2, op=0.7)
    return ic.svg()


def _reel(ic, cx, cy, r):
    alu = ic.lin([(0, "#f4f6f8"), (0.5, "#b8bec6"), (1, "#6a7078")], cx - r, cy - r, cx + r, cy + r)
    holes = " ".join(circle(*polar(cx, cy, r * 0.56, a), r * 0.2) for a in range(-90, 270, 72))
    ic.path(circle(cx, cy, r * 0.86), fill="#2a2420")                     # the wound film
    ic.path(circle(cx, cy, r * 0.86), fill="none", stroke="#4a4038", sw=1)
    for k in range(3):
        ic.path(circle(cx, cy, r * (0.5 + k * 0.12)), fill="none", stroke="#3a322c", sw=0.8)
    ic.solid(circle(cx, cy, r) + " " + holes, alu, "#1e2024", 1.2, extra=' fill-rule="evenodd"')
    ic.path(circle(cx, cy, r * 0.14), fill="#3a3e44")
    ic.path(f"M{f(cx - r * 0.7)} {f(cy - r * 0.62)}A{f(r)} {f(r)} 0 0 1 {f(cx + r * 0.1)} {f(cy - r * 0.97)}", stroke="#fff", sw=1.6, op=0.7)


def d() -> str:
    ic = Icon()
    ic.contact(120, 228, 108, 9, 0.6)
    # beam from the lens to the right (behind)
    ic.path("M196 150L256 112V196L196 166Z", fill=ic.lin([(0, "#fff6c8", 0.6), (1, "#fff6c8", 0)], 196, 0, 256, 0))
    body = lambda y0, y1: ic.lin([(0, "#9aa890"), (0.5, "#6e7c64"), (1, "#3e4838")], 0, y0, 0, y1)
    # arms holding the reels
    for d_ in ("M86 132L64 70", "M150 132L178 86"):
        ic.path(d_, stroke="#1e2418", sw=9, extra=' stroke-linecap="round"')
        ic.path(d_, stroke="#7e8c74", sw=6, extra=' stroke-linecap="round"')
    _reel(ic, 64, 64, 50)
    _reel(ic, 182, 84, 40)
    # film running from the front reel down round the sprockets to the gate and back up
    ic.path("M64 114C70 136 92 150 112 146M150 146C170 146 186 132 182 124", stroke="#1e1a14", sw=3.4)
    # body, base and the lens barrel
    ic.solid(rrect(28, 196, 184, 18, 4), ic.lin([(0, "#4a5440"), (1, "#262c20")], 0, 196, 0, 214), "#12160e", 1.2)
    ic.solid("M44 132H176Q186 132 186 142V196H40V136Q40 132 44 132Z", body(132, 196), "#12160e", 1.3)
    ic.path("M46 134.4H176", stroke="#d8e4cc", sw=1.2, op=0.7)
    for k in range(6):
        ic.path(f"M56 {150 + k * 6}H96", stroke="#2e3628", sw=1.6)
    ic.solid(rrect(110, 140, 44, 40, 4), ic.lin([(0, "#3a4234"), (1, "#20261c")], 0, 140, 0, 180), "#0a0c08", 1)
    ic.path(circle(132, 160, 10), fill=ic.rad([(0, "#fff6c8"), (0.5, "#e8b84a"), (1, "#6a4a10")], 130, 158, 12))
    ic.solid(rrect(182, 144, 22, 28, 3), ic.lin([(0, "#f4f6f8"), (0.5, "#9aa1a9"), (1, "#3a3e44")], 0, 144, 0, 172), "#16181b", 1.1)
    ic.solid(rrect(200, 146, 8, 24, 2), "#2a2d31", "#000", 0.9)
    ic.path("M204 150V166", stroke="#bfe4ff", sw=2.4, op=0.8)
    for x in (52, 172):
        ic.solid(circle(x, 186, 5), ic.lin([(0, "#f4f6f8"), (1, "#7a8088")], 0, 181, 0, 191), "#1e2024", 0.8)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c, "d": d}
