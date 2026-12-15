"""System monitor sensor widget (core usage, memory usage, sensors): three different objects.
a  Bar meters — a small black instrument with four lit bar graphs side by side, one per core, green rising to amber and red.
b  Oscilloscope — a bench scope: a round green screen with a bright trace and graticule, knobs and a probe socket beside it.
c  Rev counter — a car tachometer: a black dial with a red zone, white numerals drawn as paths and an orange needle.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from .devkit import lamp, screw
from . import letters as L

TITLES = {"a": "Bar meters", "b": "Oscilloscope", "c": "Rev counter"}


def a() -> str:
    ic = Icon()
    ic.contact(128, 222, 104, 7, 0.6)
    X, Y, W, H = 26, 24, 204, 192
    ic.solid(rrect(X, Y, W, H, 14), ic.lin([(0, "#4a4d52"), (0.3, "#2a2c30"), (1, "#0d0e10")], 0, Y, 0, Y + H), "#000", 1.4)
    ic.path(f"M{X + 14} {Y + 1.6}H{X + W - 14}", stroke="#8a8f96", sw=1.1)
    ic.path(rrect(X + 14, Y + 14, W - 28, H - 48, 6), fill="#050506")
    levels = (9, 6, 12, 4)
    for c in range(4):
        x = X + 26 + c * 44
        for k in range(13):
            y = Y + H - 50 - k * 10.4
            col = "#5fe07a" if k < 8 else ("#f2c14a" if k < 11 else "#f2574a")
            on = k < levels[c]
            ic.path(rrect(x, y, 32, 7.6, 1.6), fill=col if on else shade(col, -0.78))
            if on:
                ic.path(rrect(x + 2, y + 1, 28, 2, 1), fill="#fff", op=0.35)
    for c in range(4):
        x = X + 26 + c * 44
        ic.path(rrect(x + 4, Y + H - 26, 24, 8, 4), fill="#3a3d42")
        ic.add(L.paths(str(c + 1), x + 16, Y + H - 22, 6, "#c9ccd1"))
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 222, 116, 8, 0.6)
    X, Y, W, H = 12, 40, 232, 172
    ic.solid(rrect(X, Y, W, H, 10), ic.lin([(0, "#d9d4c4"), (0.5, "#b8b2a0"), (1, "#7a7464")], 0, Y, 0, Y + H), "#2a2820", 1.4)
    ic.path(f"M{X + 10} {Y + 1.6}H{X + W - 10}", stroke="#f4f0e4", sw=1.2)
    # round screen in its black bezel
    cx, cy, R = X + 82, Y + 84, 66
    ic.solid(circle(cx, cy, R + 6), ic.lin([(0, "#3a3d42"), (1, "#0b0c0e")], 0, cy - R, 0, cy + R), "#000", 1.2)
    ic.path(circle(cx, cy, R), fill=ic.rad([(0, "#1a4a2a"), (1, "#05140a")], cx, cy, R))
    for k in range(-4, 5):
        ic.path(f"M{f(cx + k * 13)} {f(cy - R + 8)}V{f(cy + R - 8)}", stroke="#2a6a3a", sw=0.8)
        ic.path(f"M{f(cx - R + 8)} {f(cy + k * 13)}H{f(cx + R - 8)}", stroke="#2a6a3a", sw=0.8)
    pts = []
    for k in range(61):
        x = cx - 56 + k * 112 / 60
        y = cy - 26 * math.sin(k / 60 * math.pi * 4) * math.exp(-k / 60 * 1.2)
        pts.append(f"{f(x)} {f(y)}")
    d = "M" + " L".join(pts)
    ic.path(d, stroke="#5aff8a", sw=6, op=0.25, extra=' stroke-linejoin="round"')
    ic.path(d, stroke="#c8ffd8", sw=2, extra=' stroke-linejoin="round"')
    ic.path(f"M{cx - 44} {cy - 44}A62 62 0 0 1 {cx - 4} {cy - 60}", stroke="#fff", sw=4, op=0.3, extra=' stroke-linecap="round"')
    # knobs and sockets
    for k, (kx, ky, r) in enumerate(((X + 182, Y + 40, 16), (X + 182, Y + 92, 12), (X + 214, Y + 92, 10))):
        ic.solid(circle(kx, ky, r), ic.lin([(0, "#5a5f66"), (1, "#121315")], 0, ky - r, 0, ky + r), "#000", 1.1)
        ic.path(f"M{kx} {ky}L{f(kx + (r - 3) * math.cos(-1.1 - k))} {f(ky + (r - 3) * math.sin(-1.1 - k))}", stroke="#f2f2ee", sw=1.8, extra=' stroke-linecap="round"')
    for k, col in enumerate(("#d8352a", "#2a2c30")):
        sx = X + 176 + k * 34
        ic.solid(circle(sx, Y + 140, 10), ic.lin([(0, "#e0b44a"), (1, "#8a6414")], 0, Y + 130, 0, Y + 150), "#2a1a04", 1)
        ic.path(circle(sx, Y + 140, 5), fill=col)
    lamp(ic, X + 22, Y + H - 16, 2.6, "#5fe07a")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 90, 7, 0.55)
    cx, cy, R = 128, 124, 106
    ic.solid(circle(cx, cy, R), ic.lin([(0, "#f4f5f7"), (0.5, "#9aa0a7"), (1, "#3a3d42")], cx - R, cy - R, cx + R, cy + R), "#0b0c0e", 1.4)
    ic.path(circle(cx, cy, R - 8), fill=ic.rad([(0, "#2a2c30"), (1, "#0b0c0e")], cx, cy - 20, R))
    a0, a1 = 135, 405
    # red zone at the top end
    ic.path(f"M{f(cx + (R - 16) * math.cos(math.radians(355)))} {f(cy + (R - 16) * math.sin(math.radians(355)))}A{R - 16} {R - 16} 0 0 1 {f(cx + (R - 16) * math.cos(math.radians(405)))} {f(cy + (R - 16) * math.sin(math.radians(405)))}",
            stroke="#d8352a", sw=10)
    for k in range(41):
        a = math.radians(a0 + k * (a1 - a0) / 40)
        big = k % 5 == 0
        r0 = R - (26 if big else 20)
        ic.path(f"M{f(cx + r0 * math.cos(a))} {f(cy + r0 * math.sin(a))}L{f(cx + (R - 12) * math.cos(a))} {f(cy + (R - 12) * math.sin(a))}",
                stroke="#f4f5f7", sw=2.4 if big else 1.2)
    for k in range(9):
        a = math.radians(a0 + k * (a1 - a0) / 8)
        ic.add(L.paths(str(k), cx + (R - 42) * math.cos(a), cy + (R - 42) * math.sin(a), 15, "#f4f5f7"))
    # needle
    na = math.radians(a0 + 0.62 * (a1 - a0))
    ic.path(poly([(cx + (R - 18) * math.cos(na), cy + (R - 18) * math.sin(na)), (cx + 5 * math.cos(na + 1.57), cy + 5 * math.sin(na + 1.57)),
                  (cx - 22 * math.cos(na), cy - 22 * math.sin(na)), (cx + 5 * math.cos(na - 1.57), cy + 5 * math.sin(na - 1.57))]), fill="#ff7a1e")
    ic.solid(circle(cx, cy, 14), ic.rad([(0, "#6a6f76"), (1, "#0b0c0e")], cx - 4, cy - 4, 16), "#000", 1)
    ic.path(rrect(cx - 18, cy + 40, 36, 14, 3), fill="#050506")
    ic.add(L.paths("RPM", cx, cy + 47, 8, "#8a8f96"))
    ic.path(f"M{cx - 76} {cy - 56}A94 94 0 0 1 {cx - 10} {cy - 92}", stroke="#fff", sw=4, op=0.3, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
