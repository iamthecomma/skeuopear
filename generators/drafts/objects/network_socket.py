"""Network socket (RJ45 / RJ11 female): three different objects.
a  Wall plate — a cream wall plate with two sockets (network above, phone below), two screws, a little printed tab.
b  Floor box — a brass floor outlet with its hinged lid flipped open, two sockets set in it, the floorboards around.
c  Patch panel — a strip of black keystone sockets with white number labels, a yellow cable clicked into one of them.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, shade, f
from .devkit import screw, label_lines
from .network_card import port

TITLES = {"a": "Wall plate", "b": "Floor box", "c": "Patch panel"}
CREAM = "#efe8d6"
BRASS = "#c8a050"


def a() -> str:
    ic = Icon()
    ic.contact(128, 232, 70, 6, 0.4)
    X, Y, W, H = 58, 16, 140, 212
    ic.solid(rrect(X, Y, W, H, 14), ic.lin([(0, shade(CREAM, 0.4)), (0.5, CREAM), (1, shade(CREAM, -0.2))], X, Y, X + W, Y + H), "#4a4030", 1.4)
    ic.path(rrect(X + 6, Y + 6, W - 12, H - 12, 10), stroke=shade(CREAM, -0.15), sw=1.2)
    screw(ic, 128, Y + 22, 5.5, "#e8e0cc")
    screw(ic, 128, Y + H - 22, 5.5, "#e8e0cc")
    port(ic, 96, 64, 64, 48)
    ic.solid(rrect(102, 132, 52, 42, 2), ic.lin([(0, "#f4f5f7"), (1, "#8f949b")], 0, 132, 0, 174), "#1d1f22", 1)
    ic.path("M108 138H148V164H133V170H123V164H108Z", fill="#0b0c0e")
    for k in range(4):
        ic.path(rrect(115 + k * 7.4, 140, 4.4, 6, 0.6), fill="#e0b44a")
    for y in (118, 180):
        ic.path(rrect(108, y, 40, 9, 2), fill="#fff")
        label_lines(ic, 112, y + 3, [20], 0, 2.4, "#5a5040")
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 220, 112, 6, 0.3)
    # floorboards
    for k in range(5):
        y = 120 + k * 22
        ic.path(poly([(16 - k * 3, y), (240 + k * 3, y), (242 + k * 3, y + 21), (14 - k * 3, y + 21)]), fill=shade("#9a6a3e", -0.1 * (k % 2)))
        ic.path(f"M{14 - k * 3} {y + 21}H{242 + k * 3}", stroke="#4a2a12", sw=1.2)
    # open lid standing up at the back
    ic.solid(poly([(62, 24), (194, 24), (204, 118), (52, 118)]), ic.lin([(0, shade(BRASS, 0.4)), (1, shade(BRASS, -0.4))], 0, 24, 0, 118), "#3a2a08", 1.4)
    ic.path(poly([(72, 34), (184, 34), (192, 108), (64, 108)]), stroke=shade(BRASS, -0.3), sw=1.4)
    # the box: brass rim in perspective, dark inside with two sockets
    ic.solid(poly([(40, 118), (216, 118), (232, 206), (24, 206)]), ic.lin([(0, shade(BRASS, 0.5)), (1, shade(BRASS, -0.3))], 0, 118, 0, 206), "#3a2a08", 1.4)
    ic.path(poly([(54, 128), (202, 128), (214, 196), (42, 196)]), fill=ic.lin([(0, "#121315"), (1, "#2a2c30")], 0, 128, 0, 196))
    port(ic, 70, 146, 50, 38)
    port(ic, 136, 146, 50, 38)
    for (sx, sy) in ((48, 124), (208, 124), (36, 200), (220, 200)):
        ic.path(circle(sx, sy, 3), fill=shade(BRASS, -0.5))
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 200, 124, 6, 0.5)
    X, Y, W, H = 4, 74, 248, 92
    ic.solid(rrect(X, Y, W, H, 4), ic.lin([(0, "#4a4d52"), (1, "#16171a")], 0, Y, 0, Y + H), "#000", 1.4)
    for x in (X + 8, X + W - 8):
        ic.path(rrect(x - 4, Y + 14, 8, 16, 4), fill="#050506")
        ic.path(rrect(x - 4, Y + 62, 8, 16, 4), fill="#050506")
    ic.path(f"M{X + 4} {Y + 1.4}H{X + W - 4}", stroke="#8a8f96", sw=1)
    for k in range(6):
        x = X + 24 + k * 36
        ic.path(rrect(x, Y + 12, 30, 14, 2), fill="#f2f2ee")
        ic.path(rrect(x + 8, Y + 17, 14, 4, 2), fill="#3a3d42")
        ic.solid(rrect(x, Y + 34, 30, 44, 3), "#0b0c0e", "#000", 1)
        port(ic, x + 3, Y + 42, 24, 22)
    # the yellow cable in socket 3
    x = X + 24 + 2 * 36
    ic.path(f"M{x + 15} {Y + 88}C{x + 15} 210 {x + 50} 220 {x + 70} 250", stroke="#000", sw=11)
    ic.path(f"M{x + 15} {Y + 88}C{x + 15} 210 {x + 50} 220 {x + 70} 250", stroke="#f2c14a", sw=8)
    ic.solid(rrect(x + 2, Y + 40, 26, 50, 4), ic.lin([(0, "#ffe08a"), (1, "#c8961e")], x, 0, x + 28, 0), "#3a2a04", 1.1)
    ic.path(rrect(x + 8, Y + 48, 14, 8, 2), fill="#8a6410")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
