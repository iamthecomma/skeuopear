"""Gamepad: three different objects (the games folder already has an arcade joystick).
a  Console controller — a graphite pad with two grips: a cross pad, two thumbsticks and four coloured face buttons.
b  Retro flat pad — a cream rectangle with a brown face plate, a black cross pad, two small grey keys and two teal buttons, a cord.
c  Racing wheel — a leather-rimmed steering wheel with a brushed centre hub, two paddles behind and stitched grips.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse

TITLES = {"a": "Console controller", "b": "Retro flat pad", "c": "Racing wheel"}
CREAM = "#ece2c8"
TEAL = "#2aa8a0"


def cross(ic: Icon, cx, cy, s, t, fill, rim="#000"):
    h = t / 2
    d = (f"M{f(cx - h)} {f(cy - s)}H{f(cx + h)}V{f(cy - h)}H{f(cx + s)}V{f(cy + h)}H{f(cx + h)}V{f(cy + s)}H{f(cx - h)}V{f(cy + h)}"
         f"H{f(cx - s)}V{f(cy - h)}H{f(cx - h)}Z")
    ic.solid(d, fill, rim, 1)


def stick(ic: Icon, cx, cy, r):
    ic.path(circle(cx, cy, r + 4), fill="#0b0c0e")
    ic.solid(circle(cx, cy, r), ic.rad([(0, "#6a6f76"), (1, "#1d1f22")], cx - r * 0.3, cy - r * 0.4, r * 1.3), "#000", 1)
    ic.path(circle(cx, cy, r * 0.62), fill=ic.rad([(0, "#2a2c30"), (1, "#4a4d52")], cx, cy, r * 0.62))
    for k in range(10):
        a = math.radians(k * 36)
        ic.path(circle(cx + r * 0.8 * math.cos(a), cy + r * 0.8 * math.sin(a), 0.9), fill="#2a2c30")


def a() -> str:
    ic = Icon()
    ic.contact(128, 214, 108, 8, 0.6)
    body = ("M66 64H190Q228 64 240 112L250 172Q256 210 226 214Q206 216 192 192L178 168H78L64 192Q50 216 30 214Q0 210 6 172L16 112Q28 64 66 64Z")
    ic.solid(body, ic.lin([(0, "#6a6f76"), (0.35, "#3a3d42"), (1, "#121315")], 0, 64, 0, 214), "#000", 1.4)
    ic.path("M70 66.6H186", stroke="#b3b8be", sw=1.2)
    # shoulder buttons peeking over the top
    for x in (42, 172):
        ic.solid(rrect(x, 54, 42, 16, 8), ic.lin([(0, "#5a5f66"), (1, "#1d1f22")], 0, 54, 0, 70), "#000", 1.1)
    cross(ic, 66, 112, 20, 13, ic.lin([(0, "#4a4d52"), (1, "#16171a")], 0, 92, 0, 132))
    for (dx, dy, col) in ((0, -16, "#e8743a"), (16, 0, "#2aa8a0"), (-16, 0, "#2aa8a0"), (0, 16, "#e8743a")):
        cx, cy = 190 + dx, 112 + dy
        ic.path(circle(cx, cy, 10), fill="#0b0c0e")
        ic.solid(circle(cx, cy, 8), ic.rad([(0, shade(col, 0.5)), (1, shade(col, -0.3))], cx - 2, cy - 3, 10), "#000", 0.8)
    stick(ic, 98, 152, 16)
    stick(ic, 158, 152, 16)
    for x in (112, 136):
        ic.path(rrect(x, 106, 10, 5, 2.5), fill="#0b0c0e")
    ic.path(circle(128, 132, 6), fill="#0b0c0e")
    ic.path(circle(128, 132, 4.4), fill="#58c8f2")
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 196, 114, 7, 0.55)
    # cord leaving the top
    ic.path("M128 72C128 40 170 40 176 14", stroke="#050506", sw=5, extra=' stroke-linecap="round"')
    ic.path("M128 72C128 40 170 40 176 14", stroke="#3a3d42", sw=2.6, extra=' stroke-linecap="round"')
    X, Y, W, H = 14, 70, 228, 116
    ic.solid(rrect(X, Y, W, H, 12), ic.lin([(0, shade(CREAM, 0.4)), (0.5, CREAM), (1, shade(CREAM, -0.3))], 0, Y, 0, Y + H), "#3a3020", 1.4)
    ic.path(f"M{X + 12} {Y + 1.6}H{X + W - 12}", stroke="#fff", sw=1.2)
    ic.path(rrect(X + 10, Y + 22, W - 20, H - 34, 6), fill=ic.lin([(0, "#6a4a2e"), (1, "#4a321e")], 0, Y + 22, 0, Y + H))
    ic.path(rrect(X + 10, Y + 22, W - 20, H - 34, 6), stroke="#2a1a0e", sw=1)
    cross(ic, 62, 136, 24, 14, ic.lin([(0, "#3a3d42"), (1, "#0d0e10")], 0, 112, 0, 160))
    ic.path(circle(62, 136, 4), fill="#2a2c30")
    for x in (106, 132):
        ic.path(rrect(x - 1, 140, 20, 10, 5), fill="#2a1a0e")
        ic.solid(rrect(x, 141, 18, 7, 3.5), ic.lin([(0, "#c9ccd1"), (1, "#7b8087")], 0, 141, 0, 148), "#1d1f22", 0.8)
    for cx in (176, 208):
        ic.path(circle(cx, 140, 15), fill=shade(CREAM, -0.1))
        ic.solid(circle(cx, 140, 11), ic.rad([(0, shade(TEAL, 0.5)), (1, shade(TEAL, -0.35))], cx - 3, 136, 14), "#06302c", 1)
    ic.path(rrect(108, 116, 40, 6, 3), fill="#c86a2a")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 92, 7, 0.55)
    cx, cy = 128, 124
    # paddles behind the wheel
    for s in (-1, 1):
        ic.solid(rrect(cx + s * 58 - 10, cy - 54, 20, 70, 8), ic.lin([(0, "#e3e6e9"), (1, "#6a6f76")], 0, cy - 54, 0, cy + 16), "#1d1f22", 1.1)
    # leather rim with stitched grips
    ic.solid(ring(cx, cy, 104, 82), ic.lin([(0, "#4a4d52"), (0.5, "#1d1f22"), (1, "#0b0c0e")], 0, cy - 104, 0, cy + 104), "#000", 1.4, extra=' fill-rule="evenodd"')
    ic.path(f"M{cx - 78} {cy - 62}A100 100 0 0 1 {cx + 10} {cy - 102}", stroke="#8a8f96", sw=1.4, op=0.6)
    for a0 in (150, 30 - 60):
        for k in range(10):
            a = math.radians(a0 + k * 6)
            ic.path(f"M{f(cx + 86 * math.cos(a))} {f(cy + 86 * math.sin(a))}L{f(cx + 100 * math.cos(a))} {f(cy + 100 * math.sin(a))}", stroke="#c8402e", sw=1.2)
    ic.path(f"M{cx - 8} {cy - 104}H{cx + 8}V{cy - 82}H{cx - 8}Z", fill="#e2483c")
    # spokes and hub
    for d in ("M{0} {1}L{2} {3}".format(cx - 84, cy - 6, cx - 30, cy - 14), "M{0} {1}L{2} {3}".format(cx + 84, cy - 6, cx + 30, cy - 14), "M{0} {1}L{0} {2}".format(cx, cy + 30, cy + 84)):
        ic.path(d, stroke="#000", sw=24)
        ic.path(d, stroke=ic.lin([(0, "#c3c7cc"), (1, "#5a5f66")], 0, cy - 20, 0, cy + 84), sw=21)
    ic.solid(rrect(cx - 40, cy - 34, 80, 66, 18), ic.lin([(0, "#f4f5f7"), (0.5, "#b3b8be"), (1, "#5a5f66")], 0, cy - 34, 0, cy + 32), "#1d1f22", 1.3)
    for k in range(10):
        ic.path(f"M{cx - 34} {cy - 26 + k * 5.6}H{cx + 34}", stroke="#d9dce0", sw=0.8, op=0.8)
    for (bx, by, col) in ((cx - 22, cy + 14, "#3fbf5a"), (cx + 22, cy + 14, "#e2483c")):
        ic.solid(circle(bx, by, 6), ic.rad([(0, shade(col, 0.5)), (1, col)], bx - 2, by - 2, 7), "#000", 0.9)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
