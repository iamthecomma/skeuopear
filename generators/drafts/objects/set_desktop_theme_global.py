"""Settings › Global Theme (preferences-desktop-theme-global): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a disc that is day on one half (sun rays) and night on the other.
b  Room box — an open-fronted walnut box holding a whole tiny room: patterned wallpaper, curtained window, rug, armchair, lamp.
c  Snow globe — a glass globe on a red-lacquered base, a little house and pine trees inside, snow falling.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Room box", "c": "Snow globe"}


def a() -> str:
    return T.tile(Icon(), T.sun_moon)


def b() -> str:
    ic = Icon()
    ic.contact(128, 224, 118, 9, 0.5)
    # an open-fronted walnut room box: back wall, left wall, floor, then the box's front edges
    back = poly([(70, 48), (220, 48), (220, 150), (70, 150)])
    left = poly([(22, 22), (70, 48), (70, 150), (22, 206)])
    floor = poly([(70, 150), (220, 150), (238, 206), (22, 206)])
    ic.path(back, fill=ic.lin([(0, "#2a5a5a"), (1, "#1a3a3c")], 0, 48, 0, 150))
    for k in range(10):
        x = 78 + k * 15
        ic.path(f"M{x} 50V148", stroke="#e8c870", sw=2.2, op=0.75)
        for j in range(5):
            ic.path(circle(x + 7.5, 60 + j * 20 + (k % 2) * 10, 2), fill="#e8c870", op=0.8)
    ic.path(left, fill=ic.lin([(0, "#1a3a3c"), (1, "#2a5052")], 22, 0, 70, 0))
    # window on the left wall with curtains and daylight
    ic.solid(poly([(34, 58), (60, 70), (60, 120), (34, 120)]), ic.lin([(0, "#d8ecf8"), (1, "#8ac0e8")], 0, 58, 0, 120), "#3a2a1a", 1.2)
    ic.path("M47 64V120M34 92L60 94", stroke="#f4ecd8", sw=2)
    ic.path("M30 54L64 68L64 72L30 58Z", fill="#7a1a1a")
    ic.path("M30 58Q36 90 32 124H40Q42 90 38 61Z", fill="#a82a2a")
    ic.path("M64 72Q58 100 62 124H56Q54 100 58 70Z", fill="#a82a2a")
    # floor: oak boards in perspective and a round rug
    ic.path(floor, fill=ic.lin([(0, "#a87442"), (1, "#c89060")], 0, 150, 0, 206))
    for k in range(9):
        x0 = 70 + k * 150 / 8
        x1 = 22 + k * 216 / 8
        ic.path(f"M{f(x0)} 150L{f(x1)} 206", stroke="#6a4020", sw=1, op=0.7)
    ic.solid(ellipse(140, 180, 58, 15), ic.rad([(0, "#e8b440"), (0.6, "#c8501a"), (1, "#8a2a0a")], 140, 180, 58, sy=0.26), "#3a1406", 1)
    ic.path(ellipse(140, 180, 40, 10), stroke="#f4ecd8", sw=1.4, op=0.7)
    # armchair (mustard) and a lit floor lamp
    ic.solid("M104 128Q104 108 126 108H150Q170 108 170 128V150H104Z", ic.lin([(0, "#f0c040"), (1, "#b08010")], 0, 108, 0, 150), "#3a2806", 1.2)
    ic.solid(rrect(98, 132, 82, 22, 8), ic.lin([(0, "#e8b030"), (1, "#a07008")], 0, 132, 0, 154), "#3a2806", 1.2)
    for x in (104, 172):
        ic.path(f"M{x} 154V170", stroke="#2a1406", sw=3)
    ic.path("M200 172V84", stroke="#2a2420", sw=2.6)
    ic.path(ellipse(200, 172, 10, 3), fill="#2a2420")
    ic.path(ellipse(200, 120, 34, 50), fill=ic.rad([(0, "#ffe8a0", 0.5), (1, "#ffe8a0", 0)], 200, 100, 46))
    ic.solid("M186 84L192 64H208L214 84Z", ic.lin([(0, "#fff4d0"), (1, "#f0c060")], 0, 64, 0, 84), "#5a3a08", 1)
    # the box itself: walnut edges round the opening
    wood = ic.lin([(0, "#c08050"), (0.5, "#7a4420"), (1, "#3a1e0a")], 0, 14, 0, 30)
    ic.solid(poly([(14, 14), (242, 14), (242, 26), (220, 48), (70, 48), (22, 26), (22, 206), (14, 214)]), wood, "#1a0c04", 1.3)
    ic.path(poly([(22, 22), (70, 48), (70, 150), (22, 206)]), stroke="#1a0c04", sw=1.2, op=0.6)
    ic.solid(poly([(14, 206), (242, 206), (242, 218), (14, 218)]), ic.lin([(0, "#a86a3a"), (1, "#3a1e0a")], 0, 206, 0, 218), "#1a0c04", 1.3)
    ic.solid(poly([(232, 26), (242, 14), (242, 218), (232, 206)]), ic.lin([(0, "#7a4420"), (1, "#3a1e0a")], 232, 0, 242, 0), "#1a0c04", 1.3)
    ic.path("M16 15.5H240", stroke="#e0a878", sw=1.2)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 228, 86, 8, 0.55)
    # base: red-lacquered drum with a gold band
    ic.solid("M58 178H198L214 222Q128 236 42 222Z", ic.lin([(0, "#e04a3a"), (0.5, "#a81a12"), (1, "#5a0806")], 42, 0, 214, 0), "#2a0402", 1.4)
    ic.path("M54 194H202", stroke="#e8c050", sw=5)
    ic.path("M54 194H202", stroke="#fff4c0", sw=1.4, op=0.7)
    # inside the globe: sky behind, snowy ground, a cottage, two pines
    gx, gy, r = 128, 108, 78
    ic.path(circle(gx, gy, r), fill=ic.rad([(0, "#5a8ad8"), (1, "#1a2a68")], gx, gy - 20, r))
    ic.path(f"M{gx - 74} 150Q128 128 {gx + 74} 150A{r} {r} 0 0 1 {gx - 74} 150Z", fill="#f4f8ff")
    ic.solid("M106 124H150V152H106Z", ic.lin([(0, "#c86a3a"), (1, "#8a3a1a")], 106, 0, 150, 0), "#2a0a04", 1)
    ic.solid("M98 126L128 100L158 126Z", "#f4f8ff", "#3a4a6a", 1)
    ic.path(rrect(122, 134, 12, 18, 1), fill="#3a1a0a")
    ic.path(rrect(110, 130, 9, 9, 1), fill="#ffd060")
    ic.path(rrect(138, 130, 9, 9, 1), fill="#ffd060")
    for x, h in ((78, 48), (176, 40)):
        for j in range(3):
            w = 20 - j * 5
            ic.solid(poly([(x - w, 150 - j * 13), (x, 150 - h - j * 2 + j * 4 - 10), (x + w, 150 - j * 13)]), "#1e6a3a", "#08200c", 1)
        ic.path(f"M{x - 12} {146}Q{x} {142} {x + 12} {146}", stroke="#fff", sw=2)
    # snow
    for k in range(34):
        a = k * 2.4
        rr = 18 + (k * 37) % 56
        x, y = gx + rr * math.cos(a), gy - 10 + rr * 0.8 * math.sin(a)
        if (x - gx) ** 2 + (y - gy) ** 2 < (r - 6) ** 2 and y < 140:
            ic.path(circle(x, y, 1.6 + (k % 3) * 0.6), fill="#fff", op=0.9)
    # glass: rim, a broad reflection on the left, a small one on the right
    ic.path(circle(gx, gy, r), stroke="#0a1030", sw=2.4)
    ic.path(f"M{gx - 60} {gy - 10}A{r - 12} {r - 12} 0 0 1 {gx - 10} {gy - 64}Q{gx - 50} {gy - 52} {gx - 60} {gy - 10}Z", fill="#fff", op=0.45)
    ic.path(ellipse(gx + 48, gy + 30, 6, 12), fill="#fff", op=0.25)
    ic.path(ellipse(128, 182, 64, 8), fill="#000", op=0.25)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
