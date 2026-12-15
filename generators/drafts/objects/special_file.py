"""Special files (block and character devices, pipes, sockets, mount points): three different objects.
a  Wall socket — an ivory socket plate with two pins' holes and an earth slot, the type engraved under it.
b  Pipe and valve — a brass pipe bending down through an elbow with a red valve wheel, a tag with the type on its stem.
c  Junction box — a grey steel box with conduits coming in and coloured wires on a terminal strip, the type on a warning label.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, poly, circle, f, shade, mix, polar
from .shapes import ellipse
from . import doc as D
from . import letters as L

TITLES = {"a": "Wall socket", "b": "Pipe and valve", "c": "Junction box"}
LABEL = "SOCK"


def a() -> str:
    ic = Icon()
    ic.contact(128, 232, 92, 7, 0.5)
    ivory = ic.lin([(0, "#fffcf2"), (0.6, "#efe8d6"), (1, "#d6ccb2")], 40, 20, 216, 230)
    ic.solid(rrect(40, 20, 176, 210, 16), ivory, "#5a5040", 1.3)
    ic.path("M54 21.6H202", stroke="#fff", sw=1.4, op=0.9)
    ic.path(rrect(48, 28, 160, 194, 12), fill="none", stroke="#c8bea4", sw=1)
    # the socket: a recessed round well with two holes and an earth slot
    ic.path(circle(128, 104, 56), fill=ic.lin([(0, "#bcb29a"), (1, "#fffaf0")], 0, 48, 0, 160))
    ic.solid(circle(128, 104, 50), ic.rad([(0, "#f8f2e2"), (1, "#ddd4be")], 120, 92, 60), "#8a806a", 1)
    for x in (104, 152):
        ic.path(circle(x, 108, 9), fill="#1e1a14")
        ic.path(f"M{x - 7} 104A9 9 0 0 1 {x + 7} 104", stroke="#000", sw=2, op=0.5)
    ic.path(rrect(120, 68, 16, 12, 2), fill="#1e1a14")
    # screws top and bottom
    for y in (36, 210):
        ic.solid(circle(128, y, 6), ic.lin([(0, "#f4f6f8"), (1, "#8a9098")], 0, y - 6, 0, y + 6), "#3a3e44", 0.8)
        ic.path(f"M124 {y + 3}L132 {y - 3}", stroke="#4a4f56", sw=1.4)
    # the type engraved
    ic.add(L.label(LABEL, 128, 182, 18, "#6a604a", 110, under="#ffffff"))
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(160, 236, 60, 7, 0.5)
    brass = lambda y0, y1: ic.lin([(0, "#7a5410"), (0.3, "#fbe08a"), (0.55, "#d6a83a"), (1, "#6a4608")], 0, y0, 0, y1)
    brass_v = lambda x0, x1: ic.lin([(0, "#7a5410"), (0.3, "#fbe08a"), (0.55, "#d6a83a"), (1, "#6a4608")], x0, 0, x1, 0)
    # horizontal run from the left, an elbow, the vertical run down to a floor flange
    ic.solid("M0 110H140V146H0Z", brass(110, 146), "#3a2404", 1.3)
    ic.solid("M136 104H176A40 40 0 0 1 216 144V160H176V146H136Z", ic.lin([(0, "#fbe08a"), (0.5, "#d6a83a"), (1, "#6a4608")], 136, 104, 216, 160),
             "#3a2404", 1.3)
    ic.solid("M176 156H216V226H176Z", brass_v(176, 216), "#3a2404", 1.3)
    ic.solid(rrect(164, 222, 64, 12, 3), brass_v(164, 228), "#3a2404", 1.2)
    # couplings (bands) and their bolts
    for x in (40, 126):
        ic.solid(rrect(x, 104, 12, 48, 3), brass(104, 152), "#3a2404", 1)
    ic.solid(rrect(170, 170, 52, 12, 3), brass_v(170, 222), "#3a2404", 1)
    # valve body on the horizontal run, stem, red hand wheel seen from above-front
    ic.solid(rrect(66, 98, 44, 56, 8), brass(98, 154), "#3a2404", 1.2)
    ic.solid("M82 98V70H94V98Z", brass_v(82, 94), "#3a2404", 1)
    wheel = ellipse(88, 66, 38, 13) + " " + ellipse(88, 66, 29, 9)
    ic.path(wheel, fill=ic.lin([(0, "#f0604a"), (1, "#8a1a10")], 0, 53, 0, 79), stroke="#3a0604", sw=1.2, extra=' fill-rule="evenodd"')
    for a in (0, 60, 120):
        x0, y0 = 88 + 29 * math.cos(math.radians(a)), 66 + 9 * math.sin(math.radians(a))
        ic.path(f"M{f(x0)} {f(y0)}L{f(176 - x0)} {f(132 - y0)}", stroke="#8a1a10", sw=4.2, extra=' stroke-linecap="round"')
    ic.path(ellipse(88, 66, 6, 2.6), fill="#3a0604")
    # flowing light along the top of the pipe
    ic.path("M4 115H130", stroke="#fff6c8", sw=1.6, op=0.6)
    D.tag(ic, 52, 194, 74, 28, LABEL, angle=20, string="M88 72Q74 150 32 194")   # hangs from its hole: right end down (XI2)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 104, 8, 0.5)
    steel = ic.lin([(0, "#d6dade"), (0.5, "#a8aeb4"), (1, "#70767c")], 0, 40, 0, 220)
    # conduits entering from left and top
    for d in ("M0 120H40", "M128 0V40"):
        ic.path(d, stroke="#2a2e34", sw=24)
        ic.path(d, stroke="#9aa0a8", sw=20)
        ic.path(d, stroke="#e8ebee", sw=4, op=0.6)
    ic.solid(rrect(32, 36, 192, 184, 8), steel, "#1e2226", 1.4)
    ic.path("M40 37.6H216", stroke="#fff", sw=1.4, op=0.8)
    ic.path(rrect(44, 48, 168, 160, 4), fill="#3a3e44")
    # terminal strip with screws, wires coming from the conduits to it
    ic.solid(rrect(60, 140, 136, 30, 3), ic.lin([(0, "#5a5f66"), (1, "#2a2d31")], 0, 140, 0, 170), "#0e0f11", 1)
    for k, col in enumerate(("#c8392b", "#2f63b8", "#3f9a5c", "#e8c23a", "#8a5a2a")):
        x = 74 + k * 27
        ic.path(f"M44 {116 + k * 2}C60 {116 + k * 2} {x} 110 {x} 146" if k < 3 else f"M128 48C128 70 {x} 90 {x} 146",
                stroke="#0e0f11", sw=6.4)
        ic.path(f"M44 {116 + k * 2}C60 {116 + k * 2} {x} 110 {x} 146" if k < 3 else f"M128 48C128 70 {x} 90 {x} 146", stroke=col, sw=4.4)
        ic.solid(circle(x, 156, 7), ic.lin([(0, "#f4f6f8"), (1, "#7a8088")], 0, 149, 0, 163), "#1e2226", 0.8)
        ic.path(f"M{x - 4} 156H{x + 4}", stroke="#3a3e44", sw=1.6)
    # warning label: yellow with a black border band and the type
    ic.solid(rrect(76, 178, 104, 26, 3), "#f8d02a", "#2a2200", 0.9)
    ic.add(L.label(LABEL, 128, 191, 14, "#1e1a00", 90))
    for (x, y) in ((44, 48), (212, 48), (44, 208), (212, 208)):
        ic.solid(circle(x, y, 5), ic.lin([(0, "#f4f6f8"), (1, "#8a9098")], 0, y - 5, 0, y + 5), "#1e2226", 0.8)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
