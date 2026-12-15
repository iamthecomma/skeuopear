"""Headset: three different objects (each one has a microphone in front of the mouth, unlike the headphones).
a  Gaming headset — chunky black cups with lime light rings, a mesh band, a bendy boom mic with a lit tip.
b  Office headset — one leather ear pad on a thin band, a slim boom across the cheek and a call box with green and red keys on its cord.
c  Aviation headset — olive domed cups, a thick padded strap, a boom mic in a black foam ball and a coiled cord to a twin plug.
   (round 2, SKEUOPEAR SR, "improve detail and edges": the coil is a run of kit2 rods (was 0.85-unit rims = a pixel ladder),
   no dashed hairline on the strap, the cups' thin ring + arc became a raised face plate with screws, foam bumps ≥ 2 units.)
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, ring_sector, poly, shade, f
from .shapes import ellipse
from .kit2 import rod, crescent, level_line

TITLES = {"a": "Gaming headset", "b": "Office headset", "c": "Aviation headset"}
LIME = "#8ae03a"
OLIVE = "#5f6b3a"


def boom(ic: Icon, d, w, colour, rim="#050506"):
    ic.path(d, stroke=rim, sw=w + 2.6, extra=' stroke-linecap="round" stroke-linejoin="round"')
    ic.path(d, stroke=colour, sw=w, extra=' stroke-linecap="round" stroke-linejoin="round"')


def a() -> str:
    ic = Icon()
    ic.contact(128, 228, 104, 7, 0.55)
    # band: black frame with a mesh strap under it
    ic.solid(ring_sector(128, 130, 98, 86, 180, 360), ic.lin([(0, "#4a4d52"), (1, "#121315")], 0, 30, 0, 130), "#050506")
    ic.solid(ring_sector(128, 134, 84, 76, 195, 345), ic.lin([(0, "#2a2c30"), (1, "#3a3d42")], 0, 50, 0, 134), "#050506", 1)
    for k in range(13):
        ang = 200 + k * 11
        import math
        x0, y0 = 128 + 77 * math.cos(math.radians(ang)), 134 + 77 * math.sin(math.radians(ang))
        x1, y1 = 128 + 83 * math.cos(math.radians(ang + 4)), 134 + 83 * math.sin(math.radians(ang + 4))
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke=LIME, sw=1, op=0.7)
    # boom: from the left cup, bending down and in, a lit capsule at its tip
    boom(ic, "M56 196C60 220 84 226 108 218", 5, "#2a2c30")
    ic.solid(rrect(102, 210, 22, 13, 6), ic.lin([(0, "#3a3d42"), (1, "#0d0e10")], 0, 210, 0, 223), "#050506", 1)
    ic.path(rrect(118, 212, 4, 9, 2), fill=LIME)
    for s in (-1, 1):
        cx = 128 + s * 86
        ic.solid(rrect(cx - 8, 120, 16, 30, 4), ic.lin([(0, "#3a3d42"), (1, "#121315")], 0, 120, 0, 150), "#050506", 1)
        # cushion toward the head, then the chunky angular cup
        ic.solid(ellipse(cx - s * 18, 178, 14, 42), ic.lin([(0, "#3a3b40"), (1, "#121315")], 0, 136, 0, 220), "#050506", 1.1)
        shell = poly([(cx - 26, 146), (cx + 26, 146), (cx + 32, 172), (cx + 26, 214), (cx - 26, 214), (cx - 32, 172)])
        from .shapes import round_poly
        pts = [(cx - 24, 144), (cx + 24, 144), (cx + 32, 176), (cx + 24, 214), (cx - 24, 214), (cx - 32, 176)]
        ic.solid(round_poly(pts, 8), ic.lin([(0, "#5a5f66"), (0.5, "#2a2c30"), (1, "#0d0e10")], cx - 30, 144, cx + 30, 214), "#050506", 1.3)
        ic.path(ring(cx, 179, 20, 15), fill=ic.lin([(0, shade(LIME, 0.4)), (1, shade(LIME, -0.3))], 0, 159, 0, 199), extra=' fill-rule="evenodd"')
        ic.path(circle(cx, 179, 14), fill=ic.lin([(0, "#3a3d42"), (1, "#16171a")], 0, 165, 0, 193))
        for k in range(3):
            ic.path(f"M{cx - 8} {173 + k * 6}H{cx + 8}", stroke="#5a5f66", sw=1.4, extra=' stroke-linecap="round"')
        ic.path(f"M{cx - 18} 149H{cx + 18}", stroke="#8a8f96", sw=1.1)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(120, 230, 96, 6, 0.5)
    # thin steel band from a T-pad on the right to the ear pad on the left
    ic.solid(ring_sector(128, 128, 88, 82, 180, 360), ic.lin([(0, "#f4f5f7"), (1, "#7b8087")], 0, 40, 0, 128), "#1d1f22", 1.1)
    ic.solid(rrect(208, 124, 16, 40, 6), ic.lin([(0, "#3a3d42"), (1, "#121315")], 208, 0, 224, 0), "#050506", 1.1)
    ic.solid(rrect(212, 118, 8, 14, 2), "#8f949b", "#1d1f22", 0.8)
    # cord from the ear piece down to the call box, then away
    ic.path("M48 196C46 214 72 214 92 206", stroke="#050506", sw=4.4, extra=' stroke-linecap="round"')
    ic.path("M48 196C46 214 72 214 92 206", stroke="#4a4d52", sw=2.2, extra=' stroke-linecap="round"')
    ic.path("M150 206C176 212 196 220 226 216", stroke="#050506", sw=4.4, extra=' stroke-linecap="round"')
    ic.path("M150 206C176 212 196 220 226 216", stroke="#4a4d52", sw=2.2, extra=' stroke-linecap="round"')
    ic.solid(rrect(88, 192, 66, 26, 8), ic.lin([(0, "#e3e6e9"), (1, "#8f949b")], 0, 192, 0, 218), "#1d1f22", 1.2)
    for bx, col in ((104, "#3fbf5a"), (138, "#e2483c")):
        ic.solid(circle(bx, 205, 7), ic.rad([(0, shade(col, 0.5)), (1, shade(col, -0.3))], bx - 2, 202, 9), "#1d1f22", 0.9)
    ic.path(rrect(116, 200, 10, 10, 2), fill="#5a5f66")
    # ear piece: a leather pad seen face-on in its graphite ring
    cx, cy = 50, 160
    ic.solid(rrect(cx - 5, 120, 10, 22, 2), "#8f949b", "#1d1f22", 0.9)
    ic.solid(circle(cx, cy, 34), ic.lin([(0, "#5a5f66"), (1, "#121315")], cx - 34, cy - 34, cx + 34, cy + 34), "#050506", 1.3)
    ic.path(circle(cx, cy, 28), fill=ic.rad([(0, "#5a4636"), (0.75, "#3a2a1e"), (1, "#20160e")], cx - 6, cy - 8, 34))
    ic.path(ring(cx, cy, 28, 26.5), fill="#7a6250", extra=' fill-rule="evenodd"')
    ic.path(circle(cx, cy, 10), fill="#20160e")
    for k in range(8):
        import math
        a_ = math.radians(k * 45)
        ic.path(circle(cx + 5 * math.cos(a_), cy + 5 * math.sin(a_), 1.1), fill="#5a4636")
    # boom across the cheek to the mouth, foam-less slim capsule
    boom(ic, f"M{cx + 20} {cy + 18}C{cx + 46} {cy + 40} {cx + 80} {cy + 30} {cx + 104} {cy + 10}", 3.4, "#c9ccd1", "#1d1f22")
    ic.solid(rrect(cx + 98, cy - 2, 26, 14, 7), ic.lin([(0, "#3a3d42"), (1, "#0d0e10")], 0, cy - 2, 0, cy + 12), "#050506", 1)
    for k in range(4):
        ic.path(circle(cx + 106 + k * 4.4, cy + 5, 1), fill="#8f949b")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 230, 100, 7, 0.55)
    # headband: steel band with a thick black padded strap hanging under it, a buckle
    ic.solid(ring_sector(128, 122, 92, 84, 180, 360), ic.lin([(0, "#e3e6e9"), (1, "#7b8087")], 0, 30, 0, 122), "#1d1f22", 1.1)
    ic.solid(ring_sector(128, 126, 80, 66, 205, 335), ic.lin([(0, "#3a3d42"), (1, "#0d0e10")], 0, 46, 0, 126), "#050506", 1.2)
    crescent(ic, 128, 126, 79, 4, 215, 300, "#9aa0a7", 0.35)
    ic.solid(rrect(118, 40, 20, 14, 2), ic.lin([(0, "#f4f5f7"), (1, "#8f949b")], 0, 40, 0, 54), "#1d1f22", 0.9)
    # coiled cord out of the bottom of the right cup: back strands first, then the front half of every loop;
    # it ends in a twin plug lying on the desk
    loops = [(214 - k * 2.4, 214 + k * 4.6) for k in range(5)]
    for x, y in loops:
        rod(ic, f"M{f(x - 7)} {f(y)}L{f(x + 7)} {f(y - 3)}", core=4, rim=1.5, dark="#050506", body="#2a2c30", light="#4a4d52")
    for x, y in loops:
        rod(ic, f"M{f(x - 7)} {f(y)}A7 3.4 0 0 0 {f(x + 7)} {f(y)}", core=4, rim=1.5, dark="#050506", body="#4a4d52", light="#9aa0a7")
    rod(ic, "M198 236C192 242 186 238 182 236", core=4, rim=1.5, dark="#050506", body="#4a4d52", light="#9aa0a7")
    ic.solid(rrect(160, 228, 24, 14, 3), ic.lin([(0, "#3a3d42"), (1, "#0d0e10")], 0, 228, 0, 242), "#050506", 1.0)
    for y in (229, 237):
        ic.solid(rrect(142, y, 20, 5, 2), ic.lin([(0, "#f4f5f7"), (1, "#7b8087")], 0, y, 0, y + 5), "#1d1f22", 0.7)
        level_line(ic, 150, y, 150, y + 5, "#1d1f22", 1.0)
    # boom mic from the left cup with a black foam windscreen
    boom(ic, "M52 196C56 222 90 222 112 206", 4.6, "#8f949b", "#1d1f22")
    ic.solid(circle(118, 202, 15), ic.rad([(0, "#4a4d52"), (1, "#0d0e10")], 113, 196, 18), "#000", 1.1)
    for dx, dy in ((-6, -6), (3, -8), (-9, 2), (1, -1), (8, 1), (-4, 8), (6, 8)):
        ic.path(circle(118 + dx, 202 + dy, 2.2), fill="#202226")
    ic.path(ellipse(112, 195, 4, 3), fill="#5a5f66")
    for s in (-1, 1):
        cx = 128 + s * 86
        ic.solid(rrect(cx - 6, 112, 12, 34, 3), ic.lin([(0, "#7b8087"), (0.4, "#f4f5f7"), (1, "#7b8087")], cx - 6, 0, cx + 6, 0), "#1d1f22", 1)
        ic.solid(ellipse(cx - s * 20, 172, 14, 40), ic.lin([(0, "#3a3b40"), (1, "#0d0e10")], 0, 132, 0, 212), "#050506", 1.1)
        ic.solid(ellipse(cx, 172, 30, 44), ic.rad([(0, shade(OLIVE, 0.45)), (0.6, OLIVE), (1, shade(OLIVE, -0.45))], cx - 10, 152, 52), "#151a0a", 1.4)
        ic.path(ellipse(cx + 2, 174, 22, 34), fill=shade(OLIVE, -0.3))
        ic.path(ellipse(cx, 172, 21, 33), fill=ic.lin([(0, shade(OLIVE, 0.35)), (1, shade(OLIVE, -0.2))], cx - 20, 140, cx + 20, 205))
        for a_ in (-60, 60, 180):
            import math
            sx, sy = cx + 16 * math.cos(math.radians(a_ - 90)), 172 + 26 * math.sin(math.radians(a_ - 90))
            ic.solid(circle(sx, sy, 3.2), ic.lin([(0, "#e3e6e9"), (1, "#5a5f66")], sx - 3, sy - 3, sx + 3, sy + 3), "#151a0a", 0.6)
        ic.path(ellipse(cx - 12, 152, 6, 11), fill=shade(OLIVE, 0.5))
    # a volume knob on the right cup
    ic.solid(circle(214, 172, 7), ic.lin([(0, "#e3e6e9"), (1, "#5a5f66")], 0, 165, 0, 179), "#1d1f22", 0.9)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
