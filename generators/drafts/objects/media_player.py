"""Media player: three different objects (the music player app already has a jukebox, a turntable and a cassette walkman).
a  Pocket player — a slim teal player with a colour screen showing cover art and a progress bar, five round keys below.
   (round 2, SKEUOPEAR SR2, 2026-12-01: wider, earphone plug + cord rod, hold switch, status row, progress knob, key plate, designed key glyphs, filled side sheen)
b  Disc player — a round silver portable CD player, its lid window showing the disc spinning, earphones plugged in.
c  Portable DVD player — a clamshell opened: a wide screen showing a film scene, a disc lid and keys in the base.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import kit2
from .devkit import screen_picture, disc_surface

TITLES = {"a": "Pocket player", "b": "Disc player", "c": "Portable DVD player"}
TEAL = "#2a9a9c"


def a() -> str:
    ic = Icon()
    ic.contact(128, 236, 66, 6, 0.6)
    X, Y, W, H = 68, 22, 120, 210
    # earphone plug in the top, its cord leaving as a rod (behind the body); the hold switch on the right side
    kit2.rod(ic, f"M{X + 30} {Y - 2}C{X + 30} {Y - 14} {X + 40} {Y - 18} {X + 52} {Y - 30}", core=5, rim=1.6, dark="#0b0c0e", body="#e8eaee", light="#ffffff")
    ic.solid(rrect(X + 22, Y - 12, 16, 16, 4), ic.lin([(0, "#f4f5f7"), (1, "#9aa0a7")], X + 22, 0, X + 38, 0), "#1d1f22", 1)
    ic.solid(rrect(X + W - 4, Y + 40, 8, 24, 2), ic.lin([(0, "#3a3d42"), (1, "#16171a")], 0, 0, 1, 0), "#000000", 0.8)
    ic.path(rrect(X + W, Y + 44, 4, 8, 1.5), fill="#e0453a")
    # teal anodised body, lit band on the left (filled), the screen in a black glass field
    ic.solid(rrect(X, Y, W, H, 18), ic.lin([(0, shade(TEAL, -0.3)), (0.25, shade(TEAL, 0.35)), (0.6, TEAL), (1, shade(TEAL, -0.5))], X, 0, X + W, 0), "#062a2a", 1.2)
    ic.path(rrect(X + 6, Y + 26, 4, H - 52, 2), fill="#ffffff", op=0.35)
    ic.path(rrect(X + 12, Y + 12, W - 24, 112, 6), fill="#0b0c0e")
    SX, SY, SW = X + 18, Y + 18, W - 36
    # status row: track number bars on the left, a battery on the right
    ic.path(rrect(SX, SY + 1, 20, 3.4, 1.7), fill="#8a8f96")
    ic.path(rrect(SX + SW - 16, SY, 14, 6, 1.5), fill="#5fe07a")
    ic.path(rrect(SX + SW - 2, SY + 1.5, 2, 3, 0.8), fill="#5fe07a")
    # cover art: an abstract record sleeve (sun over stripes), then the progress bar and two text lines
    CY = SY + 10
    ic.path(rrect(SX, CY, SW, 64, 2), fill=ic.lin([(0, "#e8743a"), (1, "#c8402e")], 0, CY, 0, CY + 64))
    ic.path(circle(SX + SW / 2, CY + 30, 15), fill="#f6d27a")
    for k in range(4):
        ic.path(rrect(SX, CY + 44 + k * 5, SW, 2.6, 0), fill="#8a2a1e")
    ic.path(rrect(SX, CY + 72, SW, 4, 2), fill="#3a3d42")
    ic.path(rrect(SX, CY + 72, SW * 0.6, 4, 2), fill="#58c8f2")
    ic.path(circle(SX + SW * 0.6, CY + 74, 3.4), fill="#ffffff")
    ic.path(rrect(SX, CY + 82, 56, 4, 2), fill="#d9dce0")
    ic.path(rrect(SX, CY + 90, 38, 3, 1.5), fill="#8a8f96")
    # keypad: a darker teal plate with five keys, each with its own designed glyph
    cx, cy = X + W / 2, Y + 166
    ic.path(rrect(cx - 42, cy - 40, 84, 80, 20), fill=ic.lin([(0, shade(TEAL, -0.45)), (1, shade(TEAL, -0.1))], 0, cy - 40, 0, cy + 40))
    G = "#2a3a3c"
    for (dx, dy, r) in ((0, 0, 15), (0, -28, 9.5), (0, 28, 9.5), (-28, 0, 9.5), (28, 0, 9.5)):
        ic.solid(circle(cx + dx, cy + dy, r), ic.lin([(0, "#f4f5f7"), (1, "#b3b8be")], 0, cy + dy - r, 0, cy + dy + r), "#062a2a", 1)
    ic.path(rrect(cx - 4, cy - 29.2, 8, 2.4, 1.2), fill=G)                  # volume +
    ic.path(rrect(cx - 1.2, cy - 32, 2.4, 8, 1.2), fill=G)
    ic.path(rrect(cx - 4, cy + 26.8, 8, 2.4, 1.2), fill=G)                  # volume −
    for sgn in (-1, 1):                                                     # previous / next: two triangles and a bar
        bx = cx + sgn * 28
        ic.path(poly([(bx - sgn * 5, cy - 4), (bx - sgn * 5, cy + 4), (bx, cy)]), fill=G)
        ic.path(poly([(bx, cy - 4), (bx, cy + 4), (bx + sgn * 5, cy)]), fill=G)
        ic.path(rrect(bx + sgn * 5 - (1.2 if sgn > 0 else 1.2), cy - 4, 2.4, 8, 0.6), fill=G)
    ic.path(poly([(cx - 7, cy - 6), (cx + 1, cy), (cx - 7, cy + 6)]), fill=G)  # play / pause
    for k in range(2):
        ic.path(rrect(cx + 3 + k * 4, cy - 6, 2.4, 12, 0.6), fill=G)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 222, 106, 9, 0.6)
    # earphone cord
    ic.path("M218 160C244 180 236 214 206 226", stroke="#050506", sw=4.4, extra=' stroke-linecap="round"')
    ic.path("M218 160C244 180 236 214 206 226", stroke="#e3e6e9", sw=2.4, extra=' stroke-linecap="round"')
    cx, cy, R = 124, 128, 104
    ic.solid(circle(cx, cy, R), ic.lin([(0, "#ffffff"), (0.45, "#c3c7cc"), (1, "#5a5f66")], cx - R, cy - R, cx + R, cy + R), "#1d1f22", 1.4)
    ic.path(ring(cx, cy, R - 6, R - 8), fill="#8f949b", extra=' fill-rule="evenodd"')
    # window with the disc under it
    ic.path(circle(cx, cy - 6, 70), fill="#16171a")
    disc_surface(ic, cx, cy - 6, 66, 9)
    ic.path(circle(cx, cy - 6, 70), fill=ic.lin([(0, "#fff", 0.3), (0.5, "#fff", 0.05), (1, "#fff", 0)], cx - 70, cy - 76, cx + 20, cy + 30))
    # keys along the front edge
    for k in range(4):
        a = math.radians(60 + k * 20)
        kx, ky = cx + (R - 16) * math.cos(a), cy + (R - 16) * math.sin(a)
        ic.solid(circle(kx, ky, 6), ic.lin([(0, "#5a5f66"), (1, "#1d1f22")], 0, ky - 6, 0, ky + 6), "#000", 0.9)
    ic.solid(rrect(208, 150, 18, 14, 3), "#2a2c30", "#000", 1)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 116, 8, 0.6)
    # base with the disc lid
    ic.solid(poly([(22, 150), (234, 150), (250, 214), (6, 214)]), ic.lin([(0, "#5a5f66"), (1, "#1d1f22")], 0, 150, 0, 214), "#000", 1.4)
    ic.path(ellipse(128, 182, 54, 18), fill="#2a2c30")
    ic.path(ellipse(128, 181, 50, 15), fill=ic.lin([(0, "#6a6f76"), (1, "#3a3d42")], 0, 166, 0, 196))
    ic.path(ellipse(128, 181, 8, 3), fill="#1d1f22")
    for k in range(5):
        ic.path(ellipse(40 + k * 12, 196, 4.4, 2.6), fill="#9aa0a7")
    # screen lid standing up
    ic.solid(rrect(30, 22, 196, 132, 10), ic.lin([(0, "#4a4d52"), (1, "#16171a")], 0, 22, 0, 154), "#000", 1.4)
    ic.path(rrect(40, 32, 176, 112, 3), fill="#0b0c0e")
    screen_picture(ic, 42, 34, 172, 108, 2, "sea")
    # film bars (letterbox) on the picture
    ic.path(rrect(42, 34, 172, 12, 2), fill="#0b0c0e")
    ic.path(rrect(42, 130, 172, 12, 2), fill="#0b0c0e")
    ic.path("M36 23.6H220", stroke="#9aa0a7", sw=1)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
