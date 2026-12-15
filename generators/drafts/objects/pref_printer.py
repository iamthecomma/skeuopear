"""Printers (preferences-devices-printer) — redone in round AC (IC3, 2026-11-25): the user said "improve and be creative,
all three look the same". The printer DEVICE (printer.py) is an inkjet, a laser and a label printer, so the pane gets three
ways of printing that are not a desk printer (ICON-CLASHES C):
a  Drum duplicator — a sage enamel office duplicator: the inked drum with its violet stencil on top, a hand crank at the
   side, blank sheets on the feed shelf and a fresh sheet of violet lines coming out over the front.
b  Woodblock print — a cherry-wood block, its raised mountain-and-sun inked vermilion (mirrored), in front of the washi
   sheet printed from it, signed with a red seal.
c  Hand press — a black cast-iron hand press with a crimson head and gold lining: the platen over the bed, the bar handle
   with its wooden grip, a printed sheet lying on the bed.
(Planned c was a fax machine: swapped, its silhouette is a desk printer's.)
"""
from __future__ import annotations

from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse, bolt
from . import kit2
from . import placekit as PK

TITLES = {"a": "Drum duplicator", "b": "Woodblock print", "c": "Hand press"}
RIM = "#15181b"
VIOLET = "#5a3a9a"
VERMILION = "#d8442a"


def a() -> str:
    ic = Icon()
    ic.contact(128, 226, 108, 8, 0.5)
    # feed shelf on the left with a stack of blank sheets
    ic.solid(rrect(10, 134, 60, 10, 3), ic.lin([(0, "#c8d0c0"), (1, "#6a7466")], 0, 134, 0, 144), RIM, 1.1)
    for k in range(4):
        y = 118 + k * 4
        ic.solid(rrect(14, y, 54, 4, 1), "#fbfaf4" if k % 2 == 0 else "#e8e6dc", "#8a8a80", 0.5)
    # the cabinet: sage enamel, two feet, a lit top edge
    for x in (52, 190):
        ic.solid(rrect(x, 206, 16, 16, 3), "#2a2d30", RIM, 1.0)
    ic.solid(rrect(40, 140, 176, 70, 10), ic.lin([(0, "#a8c0a0"), (0.5, "#7a9a72"), (1, "#3e5a3a")], 0, 140, 0, 210), RIM, 1.2)
    ic.path(rrect(46, 144, 164, 6, 3), fill="#cfe0c8", op=0.8)
    # the drum: a cylinder lying across the top, steel ends, the violet stencil wrapped round it
    ic.solid(rrect(54, 76, 148, 70, 14), ic.lin([(0, "#5a6168"), (0.2, "#f2f4f6"), (0.5, "#b4bbc2"), (1, "#3e4448")],
                                                 0, 76, 0, 146), RIM, 1.2)
    ic.path(rrect(72, 80, 112, 62, 4), fill=ic.lin([(0, "#8a6ac8"), (0.22, "#c0a8f0"), (0.5, VIOLET), (1, "#2a1a50")],
                                                    0, 80, 0, 142))
    for k, w in enumerate((88, 70, 92, 60, 80)):
        kit2.level_line(ic, 84, 92 + k * 9, 84 + w, 92 + k * 9, mix("#ffffff", VIOLET, 0.55), 2)
    # the right hub and the crank: arm down to a wooden handle
    ic.solid(ellipse(204, 111, 9, 30), ic.lin([(0, "#e8ecef"), (1, "#5a6168")], 196, 0, 214, 0), RIM, 1.1)
    kit2.rod(ic, "M208 108L232 152", core=6, rim=1.6, body="#9aa1a8", light="#f4f6f8")
    ic.path(circle(208, 108, 9), fill=RIM)
    ic.path(circle(208, 108, 7.6), fill=ic.rad([(0, "#ffffff"), (1, "#6a7178")], 205, 105, 10))
    ic.solid(rrect(224, 148, 18, 34, 7), ic.lin([(0, "#c88a4a"), (0.4, "#e8b070"), (1, "#6a3a14")], 224, 0, 242, 0), RIM, 1.1)
    # the fresh print coming out from under the drum over the cabinet front
    ic.path(rrect(84, 146, 90, 6, 1), fill="#000", op=0.35)
    ic.solid(rrect(80, 138, 96, 76, 2), ic.lin([(0, "#fffdf6"), (1, "#e6e0d0")], 0, 138, 0, 214), "#5a5448", 0.9)
    for k, w in enumerate((62, 74, 50, 70, 58, 40)):
        kit2.level_line(ic, 90, 152 + k * 9, 90 + w, 152 + k * 9, mix(VIOLET, "#fffdf6", 0.85), 2.4)
    ic.path(rrect(80, 206, 96, 8, 2), fill="#000", op=0.12)
    return ic.svg()


def _motif():
    """Mountain with a snow line and a sun: one filled outline on a 100 box."""
    mountain = PK.polygon([(4, 92), (42, 30), (50, 24), (58, 30), (96, 92)], 5)
    snow = PK.polygon([(36, 42), (42, 32), (50, 26), (58, 32), (64, 42), (57, 38), (50, 44), (43, 38)], 2)
    sun = PK.disc(80, 20, 13)
    return PK.U(mountain, sun), snow


def b() -> str:
    ic = Icon()
    ic.contact(150, 230, 100, 8, 0.5)
    # the print: a washi sheet hanging level behind, the motif in vermilion, a red seal at the corner
    ic.path(rrect(20, 20, 150, 150, 2), fill="#000", op=0.25)
    ic.solid(rrect(16, 14, 150, 152, 2), ic.lin([(0, "#fffaf0"), (1, "#eee4cc")], 0, 14, 0, 166), "#6a5a40", 0.9)
    mot, snow = _motif()
    ic.path(PK.to_d(mot, 90, 82, 108), fill=VERMILION, extra=PK.EO)
    ic.path(PK.to_d(snow, 90, 82, 108), fill="#fffaf0", extra=PK.EO)
    for k in range(3):
        kit2.level_line(ic, 44, 140 + k * 7, 136, 140 + k * 7, mix(VERMILION, "#fffaf0", 0.75), 2.4)
    ic.solid(rrect(30, 130, 14, 18, 2), "#c0281a", "#7a1208", 0.6)
    # the block: cherry wood, a top face seen from above and its front edge, carved and inked
    x, y, w, h = 92, 106, 148, 100
    ic.solid(rrect(x, y + h - 4, w, 26, 4), ic.lin([(0, "#8a4a22"), (1, "#4a2410")], 0, y + h, 0, y + h + 22), RIM, 1.2)
    for gx in range(x + 10, x + w - 4, 12):
        kit2.level_line(ic, gx, y + h + 6, gx, y + h + 18, "#5a2e14", 1.6)
    ic.solid(rrect(x, y, w, h, 4), ic.lin([(0, "#e8b888"), (0.6, "#c88a58"), (1, "#a86a3a")], x, y, x + w, y + h), RIM, 1.2)
    ic.path(rrect(x + 6, y + 6, w - 12, h - 12, 2), fill=ic.lin([(0, "#a8683a"), (1, "#c0824e")], 0, y, 0, y + h))
    for gy in range(y + 12, y + h - 8, 8):
        kit2.level_line(ic, x + 10, gy, x + w - 10, gy, "#b0703e", 1.2)
    # the raised motif, mirrored (sun on the left): a lit relief edge then the inked face
    from PySide6.QtGui import QTransform
    flip = QTransform(-1, 0, 0, 1, 100, 0)
    mm = flip.map(mot)
    sm = flip.map(snow)
    cx, cy, s = x + w / 2, y + h / 2 + 2, 76
    ic.path(PK.to_d(mm, cx, cy, s, 2.4, 2.4), fill="#5a2a10", extra=PK.EO)
    ic.path(PK.to_d(mm, cx, cy, s, -1.2, -1.2), fill="#f0c898", extra=PK.EO)
    ic.path(PK.to_d(mm, cx, cy, s), fill=ic.lin([(0, "#e85a3a"), (1, "#a82a14")], cx - 40, cy - 40, cx + 40, cy + 40), extra=PK.EO)
    ic.path(PK.to_d(sm, cx, cy, s), fill="#d8a070", extra=PK.EO)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 230, 112, 8, 0.55)
    iron = lambda x0, x1: ic.lin([(0, "#3a3f44"), (0.3, "#6a7278"), (0.6, "#2a2e32"), (1, "#121416")], x0, 0, x1, 0)
    GOLD = "#e0b040"
    # the foot
    ic.solid(rrect(28, 204, 200, 18, 5), ic.lin([(0, "#4a5056"), (1, "#16181a")], 0, 204, 0, 222), RIM, 1.2)
    # the two pillars with plumb gold lining
    for x in (46, 186):
        ic.solid(rrect(x, 50, 24, 158, 4), iron(x, x + 24), RIM, 1.2)
        kit2.level_line(ic, x + 6, 66, x + 6, 196, GOLD, 2.4)
    # the head: an arched casting painted crimson, a gold boss
    head = "M40 84V64C40 30 216 30 216 64V84Z"
    ic.solid(head, ic.lin([(0, "#e05a48"), (0.5, "#a82a20"), (1, "#5a120c")], 0, 34, 0, 84), RIM, 1.3)
    kit2.crescent(ic, 128, 120, 84, 4, 212, 328, "#ffd0c0", 0.5)
    ic.path(circle(128, 60, 11), fill=RIM)
    ic.path(circle(128, 60, 9.6), fill=ic.rad([(0, "#fff0b0"), (0.5, GOLD), (1, "#7a5410")], 125, 57, 12))
    # the screw and the platen
    ic.solid(rrect(118, 84, 20, 30, 3), ic.lin([(0, "#6a7178"), (0.35, "#e8ecef"), (1, "#3a3f44")], 118, 0, 138, 0), RIM, 1.0)
    for gy in range(88, 112, 6):
        kit2.level_line(ic, 120, gy, 136, gy, "#4a5056", 1.6)
    # the bar handle out to the right, a wooden grip at its end
    kit2.rod(ic, "M138 100L214 124", core=7, rim=1.6, body="#7a8188", light="#e8ecef")
    kit2.rod(ic, "M206 121L236 130", core=12, rim=1.6, body="#a8642c", light="#e8a868")
    ic.solid(rrect(74, 112, 108, 20, 4), ic.lin([(0, "#c8ced4"), (0.4, "#8a9198"), (1, "#3a3f44")], 0, 112, 0, 132), RIM, 1.2)
    # the bed in perspective with a printed sheet lying on it
    bed = poly([(36, 150), (220, 150), (238, 176), (18, 176)])
    ic.solid(bed, ic.lin([(0, "#5a6066"), (1, "#2a2e32")], 0, 150, 0, 176), RIM, 1.2)
    ic.solid(rrect(18, 176, 220, 10, 2), ic.lin([(0, "#2a2e32"), (1, "#101214")], 0, 176, 0, 186), RIM, 1.0)
    ic.solid(poly([(84, 154), (172, 154), (178, 172), (78, 172)]), "#2a2420", RIM, 0.6)
    ic.solid(poly([(40, 154), (76, 154), (70, 172), (30, 172)]), "#fffaf0", "#6a6050", 0.7)
    for k in range(3):
        kit2.level_line(ic, 42 - k * 2, 158 + k * 5, 70 - k * 2, 158 + k * 5, "#2a2420", 1.6)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
