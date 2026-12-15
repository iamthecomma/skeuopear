"""Settings › Drawing Tablet (preferences-desktop-tablet): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a pen finishing a wavy line on a pad.
b  Signature pad — a shop counter's grey signature pad, a signature on its glass, the pen on a coiled cord.
c  Wax tablet — a Roman wooden diptych lying open, both leaves filled with honey-coloured wax scratched with writing,
   a bone stylus across it.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Signature pad", "c": "Wax tablet"}


def a() -> str:
    return T.tile(Icon(), T.stylus_pad)


def b() -> str:
    ic = Icon()
    ic.contact(128, 212, 116, 12, 0.5)
    # pad body in slight perspective
    body = poly([(30, 70), (214, 58), (236, 186), (40, 204)])
    ic.solid(poly([(40, 204), (236, 186), (236, 196), (40, 214)]), "#4a4e56", "#0c0d10", 1.2)
    ic.solid(body, ic.lin([(0, "#8a909a"), (0.5, "#5e646e"), (1, "#3a3e46")], 0, 58, 0, 204), "#0c0d10", 1.4)
    ic.path("M32 71.5L213 59.5", stroke="#c8ccd4", sw=1.4)
    # glass screen with a signature line and a signature
    scr = poly([(50, 86), (196, 76), (210, 162), (58, 176)])
    ic.solid(scr, ic.lin([(0, "#dfe8e0"), (1, "#a8b8a8")], 0, 76, 0, 176), "#1a1c20", 1.2)
    ic.path("M70 154L196 144", stroke="#5a6a5a", sw=1.6)
    ic.path("M72 150l8 -8m0 8l-8 -8", stroke="#5a6a5a", sw=1.6)
    ic.path("M84 140C92 104 104 98 102 120C100 140 92 146 104 132C116 116 118 112 122 128C126 140 132 118 140 120"
            "C148 122 146 134 158 124C168 114 176 112 186 116", stroke="#1a2a8a", sw=3.2, extra=' stroke-linecap="round" stroke-linejoin="round"')
    ic.path(poly([(52, 88), (120, 83), (60, 130)]), fill="#fff", op=0.25)
    # the pen on its coiled cord, lying across the right edge
    for k in range(9):
        x = 206 - k * 6
        ic.path(ellipse(x, 222 - k * 1.6, 4, 7), stroke="#1a1c20", sw=2.6)
    ic.solid(poly([(200, 40), (210, 34), (246, 92), (238, 100)]), ic.lin([(0, "#5a5e66"), (1, "#14161a")], 200, 0, 246, 0), "#000", 1.2)
    ic.solid(poly([(238, 100), (246, 92), (250, 104)]), "#c8ccd2", "#000", 1)
    ic.path("M204 40Q196 30 210 22", stroke="#1a1c20", sw=3)
    ic.path("M204 38L240 94", stroke="#8a8e96", sw=1.2, op=0.8)
    # a green lamp and the brand-free button row
    ic.path(circle(222, 176, 3.4), fill="#40d860")
    for k in range(3):
        ic.solid(rrect(80 + k * 36, 184, 24, 8, 3), "#2a2c32", "#000", 0.8)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 208, 120, 10, 0.5)
    wood = ic.lin([(0, "#b07040"), (0.5, "#8a5228"), (1, "#5a3014")], 0, 60, 0, 200)
    # two leaves, hinged by leather thongs in the middle, lying slightly open in perspective
    for leaf in (poly([(14, 74), (124, 66), (124, 192), (24, 200)]), poly([(132, 66), (242, 74), (232, 200), (132, 192)])):
        ic.solid(leaf, wood, "#2a1406", 1.4)
    for leaf in (poly([(26, 84), (114, 78), (114, 182), (34, 188)]), poly([(142, 78), (230, 84), (222, 188), (142, 182)])):
        ic.solid(leaf, ic.lin([(0, "#e8b848"), (0.6, "#c88a1e"), (1, "#a06a10")], 0, 78, 0, 188), "#5a3008", 1)
    # wood grain on the frames
    for k in range(4):
        ic.path(f"M{18 + k * 2} {80 + k * 34}l3 20", stroke="#5a3014", sw=1, op=0.6)
        ic.path(f"M{238 - k * 2} {80 + k * 34}l-3 20", stroke="#5a3014", sw=1, op=0.6)
    # scratched writing: short strokes in rows (letters scratched in the wax show the dark wood)
    import random
    rnd = random.Random(7)
    for (x0, x1, y0, sl) in ((34, 108, 96, 0.06), (148, 220, 94, -0.06)):
        for row in range(6):
            y = y0 + row * 15
            x = x0 + 4
            while x < x1 - 6:
                w = rnd.choice((3, 4, 5, 6))
                ic.path(f"M{x} {y + (x - x0) * sl}l{rnd.choice((-2, 0, 2))} 7", stroke="#5a3008", sw=1.6, extra=' stroke-linecap="round"')
                x += w
                if rnd.random() < 0.18:
                    x += 6
    # leather hinge ties
    for y in (96, 160):
        ic.solid(rrect(118, y, 20, 10, 4), "#6a3a1a", "#2a1406", 1)
    # bone stylus across the right leaf: pointed one end, flat spatula the other
    ic.solid(poly([(150, 214), (154, 208), (246, 128), (250, 134)]), ic.lin([(0, "#fffaf0"), (1, "#c8b898")], 0, 128, 0, 214), "#3a3020", 1.1)
    ic.solid(poly([(138, 222), (150, 214), (154, 208)]), "#d8ccb0", "#3a3020", 1)
    ic.solid(ellipse(248, 128, 7, 4), "#e8dcc0", "#3a3020", 1)
    ic.path(ellipse(128, 194, 6, 3), fill="#2a1406")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
