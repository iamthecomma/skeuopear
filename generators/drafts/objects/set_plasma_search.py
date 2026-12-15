"""Settings › Plasma Search (plasma-search): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a magnifying glass.
b  Binoculars — black leatherette field binoculars with chrome barrels, the big front lenses catching blue light.
c  Searchlight — a red-painted searchlight drum on its yoke and stand, a beam of light fanning out from its lens.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Binoculars", "c": "Searchlight"}


def a() -> str:
    return T.tile(Icon(), T.magnifier)


def b() -> str:
    ic = Icon()
    ic.contact(128, 226, 112, 8, 0.55)
    chrome = lambda x0, x1: ic.lin([(0, "#ffffff"), (0.35, "#c9ccd1"), (0.7, "#5a5f66"), (1, "#a8adb4")], x0, 0, x1, 0)
    leather = lambda x0, x1: ic.lin([(0, "#4a4d54"), (0.35, "#26282c"), (1, "#0a0b0c")], x0, 0, x1, 0)
    # hinge bridge between the barrels
    ic.solid(rrect(104, 70, 48, 30, 8), chrome(104, 152), "#14161a", 1.2)
    ic.solid(rrect(118, 56, 20, 20, 5), leather(118, 138), "#000", 1.1)
    for k in range(4):
        ic.path(f"M{120 + k * 5} 58V74", stroke="#5a5e66", sw=1.2)
    for cx in (68, 188):
        sgn = -1 if cx < 128 else 1
        # eyepiece (top, narrow) to objective (bottom, wide)
        ic.solid(rrect(cx - 18, 26, 36, 30, 6), leather(cx - 18, cx + 18), "#000", 1.2)
        ic.solid(rrect(cx - 22, 50, 44, 14, 3), chrome(cx - 22, cx + 22), "#14161a", 1.1)
        body = f"M{cx - 26} 64H{cx + 26}L{cx + 46} 150H{cx - 46}Z"
        ic.solid(body, leather(cx - 46, cx + 46), "#000", 1.3)
        for k in range(9):  # leatherette grain bands
            y = 74 + k * 9
            w = 26 + (y - 64) * 20 / 86
            ic.path(f"M{f(cx - w + 4)} {y}H{f(cx + w - 4)}", stroke="#3a3d42", sw=1, op=0.7)
        ic.solid(rrect(cx - 50, 146, 100, 22, 5), chrome(cx - 50, cx + 50), "#14161a", 1.3)
        # objective lens: a ring and the blue coated glass
        ic.solid(ellipse(cx, 196, 50, 34), leather(cx - 50, cx + 50), "#000", 1.3)
        ic.solid(rrect(cx - 50, 164, 100, 32, 0), leather(cx - 50, cx + 50), "#000", 0.01)
        ic.path(ellipse(cx, 196, 42, 27), fill="#14161a")
        ic.path(ellipse(cx, 196, 38, 24), fill=ic.rad([(0, "#c8f0ff"), (0.3, "#4aa8e0"), (0.75, "#1a3a8a"), (1, "#0a0f2a")], cx - 12, 188, 44))
        ic.path(ellipse(cx - 14, 188, 12, 6), fill="#fff", op=0.75)
        ic.path(ellipse(cx + 16, 206, 6, 3), fill="#e8b0ff", op=0.5)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(118, 236, 70, 7, 0.55)
    # beam: a fan of light from the lens toward the top right (light, solid tints)
    ic.path("M150 86L256 0V24L256 150Z", fill=ic.lin([(0, "#fff8d0", 0.75), (1, "#fff8d0", 0)], 150, 86, 256, 40))
    ic.path("M150 86L256 16V110Z", fill=ic.lin([(0, "#ffffff", 0.6), (1, "#ffffff", 0)], 150, 86, 256, 60))
    red = lambda y0, y1: ic.lin([(0, "#ff8a6a"), (0.3, "#d0381e"), (0.8, "#7a1008"), (1, "#4a0804")], 0, y0, 0, y1)
    # tripod stand
    for (x1, w) in ((52, 1), (184, 1), (118, 0)):
        ic.path(f"M118 160L{x1} 230", stroke="#14161a", sw=9, extra=' stroke-linecap="round"')
        ic.path(f"M118 160L{x1} 230", stroke="#6a6f76", sw=5.5, extra=' stroke-linecap="round"')
    ic.solid(rrect(106, 132, 24, 36, 4), ic.lin([(0, "#e8eaee"), (1, "#4a4d54")], 106, 0, 130, 0), "#14161a", 1.2)
    # yoke
    ic.path("M60 128V92M176 128V70", stroke="#14161a", sw=11, extra=' stroke-linecap="round"')
    ic.path("M60 132H176", stroke="#14161a", sw=11, extra=' stroke-linecap="round"')
    ic.path("M60 128V92M176 128V70M60 132H176", stroke="#9aa0a8", sw=7, extra=' stroke-linecap="round" stroke-linejoin="round"')
    # drum, tilted up toward the beam
    with ic.group(transform="rotate(-30 118 92)"):
        ic.solid(rrect(54, 54, 118, 76, 14), red(54, 130), "#2a0402", 1.5)
        for k in range(4):
            x = 70 + k * 18
            ic.path(rrect(x, 58, 6, 68, 3), fill="#5a0a04", op=0.6)
            ic.path(f"M{x + 6.5} 60V124", stroke="#ff9a80", sw=1, op=0.6)
        ic.solid(rrect(40, 66, 18, 52, 6), red(66, 118), "#2a0402", 1.2)
        # chrome front rim and the lens
        ic.solid(ellipse(176, 92, 16, 46), ic.lin([(0, "#ffffff"), (0.5, "#b8bcc2"), (1, "#4a4d54")], 0, 46, 0, 138), "#14161a", 1.3)
        ic.path(ellipse(178, 92, 11, 38), fill=ic.rad([(0, "#ffffff"), (0.5, "#fff4c0"), (1, "#f0c040")], 176, 84, 40))
        for k in range(4):
            y = 70 + k * 14
            ic.path(f"M{173} {y}C{180} {y + 3} {180} {y + 8} {173} {y + 10}", stroke="#e0b030", sw=1.2, op=0.7)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
