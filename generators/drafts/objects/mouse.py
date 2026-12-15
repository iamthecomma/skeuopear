"""Mouse: three different objects.
a  Desk mouse — a white two-button mouse seen from above at an angle, a grey scroll wheel, its cable curling away.
b  Trackball — a graphite cradle holding a big glossy red ball, two wide buttons in front of it.
c  Gaming mouse — an angular black mouse with side thumb buttons and a lit green stripe along its spine, on a cloth pad.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, shade, f
from .shapes import ellipse, round_poly

TITLES = {"a": "Desk mouse", "b": "Trackball", "c": "Gaming mouse"}
RED = "#d0342c"


def a() -> str:
    ic = Icon()
    ic.contact(128, 226, 70, 9, 0.55)
    ic.path("M128 40C128 14 176 18 200 28S238 10 248 4", stroke="#3a3d42", sw=5, extra=' stroke-linecap="round"')
    ic.path("M128 40C128 14 176 18 200 28S238 10 248 4", stroke="#e3e6e9", sw=2.8, extra=' stroke-linecap="round"')
    body = "M128 30C178 30 196 80 196 140C196 200 166 226 128 226C90 226 60 200 60 140C60 80 78 30 128 30Z"
    ic.solid(body, ic.rad([(0, "#ffffff"), (0.6, "#e3e6e9"), (1, "#9aa0a7")], 110, 90, 140), "#2a2c30", 1.4)
    # button split and the wheel
    ic.path("M128 32V104", stroke="#8f949b", sw=1.4)
    ic.path("M64 106Q128 120 192 106", stroke="#b3b8be", sw=1.2)
    ic.solid(rrect(121, 52, 14, 32, 7), ic.lin([(0, "#5a5f66"), (0.5, "#9aa0a7"), (1, "#3a3d42")], 121, 0, 135, 0), "#1d1f22", 1)
    for k in range(6):
        ic.path(f"M123 {56 + k * 4.6}H133", stroke="#3a3d42", sw=0.9)
    ic.path("M80 70C84 50 100 38 118 36", stroke="#fff", sw=4, op=0.9, extra=' stroke-linecap="round"')
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 222, 112, 9, 0.6)
    base = "M30 120Q26 80 70 70H186Q230 80 226 120L220 196Q216 214 196 214H60Q40 214 36 196Z"
    ic.solid(base, ic.lin([(0, "#5a5f66"), (0.3, "#3a3d42"), (1, "#121315")], 0, 70, 0, 214), "#000", 1.4)
    ic.path("M72 72.4H184", stroke="#9aa0a7", sw=1.2)
    # buttons in front
    for x0, x1 in ((40, 124), (132, 216)):
        ic.solid(f"M{x0} 168H{x1}V200Q{x1} 206 {x1 - 6} 206H{x0 + 6}Q{x0} 206 {x0} 200Z", ic.lin([(0, "#6a6f76"), (1, "#2a2c30")], 0, 168, 0, 206), "#000", 1.1)
    # cup and ball
    ic.path(ellipse(128, 112, 62, 58), fill="#0b0c0e")
    ic.solid(circle(128, 108, 54), ic.rad([(0, "#ff9a8a"), (0.35, RED), (1, shade(RED, -0.65))], 108, 86, 74), "#2a0604", 1.3)
    for (sx, sy, r) in ((150, 120, 2), (112, 132, 1.6), (140, 84, 1.4), (100, 106, 1.8), (164, 98, 1.5)):
        ic.path(circle(sx, sy, r), fill=shade(RED, -0.35))
    ic.path(ellipse(108, 84, 16, 10), fill="#fff", op=0.75)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 104, 7, 0.4)
    # cloth pad
    ic.solid(poly([(30, 150), (226, 150), (252, 226), (4, 226)]), ic.lin([(0, "#2a3440"), (1, "#121820")], 0, 150, 0, 226), "#000", 1.2)
    ic.path("M8 223H248", stroke="#58c8f2", sw=1.4, op=0.8)
    # mouse body: faceted
    pts = [(128, 22), (176, 46), (194, 120), (184, 196), (128, 214), (72, 196), (62, 120), (80, 46)]
    ic.solid(round_poly(pts, 14), ic.lin([(0, "#4a4d52"), (0.5, "#1d1f22"), (1, "#0b0c0e")], 60, 20, 196, 214), "#000", 1.4)
    ic.path(round_poly([(128, 30), (170, 52), (186, 112), (128, 120), (70, 112), (86, 52)], 10), fill=ic.lin([(0, "#3a3d42"), (1, "#1d1f22")], 0, 30, 0, 120))
    ic.path("M128 26V116", stroke="#050506", sw=2)
    # lit stripe along the spine, the wheel in a green ring
    ic.path("M128 124V200", stroke="#050506", sw=8, extra=' stroke-linecap="round"')
    ic.path("M128 124V200", stroke="#6ae08a", sw=4, extra=' stroke-linecap="round"')
    ic.solid(rrect(121, 50, 14, 34, 7), ic.lin([(0, "#3a3d42"), (0.5, "#8f949b"), (1, "#1d1f22")], 121, 0, 135, 0), "#000", 1)
    ic.path(rrect(119, 48, 18, 38, 9), stroke="#6ae08a", sw=1.4)
    # side thumb buttons
    for y in (112, 136):
        ic.solid(rrect(58, y, 14, 18, 4), ic.lin([(0, "#5a5f66"), (1, "#1d1f22")], 0, y, 0, y + 18), "#000", 1)
    ic.path("M92 44L118 30", stroke="#8a8f96", sw=2, op=0.8, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
