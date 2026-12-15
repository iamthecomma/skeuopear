"""Dialog password: three different objects that ask for a secret (a keys/signs, b objects, c lights, like the other dialogs).
a  Brass key — a big old key with an ornate bow and a cut bit, lying on a slant, a small paper tag tied to it.
b  Combination padlock — a steel padlock with a black numbered dial on its face, the shackle shut.
c  Door keypad — a lit entry keypad on a wall: a small green screen with four stars, glowing keys, a red lamp waiting.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from .devkit import lamp
from . import letters as L

TITLES = {"a": "Brass key", "b": "Combination padlock", "c": "Door keypad"}
BRASS = "#d8a83a"


def a() -> str:
    ic = Icon()
    ic.contact(128, 222, 100, 7, 0.5)
    g = ic.lin([(0, shade(BRASS, 0.5)), (0.5, BRASS), (1, shade(BRASS, -0.45))], 0, 100, 0, 150)
    with ic.group(transform="rotate(-30 128 128)"):
        # bow: a ring with three lobes
        for (dx, dy) in ((-14, 0), (0, -14), (0, 14)):
            ic.solid(circle(58 + dx, 128 + dy, 18), g, "#3a2604", 1.3)
        ic.solid(circle(58, 128, 24), g, "#3a2604", 1.3)
        ic.path(circle(58, 128, 10), fill="#1a1206")
        ic.path(ring(58, 128, 10, 8.6), fill=shade(BRASS, -0.5), extra=' fill-rule="evenodd"')
        # collar, shank, bit
        ic.solid(rrect(80, 118, 16, 20, 3), g, "#3a2604", 1.2)
        ic.solid(rrect(94, 122, 130, 12, 6), ic.lin([(0, shade(BRASS, 0.5)), (0.45, BRASS), (1, shade(BRASS, -0.5))], 0, 122, 0, 134), "#3a2604", 1.2)
        ic.solid("M192 130H222V172H214V160H206V170H198V160H192Z", g, "#3a2604", 1.2)
        ic.path("M100 124.4H218", stroke="#fff2c8", sw=1.2)
        ic.path("M44 112A22 22 0 0 1 62 106", stroke="#fff", sw=2.4, op=0.6, extra=' stroke-linecap="round"')
    # the tag on its string, hanging below the shank
    ic.path("M72 178C84 200 104 208 122 206", stroke="#8a7050", sw=1.8)
    with ic.group(transform="rotate(-6 146 206)"):
        ic.solid(poly([(128, 190), (176, 190), (176, 222), (128, 222), (120, 206)]), ic.lin([(0, "#f4ecd8"), (1, "#d8ccb0")], 0, 190, 0, 222), "#6b5a3a", 0.9)
        ic.path(circle(130, 206, 3), fill="#6b5a3a")
        for k in range(4):
            ic.path(circle(142 + k * 9, 206, 2.8), fill="#2a2a34")
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 82, 7, 0.6)
    # shackle
    ic.path("M84 112V76A44 44 0 0 1 172 76V112", stroke="#1d1f22", sw=26)
    ic.path("M84 112V76A44 44 0 0 1 172 76V112", stroke=ic.lin([(0, "#6a6f76"), (0.3, "#f4f5f7"), (0.7, "#9aa0a7"), (1, "#5a5f66")], 72, 0, 184, 0), sw=22)
    # body
    X, Y, W, H = 44, 104, 168, 124
    ic.solid(rrect(X, Y, W, H, 16), ic.lin([(0, "#e3e6e9"), (0.5, "#9aa0a7"), (1, "#4a4f55")], X, Y, X + W, Y + H), "#1d1f22", 1.4)
    ic.path(f"M{X + 16} {Y + 1.6}H{X + W - 16}", stroke="#fff", sw=1.2)
    # dial with numbers drawn as paths
    cx, cy, R = 128, 166, 48
    ic.solid(circle(cx, cy, R), ic.rad([(0, "#4a4d52"), (1, "#0b0c0e")], cx - 14, cy - 16, R * 1.3), "#000", 1.3)
    for k in range(40):
        a = math.radians(-90 + k * 9)
        r0 = R - (8 if k % 5 == 0 else 5)
        ic.path(f"M{f(cx + r0 * math.cos(a))} {f(cy + r0 * math.sin(a))}L{f(cx + (R - 2) * math.cos(a))} {f(cy + (R - 2) * math.sin(a))}", stroke="#e3e6e9", sw=1.1)
    for k, num in enumerate(("0", "10", "20", "30")):
        a = math.radians(-90 + k * 90)
        ic.add(L.paths(num, cx + (R - 20) * math.cos(a), cy + (R - 20) * math.sin(a), 9, "#e3e6e9"))
    ic.solid(circle(cx, cy, 14), ic.rad([(0, "#f4f5f7"), (1, "#6a6f76")], cx - 4, cy - 4, 16), "#000", 1)
    ic.path(poly([(cx - 5, Y - 4 + 14), (cx + 5, Y - 4 + 14), (cx, Y + 18)]), fill="#d8352a")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 70, 6, 0.4)
    X, Y, W, H = 58, 12, 140, 216
    ic.path(circle(128, 120, 120), fill=ic.rad([(0, "#58c8f2", 0.25), (1, "#58c8f2", 0)], 128, 120, 120))
    ic.solid(rrect(X, Y, W, H, 18), ic.lin([(0, "#4a4d52"), (0.3, "#2a2c30"), (1, "#0d0e10")], X, Y, X + W, Y + H), "#000", 1.4)
    ic.path(f"M{X + 18} {Y + 1.6}H{X + W - 18}", stroke="#8a8f96", sw=1.1)
    # screen with four stars
    ic.solid(rrect(X + 18, Y + 18, W - 36, 34, 4), "#0b0c0e", "#000", 1)
    ic.path(rrect(X + 22, Y + 22, W - 44, 26, 2), fill=ic.lin([(0, "#3a6a3a"), (1, "#1a3a1a")], 0, Y + 22, 0, Y + 48))
    from .emblems import mark
    for k in range(4):
        for d, rule in mark("star", X + 42 + k * 19, Y + 35, 9):
            ic.path(d, fill="#9af2a0", extra=f' fill-rule="{rule}"')
    # lit keys
    for r in range(4):
        for c_ in range(3):
            kx, ky = X + 22 + c_ * 34, Y + 66 + r * 32
            ic.path(rrect(kx, ky, 28, 26, 6), fill="#0b0c0e")
            ic.path(rrect(kx + 1, ky + 1, 26, 23, 5), fill=ic.lin([(0, "#3a3d42"), (1, "#1d1f22")], 0, ky, 0, ky + 24))
            ic.path(rrect(kx + 1, ky + 1, 26, 23, 5), stroke="#58c8f2", sw=1.2, op=0.8)
            n = r * 3 + c_ + 1
            ch = str(n) if n <= 9 else ("*" if n == 10 else ("0" if n == 11 else "#"))
            if ch.isdigit():
                ic.add(L.paths(ch, kx + 14, ky + 12.5, 11, "#bfeaff"))
            else:
                ic.path(circle(kx + 14, ky + 12.5, 3), fill="#bfeaff")
    lamp(ic, X + W - 26, Y + H - 14, 3.4, "#f2574a")
    lamp(ic, X + 26, Y + H - 14, 3.4, "#1f3a28")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
