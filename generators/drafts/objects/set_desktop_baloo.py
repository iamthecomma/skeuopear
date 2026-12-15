"""Settings › File Search (preferences-desktop-baloo): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a page and a magnifier over its corner.
b  Metal detector — a detector's search coil sweeping over the ground, a buried coin glinting under it, signal arcs rising.
c  Gold pan — a prospector's steel pan swirled with water and gravel, nuggets of gold caught in its ridges.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Metal detector", "c": "Gold pan"}


def a() -> str:
    return T.tile(Icon(), T.page_lens)


def _nugget(ic, x, y, r):
    pts = [(x + r * (1 + 0.25 * math.sin(k * 2.3)) * math.cos(k * math.pi / 4), y + r * 0.75 * (1 + 0.25 * math.cos(k * 1.7)) * math.sin(k * math.pi / 4)) for k in range(8)]
    ic.solid(poly(pts), ic.rad([(0, "#fff8c0"), (0.4, "#f2c83a"), (1, "#8a5a04")], x - r * 0.4, y - r * 0.4, r * 1.4), "#3a2402", 0.9)
    ic.path(circle(x - r * 0.3, y - r * 0.25, r * 0.22), fill="#fff", op=0.85)


def b() -> str:
    ic = Icon()
    # ground: a cut-away slab of soil with grass on top
    ic.solid("M0 170H256V256H0Z", ic.lin([(0, "#8a5a32"), (1, "#3a220e")], 0, 170, 0, 256), "#1e1006", 1.2)
    for k in range(26):
        x = k * 10 + 3
        ic.path(f"M{x} 172L{x + 3} {160 - (k * 7) % 9}L{x + 6} 172Z", fill="#4a9a3a" if k % 2 else "#3a7a2a")
    for (x, y, r) in ((30, 210, 5), (200, 230, 6), (90, 240, 4), (230, 196, 4), (60, 190, 3)):
        ic.path(ellipse(x, y, r * 1.4, r), fill="#a8784a")
    # the buried coin, glinting
    ic.solid(ellipse(128, 222, 20, 8), ic.lin([(0, "#fff0b0"), (0.5, "#d8a838"), (1, "#6a4a0a")], 0, 214, 0, 230), "#3a2a04", 1.1)
    # signal arcs rising from the coin
    for k, r in enumerate((26, 40, 54)):
        ic.path(f"M{128 - r} {214 - r * 0.4}A{r} {r * 0.6} 0 0 1 {128 + r} {214 - r * 0.4}", stroke="#f8d860", sw=3, op=0.9 - k * 0.2, extra=' stroke-linecap="round"')
    # shaft from the coil up to the handle and arm cuff
    ic.path("M142 150L214 30", stroke="#14161a", sw=10, extra=' stroke-linecap="round"')
    ic.path("M142 150L214 30", stroke="#a8adb4", sw=6.4, extra=' stroke-linecap="round"')
    ic.path("M144 144L210 34", stroke="#fff", sw=1.6, op=0.6)
    ic.solid(rrect(160, 84, 34, 26, 5), ic.lin([(0, "#4a4d54"), (1, "#0e0f11")], 0, 84, 0, 110), "#000", 1.2)
    ic.path(circle(170, 97, 3.4), fill="#3fbf5a")
    ic.path(circle(181, 97, 3.4), fill="#f2c14a")
    ic.solid(rrect(198, 22, 40, 18, 8), ic.lin([(0, "#4a4d54"), (1, "#0e0f11")], 0, 22, 0, 40), "#000", 1.1)
    # search coil: an open ring seen from above at a slant
    ic.solid(f"{ellipse(128, 156, 56, 18)} {ellipse(128, 156, 40, 11)}", ic.lin([(0, "#3a3d42"), (0.5, "#14161a"), (1, "#3a3d42")], 72, 0, 184, 0), "#000", 1.2, extra=' fill-rule="evenodd"')
    ic.path(f"M84 150C100 141 156 141 172 150", stroke="#8a8e96", sw=2, op=0.8)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 214, 116, 10, 0.55)
    cx, cy = 128, 132
    # pan: wide shallow steel dish seen at an angle
    ic.solid(ellipse(cx, cy, 118, 70), ic.lin([(0, "#f4f6f8"), (0.35, "#a8adb4"), (1, "#3a3d42")], 0, cy - 70, 0, cy + 70), "#14161a", 1.5)
    ic.path(ellipse(cx, cy - 4, 108, 62), fill=ic.lin([(0, "#3a3d42"), (0.4, "#5a5f66"), (1, "#c9ccd1")], 0, cy - 66, 0, cy + 58))
    # riffles (ridges) round one side
    for k in range(4):
        ic.path(f"M{cx - 100 + k * 6} {cy - 10 + k * 8}C{cx - 70} {cy + 30 + k * 6} {cx + 30} {cy + 40 + k * 6} {cx + 80 - k * 4} {cy + 20 + k * 6}", stroke="#2a2c30", sw=2.4, op=0.7)
    # water swirl and gravel in the bottom
    ic.path(ellipse(cx + 6, cy + 2, 76, 38), fill=ic.lin([(0, "#7ac0e0", 0.85), (1, "#2a6a8a", 0.85)], 0, cy - 36, 0, cy + 40))
    ic.path(f"M{cx - 60} {cy - 4}C{cx - 30} {cy - 30} {cx + 40} {cy - 30} {cx + 66} {cy}", stroke="#e8f6ff", sw=2.4, op=0.8, extra=' stroke-linecap="round"')
    ic.path(f"M{cx - 40} {cy + 18}C{cx} {cy + 30} {cx + 40} {cy + 24} {cx + 58} {cy + 12}", stroke="#e8f6ff", sw=1.8, op=0.6, extra=' stroke-linecap="round"')
    for (x, y, r, col) in ((-30, 10, 5, "#6a6258"), (14, 24, 6, "#5a5048"), (40, 6, 4, "#7a6a58"), (-10, -12, 4, "#5a5048"), (52, 22, 5, "#6a6258")):
        ic.solid(ellipse(cx + x, cy + y, r * 1.3, r), ic.rad([(0, shade(col, 0.4)), (1, shade(col, -0.4))], cx + x - 2, cy + y - 2, r * 1.6), "#14100c", 0.8)
    for (x, y, r) in ((cx - 12, cy + 8, 10), (cx + 24, cy - 4, 8), (cx + 4, cy + 26, 7), (cx - 44, cy - 6, 6)):
        _nugget(ic, x, y, r)
    ic.path(f"M{cx - 104} {cy - 20}C{cx - 80} {cy - 60} {cx + 20} {cy - 72} {cx + 70} {cy - 60}", stroke="#fff", sw=3, op=0.6, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
