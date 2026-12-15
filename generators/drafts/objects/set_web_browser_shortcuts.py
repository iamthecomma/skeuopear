"""Settings › Web Search Keywords (preferences-web-browser-shortcuts): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a shipping tag printed with a globe.
b  Radio presets — the chrome face of a car radio: a lit amber dial and a row of five preset buttons, one pressed in.
c  Desire path — a corner of lawn where the paved path goes the long way round and a worn dirt trail cuts straight across.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import letters
from . import setkit as T

TITLES = {"a": "Tile", "b": "Radio presets", "c": "Desire path"}


def a() -> str:
    return T.tile(Icon(), T.tag_globe)


def b() -> str:
    ic = Icon()
    ic.contact(128, 196, 120, 10, 0.5)
    ic.solid(rrect(8, 62, 240, 130, 12), ic.lin([(0, "#ffffff"), (0.3, "#c8ccd2"), (0.6, "#8a9098"), (1, "#4a4e56")], 0, 62, 0, 192), "#14161a", 1.4)
    ic.path("M18 63.5H238", stroke="#fff", sw=1.4)
    # tuning dial window: amber glow, frequency scale, red needle
    ic.solid(rrect(56, 76, 144, 46, 4), "#0a0a0c", "#000", 1.2)
    ic.path(rrect(60, 80, 136, 38, 2), fill=ic.lin([(0, "#ffd080"), (0.5, "#f0a030"), (1, "#c86a10")], 0, 80, 0, 118))
    for k in range(27):
        x = 66 + k * 4.8
        ic.path(f"M{f(x)} 84V{90 if k % 2 else 94}", stroke="#3a1a04", sw=1)
    for k, n in enumerate(("88", "92", "96", "100", "104")):
        ic.add(letters.paths(n, 72 + k * 28, 104, 7, "#3a1a04"))
    ic.path("M138 82V116", stroke="#d81a1a", sw=2.4)
    # two knobs
    for x in (32, 224):
        ic.solid(circle(x, 100, 18), ic.lin([(0, "#ffffff"), (0.5, "#a8adb4"), (1, "#3a3e44")], x - 18, 82, x + 18, 118), "#14161a", 1.3)
        for k in range(12):
            import math
            a = k * math.pi / 6
            ic.path(f"M{f(x + 14 * math.cos(a))} {f(100 + 14 * math.sin(a))}L{f(x + 17 * math.cos(a))} {f(100 + 17 * math.sin(a))}", stroke="#3a3e44", sw=1.2)
        ic.solid(circle(x, 100, 8), ic.rad([(0, "#ffffff"), (1, "#8a9098")], x - 2, 98, 9), "#3a3e44", 0.8)
    # five preset buttons, #3 pressed in (lower, darker, lit edge)
    for k in range(5):
        x = 30 + k * 40
        down = k == 2
        y = 140 + (4 if down else 0)
        ic.solid(rrect(x, y, 34, 30 - (4 if down else 0), 4), ic.lin([(0, "#3a3d44"), (1, "#0e0f12")], 0, y, 0, y + 30) if not down else ic.lin([(0, "#1e2024"), (1, "#0a0b0c")], 0, y, 0, y + 26), "#000", 1.2)
        ic.path(f"M{x + 3} {y + 2}H{x + 31}", stroke="#8a8e96" if not down else "#f0a030", sw=1.4)
        ic.add(letters.paths(str(k + 1), x + 17, y + 14, 10, "#f0f0f0" if not down else "#f0a030"))
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 220, 120, 10, 0.4)
    # lawn as a slanted block (top face + front edge of soil)
    top = poly([(40, 60), (240, 70), (216, 200), (16, 190)])
    ic.solid(poly([(16, 190), (216, 200), (216, 214), (16, 204)]), ic.lin([(0, "#7a4a24"), (1, "#4a2a10")], 0, 190, 0, 214), "#1a0c04", 1.2)
    ic.solid(top, ic.lin([(0, "#7ac850"), (1, "#3a8a2a")], 0, 60, 0, 200), "#14300a", 1.4)
    for k in range(80):
        x, y = 34 + (k * 43) % 196, 70 + (k * 29) % 120
        ic.path(f"M{x} {y}l-1 -5M{x + 2} {y}l1 -4", stroke="#2a6a1a", sw=1, op=0.7)
    # paved path: an L around the corner (bottom edge then right edge), grey slabs
    pave = poly([(20, 160), (186, 168), (198, 70), (226, 72), (212, 198), (16, 188)])
    ic.solid(pave, ic.lin([(0, "#d8d4c8"), (1, "#a8a498")], 0, 70, 0, 198), "#3a3830", 1.2)
    for k in range(8):
        ic.path(f"M{f(36 + k * 21)} {f(161 + k * 0.9)}L{f(34 + k * 21)} {f(190 + k * 0.8)}", stroke="#7a7870", sw=1.2)
    for k in range(5):
        y = 88 + k * 18
        ic.path(f"M{f(198 - k * 2.2)} {y}L{f(225 - k * 2.4)} {y + 1}", stroke="#7a7870", sw=1.2)
    # the desire path: a worn dirt trail cutting the corner diagonally
    trail = "M40 166C80 150 140 110 200 84L204 98C150 120 92 160 50 178Z"
    ic.path(trail, fill=ic.lin([(0, "#c8a070"), (1, "#9a7040")], 40, 0, 204, 0))
    for k in range(9):
        x = 58 + k * 16
        y = 164 - k * 9.6
        ic.path(ellipse(x, y, 3, 1.6), fill="#7a5028", op=0.7)
    # a small "keep off the grass" post being ignored
    ic.solid(rrect(104, 92, 4, 34, 1), "#5a3a1a", "#1a0c04", 0.8)
    ic.solid(rrect(90, 80, 32, 18, 2), "#f4f0e8", "#2a2820", 1)
    ic.path("M95 87H117M95 92H112", stroke="#c83a2a", sw=1.8)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
