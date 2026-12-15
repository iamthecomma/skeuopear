"""Phone: three different objects (KDE Connect already has a phone on a dock and walkie-talkies).
a  Smartphone — a graphite slab tilted on the desk, its lock screen lit with an evening landscape and the time drawn in bars.
   (round 2, SKEUOPEAR SR2, 2026-12-01: upright (8° tilt FAIL), lit graphite band + side keys, punch-hole camera, status row, Inter digits, notification card; no iPhone trade dress)
b  Flip phone — a silver clamshell opened: a small blue screen in the lid, a keypad of pale keys, the hinge barrel between them.
c  Rotary telephone — a glossy red desk phone with the handset in its cradle, a chrome finger dial and a coiled cord.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from .devkit import screen_picture
from . import letters as L

TITLES = {"a": "Smartphone", "b": "Flip phone", "c": "Rotary telephone"}
RED = "#c8302a"


def a() -> str:
    ic = Icon()
    ic.contact(128, 238, 70, 6, 0.6)
    X, Y, W, H = 66, 10, 124, 226
    # side keys first (they stick out of the band): power key and a long volume rocker, both on the right
    for (ky, kh) in ((58, 20), (90, 42)):
        ic.solid(rrect(X + W - 4, Y + ky, 8, kh, 2), ic.lin([(0, "#3a3d42"), (0.6, "#8e939a"), (1, "#2a2c30")], X + W - 2, 0, X + W + 4, 0), "#0b0c0e", 0.8)
    # graphite band: one dark rim, the band lit left-to-right, then the black glass (no second outline)
    ic.solid(rrect(X, Y, W, H, 24), ic.lin([(0, "#9aa0a7"), (0.12, "#55595f"), (0.88, "#3a3d42"), (1, "#16171a")], X, 0, X + W, 0), "#000", 1.2)
    ic.path(rrect(X + 4, Y + 4, W - 8, H - 8, 20), fill="#08090a")
    SX, SY, SW, SH = X + 10, Y + 10, W - 20, H - 20
    screen_picture(ic, SX, SY, SW, SH, 14, "dusk")
    # status row: the punch-hole camera, signal bars on the left, the battery on the right
    ic.path(circle(X + W / 2, SY + 11, 5), fill="#050506")
    ic.path(circle(X + W / 2 - 1.4, SY + 9.6, 1.6), fill="#3a4a6a")
    for k in range(4):
        ic.path(rrect(SX + 10 + k * 5, SY + 15 - (k + 1) * 2.4, 3.2, (k + 1) * 2.4, 0.8), fill="#fff")
    ic.path(rrect(SX + SW - 26, SY + 7, 16, 8, 2), fill="#fff", op=0.5)
    ic.path(rrect(SX + SW - 25, SY + 8, 11, 6, 1.4), fill="#fff")
    ic.path(rrect(SX + SW - 9.5, SY + 9.5, 2, 3, 0.8), fill="#fff", op=0.5)
    # date as a short bar, the time in Inter Bold digits with a designed colon
    ic.path(rrect(X + W / 2 - 20, SY + 26, 40, 5, 2.5), fill="#fff", op=0.8)
    ic.add(L.paths("10", X + W / 2 - 24, SY + 52, 28, "#ffffff"))
    ic.add(L.paths("08", X + W / 2 + 24, SY + 52, 28, "#ffffff"))
    for cy_ in (SY + 46, SY + 58):
        ic.path(rrect(X + W / 2 - 2.6, cy_ - 2.6, 5.2, 5.2, 1.4), fill="#fff")
    # a notification card on frosted glass: app tile, two lines of text
    NY = SY + SH - 64
    ic.path(rrect(SX + 8, NY, SW - 16, 30, 8), fill="#f4f1ee", op=0.82)
    ic.path(rrect(SX + 13, NY + 5, 20, 20, 5), fill=ic.lin([(0, "#7fd46a"), (1, "#2f9a3c")], 0, NY + 5, 0, NY + 25))
    ic.path(rrect(SX + 18, NY + 10, 10, 8, 3), fill="#fff")
    ic.path(rrect(SX + 39, NY + 7, 40, 5, 2.5), fill="#2a2c30")
    ic.path(rrect(SX + 39, NY + 17, 52, 4, 2), fill="#6a6f76")
    # the home bar
    ic.path(rrect(X + W / 2 - 22, SY + SH - 7, 44, 4, 2), fill="#fff", op=0.85)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 234, 64, 6, 0.55)
    SIL = [(0, "#6a6f76"), (0.25, "#f4f5f7"), (0.6, "#c3c7cc"), (1, "#6a6f76")]
    # lid with the screen, leaning back (narrower top)
    ic.solid(poly([(86, 14), (170, 14), (180, 116), (76, 116)]), ic.lin(SIL, 76, 0, 180, 0), "#1d1f22", 1.3)
    ic.path(poly([(96, 30), (160, 30), (166, 100), (90, 100)]), fill="#1d1f22")
    ic.path(poly([(99, 33), (157, 33), (162, 97), (93, 97)]), fill=ic.lin([(0, "#9ae0f6"), (1, "#2a7ab8")], 0, 33, 0, 97))
    for k in range(3):
        ic.path(rrect(104 + k * 2, 44 + k * 14, 40 - k * 8, 6, 3), fill="#0d2a4a", op=0.85)
    ic.path(rrect(118, 20, 20, 4, 2), fill="#2a2c30")
    # hinge barrel
    ic.solid(rrect(72, 114, 112, 18, 9), ic.lin([(0, "#f4f5f7"), (0.5, "#9aa0a7"), (1, "#5a5f66")], 0, 114, 0, 132), "#1d1f22", 1.2)
    # base with the keypad
    ic.solid(poly([(74, 132), (182, 132), (172, 228), (84, 228)]), ic.lin(SIL, 74, 0, 182, 0), "#1d1f22", 1.3)
    ic.solid(rrect(108, 138, 40, 16, 8), ic.lin([(0, "#e3e6e9"), (1, "#8f949b")], 0, 138, 0, 154), "#3a3d42", 0.9)
    for r in range(4):
        for c_ in range(3):
            x = 94 + c_ * 24 + r * 0.6
            y = 160 + r * 16
            ic.path(rrect(x, y, 20, 12, 4), fill="#3a3d42")
            ic.path(rrect(x + 0.6, y + 0.6, 18.8, 10.6, 3.6), fill=ic.lin([(0, "#ffffff"), (1, "#c9ccd1")], 0, y, 0, y + 12))
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 222, 108, 8, 0.6)
    # coiled cord from the handset's end down to the side
    for k in range(8):
        ic.path(ellipse(216 + k * 1.2, 104 + k * 9, 7, 3.2), stroke="#3a0a08", sw=3.4)
        ic.path(ellipse(216 + k * 1.2, 104 + k * 9, 7, 3.2), stroke=shade(RED, 0.1), sw=1.8)
    # body: a domed red base
    body = "M26 210Q20 210 24 196L56 96Q60 84 74 84H182Q196 84 200 96L232 196Q236 210 230 210Z"
    ic.solid(body, ic.lin([(0, shade(RED, 0.45)), (0.45, RED), (1, shade(RED, -0.5))], 0, 84, 0, 210), "#2a0604", 1.4)
    ic.path("M70 90Q128 84 186 90", stroke="#ffd2cc", sw=1.6, op=0.8)
    # finger dial: a chrome plate with ten holes, a stop and a paper centre
    cx, cy, R = 128, 154, 46
    ic.solid(circle(cx, cy, R), ic.lin([(0, "#ffffff"), (0.5, "#c3c7cc"), (1, "#6a6f76")], cx - R, cy - R, cx + R, cy + R), "#1d1f22", 1.3)
    for k in range(10):
        a = math.radians(-60 - k * 28)
        hx, hy = cx + 33 * math.cos(a), cy + 33 * math.sin(a)
        ic.path(circle(hx, hy, 8), fill="#2a0604")
        ic.path(circle(hx, hy, 6.8), fill=ic.lin([(0, shade(RED, -0.4)), (1, RED)], 0, hy - 7, 0, hy + 7))
    ic.path(circle(cx, cy, 17), fill="#f2ead8")
    ic.path(circle(cx, cy, 17), stroke="#8a7a5a", sw=1)
    ic.path(rrect(cx - 9, cy - 3, 18, 6, 3), fill="#c8a060")
    ic.path(f"M{cx + 38} {cy + 28}L{cx + 48} {cy + 36}", stroke="#c3c7cc", sw=3, extra=' stroke-linecap="round"')
    # handset across the top in its cradle: two cups and the grip
    hs = "M30 60Q24 40 46 34L76 30Q90 30 96 42L160 42Q166 30 180 30L210 34Q232 40 226 60L218 84Q214 94 200 92L176 88Q164 84 164 72H92Q92 84 80 88L56 92Q42 94 38 84Z"
    ic.solid(hs, ic.lin([(0, shade(RED, 0.5)), (0.5, RED), (1, shade(RED, -0.45))], 0, 30, 0, 94), "#2a0604", 1.4)
    ic.path("M48 38L76 34Q86 34 92 44", stroke="#ffd2cc", sw=2, op=0.8, extra=' stroke-linecap="round"')
    ic.path("M100 46H156", stroke="#ffd2cc", sw=2, op=0.7, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
