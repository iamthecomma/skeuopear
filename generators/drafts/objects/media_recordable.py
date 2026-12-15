"""Writable disc (media-write-cd / -dvd): three different objects.
a  Blank and marker — a gold blank disc with a black felt-tip lying across it, a few handwritten lines on its label ring.
b  Burner tray — a drive's tray slid out with a dye-blue blank in it, the red writing laser glowing from under its edge.
c  Etched label — a disc turned label side up, a fine beam etching a picture into it ring by ring, half done.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from .devkit import disc_surface, lamp

TITLES = {"a": "Blank and marker", "b": "Burner tray", "c": "Etched label"}


def blank(ic: Icon, cx, cy, r, dye=("#f6e2a0", "#d8a83a", "#a87a1e")):
    """A recordable disc: dye-coloured data side with its burn rings, a clear hub."""
    ic.solid(circle(cx, cy, r), ic.lin([(0, dye[0]), (0.5, dye[1]), (1, dye[2])], cx - r, cy - r, cx + r, cy + r), "#3a2a08", 1.3)
    for k in range(5):
        ic.path(circle(cx, cy, r * (0.45 + k * 0.11)), stroke=shade(dye[1], -0.15 if k % 2 else 0.2), sw=1.1)
    ic.path(f"M{f(cx - r * 0.8)} {f(cy - r * 0.3)}A{f(r * 0.85)} {f(r * 0.85)} 0 0 1 {f(cx - r * 0.2)} {f(cy - r * 0.84)}", stroke="#fff", sw=r * 0.08, op=0.6, extra=' stroke-linecap="round"')
    ic.path(circle(cx, cy, r * 0.3), fill="#e8ecf0")
    ic.path(circle(cx, cy, r * 0.3), stroke="#9aa0a7", sw=1)
    ic.path(circle(cx, cy, r * 0.1), fill="#232427")


def a() -> str:
    ic = Icon()
    ic.contact(128, 226, 100, 8, 0.55)
    blank(ic, 124, 124, 100)
    # handwriting: a few loops on the upper part of the disc
    ic.path("M76 74C80 62 88 62 90 72C92 82 98 62 104 70C108 76 112 66 118 70C124 74 128 64 134 70", stroke="#1d1f22", sw=2.6, extra=' stroke-linecap="round" stroke-linejoin="round"')
    ic.path("M84 92C96 88 112 92 126 88", stroke="#1d1f22", sw=2.4, extra=' stroke-linecap="round"')
    # marker
    with ic.group(transform="rotate(-36 160 170)"):
        ic.solid(poly([(96, 164), (110, 158), (110, 174)]), "#1d1f22", "#000", 1)
        ic.solid(rrect(108, 156, 30, 20, 4), ic.lin([(0, "#e3e6e9"), (1, "#7b8087")], 0, 156, 0, 176), "#1d1f22", 1)
        ic.solid(rrect(136, 154, 108, 24, 10), ic.lin([(0, "#3a3d42"), (0.5, "#1d1f22"), (1, "#0b0c0e")], 0, 154, 0, 178), "#000", 1.2)
        ic.path(rrect(150, 158, 70, 4, 2), fill="#5a5f66")
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 220, 118, 7, 0.55)
    # the drive's front at the back, the tray out towards us
    ic.solid(rrect(14, 28, 228, 44, 4), ic.lin([(0, "#3a3d42"), (1, "#121315")], 0, 28, 0, 72), "#000", 1.3)
    lamp(ic, 216, 50, 3, "#f2574a")
    ic.path(rrect(198, 46, 10, 8, 2), fill="#5a5f66")
    tray = poly([(34, 70), (222, 70), (240, 206), (16, 206)])
    ic.solid(tray, ic.lin([(0, "#2a2c30"), (1, "#0b0c0e")], 0, 70, 0, 206), "#000", 1.3)
    ic.path(ellipse(128, 138, 100, 56), fill="#050506")
    # laser glow coming up from under the disc's lower edge
    ic.path(ellipse(150, 176, 60, 20), fill=ic.rad([(0, "#ff4a2a", 0.85), (0.5, "#ff4a2a", 0.3), (1, "#ff4a2a", 0)], 150, 176, 60, sy=0.33))
    with ic.group(transform="translate(128 136) scale(1 0.56) translate(-128 -136)"):
        blank(ic, 128, 136, 94, ("#8ab0f0", "#2a5ac4", "#14306a"))
    ic.path(ellipse(150, 186, 18, 5), fill="#ffd0c0", op=0.9)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 100, 8, 0.55)
    cx, cy, R = 120, 132, 100
    ic.solid(circle(cx, cy, R), ic.lin([(0, "#c8a878"), (1, "#8a6a40")], cx - R, cy - R, cx + R, cy + R), "#2a1a08", 1.3)
    # etched part: the outer rings already show a picture (sepia mountains), the inner ones not yet
    done = R * 0.98
    ic.path(ring(cx, cy, done, R * 0.62), fill="#5a3e22", extra=' fill-rule="evenodd"')
    for k in range(9):
        r = R * (0.64 + k * 0.04)
        a0, a1 = 200 - k * 3, 340 + k * 2
        x0, y0 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
        x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
        ic.path(f"M{f(x0)} {f(y0)}A{f(r)} {f(r)} 0 0 1 {f(x1)} {f(y1)}", stroke="#d8b888" if k % 2 else "#b89060", sw=2)
    for k in range(60):
        r = R * 0.64 + (k * 7.3) % (R * 0.33)
        a = math.radians(20 + (k * 37) % 140)
        ic.path(circle(cx + r * math.cos(a), cy + r * math.sin(a), 1.4), fill="#e8d0a0")
    for k in range(12):
        ic.path(circle(cx, cy, R * (0.34 + k * 0.024)), stroke=shade("#c8a878", -0.08 if k % 2 else 0.06), sw=1)
    ic.path(circle(cx, cy, R * 0.3), fill="#e8ecf0")
    ic.path(circle(cx, cy, R * 0.1), fill="#232427")
    # the beam: a fine bright line from upper right to the edge of the etched part
    bx, by = cx + R * 0.62 * math.cos(math.radians(-30)), cy + R * 0.62 * math.sin(math.radians(-30))
    ic.path(poly([(252, 10), (244, 6), (bx - 2, by), (bx + 2, by)]), fill=ic.lin([(0, "#ffe0b0", 0.2), (1, "#fff8e8", 0.95)], 248, 8, bx, by))
    ic.path(circle(bx, by, 8), fill=ic.rad([(0, "#ffffff", 1), (0.4, "#ffe0a0", 0.7), (1, "#ffe0a0", 0)], bx, by, 8))
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
