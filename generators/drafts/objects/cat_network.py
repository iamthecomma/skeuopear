"""Menu category Network: three different objects.
a  Patch — the embroidered merit-badge patch (catkit.py) with three linked nodes stitched on.
b  Cable drum — a plywood cable reel standing on its rims, wound with blue network cable, a plugged end trailing off.
c  Switchboard — an operator's oak switchboard: a field of brass jacks with lamps, patch cords looping up from the shelf.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import catkit as K

TITLES = {"a": "Patch", "b": "Cable drum", "c": "Switchboard"}


def a() -> str:
    return K.patch(Icon(), "#2a3a4a", "#d8b060", K.nodes)


def _plug(ic, x, y, ang, col):
    """An RJ45-style clear plug with its boot, pointing along ang (degrees)."""
    with ic.group(transform=f"rotate({f(ang)} {f(x)} {f(y)})"):
        ic.solid(rrect(x - 16, y - 7, 16, 14, 3), col, shade(col, -0.6), 1)
        ic.solid(rrect(x, y - 8, 22, 16, 2), ic.lin([(0, "#f4f8fa"), (0.5, "#c8d4da"), (1, "#8a9aa2")], 0, y - 8, 0, y + 8), "#3a4a52", 1)
        for k in range(4):
            ic.path(f"M{x + 6 + k * 4} {y - 6}V{y - 1}", stroke="#d8a838", sw=1.6)
        ic.path(f"M{x + 4} {y + 8}L{x + 16} {y + 13}", stroke="#8a9aa2", sw=2.4)


def b() -> str:
    ic = Icon()
    ic.contact(140, 226, 110, 9, 0.6)
    ply = lambda cx, cy: ic.rad([(0, "#f0d0a0"), (0.7, "#d8a868"), (1, "#a8743a")], cx - 20, cy - 30, 110)
    cable, cable_d = "#2f7ad8", "#123a7a"
    fx, fy, bx, by, rx, ry, rr = 92, 132, 168, 116, 46, 94, 58
    # back flange
    ic.solid(ellipse(bx, by, rx, ry), ply(bx, by), "#3a2208", 1.4)
    ic.path(ellipse(bx + 3, by, rx - 6, ry - 6), fill="#8a5a2a", op=0.5)
    # the wound cable between the flanges: a cylinder seen at an angle, turns drawn as repeated arcs
    top = (fx, fy - rr); top_b = (bx, by - rr); bot_b = (bx, by + rr); bot = (fx, fy + rr)
    ic.solid(f"M{top[0]} {top[1]}L{top_b[0]} {top_b[1]}A{rx * rr / ry} {rr} 0 0 1 {bot_b[0]} {bot_b[1]}L{bot[0]} {bot[1]}Z",
             ic.lin([(0, "#7ab8f8"), (0.35, cable), (1, cable_d)], 0, fy - rr, 0, fy + rr), "#081a3a", 1.2)
    n = 11
    for k in range(1, n):
        t = k / n
        x, y = fx + (bx - fx) * t, fy + (by - fy) * t
        ic.path(f"M{f(x)} {f(y - rr)}A{f(rx * rr / ry)} {rr} 0 0 1 {f(x)} {f(y + rr)}", stroke="#0c2a5a", sw=2.2)
        ic.path(f"M{f(x - 2)} {f(y - rr + 4)}A{f(rx * rr / ry)} {rr - 4} 0 0 1 {f(x + 8)} {f(y - rr * 0.3)}", stroke="#b8dcff", sw=1.4, op=0.7)
    # front flange: plywood disc with its edge, growth rings, spokes of bolts and the arbor hole
    ic.solid(ellipse(fx, fy, rx, ry), ply(fx, fy), "#3a2208", 1.4)
    ic.path(ellipse(fx, fy, rx - 4, ry - 4), stroke="#fff3d8", sw=1.2, op=0.6)
    for k, r in enumerate((0.82, 0.64, 0.46)):
        ic.path(ellipse(fx + 2, fy + 3, rx * r, ry * r), stroke="#b07a40", sw=1.2, op=0.55)
    for k in range(6):
        a = math.radians(k * 60 + 30)
        x, y = fx + rx * 0.6 * math.cos(a), fy + ry * 0.6 * math.sin(a)
        ic.solid(ellipse(x, y, 3.4, 5), ic.rad([(0, "#f0f2f4"), (1, "#5a5f66")], x - 1, y - 2, 6), "#1e2024", 0.8)
    ic.solid(ellipse(fx, fy, rx * 0.22, ry * 0.22), "#2a1606", "#1a0e02", 1)
    ic.path(ellipse(fx + 2, fy + 3, rx * 0.15, ry * 0.15), fill="#000", op=0.6)
    # the free cable end: off the top of the winding, round the front and down to a plug on the floor
    d = f"M{bx - 10} {by - rr + 2}C{bx + 40} {by - rr - 30} {250} 120 {232} 176C{222} 206 {196} 214 {180} 208"
    ic.path(d, stroke="#081a3a", sw=9, extra=' stroke-linecap="round"')
    ic.path(d, stroke=cable, sw=6, extra=' stroke-linecap="round"')
    ic.path(f"M{bx - 6} {by - rr - 1}C{bx + 38} {by - rr - 30} {246} 118 {230} 168", stroke="#b8dcff", sw=1.6, op=0.6)
    _plug(ic, 180, 208, 200, cable)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 230, 116, 8, 0.6)
    oak = lambda x0, x1: ic.lin([(0, "#c88a4a"), (0.5, "#a8683a"), (1, "#6a3a1a")], x0, 0, x1, 0)
    # cabinet: tall oak back with a cornice, the jack panel, and the shelf in front
    ic.solid(rrect(18, 20, 220, 150, 6), oak(18, 238), "#2a1606", 1.4)
    ic.solid(rrect(12, 14, 232, 18, 4), ic.lin([(0, "#d89a5a"), (1, "#7a4a22")], 0, 14, 0, 32), "#2a1606", 1.2)
    ic.solid(rrect(32, 40, 192, 118, 3), ic.lin([(0, "#2a2c30"), (1, "#121315")], 0, 40, 0, 158), "#000", 1.2)
    lamp_cols = ("#f2c14a", "#3a3d42", "#3a3d42", "#d8352a", "#3a3d42", "#f2c14a", "#3a3d42", "#3a3d42")
    holes = {}
    for row in range(4):
        y = 56 + row * 27
        for col in range(8):
            x = 46 + col * 23.4
            on = lamp_cols[(col + row * 3) % 8]
            ic.path(circle(x, y - 9, 3.4), fill=shade(on, -0.6))
            ic.path(circle(x, y - 9, 2.6), fill=ic.rad([(0, "#fff"), (0.4, on), (1, shade(on, -0.4))], x - 1, y - 10, 4) if on != "#3a3d42" else on)
            ic.path(circle(x, y + 3, 6), fill=ic.lin([(0, "#fff0b0"), (0.5, "#d8a838"), (1, "#6a4a0a")], x - 6, 0, x + 6, 0))
            ic.path(circle(x, y + 3, 3), fill="#050506")
            holes[(row, col)] = (x, y + 3)
    # shelf with rows of plugs and keys
    ic.solid(poly([(4, 170), (252, 170), (244, 200), (12, 200)]), ic.lin([(0, "#d89a5a"), (1, "#8a5228")], 0, 170, 0, 200), "#2a1606", 1.3)
    ic.solid(rrect(12, 200, 232, 18, 2), ic.lin([(0, "#8a5228"), (1, "#4a2a12")], 0, 200, 0, 218), "#2a1606", 1.2)
    ic.path("M8 171H248", stroke="#f0c088", sw=1.2, op=0.7)
    # patch cords: from plugs on the shelf up into jacks, hanging in a sag
    cords = [((40, 182), (0, 1), "#d8352a"), ((76, 182), (2, 4), "#2a2c30"), ((112, 182), (1, 6), "#2f7ad8"),
             ((148, 182), (3, 2), "#2a7a3a"), ((184, 182), (0, 5), "#d8a838"), ((216, 182), (2, 7), "#d8352a")]
    for (sx, sy), hole, col in cords:
        hx, hy = holes[hole]
        d = f"M{sx} {sy}C{sx} {sy - 30} {hx} {hy + 60} {hx} {hy + 8}"
        ic.path(d, stroke=shade(col, -0.6), sw=5.6, extra=' stroke-linecap="round"')
        ic.path(d, stroke=col, sw=3.6, extra=' stroke-linecap="round"')
        ic.solid(rrect(hx - 3.5, hy - 2, 7, 12, 2), ic.lin([(0, "#fff0b0"), (1, "#8a6a10")], hx - 3.5, 0, hx + 3.5, 0), "#3a2a06", 0.8)
        ic.solid(rrect(sx - 6, sy - 4, 12, 10, 3), ic.lin([(0, "#fff0b0"), (0.5, "#d8a838"), (1, "#6a4a0a")], sx - 6, 0, sx + 6, 0), "#3a2a06", 1)
    # resting plugs and toggle keys along the shelf front
    for k in range(7):
        x = 24 + k * 34
        ic.solid(rrect(x - 3, 188, 6, 8, 1.5), ic.lin([(0, "#f4f4f4"), (1, "#8a8e96")], x - 3, 0, x + 3, 0), "#1e2024", 0.7)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
