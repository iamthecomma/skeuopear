"""Settings › Desktop Effects (preferences-desktop-effects): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with three sparkling stars.
b  Kaleidoscope — a brass-capped kaleidoscope tube, and floating beside its eyepiece the six-fold pattern you see inside.
c  Mirror ball — a disco ball of small square mirrors hanging from its chain, throwing coloured flecks of light.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f, polar
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Kaleidoscope", "c": "Mirror ball"}


def a() -> str:
    return T.tile(Icon(), T.sparkles)


def b() -> str:
    ic = Icon()
    ic.contact(110, 230, 100, 8, 0.5)
    # the view: a round disc with a six-fold pattern, top right
    vx, vy, vr = 168, 78, 72
    ic.solid(circle(vx, vy, vr), "#1a1030", "#000", 1.4)
    cols = ("#d8352a", "#f2c14a", "#3a9ad8", "#3fbf5a", "#c84ac0", "#f08a3a")
    def kite(r0, r1, rm, half, a0, col):
        p0 = polar(vx, vy, r0, a0); p1 = polar(vx, vy, rm, a0 - half); p2 = polar(vx, vy, r1, a0); p3 = polar(vx, vy, rm, a0 + half)
        ic.path(poly([p0, p1, p2, p3]), fill=col, stroke="#1a1030", sw=1)
    for k in range(6):
        kite(6, 52, 30, 18, k * 60, cols[0])
        kite(20, 66, 46, 12, k * 60 + 30, cols[2])
        kite(10, 34, 22, 9, k * 60 + 30, cols[1])
        kite(44, 68, 56, 7, k * 60, cols[3])
    ic.path(ring(vx, vy, vr, vr - 5), fill="#2a1a4a", extra=' fill-rule="evenodd"')
    # the tube: from bottom left up toward the view
    with ic.group(transform="rotate(-38 92 170)"):
        x0, x1, y0, y1 = 10, 176, 150, 190
        ic.solid(rrect(x0, y0, x1 - x0, y1 - y0, 6), ic.lin([(0, "#7a9ae8"), (0.3, "#3a4ab8"), (0.8, "#1a1a6a"), (1, "#0a0a3a")], 0, y0, 0, y1), "#05052a", 1.4)
        for k in range(7):  # paper wrap stars
            x = 34 + k * 20
            ic.path(circle(x, 162 + (k % 2) * 14, 2.6), fill="#f2c14a")
        for (x, w) in ((x0 - 4, 26), (x1 - 22, 26)):
            ic.solid(rrect(x, y0 - 4, w, y1 - y0 + 8, 5), ic.lin([(0, "#fff0b0"), (0.4, "#d8a838"), (1, "#6a4a0a")], 0, y0 - 4, 0, y1 + 4), "#3a2a04", 1.2)
            for k in range(4):
                ic.path(f"M{x + 4 + k * 6} {y0 - 2}V{y1 + 2}", stroke="#8a6410", sw=1, op=0.7)
        ic.path(f"M{x0 + 26} {y0 + 6}H{x1 - 26}", stroke="#c8d0ff", sw=2.4, op=0.6, extra=' stroke-linecap="round"')
        ic.solid(ellipse(x0 - 4, (y0 + y1) / 2, 5, 16), "#14100a", "#000", 1)
    return ic.svg()


def c() -> str:
    ic = Icon()
    cx, cy, R = 128, 138, 86
    # chain and cap
    for k in range(5):
        ic.path(ellipse(cx, 8 + k * 9, 3.4 if k % 2 else 2, 5), stroke="#8a8e96", sw=2.4)
    ic.solid(rrect(cx - 10, 46, 20, 10, 3), ic.lin([(0, "#fff"), (1, "#5a5f66")], cx - 10, 0, cx + 10, 0), "#14161a", 1)
    # flecks of light thrown around (behind the ball)
    flecks = ((22, 70, "#f2c14a"), (40, 200, "#58c8f2"), (226, 92, "#e88ac8"), (236, 196, "#f2c14a"), (20, 140, "#e88ac8"), (210, 34, "#58c8f2"), (54, 30, "#ffffff"))
    for (x, y, col) in flecks:
        ic.path(T._star4(x, y, 10), fill=col)
    # ball: grid of mirror tiles following the sphere (latitude rows x longitude columns)
    ic.path(circle(cx, cy, R + 1.6), fill="#14161a")
    rows, cols = 12, 14
    for i in range(rows):
        la0, la1 = -90 + i * 180 / rows, -90 + (i + 1) * 180 / rows
        for j in range(cols):
            lo0, lo1 = -90 + j * 180 / cols, -90 + (j + 1) * 180 / cols
            pts = []
            for (la, lo) in ((la0, lo0), (la0, lo1), (la1, lo1), (la1, lo0)):
                x = cx + R * math.cos(math.radians(la)) * math.sin(math.radians(lo))
                y = cy + R * math.sin(math.radians(la))
                pts.append((x, y))
            lam = (math.cos(math.radians((lo0 + lo1) / 2 + 30)) * math.cos(math.radians((la0 + la1) / 2 + 30)))
            v = max(0.0, min(1.0, 0.25 + 0.7 * lam + 0.15 * ((i * 7 + j * 3) % 5) / 4))
            g = int(60 + 190 * v)
            col = f"#{g:02x}{g:02x}{min(255, g + 12):02x}"
            if (i, j) in ((3, 4), (2, 5), (4, 3)):
                col = "#ffffff"
            elif (i * 5 + j * 3) % 17 == 0:
                col = "#9ad8f8"
            elif (i * 3 + j * 7) % 19 == 0:
                col = "#f8b8e0"
            ic.path(poly(pts), fill=col, stroke="#2a2c30", sw=0.9)
    ic.path(ring(cx, cy, R + 1.6, R - 0.6), fill="#14161a", extra=' fill-rule="evenodd"')
    ic.path(T._star4(cx - 36, cy - 42, 16, 0.2), fill="#ffffff")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
