"""Touchpad: three different objects.
a  Palm rest — the corner of a laptop's silver palm rest: a black glass touchpad with two wide buttons, two touch points glowing on it.
b  Desk touchpad — a standalone dark glass pad on a sloped walnut base, a thin line of light along its front edge.
c  Couch keyboard — a compact charcoal keyboard with a round-cornered touchpad built in at its right.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, shade, f
from .keyboard import keys_persp

TITLES = {"a": "Palm rest", "b": "Desk touchpad", "c": "Couch keyboard"}
WALNUT = "#6e4126"


def touch(ic: Icon, cx, cy, r=14):
    ic.path(circle(cx, cy, r), fill=ic.rad([(0, "#9ae0f6", 0.9), (0.5, "#58c8f2", 0.4), (1, "#58c8f2", 0)], cx, cy, r))
    ic.path(circle(cx, cy, r * 0.32), fill="#e8f6ff")


def a() -> str:
    ic = Icon()
    ic.contact(128, 226, 120, 6, 0.5)
    ic.solid(poly([(20, 28), (236, 28), (252, 218), (4, 218)]), ic.lin([(0, "#e3e6e9"), (0.5, "#c3c7cc"), (1, "#8f949b")], 0, 28, 0, 218), "#2a2c30", 1.4)
    # keyboard edge peeking at the top
    for k in range(12):
        ic.path(rrect(26 + k * 17.4, 30, 15, 12, 2), fill="#1d1f22")
    pad = poly([(62, 64), (194, 64), (204, 168), (52, 168)])
    ic.solid(pad, ic.lin([(0, "#2a2c30"), (1, "#0d0e10")], 0, 64, 0, 168), "#000", 1.3)
    ic.path("M64 66.4H192", stroke="#6a6f76", sw=1)
    for x0, x1 in ((52, 127), (129, 204)):
        ic.solid(poly([(x0, 172), (x1, 172), (x1 + 2, 196), (x0 - 2, 196)]), ic.lin([(0, "#3a3d42"), (1, "#16171a")], 0, 172, 0, 196), "#000", 1)
    ic.path("M84 146Q110 120 142 108", stroke=ic.lin([(0, "#58c8f2", 0), (1, "#9ae0f6", 0.8)], 84, 0, 142, 0), sw=7, extra=' stroke-linecap="round"')
    touch(ic, 142, 108, 16)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 212, 118, 8, 0.6)
    ic.solid(poly([(28, 70), (228, 70), (248, 196), (8, 196)]), ic.lin([(0, shade(WALNUT, 0.3)), (1, shade(WALNUT, -0.3))], 0, 70, 0, 196), "#1e0f05", 1.4)
    ic.solid(poly([(8, 196), (248, 196), (244, 210), (12, 210)]), ic.lin([(0, shade(WALNUT, -0.3)), (1, shade(WALNUT, -0.6))], 0, 196, 0, 210), "#1e0f05", 1.2)
    for k in range(7):
        ic.path(f"M{34 + k * 30} 72L{20 + k * 36} 194", stroke=shade(WALNUT, -0.15 if k % 2 else 0.1), sw=0.9)
    ic.solid(poly([(42, 80), (214, 80), (230, 186), (26, 186)]), ic.lin([(0, "#3a3d42"), (0.15, "#1d1f22"), (1, "#0b0c0e")], 0, 80, 0, 186), "#000", 1.3)
    ic.path("M44 82.4H212", stroke="#8a8f96", sw=1.1)
    ic.path("M30 182H226", stroke="#58c8f2", sw=2.4, extra=' stroke-linecap="round"')
    ic.path(poly([(48, 86), (120, 86), (96, 140), (40, 140)]), fill="#fff", op=0.08)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 196, 122, 7, 0.55)
    ic.solid(poly([(16, 70), (240, 70), (252, 180), (4, 180)]), ic.lin([(0, "#4a4d52"), (1, "#1d1f22")], 0, 70, 0, 180), "#000", 1.4)
    ic.solid(poly([(4, 180), (252, 180), (248, 192), (8, 192)]), "#121315", "#000", 1.1)
    ic.path("M18 71.6H238", stroke="#8a8f96", sw=1)
    # keys on the left two thirds
    with ic.group():
        for r in range(4):
            y = 82 + r * 23
            xl = 22 - r * 3
            for c in range(9):
                x = xl + c * 18.6
                ic.path(rrect(x, y + 1.6, 16, 18, 3), fill="#050506")
                ic.path(rrect(x, y, 16, 17, 3), fill=ic.lin([(0, "#5a5f66"), (1, "#2a2c30")], 0, y, 0, y + 17))
    # built-in touchpad
    ic.solid(rrect(196, 84, 46, 84, 10), ic.lin([(0, "#2a2c30"), (1, "#0d0e10")], 0, 84, 0, 168), "#000", 1.2)
    ic.path(rrect(196, 84, 46, 84, 10), stroke="#58c8f2", sw=1, op=0.6)
    touch(ic, 219, 120, 11)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
