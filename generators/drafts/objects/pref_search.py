"""Spotlight (preferences-desktop-search) — redone in round AC (IC3, 2026-11-25): the user said "horrible, all the same".
Three ways of finding something, none of them a magnifier (used many times) or a radar/periscope/haystack (search app):
a  Hurricane lantern — a red tin storm lantern held up by its wire bail, the flame bright behind the glass globe.
b  Fingerprint kit — a white card with an inked fingerprint lifted on it, the soft dusting brush lying beside it.
c  Sieve — a round wooden riddle seen from above, its wire mesh holding back three bright gems out of the sand.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse, bolt
from . import kit2

TITLES = {"a": "Hurricane lantern", "b": "Fingerprint kit", "c": "Sieve"}
RIM = "#15181b"


def a() -> str:
    ic = Icon()
    ic.contact(128, 230, 70, 8, 0.55)
    red = lambda x0, x1: ic.lin([(0, "#7a1410"), (0.3, "#f0584a"), (0.55, "#c8302a"), (1, "#5a0c08")], x0, 0, x1, 0)
    # glow round the globe (light)
    ic.path(circle(128, 130, 96), fill=ic.rad([(0, "#ffd870", 0.45), (1, "#ffb040", 0)], 128, 130, 96))
    # the bail: a wire loop over the top (a rod), its ring
    kit2.rod(ic, "M84 96C84 30 172 30 172 96", core=5, rim=1.6, body="#8a9198", light="#e8ecef")
    # side tubes (the frame), the tank at the bottom, the cap on top
    for x in (70, 174):
        ic.solid(rrect(x, 80, 12, 118, 5), red(x, x + 12), RIM, 1.1)
    ic.solid("M64 186H192L198 220C198 226 194 228 188 228H68C62 228 58 226 58 220Z", red(58, 198), RIM, 1.3)
    ic.path(rrect(68, 190, 120, 6, 3), fill="#ff9a8a", op=0.6)
    ic.solid("M92 60H164L176 84H80Z", red(80, 176), RIM, 1.2)
    ic.solid(rrect(112, 46, 32, 16, 4), red(112, 144), RIM, 1.0)
    # the globe: warm glass, bulging (an ellipse between cap and tank), the flame inside
    ic.path(ellipse(128, 136, 44, 54), fill=RIM)
    ic.path(ellipse(128, 136, 42.6, 52.6), fill=ic.rad([(0, "#fff8d8"), (0.45, "#ffd060"), (1, "#c87010")], 124, 140, 56))
    ic.path("M128 108C140 124 142 140 136 152C132 160 124 160 120 152C114 140 116 124 128 108Z", fill="#ffffff")
    ic.path("M128 128C132 136 132 146 128 152C124 146 124 136 128 128Z", fill="#ffb030")
    ic.solid(rrect(118, 156, 20, 8, 2), "#5a4a3a", RIM, 0.8)                       # wick holder
    kit2.crescent(ic, 128, 136, 40, 6, 190, 250, "#ffffff", 0.7)
    # the wire guards over the globe (plumb, ≥ 4 units)
    for x in (98, 158):
        ic.path(rrect(x - 2, 86, 4, 100, 2), fill="#5a0c08")
    return ic.svg()


def _print_ridges(ic, cx, cy, s, col):
    """A fingerprint: whorl ridges as filled bands of ellipse rings (each ≥ 2.4), broken in a few places."""
    for k in range(9):
        rx, ry = 6 + k * 5.2, 9 + k * 6.6
        w = 2.6
        d = ellipse(cx, cy, rx * s, ry * s) + " " + ellipse(cx, cy, (rx - w) * s, (ry - w) * s)
        ic.path(d, fill=col, extra=' fill-rule="evenodd"')
    # breaks in the ridges: card-coloured specks laid over them
    for a0, rr in ((30, 28), (130, 40), (230, 22), (300, 46), (80, 50)):
        x, y = cx + rr * 0.8 * s * math.cos(math.radians(a0)), cy + rr * s * math.sin(math.radians(a0))
        ic.path(circle(x, y, 3.2), fill="#fbfaf6")


def b() -> str:
    ic = Icon()
    ic.contact(128, 226, 104, 9, 0.5)
    # the card, straight, a printed header band and boxes
    ic.solid(rrect(26, 26, 160, 196, 4), ic.lin([(0, "#fbfaf6"), (1, "#e4e0d4")], 0, 26, 0, 222), RIM, 1.3)
    ic.path(rrect(32, 32, 148, 18, 2), fill="#2a4a7a")
    for k in range(3):
        ic.path(rrect(38 + k * 46, 38, 30, 5, 2), fill="#cfdcf0")
    ic.path(rrect(40, 64, 132, 140, 3) + " " + rrect(42, 66, 128, 136, 2), fill="#9aa4b0", extra=' fill-rule="evenodd"')
    _print_ridges(ic, 106, 132, 1.0, "#2a2c34")
    # the dusting brush: a black handle with a ferrule and a soft fan of grey bristles (filled), lying diagonal (> 15°)
    with ic.group(transform="rotate(-38 182 168)"):
        ic.solid(rrect(172, 96, 20, 92, 8), ic.lin([(0, "#3a3d41"), (0.35, "#6a7078"), (1, "#121315")], 172, 0, 192, 0), RIM, 1.2)
        ic.solid(rrect(168, 186, 28, 16, 3), ic.lin([(0, "#7a8188"), (0.35, "#eef1f3"), (1, "#4a4f55")], 168, 0, 196, 0), RIM, 1.0)
        ic.solid("M166 200H198C206 220 204 240 182 250C160 240 158 220 166 200Z",
                 ic.lin([(0, "#8a8e94"), (0.4, "#d8dce0"), (1, "#5a5e63")], 160, 0, 204, 0), RIM, 1.1)
        for x in (174, 182, 190):
            kit2.level_line(ic, x, 206, x, 236, "#6a6e73", 1.0)
    return ic.svg()


def c() -> str:
    ic = Icon()
    cx, cy = 128, 124
    ic.contact(cx, 224, 104, 10, 0.5)
    # the wooden rim seen from above at an angle: an outer and inner ellipse, the rim's inner wall visible
    ic.path(ellipse(cx, cy + 10, 112, 92), fill=RIM)
    ic.path(ellipse(cx, cy + 10, 110.6, 90.6), fill=ic.lin([(0, "#7a4a22"), (1, "#3a1c08")], 0, cy - 80, 0, cy + 100))
    ic.path(ellipse(cx, cy, 110, 88), fill=ic.lin([(0, "#e8b878"), (0.5, "#c88a48"), (1, "#8a5424")], cx - 110, cy - 88, cx + 110, cy + 88))
    ic.path(ellipse(cx, cy + 4, 94, 72), fill=ic.lin([(0, "#5a3414"), (1, "#a8703c")], 0, cy - 68, 0, cy + 76))
    # the mesh floor (level/plumb wires, low contrast) with sand
    ic.path(ellipse(cx, cy + 10, 90, 66), fill="#c8b48a")
    for x in range(48, 210, 8):
        h = 66 * math.sqrt(max(0, 1 - ((x - cx) / 90) ** 2))
        if h > 4:
            kit2.level_line(ic, x, cy + 10 - h + 2, x, cy + 10 + h - 2, "#8a7a5a", 1.0)
    for y in range(int(cy - 52), int(cy + 74), 8):
        w = 90 * math.sqrt(max(0, 1 - ((y - cy - 10) / 66) ** 2))
        if w > 4:
            kit2.level_line(ic, cx - w + 2, y, cx + w - 2, y, "#8a7a5a", 1.0)
    # pebbles and three gems caught in the mesh
    for px, py, r, c in ((76, 120, 7, "#9a9080"), (174, 150, 6, "#8a8070"), (110, 168, 5, "#a89e8c"), (190, 110, 5, "#9a9080")):
        ic.solid(ellipse(px, py, r * 1.3, r), c, RIM, 0.7)
    gems = ((112, 118, 14, "#2a8ad8"), (152, 132, 12, "#d8303a"), (128, 156, 11, "#2ab06a"))
    for gx, gy, r, col in gems:
        pts = [(gx + r * math.cos(math.radians(a)), gy + r * 0.8 * math.sin(math.radians(a))) for a in range(-90, 270, 60)]
        ic.solid(poly(pts), col, RIM, 0.9)
        ic.path(poly([(gx, gy - r * 0.8), pts[1], (gx, gy), pts[5]]), fill=shade(col, 0.45))
        ic.path(poly([(gx, gy), pts[2], pts[3], pts[4]]), fill=shade(col, -0.3))
        ic.path(circle(gx - r * 0.3, gy - r * 0.35, 2.2), fill="#ffffff")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
