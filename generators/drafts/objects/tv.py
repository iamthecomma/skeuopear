"""Television: three different objects (the Display already has a walnut cabinet set; Remote Desktop a portable TV).
a  Flat TV — a wide black panel on a slim centre foot, a football match on the screen: green pitch, white lines, a ball.
   (round 2, SKEUOPEAR SR, "improve detail and edges": pitch lines ≥ 2.4 (1.6 white diagonals flickered), the crowd as
   blocks ≥ 4 units instead of 1.6 dots, players, a far goal, an aluminium chin with a lamp, a lit top edge on the bezel.)
b  Space-age TV — a glossy tomato-red round set on a white tulip foot, its curved screen glowing with a cartoon sky.
c  Portable set — a small grey eighties TV with a curved tube, two dials and a chrome rabbit-ear antenna.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from .devkit import screen_picture, lamp

TITLES = {"a": "Flat TV", "b": "Space-age TV", "c": "Portable set"}
RED = "#d8402e"


def a() -> str:
    ic = Icon()
    ic.contact(128, 222, 92, 6, 0.55)
    ic.solid(ellipse(128, 214, 52, 8), ic.lin([(0, "#6a6f76"), (1, "#1d1f22")], 0, 206, 0, 222), "#000", 1.1)
    ic.path(ellipse(128, 212, 46, 5), fill=ic.lin([(0, "#9aa0a7"), (1, "#4a4d52")], 0, 207, 0, 217))
    ic.solid(rrect(116, 180, 24, 32, 3), ic.lin([(0, "#2a2c30"), (0.4, "#6a6f76"), (1, "#16171a")], 116, 0, 140, 0), "#000", 1.0)
    X, Y, W, H = 8, 44, 240, 144
    ic.solid(rrect(X, Y, W, H, 6), ic.lin([(0, "#3a3d42"), (1, "#0b0c0e")], 0, Y, 0, Y + H), "#000", 1.2)
    ic.path(rrect(X + 6, Y + 1.5, W - 12, 3, 1.5), fill="#6a6f76")
    # aluminium chin under the screen, a lamp at its right
    ic.path(rrect(X + 2, Y + H - 12, W - 4, 10, 4), fill=ic.lin([(0, "#c8ccd1"), (1, "#6a6f76")], 0, Y + H - 12, 0, Y + H - 2))
    ic.path(rrect(122, Y + H - 9, 12, 4, 2), fill="#3a3d42")
    lamp(ic, X + W - 16, Y + H - 7, 1.8, "#f2574a")
    SX, SY, SW, SH = X + 7, Y + 7, W - 14, H - 22
    ic.path(rrect(SX, SY, SW, SH, 2), fill=ic.lin([(0, "#2f78d6"), (0.24, "#8cc4f2"), (0.25, "#3a9a3a"), (1, "#2a7a2a")], 0, SY, 0, SY + SH))
    # the stand opposite: roof, then rows of supporters as small blocks of colour
    ic.path(rrect(SX, SY + SH * 0.12, SW, 6, 0), fill="#c8ccd1")
    ic.path(rrect(SX, SY + SH * 0.12 + 6, SW, 20, 0), fill="#4a3f5a")
    cols = ("#f2c14a", "#e2483c", "#f4f5f7", "#3a6ad8")
    for row in range(2):
        for k in range(28):
            ic.path(rrect(SX + 3 + k * 8 + row * 4, SY + SH * 0.12 + 9 + row * 8, 5, 5, 1.5), fill=cols[(k * 3 + row) % 4])
    # pitch: mowing stripes, then the lines in perspective (filled ≥ 2.4 wide), the far goal, players, the ball
    top, bot = SY + SH * 0.34, SY + SH
    for k in range(4):
        y = top + k * 22
        ic.path(rrect(SX, y, SW, 11, 0), fill="#349034")
    LW = 2.4
    for x0, x1 in ((SX + 14, SX + 66), (SX + SW - 14, SX + SW - 66)):
        ic.path(f"M{f(x0)} {f(bot)}L{f(x1)} {f(top)}", stroke="#f4f5f7", sw=LW)
    ic.path(f"M{SX + 64} {f(top)}H{SX + SW - 64}", stroke="#f4f5f7", sw=LW)
    ic.path(f"M{SX + SW / 2} {f(top)}V{f(bot)}", stroke="#f4f5f7", sw=LW)
    ic.path(ellipse(SX + SW / 2, (top + bot) / 2 + 6, 30, 13), stroke="#f4f5f7", sw=LW)
    gx = SX + SW / 2
    ic.path(f"M{f(gx - 16)} {f(top)}V{f(top - 10)}H{f(gx + 16)}V{f(top)}", stroke="#ffffff", sw=2.4)
    for px, py, shirt in ((SX + 60, top + 36, "#e2483c"), (SX + 150, top + 22, "#3a6ad8"), (SX + 178, top + 52, "#e2483c"),
                          (SX + 96, top + 60, "#3a6ad8")):
        ic.path(rrect(px - 2.5, py, 5, 9, 2), fill=shade(shirt, -0.5))
        ic.path(rrect(px - 3.5, py - 8, 7, 9, 2.5), fill=shirt)
        ic.path(circle(px, py - 11, 3), fill="#e8b890")
    ic.solid(circle(SX + SW / 2 + 44, top + 56, 5), "#ffffff", "#2a2c30", 0.8)
    ic.path(f"M{SX} {SY}H{SX + 80}L{SX} {SY + 70}Z", fill="#fff", op=0.08)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 60, 6, 0.6)
    # tulip foot
    ic.solid(ellipse(128, 222, 50, 10), ic.lin([(0, "#ffffff"), (1, "#b3b8be")], 0, 212, 0, 232), "#3a3d42", 1.2)
    ic.solid("M114 222C118 200 120 188 120 176H136C136 188 138 200 142 222Z", ic.lin([(0, "#c9ccd1"), (0.4, "#ffffff"), (1, "#9aa0a7")], 114, 0, 142, 0), "#3a3d42", 1.1)
    # round red shell
    cx, cy, R = 128, 104, 90
    ic.solid(circle(cx, cy, R), ic.rad([(0, "#ff9a8a"), (0.5, RED), (1, shade(RED, -0.6))], cx - 30, cy - 40, R * 1.4), "#2a0604", 1.4)
    ic.path(f"M{cx - 64} {cy - 50}A82 82 0 0 1 {cx - 10} {cy - 82}", stroke="#fff", sw=5, op=0.7, extra=' stroke-linecap="round"')
    # screen: a rounded tube face in a white bezel
    ic.solid(rrect(cx - 62, cy - 50, 124, 100, 34), "#f4f5f7", "#2a0604", 1.2)
    ic.path(rrect(cx - 56, cy - 44, 112, 88, 30), fill="#16171a")
    ic.path(rrect(cx - 52, cy - 40, 104, 80, 27), fill=ic.lin([(0, "#58a8f2"), (0.7, "#a8d8f8"), (1, "#f6e2a8")], 0, cy - 40, 0, cy + 40))
    for (px, py, s) in ((cx - 24, cy - 14, 1), (cx + 20, cy + 2, 0.8)):
        ic.path(f"M{f(px - 14 * s)} {f(py + 6 * s)}C{f(px - 14 * s)} {f(py - 4 * s)} {f(px - 4 * s)} {f(py - 8 * s)} {f(px)} {f(py - 2 * s)}C{f(px + 6 * s)} {f(py - 10 * s)} {f(px + 18 * s)} {f(py - 4 * s)} {f(px + 16 * s)} {f(py + 6 * s)}Z", fill="#ffffff")
    ic.path(rrect(cx - 48, cy - 36, 50, 24, 14), fill="#fff", op=0.25)
    ic.path(circle(cx + 62, cy + 56, 7), fill=ic.lin([(0, "#ffffff"), (1, "#9aa0a7")], 0, cy + 49, 0, cy + 63))
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 100, 8, 0.6)
    # rabbit ears
    for (x1, y1) in ((70, 10), (196, 18)):
        ic.path(f"M128 52L{x1} {y1}", stroke="#2a2c30", sw=4.4, extra=' stroke-linecap="round"')
        ic.path(f"M128 52L{x1} {y1}", stroke="#e3e6e9", sw=2.4, extra=' stroke-linecap="round"')
        ic.path(circle(x1, y1, 3.6), fill="#c3c7cc")
    ic.solid(ellipse(128, 58, 22, 10), ic.lin([(0, "#5a5f66"), (1, "#1d1f22")], 0, 48, 0, 68), "#000", 1.1)
    # body: warm grey plastic box
    X, Y, W, H = 26, 62, 204, 156
    ic.solid(rrect(X, Y, W, H, 14), ic.lin([(0, "#b3b0a8"), (0.5, "#8f8c84"), (1, "#5a5852")], 0, Y, 0, Y + H), "#1d1c18", 1.4)
    ic.path(f"M{X + 14} {Y + 1.6}H{X + W - 14}", stroke="#e3e0d8", sw=1.2)
    # curved tube screen
    ic.solid(rrect(X + 14, Y + 16, 128, 112, 22), "#1d1f22", "#000", 1.2)
    ic.path(rrect(X + 20, Y + 22, 116, 100, 20), fill=ic.rad([(0, "#9ad0b8"), (0.7, "#4a8a78"), (1, "#1a3a32")], X + 70, Y + 64, 80))
    for k in range(18):
        ic.path(f"M{X + 24} {Y + 28 + k * 5.4}H{X + 132}", stroke="#3a6a5c", sw=0.8, op=0.6)
    ic.path(rrect(X + 28, Y + 28, 50, 26, 13), fill="#fff", op=0.2)
    # dials and the speaker grille at the right
    for k in range(2):
        cy = Y + 36 + k * 40
        ic.solid(circle(X + 174, cy, 14), ic.lin([(0, "#e3e6e9"), (1, "#6a6f76")], 0, cy - 14, 0, cy + 14), "#1d1f22", 1.1)
        ic.path(circle(X + 174, cy, 9), fill="#2a2c30")
        ic.path(f"M{X + 174} {cy}L{X + 174 + 7 * math.cos(-0.8 - k)} {cy + 7 * math.sin(-0.8 - k)}", stroke="#e3e6e9", sw=1.6)
    for k in range(5):
        ic.path(rrect(X + 156, Y + 100 + k * 8, 36, 3.4, 1.7), fill="#3a3832")
    lamp(ic, X + 160, Y + 142, 2.4, "#f2574a")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
