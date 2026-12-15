"""Printer error / warning: three different objects, each a printer problem you can see.
a  Paper jam — a white desk printer with a crumpled page caught in its slot and its red lamp lit.
b  Empty cartridge — an ink cartridge held up with its window showing no ink left, a last drop on the nozzle.
c  Out of paper — the printer's paper drawer pulled open and empty, a red lamp blinking on the panel.
   (round 2, SKEUOPEAR SR2, 2026-12-01: amber LCD with an empty-tray glyph, keys, lift plate, size marks, pick-up rollers, front lip with grip)
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, shade, f
from .shapes import ellipse
from .devkit import lamp, label_lines
from .kit2 import level_line

TITLES = {"a": "Paper jam", "b": "Empty cartridge", "c": "Out of paper"}


def body(ic: Icon, Y=104):
    ic.solid(poly([(28, Y), (228, Y), (240, Y + 22), (16, Y + 22)]), ic.lin([(0, "#f4f5f7"), (1, "#d9dce0")], 0, Y, 0, Y + 22), "#3a3d42", 1.2)
    ic.solid(rrect(16, Y + 20, 224, 76, 10), ic.lin([(0, "#f4f5f7"), (0.6, "#d9dce0"), (1, "#a9aeb5")], 0, Y + 20, 0, Y + 96), "#3a3d42", 1.4)
    ic.path(f"M24 {Y + 22}H232", stroke="#fff", sw=1.4)
    ic.path(rrect(58, Y + 46, 140, 10, 4), fill="#2a2c30")


def a() -> str:
    ic = Icon()
    ic.contact(128, 220, 116, 8, 0.6)
    body(ic)
    lamp(ic, 214, 140, 3.4, "#f2574a")
    ic.path(circle(214, 140, 14), fill=ic.rad([(0, "#ff4a2a", 0.5), (1, "#ff4a2a", 0)], 214, 140, 14))
    # crumpled page: folded facets, lighter and darker, bulging out of the slot
    facets = [([(70, 156), (110, 128), (128, 162)], "#ffffff"), ([(110, 128), (150, 112), (140, 158), (128, 162)], "#d9dce0"),
              ([(150, 112), (196, 136), (176, 162), (140, 158)], "#f4f5f7"), ([(70, 156), (128, 162), (96, 196), (60, 178)], "#c9ccd1"),
              ([(128, 162), (176, 162), (190, 192), (140, 206), (96, 196)], "#eef0f2"), ([(150, 112), (138, 82), (176, 96), (196, 136)], "#e3e6e9"),
              ([(110, 128), (96, 96), (138, 82), (150, 112)], "#ffffff")]
    for pts, col in facets:
        ic.solid(poly(pts), col, "#6a6f76", 0.7)
    for (x0, y0, x1, y1) in ((104, 104, 126, 116), (152, 98, 170, 110), (100, 176, 132, 182)):
        ic.path(f"M{x0} {y0}L{x1} {y1}", stroke="#9aa0a7", sw=2)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 60, 6, 0.55)
    X, Y, W, H = 66, 18, 124, 186
    ic.solid(rrect(X, Y, W, H, 10), ic.lin([(0, "#3a3d42"), (0.5, "#1d1f22"), (1, "#0b0c0e")], X, 0, X + W, 0), "#000", 1.4)
    ic.path(f"M{X + 10} {Y + 1.6}H{X + W - 10}", stroke="#8a8f96", sw=1.1)
    # label with the colour swatch
    ic.path(rrect(X + 14, Y + 16, W - 28, 50, 3), fill="#f2f2ee")
    ic.path(rrect(X + 20, Y + 22, 30, 38, 2), fill="#2ab0d8")
    label_lines(ic, X + 58, Y + 26, [44, 30, 38], 10, 4, "#5a5f66")
    # ink window: empty, a thin film of colour left at the very bottom
    ic.solid(rrect(X + 30, Y + 80, W - 60, 84, 6), "#d8e4ec", "#000", 1.2)
    ic.path(rrect(X + 33, Y + 155, W - 66, 6, 3), fill="#2ab0d8")
    for k in range(5):
        ic.path(f"M{X + 36} {Y + 90 + k * 14}H{X + 46}", stroke="#5a6a7a", sw=1.4)
    ic.path(rrect(X + 36, Y + 86, 8, 60, 4), fill="#fff", op=0.6)
    # nozzle plate and the last drop
    ic.solid(rrect(X + 30, Y + H - 4, W - 60, 14, 3), ic.lin([(0, "#e0b44a"), (1, "#9c7420")], 0, Y + H, 0, Y + H + 10), "#3a2a08", 1)
    ic.solid("M128 216C122 224 122 232 128 232C134 232 134 224 128 216Z", ic.lin([(0, "#7ad8f6"), (1, "#1a8ab8")], 0, 216, 0, 232), "#0a3a4a", 0.9)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 228, 116, 8, 0.6)
    body(ic, 62)
    # panel: an amber LCD showing an empty-tray glyph, the red lamp blinking, two keys
    ic.solid(rrect(176, 84, 40, 21, 3), "#2a2c30", "#1d1f22", 0.8)
    ic.path(rrect(179, 87, 34, 15, 1.5), fill=ic.lin([(0, "#f8d890"), (1, "#d8a850")], 0, 87, 0, 102))
    ic.path(poly([(186, 91), (200, 91), (204, 98), (182, 98)]), fill="#5a3a10")
    ic.path(rrect(205, 89, 4, 7, 1.5), fill="#d8352a")
    ic.path(rrect(205, 97.6, 4, 3, 1.5), fill="#d8352a")
    lamp(ic, 40, 94, 3.4, "#f2574a")
    ic.path(circle(40, 94, 14), fill=ic.rad([(0, "#ff4a2a", 0.5), (1, "#ff4a2a", 0)], 40, 94, 14))
    for k in range(2):
        ic.solid(rrect(56 + k * 14, 90, 10, 8, 2.5), ic.lin([(0, "#f4f5f7"), (1, "#9aa0a7")], 0, 90, 0, 98), "#3a3d42", 0.6)
    # the empty drawer pulled out: side walls, the floor with its lift plate, size marks and guides, the pick-up
    # rollers at the back under the printer, and the drawer's front lip with a finger grip
    ic.solid(poly([(42, 156), (214, 156), (236, 222), (20, 222)]), ic.lin([(0, "#6a6f76"), (1, "#2a2c30")], 0, 156, 0, 222), "#0b0c0e", 1.2)
    ic.path(poly([(52, 160), (204, 160), (222, 212), (34, 212)]), fill=ic.lin([(0, "#16171a"), (1, "#3a3d42")], 0, 160, 0, 212))
    ic.path(poly([(84, 172), (172, 172), (180, 204), (76, 204)]), fill=ic.lin([(0, "#4a4e54"), (1, "#6a6f76")], 0, 172, 0, 204))
    for k in range(2):
        ic.path(rrect(112 + k * 22, 184, 10, 8, 3), fill="#2a2c30")
    for k in range(5):
        level_line(ic, 36 + k * 3 + 8, 170 + k * 8, 36 + k * 3 + 20, 170 + k * 8, "#8f949b", 1.0)
    for x0, x1 in ((66, 56), (190, 200)):
        ic.solid(poly([(x0 - 4, 166), (x0 + 4, 166), (x1 + 4, 208), (x1 - 4, 208)]), ic.lin([(0, "#c9ccd1"), (1, "#7b8087")], x0 - 4, 0, x0 + 4, 0), "#0b0c0e", 0.8)
    for rx_ in (96, 148):
        ic.solid(rrect(rx_, 158, 14, 8, 3), ic.lin([(0, "#6a6f76"), (1, "#1d1f22")], 0, 158, 0, 166), "#000000", 0.6)
    ic.solid(rrect(20, 214, 216, 14, 4), ic.lin([(0, "#e3e6e9"), (1, "#9aa0a7")], 0, 214, 0, 228), "#3a3d42", 1.1)
    ic.path(rrect(104, 218, 48, 6, 3), fill="#5a5f66")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
