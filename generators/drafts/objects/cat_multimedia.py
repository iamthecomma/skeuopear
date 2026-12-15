"""Menu category Multimedia: three different objects (the music player has the jukebox, turntable and walkman).
a  Patch — the embroidered merit-badge patch (catkit.py) with a film reel stitched on.
b  Boombox — a chrome-trimmed portable stereo: carry handle, two speaker cones, a cassette door and a row of keys.
c  Popcorn bucket — a red-and-white striped cinema bucket heaped with fluffy popcorn.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import catkit as K

TITLES = {"a": "Patch", "b": "Boombox", "c": "Popcorn bucket"}


def a() -> str:
    return K.patch(Icon(), "#8a3a6a", "#d8b060", K.film_reel)


def b() -> str:
    ic = Icon()
    ic.contact(128, 214, 118, 9, 0.6)
    chrome = lambda y0, y1: ic.lin([(0, "#ffffff"), (0.3, "#c9ccd1"), (0.55, "#7a7f86"), (0.8, "#d8dbe0"), (1, "#5a5f66")], 0, y0, 0, y1)
    # handle
    ic.solid("M58 86V52C58 40 66 34 78 34H178C190 34 198 40 198 52V86H186V54C186 48 182 46 176 46H80C74 46 70 48 70 54V86Z",
             chrome(34, 86), "#1e2024", 1.3)
    for x in (58, 186):
        ic.solid(rrect(x - 4, 78, 20, 14, 3), "#2a2c30", "#000", 1)
    # body
    ic.solid(rrect(12, 86, 232, 122, 14), ic.lin([(0, "#4a4d54"), (0.1, "#2e3036"), (1, "#17181b")], 0, 86, 0, 208), "#000", 1.4)
    ic.path("M24 88H232", stroke="#8a8e96", sw=1.4, op=0.8)
    # chrome band across the top with keys
    ic.solid(rrect(24, 94, 208, 22, 4), chrome(94, 116), "#1e2024", 1.1)
    for k in range(6):
        x = 88 + k * 14
        ic.solid(rrect(x, 98 if k != 1 else 101, 11, 13, 1.5), ic.lin([(0, "#3a3d42"), (1, "#0e0f11")], 0, 98, 0, 112), "#000", 0.8)
        ic.path(f"M{x + 2} {100 if k != 1 else 103}H{x + 9}", stroke="#8a8e96", sw=1)
    # tuning window (dial with red needle)
    ic.solid(rrect(30, 97, 50, 16, 3), ic.lin([(0, "#f2e4b8"), (1, "#c8b47a")], 0, 97, 0, 113), "#2a2410", 1)
    for k in range(9):
        ic.path(f"M{34 + k * 5.2} 104V{110 if k % 2 else 108}", stroke="#5a4a20", sw=0.9)
    ic.path("M58 99V111", stroke="#d8352a", sw=1.6)
    ic.solid(rrect(180, 97, 46, 16, 3), "#1e2024", "#000", 0.8)
    for k in range(5):
        ic.path(circle(188 + k * 8, 105, 2.4), fill="#3fbf5a" if k < 3 else ("#f2c14a" if k == 3 else "#d8352a"))
    # speakers
    for cx in (62, 194):
        cy, R = 160, 40
        ic.solid(circle(cx, cy, R), chrome(cy - R, cy + R), "#000", 1.2)
        ic.path(circle(cx, cy, R - 4), fill="#111214")
        for k in range(16):
            a = math.radians(k * 22.5)
            ic.path(circle(cx + (R - 8) * math.cos(a), cy + (R - 8) * math.sin(a), 1.5), fill="#3a3d42")
        ic.path(circle(cx, cy, R - 12), fill=ic.rad([(0, "#5a5e66"), (0.6, "#2a2c30"), (1, "#0a0b0c")], cx - 8, cy - 10, R))
        for r in (20, 14):
            ic.path(circle(cx, cy, r), stroke="#4a4d54", sw=1.2)
        ic.solid(circle(cx, cy, 9), ic.rad([(0, "#ffffff"), (0.5, "#a8adb4"), (1, "#3a3d42")], cx - 3, cy - 3, 11), "#000", 1)
    # cassette door between the speakers
    ic.solid(rrect(106, 128, 44, 66, 4), chrome(128, 194), "#1e2024", 1.1)
    ic.solid(rrect(111, 134, 34, 52, 2), "#0e0f11", "#000", 0.8)
    ic.path(rrect(113, 150, 30, 20, 2), fill=ic.lin([(0, "#6a6e76"), (1, "#3a3d42")], 0, 150, 0, 170))
    for x in (121, 135):
        ic.path(ring(x, 160, 5, 2.4), fill="#e8eaee", extra=' fill-rule="evenodd"')
    ic.path(rrect(118, 172, 20, 6, 1), fill="#d8352a")
    ic.path("M113 136L143 136L113 158Z", fill="#fff", op=0.12)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 76, 8, 0.6)
    top_y, bot_y, xt0, xt1, xb0, xb1 = 92, 228, 44, 212, 72, 184
    # popcorn heaped above the rim (behind the front wall)
    kernels = [(70, 86, 20), (98, 72, 22), (128, 64, 24), (158, 70, 22), (186, 84, 20), (84, 50, 18), (114, 40, 19),
               (144, 42, 19), (170, 54, 17), (128, 22, 16), (56, 98, 14), (200, 96, 14), (100, 94, 16), (152, 92, 16)]
    for x, y, r in kernels:
        # a puffy kernel: a lobed cloud
        lobes = " ".join(circle(x + r * 0.42 * math.cos(math.radians(a)), y + r * 0.42 * math.sin(math.radians(a)), r * 0.62) for a in (200, 290, 20, 110))
        ic.path(lobes, fill="#6a4a1a", stroke="#6a4a1a", sw=2.6)
    for x, y, r in kernels:
        lobes = " ".join(circle(x + r * 0.42 * math.cos(math.radians(a)), y + r * 0.42 * math.sin(math.radians(a)), r * 0.62) for a in (200, 290, 20, 110))
        ic.path(lobes, fill=ic.rad([(0, "#fffdf2"), (0.6, "#f8ecc8"), (1, "#e0be72")], x - r * 0.35, y - r * 0.45, r * 1.25))
        ic.path(circle(x + r * 0.15, y + r * 0.2, r * 0.18), fill="#e8b850", op=0.8)
    # the bucket: tapered, alternating stripes following the taper
    body = poly([(xt0, top_y), (xt1, top_y), (xb1, bot_y), (xb0, bot_y)])
    ic.solid(body, "#f4efe2", "#3a0e08", 1.4)
    n = 8
    for k in range(n):
        if k % 2:
            continue
        u0, u1 = k / n, (k + 1) / n
        lx = lambda u, y: (xt0 + (xt1 - xt0) * u) + ((xb0 + (xb1 - xb0) * u) - (xt0 + (xt1 - xt0) * u)) * (y - top_y) / (bot_y - top_y)
        ic.path(poly([(lx(u0, top_y), top_y), (lx(u1, top_y), top_y), (lx(u1, bot_y), bot_y), (lx(u0, bot_y), bot_y)]), fill="#d0281e")
    # cylinder shading over the stripes (as solid-colour sheets: left light, right dark)
    ic.path(poly([(xt0, top_y), (xt0 + 26, top_y), (xb0 + 18, bot_y), (xb0, bot_y)]), fill="#fff", op=0.18)
    ic.path(poly([(xt1 - 40, top_y), (xt1, top_y), (xb1, bot_y), (xb1 - 30, bot_y)]), fill="#000", op=0.22)
    # rolled rim and base band
    ic.solid(rrect(xt0 - 6, top_y - 6, xt1 - xt0 + 12, 14, 6), ic.lin([(0, "#ffffff"), (0.5, "#e3ddd0"), (1, "#9a9284")], 0, top_y - 6, 0, top_y + 8), "#3a0e08", 1.2)
    ic.solid(rrect(xb0 - 2, bot_y - 10, xb1 - xb0 + 4, 10, 3), "#a81e16", "#3a0e08", 1)
    # label: a white star badge on the front
    sx, sy, R = 128, 160, 26
    ic.solid(circle(sx, sy, R), ic.lin([(0, "#ffffff"), (1, "#d8d2c4")], 0, sy - R, 0, sy + R), "#3a0e08", 1.2)
    star = [(sx + (R - 8 if k % 2 == 0 else (R - 8) * 0.42) * math.cos(math.radians(-90 + k * 36)),
             sy + (R - 8 if k % 2 == 0 else (R - 8) * 0.42) * math.sin(math.radians(-90 + k * 36))) for k in range(10)]
    ic.solid(poly(star), ic.lin([(0, "#f8d860"), (1, "#d89a18")], 0, sy - R, 0, sy + R), "#5a3a04", 1)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
