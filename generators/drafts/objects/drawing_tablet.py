"""Drawing tablet: three different objects.
a  Pen tablet — a black pad with its drawing area marked by corner ticks, a column of shortcut keys, the pen lying across it.
b  CAD digitizer — a large cream tablet printed with a fine grid, a crosshair puck with four buttons resting on it, its cord.
c  Pen display — a screen tablet propped on a folding stand, a bright brush stroke under the pen as it draws.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, shade, f
from .shapes import ellipse

TITLES = {"a": "Pen tablet", "b": "CAD digitizer", "c": "Pen display"}
CREAM = "#e8e0c8"


def pen(ic: Icon, x, y, ang, length=150, body=("#3a3d42", "#121315"), grip="#5a5f66"):
    with ic.group(transform=f"rotate({ang} {x} {y})"):
        ic.solid(poly([(x, y), (x + 20, y - 6), (x + 20, y + 6)]), ic.lin([(0, "#c9ccd1"), (1, "#5a5f66")], 0, y - 6, 0, y + 6), "#1d1f22", 1)
        ic.solid(rrect(x + 18, y - 7, length, 14, 7), ic.lin([(0, body[0]), (1, body[1])], 0, y - 7, 0, y + 7), "#000", 1.1)
        ic.path(rrect(x + 30, y - 7, 40, 14, 4), fill=grip)
        for k in range(8):
            ic.path(f"M{x + 34 + k * 4.6} {y - 6}V{y + 6}", stroke=shade(grip, -0.35), sw=1)
        ic.path(rrect(x + 76, y - 8.5, 14, 4, 2), fill="#8f949b")
        ic.path(f"M{x + 80} {y - 4}H{x + length + 12}", stroke="#fff", sw=1, op=0.35)


def a() -> str:
    ic = Icon()
    ic.contact(128, 214, 116, 7, 0.55)
    X, Y, W, H = 12, 52, 232, 156
    ic.solid(rrect(X, Y, W, H, 16), ic.lin([(0, "#3a3d42"), (0.4, "#1d1f22"), (1, "#0b0c0e")], 0, Y, 0, Y + H), "#000", 1.4)
    ic.path(f"M{X + 16} {Y + 1.6}H{X + W - 16}", stroke="#8a8f96", sw=1.1)
    ic.path(rrect(X + 52, Y + 18, W - 70, H - 36, 4), fill="#16171a")
    for (cx, cy, sx, sy) in ((X + 52, Y + 18, 1, 1), (X + W - 18, Y + 18, -1, 1), (X + 52, Y + H - 18, 1, -1), (X + W - 18, Y + H - 18, -1, -1)):
        ic.path(f"M{cx} {cy + sy * 14}V{cy}H{cx + sx * 14}", stroke="#8a8f96", sw=2)
    for k in range(4):
        ic.solid(rrect(X + 14, Y + 22 + k * 30, 26, 22, 5), ic.lin([(0, "#4a4d52"), (1, "#2a2c30")], 0, Y + 22 + k * 30, 0, Y + 44 + k * 30), "#000", 1)
    ic.path(rrect(X + W / 2 + 4, Y + 6, 30, 4, 2), fill="#58c8f2")
    pen(ic, 92, 168, -24)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 220, 118, 7, 0.55)
    ic.solid(poly([(28, 40), (228, 40), (250, 210), (6, 210)]), ic.lin([(0, shade(CREAM, 0.3)), (1, shade(CREAM, -0.25))], 0, 40, 0, 210), "#3a3020", 1.4)
    ic.solid(poly([(6, 210), (250, 210), (248, 220), (8, 220)]), shade(CREAM, -0.4), "#3a3020", 1)
    ic.path(poly([(42, 54), (214, 54), (230, 196), (26, 196)]), fill=shade(CREAM, 0.15))
    for k in range(11):
        t = k / 10
        y = 54 + 142 * t
        xl, xr = 42 - 16 * t, 214 + 16 * t
        ic.path(f"M{f(xl)} {f(y)}H{f(xr)}", stroke="#b8c8d8", sw=1)
    for k in range(13):
        t = k / 12
        ic.path(f"M{f(42 + 172 * t)} 54L{f(26 + 204 * t)} 196", stroke="#b8c8d8", sw=1)
    # cord and the puck
    ic.path("M150 140C190 120 210 70 236 30", stroke="#3a3020", sw=4.4, extra=' stroke-linecap="round"')
    ic.path("M150 140C190 120 210 70 236 30", stroke="#8a8070", sw=2.2, extra=' stroke-linecap="round"')
    ic.solid("M92 112H152Q164 112 164 124V168Q164 186 146 186H98Q80 186 80 168V124Q80 112 92 112Z", ic.lin([(0, "#5a5f66"), (1, "#1d1f22")], 0, 112, 0, 186), "#000", 1.3)
    for k in range(4):
        ic.solid(rrect(88 + k * 18, 118, 14, 10, 3), ("#f2c14a", "#f4f5f7", "#3b8ed8", "#3fbf5a")[k], "#000", 0.8)
    ic.path(circle(122, 158, 20), fill=ic.rad([(0, "#e8f6ff", 0.9), (1, "#9ac8e8", 0.7)], 116, 152, 24))
    ic.path(circle(122, 158, 20), stroke="#0b0c0e", sw=1.6)
    ic.path("M104 158H140M122 140V176", stroke="#c8281e", sw=1.2)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 110, 7, 0.55)
    # folding stand behind
    ic.solid(poly([(150, 100), (166, 100), (214, 224), (196, 224)]), ic.lin([(0, "#8f949b"), (1, "#3a3d42")], 0, 100, 0, 224), "#1d1f22", 1.1)
    with ic.group(transform="rotate(-14 128 150)"):
        X, Y, W, H = 22, 70, 212, 150
        ic.solid(rrect(X, Y, W, H, 14), ic.lin([(0, "#3a3d42"), (1, "#0b0c0e")], 0, Y, 0, Y + H), "#000", 1.4)
        ic.path(rrect(X + 12, Y + 12, W - 24, H - 24, 3), fill=ic.lin([(0, "#fdf8ec"), (1, "#efe6d0")], 0, Y, 0, Y + H))
        # a broad brush stroke in two colours that ends under the pen tip
        ic.path(f"M{X + 30} {Y + 104}C{X + 70} {Y + 50} {X + 110} {Y + 120} {X + 150} {Y + 60}", stroke="#2a7ab8", sw=14, extra=' stroke-linecap="round"')
        ic.path(f"M{X + 30} {Y + 104}C{X + 70} {Y + 50} {X + 110} {Y + 120} {X + 150} {Y + 60}", stroke="#58c8f2", sw=6, extra=' stroke-linecap="round"')
        ic.path(f"M{X + 40} {Y + 40}C{X + 60} {Y + 30} {X + 80} {Y + 46} {X + 96} {Y + 34}", stroke="#e8743a", sw=8, extra=' stroke-linecap="round"')
        pen(ic, X + 150, Y + 60, -50, 120, body=("#f4f5f7", "#9aa0a7"), grip="#3a3d42")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
