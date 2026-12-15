"""Settings › Background Services (preferences-system-session-services): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with two meshing gears.
b  Waterwheel — a wooden overshot waterwheel turning in a stone race, water pouring onto its buckets from a flume.
c  Bell board — a servants' mahogany bell board: a row of numbered little windows, red flags showing in the busy ones.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import letters
from . import setkit as T

TITLES = {"a": "Tile", "b": "Waterwheel", "c": "Bell board"}


def a() -> str:
    return T.tile(Icon(), T.gears2)


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 110, 7, 0.45)
    cx, cy, R = 120, 136, 84
    # stone race at the bottom
    ic.solid(rrect(16, 196, 224, 36, 4), ic.lin([(0, "#9a948a"), (1, "#5a564e")], 0, 196, 0, 232), "#1a1814", 1.3)
    for k in range(10):
        ic.path(rrect(20 + (k % 5) * 44 + (8 if k >= 5 else 0), 200 + (k // 5) * 16, 38, 12, 3), fill="#8a847a", stroke="#3a3630", sw=1)
    ic.path("M30 212Q80 204 120 214T230 210", stroke="#7ac0e8", sw=6, op=0.8, extra=' stroke-linecap="round"')
    wood = ic.lin([(0, "#c08050"), (0.5, "#7a4420"), (1, "#3a1e0a")], cx - R, cy - R, cx + R, cy + R)
    # rims, spokes, buckets
    ic.solid(ring(cx, cy, R, R - 12), wood, "#1a0c04", 1.3, extra=' fill-rule="evenodd"')
    for k in range(8):
        a = math.radians(k * 45 + 10)
        ic.path(f"M{f(cx + 14 * math.cos(a))} {f(cy + 14 * math.sin(a))}L{f(cx + (R - 10) * math.cos(a))} {f(cy + (R - 10) * math.sin(a))}", stroke="#1a0c04", sw=9)
        ic.path(f"M{f(cx + 14 * math.cos(a))} {f(cy + 14 * math.sin(a))}L{f(cx + (R - 10) * math.cos(a))} {f(cy + (R - 10) * math.sin(a))}", stroke="#9a5a2a", sw=6)
    for k in range(16):
        a = math.radians(k * 22.5)
        a2 = math.radians(k * 22.5 + 10)
        p = [(cx + R * math.cos(a), cy + R * math.sin(a)), (cx + (R + 12) * math.cos(a2), cy + (R + 12) * math.sin(a2)),
             (cx + (R + 8) * math.cos(a2 + 0.08), cy + (R + 8) * math.sin(a2 + 0.08)), (cx + (R - 2) * math.cos(a + 0.1), cy + (R - 2) * math.sin(a + 0.1))]
        ic.solid(poly(p), "#8a5228", "#1a0c04", 1)
    ic.solid(circle(cx, cy, 16), ic.rad([(0, "#d8dce2"), (1, "#3a3e44")], cx - 4, cy - 4, 18), "#000", 1.2)
    ic.solid(circle(cx, cy, 5), "#2a2c30", "#000", 0.8)
    # the flume from upper right with water pouring onto the top buckets
    ic.solid(poly([(140, 36), (246, 28), (246, 44), (140, 52)]), ic.lin([(0, "#a86a3a"), (1, "#5a3014")], 0, 28, 0, 52), "#1a0c04", 1.3)
    ic.path("M146 46C130 50 118 54 112 66", stroke="#5aa8e0", sw=12, op=0.85, extra=' stroke-linecap="round"')
    ic.path("M146 44C132 48 122 52 116 62", stroke="#d8f0ff", sw=3, op=0.8, extra=' stroke-linecap="round"')
    for k in range(5):
        ic.path(circle(100 + k * 7, 62 + (k % 2) * 6, 2.4), fill="#d8f0ff")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 212, 118, 9, 0.5)
    ic.solid(rrect(10, 50, 236, 156, 10), ic.lin([(0, "#8a3a20"), (0.5, "#5a2010"), (1, "#3a1006")], 10, 50, 246, 206), "#1a0602", 1.5)
    ic.path("M20 51.5H236", stroke="#c8704a", sw=1.4)
    ic.path(rrect(20, 60, 216, 136, 6), stroke="#c8a040", sw=2)
    # crest plate at the top
    ic.solid(rrect(84, 66, 88, 24, 4), ic.lin([(0, "#fff0b0"), (0.5, "#d8a838"), (1, "#7a5408")], 84, 66, 172, 90), "#3a2804", 1.2)
    ic.add(letters.paths("SERVICES", 128, 78, 9, "#4a3004", maxw=78))
    # two rows of windows: numbered enamel plate under each; red flag (busy) or white (idle)
    busy = {0, 2, 3, 6}
    for k in range(8):
        x = 46 + (k % 4) * 55
        y = 104 + (k // 4) * 50
        ic.solid(rrect(x - 18, y, 36, 26, 4), ic.lin([(0, "#fff0b0"), (1, "#7a5408")], x - 18, y, x + 18, y + 26), "#2a1804", 1)
        ic.path(rrect(x - 13, y + 4, 26, 18, 2), fill="#1a1410")
        if k in busy:
            ic.path(poly([(x - 2, y + 6), (x + 10, y + 10), (x - 2, y + 15)]), fill="#e83a2a")
            ic.path(f"M{x - 2} {y + 6}V{y + 21}", stroke="#c8ccd2", sw=1.6)
        else:
            ic.path(f"M{x} {y + 6}V{y + 21}", stroke="#c8ccd2", sw=1.6)
            ic.path(ellipse(x, y + 19, 6, 2), fill="#f4f0e8")
        ic.path(f"M{x - 12} {y + 5}H{x + 10}", stroke="#fff", sw=1, op=0.4)
        ic.solid(rrect(x - 10, y + 30, 20, 11, 2), "#f4f0e8", "#2a1804", 0.8)
        ic.add(letters.paths(str(k + 1), x, y + 35.5, 7, "#2a2c30"))
    # a brass bell hanging from a spring at the right edge
    ic.path("M232 58C240 64 230 70 238 76C246 82 236 88 242 94", stroke="#c8a040", sw=2)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
