"""Menu category Science (education): three different objects.
a  Patch — the embroidered merit-badge patch (catkit.py) with a bubbling flask stitched on.
b  Microscope — a cream-and-black school microscope: the tube and eyepiece, a turret of lenses, a slide on the stage, its mirror.
c  Horseshoe magnet — a red magnet with silver poles holding a little chain of paper clips, filings clustered at the poles.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import catkit as K

TITLES = {"a": "Patch", "b": "Microscope", "c": "Horseshoe magnet"}
CREAM = "#ece4cc"
STEEL = [(0, "#f4f5f7"), (0.5, "#b3b8be"), (1, "#5a5f66")]


def a() -> str:
    return K.patch(Icon(), "#3a2a5a", "#d8b060", K.flask)


def b() -> str:
    ic = Icon()
    ic.contact(128, 230, 86, 7, 0.6)
    # base and arm
    ic.solid("M54 206Q54 196 64 196H192Q202 196 202 206V222H54Z", ic.lin([(0, shade(CREAM, 0.2)), (1, shade(CREAM, -0.35))], 0, 196, 0, 222), "#3a3020", 1.4)
    ic.solid("M150 196C176 160 180 110 160 70L140 76C154 110 150 150 126 186Z", ic.lin([(0, shade(CREAM, 0.3)), (1, shade(CREAM, -0.3))], 126, 0, 180, 0), "#3a3020", 1.3)
    # stage with a slide, mirror under it
    ic.solid(rrect(60, 150, 104, 12, 3), ic.lin([(0, "#3a3d42"), (1, "#121315")], 0, 150, 0, 162), "#000", 1.2)
    ic.solid(rrect(76, 144, 64, 8, 1), "#d8ecf4", "#3a4a58", 0.9)
    ic.path(circle(104, 148, 3), fill="#8a5ad8")
    ic.solid(ellipse(104, 180, 16, 7), ic.lin(STEEL, 88, 0, 120, 0), "#1d1f22", 1)
    # tube, turret, eyepiece
    with ic.group(transform="rotate(-18 120 100)"):
        ic.solid(rrect(96, 40, 30, 80, 4), ic.lin([(0, "#2a2c30"), (0.4, "#5a5f66"), (1, "#121315")], 96, 0, 126, 0), "#000", 1.3)
        ic.solid(rrect(100, 16, 22, 28, 3), ic.lin(STEEL, 100, 0, 122, 0), "#1d1f22", 1.1)
        ic.path(ellipse(111, 16, 11, 3), fill="#1d1f22")
        ic.solid(rrect(90, 116, 42, 14, 5), ic.lin(STEEL, 90, 0, 132, 0), "#1d1f22", 1.1)
        for k, dx in enumerate((-10, 2, 14)):
            ic.solid(rrect(104 + dx, 128, 10, 18 - k * 3, 2), ic.lin(STEEL, 104 + dx, 0, 114 + dx, 0), "#1d1f22", 0.9)
    # focus knob
    ic.solid(circle(160, 120, 14), ic.lin(STEEL, 146, 0, 174, 0), "#1d1f22", 1.1)
    for k in range(12):
        a = math.radians(k * 30)
        ic.path(f"M{f(160 + 10 * math.cos(a))} {f(120 + 10 * math.sin(a))}L{f(160 + 13 * math.cos(a))} {f(120 + 13 * math.sin(a))}", stroke="#5a5f66", sw=1)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(118, 226, 96, 7, 0.55)
    RED = "#d0342c"
    # the horseshoe, opening downward
    shoe = "M54 160V104A74 74 0 0 1 202 104V160H160V104A32 32 0 0 0 96 104V160Z"
    ic.solid(shoe, ic.lin([(0, shade(RED, 0.4)), (0.5, RED), (1, shade(RED, -0.45))], 54, 30, 202, 160), "#3a0604", 1.5)
    ic.path("M62 104A66 66 0 0 1 120 38", stroke="#ffb0a0", sw=3, op=0.6, extra=' stroke-linecap="round"')
    for x in (54, 160):
        ic.solid(rrect(x, 160, 42, 30, 2), ic.lin(STEEL, x, 0, x + 42, 0), "#1d1f22", 1.3)
    # filings at the poles
    for k in range(40):
        x = 58 + (k * 37) % 34 + (104 if k % 2 else 0)
        y = 192 + (k * 13) % 10
        ic.path(f"M{x} {y}l{1.5 if k % 3 else -1.5} 4", stroke="#3a3d42", sw=1.4, extra=' stroke-linecap="round"')
    # a chain of paper clips hanging from the right pole
    for k in range(3):
        cx, cy = 181 + (k % 2) * 6, 206 + k * 16
        ic.path(rrect(cx - 7, cy - 8, 14, 26, 7), stroke="#1d1f22", sw=4)
        ic.path(rrect(cx - 7, cy - 8, 14, 26, 7), stroke="#e3e6e9", sw=2.2)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
