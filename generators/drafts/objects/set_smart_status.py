"""Settings › Storage Health (preferences-smart-status): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a drive whose face shows a heartbeat trace.
b  Blood-pressure gauge — a round dial gauge on its cuff, the black rubber bulb on its tube, the needle in the green.
c  Thermometer — a glass clinical thermometer lying at a slant, the red line at a healthy mark, its printed scale.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Blood-pressure gauge", "c": "Thermometer"}


def a() -> str:
    return T.tile(Icon(), T.drive_pulse)


def b() -> str:
    ic = Icon()
    ic.contact(128, 224, 116, 9, 0.5)
    # the cuff lying folded: navy nylon with a velcro band
    ic.solid(rrect(14, 150, 168, 64, 16), ic.lin([(0, "#3a4a7a"), (1, "#141c3a")], 0, 150, 0, 214), "#060a18", 1.4)
    ic.path(rrect(22, 162, 152, 16, 6), fill="#5a6a9a", op=0.7)
    ic.path("M22 196H174", stroke="#8a9ac8", sw=1.2, extra=' stroke-dasharray="4 3"')
    # tube from cuff to the bulb, rubber bulb with a valve
    ic.path("M170 190C210 196 226 170 214 150", stroke="#0a0a0c", sw=7, extra=' stroke-linecap="round"')
    ic.path("M170 190C210 196 226 170 214 150", stroke="#3a3d42", sw=4.4, extra=' stroke-linecap="round"')
    ic.solid(rrect(206, 128, 16, 24, 3), ic.lin([(0, "#e8eaee"), (1, "#5a5f66")], 206, 0, 222, 0), "#14161a", 1)
    ic.solid("M214 130C196 130 186 108 190 86C194 62 234 62 238 86C242 108 232 130 214 130Z", ic.rad([(0, "#5a5d64"), (0.6, "#1e2024"), (1, "#0a0b0c")], 204, 86, 40), "#000", 1.3)
    ic.path("M198 86C200 74 208 70 216 70", stroke="#8a8e96", sw=3, op=0.7, extra=' stroke-linecap="round"')
    # gauge: chrome bezel, white dial, coloured arc, scale ticks, needle
    gx, gy, r = 100, 100, 70
    ic.path("M100 170V150", stroke="#0a0a0c", sw=6)
    ic.solid(circle(gx, gy, r), ic.lin([(0, "#ffffff"), (0.5, "#a8adb4"), (1, "#3a3e44")], gx - r, gy - r, gx + r, gy + r), "#14161a", 1.4)
    ic.solid(circle(gx, gy, r - 8), ic.rad([(0, "#ffffff"), (1, "#e4e6ea")], gx - 10, gy - 10, r), "#3a3e44", 1)
    from .kit import ring_sector
    for a0, a1, col in ((-225, -135, "#3aa84a"), (-135, -90, "#f0c030"), (-90, 45, "#d83a2a")):
        ic.path(ring_sector(gx, gy, r - 12, r - 18, a0, a1), fill=col)
    for k in range(28):
        a = math.radians(-225 + k * 10)
        r0 = r - 20 if k % 3 else r - 26
        ic.path(f"M{f(gx + r0 * math.cos(a))} {f(gy + r0 * math.sin(a))}L{f(gx + (r - 18) * math.cos(a))} {f(gy + (r - 18) * math.sin(a))}", stroke="#2a2c30", sw=1.4 if k % 3 else 2.2)
    a = math.radians(-170)
    ic.path(f"M{f(gx - 10 * math.cos(a))} {f(gy - 10 * math.sin(a))}L{f(gx + (r - 22) * math.cos(a))} {f(gy + (r - 22) * math.sin(a))}", stroke="#000", sw=4.4, extra=' stroke-linecap="round"')
    ic.path(f"M{f(gx - 10 * math.cos(a))} {f(gy - 10 * math.sin(a))}L{f(gx + (r - 22) * math.cos(a))} {f(gy + (r - 22) * math.sin(a))}", stroke="#d82a2a", sw=2.6, extra=' stroke-linecap="round"')
    ic.solid(circle(gx, gy, 6), "#3a3e44", "#000", 1)
    ic.path(f"M{gx - 46} {gy - 40}A{r - 10} {r - 10} 0 0 1 {gx + 10} {gy - 60}", stroke="#fff", sw=5, op=0.6, extra=' stroke-linecap="round"')
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 214, 106, 8, 0.45)
    with ic.group(transform="rotate(-32 128 128)"):
        # glass body, the white scale backing seen through it, the bulb
        ic.solid(rrect(20, 108, 210, 40, 20), ic.lin([(0, "#ffffff"), (0.35, "#e4f0f8"), (0.7, "#b8d0e0"), (1, "#7a98b0")], 0, 108, 0, 148), "#1a2a3a", 1.3)
        ic.path(rrect(46, 118, 168, 16, 3), fill="#fbfaf4")
        for k in range(43):
            x = 52 + k * 3.8
            ic.path(f"M{f(x)} 118V{124 if k % 5 else 128}", stroke="#2a2c30", sw=0.9)
        ic.path("M128 118V130", stroke="#d82a2a", sw=1.6)
        # mercury line and bulb
        ic.solid(rrect(8, 116, 40, 24, 12), ic.lin([(0, "#e8eaee"), (0.5, "#a8adb4"), (1, "#4a4e56")], 0, 116, 0, 140), "#14161a", 1.2)
        ic.path(rrect(40, 135, 86, 5, 2.5), fill="#d82a2a")
        ic.path(rrect(40, 135.6, 86, 1.6, 0.8), fill="#ff9a8a")
        # glass shine
        ic.path(rrect(40, 111, 178, 4, 2), fill="#fff", op=0.85)
        ic.path("M222 112Q230 128 222 144", stroke="#fff", sw=2, op=0.6)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
