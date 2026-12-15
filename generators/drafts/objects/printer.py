"""Printer: three different objects.
a  Inkjet printer — a white desk printer: a sheet standing in the feeder at the back, a printed photo sliding out of the front tray.
   (round 2, SKEUOPEAR SR2, 2026-12-01: no near-level slants (sheet, photo plumb; tray clearly raked), paper guides, lid seam, lower case, LCD + keys, photo hanging from the slot)
b  Office laser printer — a tall graphite printer with a paper drawer, a small lit panel and a printed page on its top tray.
c  Label printer — a small rounded sage printer pushing out a long strip of labels, a roll window on its side.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, shade, f
from .devkit import screen_picture, lamp, label_lines, barcode
from .kit2 import level_line

TITLES = {"a": "Inkjet printer", "b": "Office laser printer", "c": "Label printer"}
SAGE = "#8aa88a"


def a() -> str:
    ic = Icon()
    ic.contact(128, 226, 116, 8, 0.6)
    # rear feeder: a grey support standing up, the sheet in it held by two sliding guides (all plumb: no near-level slants)
    ic.solid(rrect(52, 60, 152, 50, 6), ic.lin([(0, "#d9dce0"), (1, "#8f949b")], 0, 60, 0, 110), "#2a2c30", 1.1)
    ic.solid(rrect(72, 16, 112, 92, 2), ic.lin([(0, "#ffffff"), (1, "#e3e6e9")], 0, 16, 0, 108), "#5a5f66", 1)
    label_lines(ic, 84, 30, [70, 84, 62, 78, 50], 9, 3, "#b3b8be")
    for gx in (64, 184):
        ic.solid(rrect(gx, 66, 8, 30, 2), ic.lin([(0, "#6a6f76"), (1, "#3a3d42")], gx, 0, gx + 8, 0), "#1d1f22", 0.8)
    # body: white plastic, the top in perspective (ends clearly raked), a lid seam, a darker lower case
    ic.solid(poly([(28, 104), (228, 104), (240, 126), (16, 126)]), ic.lin([(0, "#f4f5f7"), (1, "#d9dce0")], 0, 104, 0, 126), "#3a3d42", 1.2)
    ic.solid(rrect(16, 124, 224, 80, 10), ic.lin([(0, "#f4f5f7"), (0.5, "#dfe2e6"), (1, "#c3c7cc")], 0, 124, 0, 204), "#3a3d42", 1.2)
    ic.path(rrect(18, 178, 220, 24, 8), fill=ic.lin([(0, "#b9bec5"), (1, "#8f949b")], 0, 178, 0, 202))
    level_line(ic, 24, 127, 232, 127, "#ffffff", 1.4)
    level_line(ic, 24, 177, 232, 177, "#8a9098", 1.0)
    # control panel: power key, a small green LCD with two lines, three keys, two lamps
    ic.solid(circle(36, 142, 7), ic.lin([(0, "#f4f5f7"), (1, "#9aa0a7")], 0, 135, 0, 149), "#3a3d42", 0.9)
    ic.path(circle(36, 142, 2.6), fill="#5fa8e0")
    ic.solid(rrect(198, 134, 32, 18, 3), "#2a2c30", "#1d1f22", 0.8)
    ic.path(rrect(201, 137, 26, 12, 1.5), fill=ic.lin([(0, "#c8e0a0"), (1, "#8aab64")], 0, 137, 0, 149))
    for k, w_ in enumerate((18, 12)):
        ic.path(rrect(204, 139.5 + k * 4.6, w_, 2.4, 1), fill="#3a4a2a")
    for k in range(3):
        ic.solid(rrect(200 + k * 10, 158, 8, 6, 2), ic.lin([(0, "#f4f5f7"), (1, "#9aa0a7")], 0, 158, 0, 164), "#3a3d42", 0.6)
    for k, col in enumerate(("#5fe07a", "#f2c14a")):
        lamp(ic, 30 + k * 12, 164, 2.4, col)
    # output tray pulled out at the foot (clearly raked sides), then the photo hanging out of the slot
    ic.solid(poly([(66, 190), (190, 190), (212, 230), (44, 230)]), ic.lin([(0, "#c9ccd1"), (1, "#7d838b")], 0, 190, 0, 230), "#2a2c30", 1)
    ic.path(rrect(58, 146, 140, 10, 4), fill="#2a2c30")
    ic.solid(rrect(74, 150, 108, 74, 2), "#ffffff", "#5a5f66", 0.9)
    ic.path(rrect(82, 158, 92, 50, 1), fill=ic.lin([(0, "#2f78d6"), (0.62, "#8cc4f2"), (0.63, "#6cbf4a"), (1, "#3d8c34")], 0, 158, 0, 208))
    ic.path(circle(150, 174, 7), fill="#fffbe6")
    ic.path("M82 208C104 196 126 200 150 194S172 196 174 198V208Z", fill="#2f7a2c")
    ic.path(rrect(74, 150, 108, 6, 1), fill="#1d1f22", op=0.35)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 98, 7, 0.6)
    X, Y, W, H = 36, 54, 184, 172
    # the output well on top with a printed page lying in it
    ic.solid(poly([(X + 10, Y - 30), (X + W - 10, Y - 30), (X + W, Y), (X, Y)]), ic.lin([(0, "#4a4d52"), (1, "#2a2c30")], 0, Y - 30, 0, Y), "#000", 1.2)
    ic.solid(poly([(X + 40, Y - 34), (X + W - 40, Y - 34), (X + W - 30, Y - 6), (X + 30, Y - 6)]), ic.lin([(0, "#ffffff"), (1, "#e3e6e9")], 0, Y - 34, 0, Y - 6), "#5a5f66", 0.9)
    for k in range(3):
        ic.path(f"M{X + 50 + k * 2} {Y - 28 + k * 7}H{X + W - 60 + k * 4}", stroke="#8f949b", sw=2.2)
    # body
    ic.solid(rrect(X, Y, W, H, 10), ic.lin([(0, "#5a5f66"), (0.1, "#3a3d42"), (1, "#16171a")], 0, Y, 0, Y + H), "#000", 1.4)
    ic.path(f"M{X + 10} {Y + 1.6}H{X + W - 10}", stroke="#9aa0a7", sw=1.1)
    # front door seam and the paper drawer with its handle and paper-level window
    ic.path(f"M{X + 8} {Y + 96}H{X + W - 8}", stroke="#050506", sw=2)
    ic.path(f"M{X + 8} {Y + 98}H{X + W - 8}", stroke="#5a5f66", sw=1)
    ic.solid(rrect(X + 8, Y + 108, W - 16, 52, 6), ic.lin([(0, "#3a3d42"), (1, "#121315")], 0, Y + 108, 0, Y + 160), "#000", 1.1)
    ic.path(rrect(X + 66, Y + 120, 52, 10, 5), fill="#050506")
    ic.path(rrect(X + 20, Y + 140, 30, 10, 2), fill="#0b0c0e")
    for k in range(5):
        ic.path(f"M{X + 22} {Y + 142 + k * 1.6}H{X + 48}", stroke="#f2f2ee", sw=0.8)
    # panel: lit little screen and keys
    ic.solid(rrect(X + W - 78, Y + 18, 64, 40, 4), "#1d1f22", "#000", 1)
    ic.path(rrect(X + W - 74, Y + 22, 38, 16, 2), fill=ic.lin([(0, "#9ae0f6"), (1, "#3b8ed8")], 0, Y + 22, 0, Y + 38))
    ic.path(rrect(X + W - 70, Y + 27, 24, 3, 1.5), fill="#0d2a4a")
    for k in range(3):
        ic.path(circle(X + W - 68 + k * 12, Y + 48, 3.6), fill="#5a5f66")
    lamp(ic, X + W - 24, Y + 30, 2.8, "#5fe07a")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(124, 214, 104, 7, 0.55)
    # label strip leaving the top slot and curling down to the right
    strip = "M100 76V42Q100 24 118 24H196Q214 24 214 42V156"
    ic.path(strip, stroke="#5a5f66", sw=30, extra=' stroke-linejoin="round"')
    ic.path(strip, stroke=ic.lin([(0, "#ffffff"), (1, "#e3e6e9")], 0, 10, 0, 160), sw=27.4, extra=' stroke-linejoin="round"')
    for k in range(4):
        y = 50 + k * 26
        ic.path(rrect(203, y, 22, 20, 3), fill="#f6e7c0")
        label_lines(ic, 206, y + 5, [15, 10], 6, 2.4, "#3a3d42")
    for k in range(3):
        x = 108 + k * 28
        ic.path(rrect(x, 15, 22, 18, 3), fill="#f6e7c0")
        barcode(ic, x + 3, 19, 16, 10)
    # body: rounded sage box seen from the front, a roll window on its side
    X, Y, W, H = 22, 66, 176, 140
    ic.solid(rrect(X, Y, W, H, 28), ic.lin([(0, shade(SAGE, 0.35)), (0.5, SAGE), (1, shade(SAGE, -0.4))], 0, Y, 0, Y + H), "#1e2a1e", 1.4)
    ic.path(f"M{X + 28} {Y + 1.6}H{X + W - 28}", stroke="#e8f2e8", sw=1.2)
    ic.path(rrect(70, Y + 4, 56, 8, 4), fill="#1e2a1e")
    ic.solid(circle(X + 52, Y + 74, 34), "#2a2c30", "#000", 1.2)
    ic.path(circle(X + 52, Y + 74, 30), fill=ic.rad([(0, "#5a6a80"), (1, "#1a1e26")], X + 44, Y + 64, 36))
    ic.path(circle(X + 52, Y + 74, 22), fill="#f2f2ee")
    ic.path(circle(X + 52, Y + 74, 9), fill="#8f949b")
    ic.path(circle(X + 52, Y + 74, 5), fill="#2a2c30")
    ic.path(f"M{X + 30} {Y + 56}A30 30 0 0 1 {X + 50} {Y + 46}", stroke="#fff", sw=2.4, op=0.7, extra=' stroke-linecap="round"')
    for k, col in enumerate(("#f2f2ee", "#f2f2ee")):
        ic.solid(rrect(X + 108, Y + 56 + k * 32, 46, 22, 8), ic.lin([(0, "#f4f5f7"), (1, "#b3b8be")], 0, Y + 56 + k * 32, 0, Y + 78 + k * 32), "#1e2a1e", 1)
    lamp(ic, X + W - 26, Y + 30, 3, "#5fe07a")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
