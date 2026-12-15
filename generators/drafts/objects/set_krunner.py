"""Settings › KRunner (krunner): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a lightning bolt that runs.
b  Relay baton — an anodised aluminium relay baton with black grip tape, mid-handover between two hands' worth of motion lines.
c  Stopwatch — a chrome stopwatch with its crown button and ring, white dial, red sweep hand mid-run.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f, polar
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Relay baton", "c": "Stopwatch"}


def a() -> str:
    return T.tile(Icon(), T.run_bolt)


def b() -> str:
    ic = Icon()
    ic.contact(128, 212, 100, 8, 0.5)
    # speed lines behind
    for k, (y, L) in enumerate(((84, 70), (110, 96), (136, 60), (160, 84))):
        ic.path(rrect(10 + k * 6, y, L, 5, 2.5), fill="#8ac8f0", op=0.55)
    with ic.group(transform="rotate(-28 128 128)"):
        x0, x1, y0, y1 = 36, 220, 108, 148
        body = ic.lin([(0, "#ffb8a8"), (0.25, "#f04a2a"), (0.7, "#a81a08"), (1, "#5a0804")], 0, y0, 0, y1)
        ic.solid(rrect(x0, y0, x1 - x0, y1 - y0, 20), body, "#2a0402", 1.5)
        # grip tape bands
        for k in range(7):
            x = 86 + k * 12
            ic.path(rrect(x, y0 + 1, 7, y1 - y0 - 2, 2), fill=ic.lin([(0, "#5a5e66"), (0.4, "#26282c"), (1, "#0a0b0c")], 0, y0, 0, y1))
        # open ends (tube rims)
        for x, sgn in ((x0 + 6, 1), (x1 - 6, -1)):
            ic.solid(ellipse(x, (y0 + y1) / 2, 8, 19), ic.lin([(0, "#ff9a88"), (1, "#7a1004")], 0, y0, 0, y1), "#2a0402", 1)
            ic.path(ellipse(x + sgn * 1, (y0 + y1) / 2, 4, 13), fill="#3a0602")
        ic.path(f"M{x0 + 18} {y0 + 7}H{x1 - 18}", stroke="#fff", sw=3, op=0.6, extra=' stroke-linecap="round"')
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 238, 84, 8, 0.55)
    cx, cy, R = 128, 142, 90
    chrome = lambda y0, y1: ic.lin([(0, "#ffffff"), (0.3, "#c9ccd1"), (0.6, "#6a6f76"), (1, "#d8dbe0")], 0, y0, 0, y1)
    # ring on top, crown stem and button; a side button at 1 o'clock
    ic.solid(ring(cx, 22, 16, 9), chrome(6, 38), "#1e2024", 1.2, extra=' fill-rule="evenodd"')
    ic.solid(rrect(cx - 9, 34, 18, 22, 3), chrome(34, 56), "#1e2024", 1.2)
    ic.solid(rrect(cx - 14, 30, 28, 10, 4), chrome(30, 40), "#1e2024", 1.1)
    with ic.group(transform=f"rotate(40 {cx} {cy})"):
        ic.solid(rrect(cx - 7, cy - R - 16, 14, 22, 3), chrome(cy - R - 16, cy - R + 6), "#1e2024", 1.1)
    # case and bezel
    ic.solid(circle(cx, cy, R), chrome(cy - R, cy + R), "#14161a", 1.5)
    ic.path(circle(cx, cy, R - 9), fill="#2a2c30")
    ic.path(circle(cx, cy, R - 11), fill=ic.rad([(0, "#ffffff"), (0.75, "#f4f2ec"), (1, "#c8c4ba")], cx - 20, cy - 30, R))
    # ticks: 60, longer every 5
    for k in range(60):
        a = k * 6 - 90
        r0 = R - 16
        r1 = r0 - (12 if k % 5 == 0 else 6)
        x0, y0 = polar(cx, cy, r0, a); x1, y1 = polar(cx, cy, r1, a)
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#1d1f22" if k % 5 == 0 else "#6a6e76", sw=2.6 if k % 5 == 0 else 1.2)
    # small minute register
    ic.path(circle(cx, cy + 34, 16), fill="#ebe8e0", stroke="#8a8e96", sw=1.2)
    for k in range(6):
        x0, y0 = polar(cx, cy + 34, 14, k * 60 - 90); x1, y1 = polar(cx, cy + 34, 10, k * 60 - 90)
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#4a4d54", sw=1.2)
    x1, y1 = polar(cx, cy + 34, 12, -30)
    ic.path(f"M{cx} {cy + 34}L{f(x1)} {f(y1)}", stroke="#1d1f22", sw=2, extra=' stroke-linecap="round"')
    # red sweep hand with a tail, centre cap
    x1, y1 = polar(cx, cy, R - 20, -40)
    x2, y2 = polar(cx, cy, 18, 140)
    ic.path(f"M{f(x2)} {f(y2)}L{f(x1)} {f(y1)}", stroke="#7a0a04", sw=5, extra=' stroke-linecap="round"')
    ic.path(f"M{f(x2)} {f(y2)}L{f(x1)} {f(y1)}", stroke="#d8352a", sw=3, extra=' stroke-linecap="round"')
    ic.solid(circle(cx, cy, 6), ic.rad([(0, "#ff8a78"), (1, "#8a1008")], cx - 2, cy - 2, 7), "#2a0402", 1)
    # glass glint
    ic.path(f"M{cx - 62} {cy - 22}A{R - 22} {R - 22} 0 0 1 {cx - 20} {cy - 66}", stroke="#fff", sw=5, op=0.5, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
