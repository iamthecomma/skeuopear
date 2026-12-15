"""Settings › Splash Screen (preferences-system-splash): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a drop landing in water, a crown of splash rising.
b  Stage curtain — red velvet curtains drawn back with gold tassels under a fringed valance, light on the stage behind.
c  Champagne — a green bottle tilted up, its cork flying off and a spray of foam bursting out: the grand opening.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Stage curtain", "c": "Champagne"}


def a() -> str:
    return T.tile(Icon(), T.splash)


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 116, 6, 0.45)
    # proscenium: gilt frame, the lit stage behind
    ic.solid(rrect(8, 14, 240, 218, 6), ic.lin([(0, "#fff0b0"), (0.5, "#c8a040"), (1, "#6a4a08")], 8, 14, 248, 232), "#2a1a04", 1.4)
    ic.path(rrect(20, 26, 216, 196, 2), fill=ic.rad([(0, "#ffe8b0"), (0.5, "#c88a40"), (1, "#3a2010")], 128, 200, 150, sy=0.8))
    ic.path(poly([(20, 186), (236, 186), (236, 222), (20, 222)]), fill=ic.lin([(0, "#a8703a"), (1, "#5a3014")], 0, 186, 0, 222))
    for k in range(7):
        ic.path(f"M20 {190 + k * 5}H236", stroke="#4a2810", sw=0.8, op=0.6)
    velvet = lambda x0, x1: ic.lin([(0, "#e8302a"), (0.25, "#8a0a0a"), (0.5, "#d8201a"), (0.75, "#6a0606"), (1, "#c81a14")], x0, 0, x1, 0)
    # left and right curtains, gathered at tie-backs
    for sgn in (-1, 1):
        x0 = 20 if sgn < 0 else 236
        inner = x0 - sgn * 92
        tie = x0 - sgn * 30
        d = (f"M{x0} 26H{inner}C{inner + sgn * 16} 80 {tie - sgn * 10} 110 {tie} 132C{tie - sgn * 4} 160 {x0 - sgn * 40} 196 {x0 - sgn * 50} 222H{x0}Z")
        ic.solid(d, velvet(min(x0, inner), max(x0, inner)), "#2a0202", 1.4)
        for k in range(4):
            xa = x0 - sgn * (14 + k * 18)
            ic.path(f"M{xa} 30C{xa - sgn * 4} 80 {tie + sgn * (6 - k * 6)} 110 {tie + sgn * (8 - k * 4)} 132C{tie} 170 {xa - sgn * 10} 200 {xa - sgn * 12} 220",
                    stroke="#4a0404", sw=1.6, op=0.6)
        # tassel
        ic.path(f"M{tie - sgn * 22} 132C{tie} 124 {tie + sgn * 18} 128 {x0} 130", stroke="#3a2804", sw=6)
        ic.path(f"M{tie - sgn * 22} 132C{tie} 124 {tie + sgn * 18} 128 {x0} 130", stroke="#e8c050", sw=4)
        ic.solid(circle(tie - sgn * 22, 134, 7), ic.rad([(0, "#fff0b0"), (1, "#a07818")], tie - sgn * 24, 131, 8), "#3a2804", 1)
        ic.solid(poly([(tie - sgn * 22 - 6, 138), (tie - sgn * 22 + 6, 138), (tie - sgn * 22 + 8, 162), (tie - sgn * 22 - 8, 162)]),
                 ic.lin([(0, "#f0d060"), (1, "#a07818")], 0, 138, 0, 162), "#3a2804", 1)
    # valance with scallops and a gold fringe
    ic.solid(rrect(20, 26, 216, 30, 0), velvet(20, 236), "#2a0202", 1.2)
    for k in range(6):
        x = 20 + k * 36
        ic.solid(f"M{x} 54H{x + 36}V58A18 12 0 0 1 {x} 58Z", velvet(x, x + 36), "#2a0202", 1.1)
        for j in range(9):
            ic.path(f"M{x + 2 + j * 4} {66 + (4 - abs(j - 4)) * 0.6}v6", stroke="#e8c050", sw=1.6)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(100, 230, 80, 7, 0.45)
    with ic.group(transform="rotate(28 100 170)"):
        # bottle: body, shoulder, neck, gold foil
        d = "M70 236V140C70 118 86 108 92 92V56H108V92C114 108 130 118 130 140V236Q100 242 70 236Z"
        ic.solid(d, ic.lin([(0, "#3a7a3a"), (0.25, "#1a4a1e"), (0.6, "#0e2a12"), (1, "#062008")], 70, 0, 130, 0), "#000", 1.4)
        ic.path("M80 228V146C80 128 90 120 96 104", stroke="#8ad88a", sw=4, op=0.5, extra=' stroke-linecap="round"')
        ic.solid("M88 52H112V98C112 108 120 116 124 124H76C80 116 88 108 88 98Z", ic.lin([(0, "#fff0b0"), (0.4, "#d8a838"), (1, "#7a5408")], 76, 0, 124, 0), "#3a2804", 1.2)
        ic.solid(rrect(74, 150, 52, 50, 4), ic.lin([(0, "#fbf6e8"), (1, "#d8ccb0")], 74, 0, 126, 0), "#3a3020", 1)
        ic.path(rrect(78, 156, 44, 10, 2), fill="#a8201a")
        ic.path("M82 176H118M86 186H114", stroke="#8a7a5a", sw=2)
        # foam bursting from the mouth
        ic.solid("M86 54C70 30 80 4 100 14C118 2 136 26 116 54Z", ic.rad([(0, "#ffffff"), (1, "#f0e6c8")], 100, 30, 30), "#8a7a5a", 1)
    # spray droplets and the flying cork
    for k in range(16):
        a = math.radians(-60 + k * 9)
        r = 40 + (k * 17) % 46
        x, y = 160 + r * math.cos(a) * 0.9, 80 + r * math.sin(a) * 0.9
        ic.solid(circle(x, y, 3 + (k % 3)), "#fbf6e0", "#8a7a5a", 0.6)
    with ic.group(transform="rotate(40 214 46)"):
        ic.solid(rrect(200, 30, 28, 34, 6), ic.lin([(0, "#e8c898"), (1, "#9a6a3a")], 200, 0, 228, 0), "#3a2010", 1.2)
        ic.solid(ellipse(214, 30, 18, 6), ic.lin([(0, "#f0d0a0"), (1, "#a87a4a")], 196, 0, 232, 0), "#3a2010", 1)
    for k in range(3):
        ic.path(f"M{190 - k * 8} {70 + k * 6}l-14 8", stroke="#f0c040", sw=2.4, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
