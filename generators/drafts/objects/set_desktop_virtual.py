"""Settings › Virtual Desktops (preferences-desktop-virtual): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with four desktops in a 2×2 grid, the current one lit.
b  Lazy Susan — a walnut turntable seen from above at an angle, four different plates set round it, one turned to the front.
c  Revolving door — a brass-framed revolving door in perspective, four glass wings round the post, a canopy on top.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Lazy Susan", "c": "Revolving door"}


def a() -> str:
    return T.tile(Icon(), T.panes4)


def b() -> str:
    ic = Icon()
    ic.contact(128, 196, 118, 18, 0.5)
    cx, cy, rx, ry = 128, 140, 112, 52
    ic.solid(ellipse(cx, cy + 12, rx, ry), "#3a1e0a", "#1a0c04", 1.3)
    ic.path(f"M{cx - rx} {cy}V{cy + 12}A{rx} {ry} 0 0 0 {cx + rx} {cy + 12}V{cy}Z", fill=ic.lin([(0, "#7a4420"), (0.5, "#a86a3a"), (1, "#3a1e0a")], cx - rx, 0, cx + rx, 0))
    ic.solid(ellipse(cx, cy, rx, ry), ic.rad([(0, "#c89060"), (0.7, "#9a5a2a"), (1, "#6a3a14")], cx - 20, cy - 16, rx, sy=ry / rx), "#1a0c04", 1.3)
    for k in range(6):
        ic.path(ellipse(cx, cy, rx * (0.2 + k * 0.14), ry * (0.2 + k * 0.14)), stroke="#6a3a14", sw=0.9, op=0.5)
    ic.solid(ellipse(cx, cy, 12, 6), "#c8a040", "#3a2804", 1)
    # four plates at back, left, right, front; the front one biggest
    plates = ((cx, cy - 34, 34, 13, "#2a5ab8", "blue"), (cx - 70, cy - 4, 32, 13, "#3a9a4a", "green"),
              (cx + 70, cy - 4, 32, 13, "#e07a2a", "orange"), (cx, cy + 26, 42, 17, "#c8382a", "red"))
    for x, y, r, h, col, _ in plates:
        ic.solid(ellipse(x, y, r, h), ic.lin([(0, "#ffffff"), (1, "#d8d4ca")], 0, y - h, 0, y + h), "#2a2620", 1.2)
        ic.path(ellipse(x, y + 1, r * 0.66, h * 0.62), fill=ic.lin([(0, shade(col, 0.3)), (1, col)], 0, y - h, 0, y + h))
        ic.path(ellipse(x, y + 1, r * 0.66, h * 0.62), stroke="#fff", sw=1.2, op=0.6)
        ic.path(ellipse(x, y + 1, r * 0.9, h * 0.86), stroke=col, sw=1.2, op=0.7)
    # a curved arrow on the wood: it turns
    ic.path(f"M{cx + 84} {cy + 34}A{rx * 0.88} {ry * 0.88} 0 0 1 {cx + 30} {cy + 48}", stroke="#fff4c0", sw=3, op=0.85, extra=' stroke-linecap="round"')
    ic.path(poly([(cx + 30, cy + 41), (cx + 18, cy + 49), (cx + 31, cy + 55)]), fill="#fff4c0", op=0.85)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 112, 12, 0.5)
    cx, fy, ty, rx, ry = 128, 214, 52, 92, 22
    # floor disc and the dark interior drum
    ic.solid(ellipse(cx, fy, rx + 8, ry + 2), ic.lin([(0, "#8a7a6a"), (1, "#3a3028")], 0, fy - ry, 0, fy + ry), "#14100c", 1.3)
    ic.path(f"M{cx - rx} {ty}V{fy}A{rx} {ry} 0 0 0 {cx + rx} {fy}V{ty}Z", fill=ic.lin([(0, "#1a2a3a"), (0.5, "#3a5a7a"), (1, "#14202c")], cx - rx, 0, cx + rx, 0))
    # wings at angle t: from the post to the rim, each a pane of glass with brass edge
    for deg in (200, 290, 20, 110):
        a = math.radians(deg)
        x1, yo = cx + rx * math.cos(a), ry * math.sin(a)
        if math.sin(a) < 0:
            pane = poly([(cx, ty + 4), (x1, ty + 4 + yo), (x1, fy - 4 + yo), (cx, fy - 4)])
            ic.path(pane, fill="#a8d8f0", op=0.25)
            ic.path(pane, stroke="#c8a040", sw=2.4, extra=' stroke-linejoin="round"')
    ic.solid(rrect(cx - 4, ty, 8, fy - ty, 2), ic.lin([(0, "#fff0b0"), (0.5, "#c8a040"), (1, "#6a4a08")], cx - 4, 0, cx + 4, 0), "#2a1a04", 1)
    for deg in (200, 290, 20, 110):
        a = math.radians(deg)
        x1, yo = cx + rx * math.cos(a), ry * math.sin(a)
        if math.sin(a) >= 0:
            pane = poly([(cx, ty + 4), (x1, ty + 4 + yo), (x1, fy - 4 + yo), (cx, fy - 4)])
            ic.path(pane, fill=ic.lin([(0, "#e8f6ff", 0.55), (1, "#a8d8f0", 0.25)], cx, ty, x1, fy))
            ic.path(pane, stroke="#2a1a04", sw=4.4, extra=' stroke-linejoin="round"')
            ic.path(pane, stroke="#d8b050", sw=2.6, extra=' stroke-linejoin="round"')
            ic.path(f"M{f(cx + (x1 - cx) * 0.2)} {f(ty + 30 + yo * 0.2)}L{f(cx + (x1 - cx) * 0.7)} {f(ty + 16 + yo * 0.7)}", stroke="#fff", sw=2.4, op=0.6)
            ic.solid(rrect(min(cx, x1) + abs(x1 - cx) * 0.3, 132 + yo * 0.5, abs(x1 - cx) * 0.4, 6, 3), "#d8b050", "#2a1a04", 0.8)
    # curved glass of the drum's front edges (the two fixed side panels)
    for sgn in (-1, 1):
        ic.solid(rrect(cx + sgn * rx - 5, ty, 10, fy - ty, 3), ic.lin([(0, "#fff0b0"), (0.5, "#c8a040"), (1, "#6a4a08")], cx + sgn * rx - 5, 0, cx + sgn * rx + 5, 0), "#2a1a04", 1.1)
    # the canopy drum on top
    ic.solid(f"M{cx - rx - 8} {ty - 30}V{ty}A{rx + 8} {ry + 2} 0 0 0 {cx + rx + 8} {ty}V{ty - 30}Z",
             ic.lin([(0, "#6a4a08"), (0.3, "#e8c860"), (0.6, "#b08020"), (1, "#4a3004")], cx - rx - 8, 0, cx + rx + 8, 0), "#2a1a04", 1.3)
    ic.solid(ellipse(cx, ty - 30, rx + 8, ry + 2), ic.lin([(0, "#fff0b0"), (1, "#a07818")], 0, ty - 52, 0, ty - 8), "#2a1a04", 1.3)
    for k in range(9):
        x = cx - 72 + k * 18
        ic.path(f"M{x} {ty - 22 + abs(k - 4) * 1.5}v14", stroke="#4a3004", sw=1.6, op=0.6)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
