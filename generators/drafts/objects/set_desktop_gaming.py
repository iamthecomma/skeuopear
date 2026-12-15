"""Settings › Game Controller (preferences-desktop-gaming): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a gamepad.
b  Pinball flipper — the lower corner of a pinball playfield: a red-rubbered flipper kicking a chrome ball, a lit insert arrow.
c  Paddle — a retro paddle controller: a wood-grain box with one big ribbed knob and a red fire button, its cord curling off.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f, polar
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Pinball flipper", "c": "Paddle"}


def a() -> str:
    return T.tile(Icon(), T.gamepad)


def b() -> str:
    ic = Icon()
    # playfield: a rounded panel of dark blue painted wood with stars and a lit arrow insert
    ic.solid(rrect(8, 8, 240, 240, 26), ic.rad([(0, "#2a4ab8"), (0.7, "#14246a"), (1, "#0a1238")], 100, 80, 220), "#05081a", 1.4)
    for (x, y, r) in ((40, 40, 6), (200, 56, 8), (60, 120, 5), (226, 150, 5)):
        ic.path(T._star4(x, y, r * 2), fill="#f2c14a", op=0.8)
    ic.solid(poly([(128, 40), (168, 92), (148, 92), (148, 130), (108, 130), (108, 92), (88, 92)]),
             ic.lin([(0, "#fff4c0"), (0.4, "#f8c040"), (1, "#d8701a")], 0, 40, 0, 130), "#5a2a04", 1.3)
    ic.path("M114 50L100 90", stroke="#fff", sw=2.4, op=0.6, extra=' stroke-linecap="round"')
    # side guide rail / inlane
    ic.path("M30 150L104 206", stroke="#000", sw=9, extra=' stroke-linecap="round"')
    ic.path("M30 150L104 206", stroke="#c9ccd1", sw=5.6, extra=' stroke-linecap="round"')
    # the flipper: pivot at left, tapering bat kicked up, red rubber ring
    px, py = 100, 206
    with ic.group(transform=f"rotate(-24 {px} {py})"):
        d = f"M{px} {py - 14}L{px + 92} {py - 6}A7 7 0 0 1 {px + 92} {py + 8}L{px} {py + 14}A14 14 0 0 1 {px} {py - 14}Z"
        ic.path(d, fill="#000", op=0.35, extra=' transform="translate(3 5)"')
        ic.solid(d, "#c8281e", "#2a0402", 1.2)
        d2 = f"M{px} {py - 9}L{px + 88} {py - 3}A3.5 3.5 0 0 1 {px + 88} {py + 4}L{px} {py + 9}A9 9 0 0 1 {px} {py - 9}Z"
        ic.path(d2, fill=ic.lin([(0, "#ffffff"), (1, "#c9ccd1")], 0, py - 9, 0, py + 9))
        ic.solid(circle(px, py, 6), ic.rad([(0, "#fff"), (1, "#5a5f66")], px - 2, py - 2, 7), "#14161a", 1)
    # chrome ball, leaving the flipper
    bx, by, br = 196, 150, 22
    ic.path(circle(bx + 4, by + 6, br), fill="#000", op=0.35)
    ic.solid(circle(bx, by, br), ic.rad([(0, "#ffffff"), (0.3, "#d8dbe0"), (0.7, "#6a6f76"), (1, "#1e2024")], bx - 8, by - 8, br * 1.3), "#0a0b0c", 1.2)
    ic.path(ellipse(bx - 6, by - 8, 7, 4), fill="#fff")
    for k in range(3):
        ic.path(f"M{bx - 30 - k * 10} {by + 18 + k * 10}L{bx - 42 - k * 10} {by + 26 + k * 10}", stroke="#c9ccd1", sw=2.4, op=0.6, extra=' stroke-linecap="round"')
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(118, 204, 100, 9, 0.6)
    # cord
    ic.path("M196 120C226 120 236 96 222 80C206 64 230 40 250 44", stroke="#0a0b0c", sw=7, extra=' stroke-linecap="round"')
    ic.path("M196 120C226 120 236 96 222 80C206 64 230 40 250 44", stroke="#3a3d42", sw=4, extra=' stroke-linecap="round"')
    # box: black top plate on a wood-grain body
    ic.solid(rrect(24, 104, 180, 92, 12), ic.lin([(0, "#c88a52"), (0.5, "#8a5428"), (1, "#4a260e")], 0, 104, 0, 196), "#1e0e04", 1.4)
    for k in range(6):
        y = 150 + k * 7
        ic.path(f"M30 {y}C80 {y - 3} 140 {y + 4} 198 {y - 1}", stroke="#4a260e", sw=1, op=0.5)
    ic.solid(rrect(24, 92, 180, 56, 10), ic.lin([(0, "#4a4d54"), (0.4, "#1e2024"), (1, "#0a0b0c")], 0, 92, 0, 148), "#000", 1.4)
    ic.path("M34 94H194", stroke="#8a8e96", sw=1.2, op=0.8)
    # big ribbed knob
    kx, ky = 82, 106
    ic.path(ellipse(kx + 3, ky + 30, 46, 14), fill="#000", op=0.4)
    ic.solid(f"M{kx - 42} {ky}V{ky + 22}A42 13 0 0 0 {kx + 42} {ky + 22}V{ky}Z", ic.lin([(0, "#5a5e66"), (0.3, "#2a2c30"), (1, "#0a0b0c")], kx - 42, 0, kx + 42, 0), "#000", 1.3)
    for k in range(15):
        x = kx - 40 + k * 5.7
        ic.path(f"M{f(x)} {ky + 2}V{ky + 22 + 12 * math.sqrt(max(0, 1 - ((x - kx) / 42) ** 2))}", stroke="#5a5e66", sw=1.6)
    ic.solid(ellipse(kx, ky, 42, 13), ic.rad([(0, "#9aa0a8"), (0.6, "#4a4d54"), (1, "#1e2024")], kx - 10, ky - 4, 46), "#000", 1.3)
    ic.path(f"M{kx} {ky}L{kx + 30} {ky - 6}", stroke="#f4f2ec", sw=3, extra=' stroke-linecap="round"')
    # fire button
    fx, fy = 164, 112
    ic.solid(ellipse(fx, fy + 6, 22, 9), "#5a0804", "#2a0402", 1.1)
    ic.solid(ellipse(fx, fy, 22, 9), ic.rad([(0, "#ff9a88"), (0.5, "#d8281e"), (1, "#7a0a04")], fx - 6, fy - 3, 24), "#2a0402", 1.2)
    ic.path(ellipse(fx - 6, fy - 3, 7, 2.4), fill="#fff", op=0.7)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
