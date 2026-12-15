"""Security level (high / medium / low): one idea per letter, so the three levels of a letter form a set.
a  Shield badge — an enamel heraldic shield in a steel rim: green with three gold chevrons (high), amber with two silver ones, red with one gold (low).
b  Door — an arched oak door in a stone frame: three iron bolts shot (high), one bolt (medium), standing ajar with light spilling out (low).
c  Lamp bar — a brass plate with three signal lamps: three lit green (high), two lit amber (medium), one lit red (low).
Modules security_high / security_medium / security_low call this with their level.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse, round_poly
from .devkit import screw

LEVEL = {"high": (3, "#2f9a44"), "medium": (2, "#e8a01e"), "low": (1, "#d0342c")}
OAK = "#8a5a2e"
STONE = "#9a948a"
GOLD = "#f2c14a"


def shield(ic: Icon, level: str):
    n, col = LEVEL[level]
    ic.contact(128, 232, 70, 7, 0.55)
    d = "M128 14C160 30 196 32 222 28V112C222 170 180 208 128 232C76 208 34 170 34 112V28C60 32 96 30 128 14Z"
    ic.solid(d, ic.lin([(0, "#f5f6f7"), (0.5, "#b4b9bf"), (1, "#5a5f66")], 34, 14, 222, 232), "#1d1f22", 1.5)
    inner = "M128 28C156 42 186 44 208 42V112C208 162 172 194 128 216C84 194 48 162 48 112V42C70 44 100 42 128 28Z"
    ic.path(inner, fill=shade(col, -0.6))
    ic.path(inner, fill=ic.rad([(0, shade(col, 0.35)), (0.6, col), (1, shade(col, -0.45))], 100, 70, 190), extra=' transform="translate(0 0.8)"')
    for k in range(n):
        y = 150 - k * 40
        v = poly([(64, y + 22), (128, y - 16), (192, y + 22), (192, y + 44), (128, y + 6), (64, y + 44)])
        ic.path(v, fill=shade(col, -0.55), extra=' transform="translate(0 2.4)"')
        metal = [(0, "#ffffff"), (0.5, "#d9dce0"), (1, "#8f949b")] if level == "medium" else [(0, "#fff2b8"), (0.5, GOLD), (1, "#b8801e")]
        ic.solid(v, ic.lin(metal, 0, y - 16, 0, y + 44), "#5a3a04" if level != "medium" else "#5a3a10", 1)
    ic.path("M56 40C80 46 104 44 126 34", stroke="#fff", sw=3, op=0.5, extra=' stroke-linecap="round"')
    return ic.svg()


def door(ic: Icon, level: str):
    n, col = LEVEL[level]
    ic.contact(128, 232, 100, 6, 0.55)
    # stone frame: an arch of blocks
    ic.solid("M36 232V96A92 92 0 0 1 220 96V232Z", ic.lin([(0, shade(STONE, 0.3)), (1, shade(STONE, -0.35))], 0, 4, 0, 232), "#2a2824", 1.4)
    for k in range(9):
        import math
        a = math.radians(180 + k * 22.5)
        x0, y0 = 128 + 92 * math.cos(a), 96 + 92 * math.sin(a)
        x1, y1 = 128 + 70 * math.cos(a), 96 + 70 * math.sin(a)
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke=shade(STONE, -0.45), sw=1.6)
    for y in (130, 170, 210):
        ic.path(f"M36 {y}H58M198 {y}H220", stroke=shade(STONE, -0.45), sw=1.6)
    # the opening, dark (or lit when the door stands ajar)
    open_ = level == "low"
    ic.path("M58 232V96A70 70 0 0 1 198 96V232Z", fill=ic.lin([(0, "#fff2c0"), (1, "#f2b84a")], 0, 30, 0, 232) if open_ else "#1a1208")
    if open_:
        ic.path(poly([(150, 232), (198, 232), (250, 256), (176, 256)]), fill="#ffe8a0", op=0.35)
        leaf = "M58 232V96A70 70 0 0 1 108 30L150 50V246Z"
    else:
        leaf = "M58 232V96A70 70 0 0 1 198 96V232Z"
    ic.path(leaf, fill=ic.lin([(0, shade(OAK, 0.3)), (1, shade(OAK, -0.35))], 58, 0, 198, 0))
    xr = 150 if open_ else 198
    for k in range(1, 5):
        x = 58 + (xr - 58) * k / 5
        ic.path(f"M{f(x)} 40V{240 if open_ else 232}", stroke=shade(OAK, -0.45), sw=1.6)
    ic.path(leaf, stroke="#1a0e04", sw=1.6)
    # iron straps, bolts, ring handle
    for y in (90, 196):
        ic.path(rrect(60, y, xr - 64, 9, 2), fill="#2a2c30")
        for x in (70, xr - 16):
            ic.path(circle(x, y + 4.5, 2.4), fill="#8f949b")
    for k in range(0 if open_ else n):
        y = 118 + k * 26
        ic.solid(rrect(150, y, 52, 10, 3), ic.lin([(0, "#8f949b"), (1, "#2a2c30")], 0, y, 0, y + 10), "#0b0c0e", 1)
        ic.solid(rrect(160, y - 4, 10, 18, 2), "#3a3d42", "#0b0c0e", 0.9)
    ic.path(ring(84 if open_ else 96, 150, 10, 7), fill="#3a3d42", extra=' fill-rule="evenodd"')
    return ic.svg()


def lamps(ic: Icon, level: str):
    n, col = LEVEL[level]
    ic.contact(128, 196, 116, 7, 0.55)
    X, Y, W, H = 10, 70, 236, 116
    ic.solid(rrect(X, Y, W, H, 20), ic.lin([(0, "#f6d27a"), (0.5, "#d8a83a"), (1, "#8a6410")], 0, Y, 0, Y + H), "#3a2604", 1.4)
    ic.path(f"M{X + 20} {Y + 1.6}H{X + W - 20}", stroke="#fff6d8", sw=1.2)
    for (sx, sy) in ((X + 14, Y + 14), (X + W - 14, Y + 14), (X + 14, Y + H - 14), (X + W - 14, Y + H - 14)):
        screw(ic, sx, sy, 4, "#e8c870")
    for k in range(3):
        cx, cy, r = 54 + k * 74, Y + H / 2, 28
        lit = k < n
        if lit:
            ic.path(circle(cx, cy, r + 26), fill=ic.rad([(0, shade(col, 0.4), 0.55), (1, col, 0)], cx, cy, r + 26))
        ic.path(circle(cx, cy, r + 6), fill="#1d1f22")
        ic.path(ring(cx, cy, r + 5, r + 1), fill=ic.lin([(0, "#f4f5f7"), (1, "#5a5f66")], 0, cy - r, 0, cy + r), extra=' fill-rule="evenodd"')
        c = col if lit else shade(col, -0.7)
        ic.path(circle(cx, cy, r), fill=ic.rad([(0, shade(c, 0.75 if lit else 0.15)), (0.45, c), (1, shade(c, -0.5))], cx - 6, cy - 8, r * 1.2))
        for rr in (8, 15, 22):
            ic.path(circle(cx, cy, rr), stroke=shade(c, 0.25), sw=0.8, op=0.6)
        ic.path(ellipse(cx - 9, cy - 12, 9, 5), fill="#fff", op=0.6 if lit else 0.2)
    return ic.svg()


def make(level: str):
    titles = {"a": "Shield badge", "b": "Door", "c": "Lamp bar"}
    return titles, {"a": lambda: shield(Icon(), level), "b": lambda: door(Icon(), level), "c": lambda: lamps(Icon(), level)}
