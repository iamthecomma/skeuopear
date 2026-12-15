"""Log files (LOG) — Mountain Lion file type, redrawn in round AC (IC2, 2026-11-25): three objects.
a  Printed page — timestamped lines: a grey time column, a coloured level mark (green, amber, one red), the message;
   the type on a slate band.
b  Time card — a buff clocking-in card standing in its steel wall rack, the week's in/out times stamped in purple
   (one late one in red), the type printed in its header.
c  Tally counter — a steel counter with five black number wheels behind a glass window, the units wheel in red, a
   knurled reset knob on its side, the type on a plate.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, f, shade, mix
from . import doc as D
from . import letters as L
from . import kit2

TITLES = {"a": "Printed page", "b": "Time card", "c": "Tally counter"}
SLATE = "#7b8794"
LABEL = "LOG"


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    levels = ("#2e9a5a", "#2e9a5a", "#e0a030", "#2e9a5a", "#2e9a5a", "#d0403a", "#2e9a5a", "#e0a030", "#2e9a5a",
              "#2e9a5a", "#2e9a5a", "#2e9a5a", "#e0a030")
    for i, lv in enumerate(levels):
        y = 30 + i * 12
        right = 160 if y < 60 else 198
        ic.path(rrect(58, y, 26, 4, 1.5), fill="#9a9aa4")
        ic.path(rrect(89, y - 0.5, 5, 5, 1), fill=lv)
        w = (right - 100) * (0.95, 0.7, 0.85, 0.6, 0.9, 0.78)[i % 6]
        ic.path(rrect(100, y, w, 4, 1.5), fill="#d0403a" if lv == "#d0403a" else "#4a4a55")
    D.foot_label(ic, LABEL, SLATE, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 226, 96, 7, 0.5)
    # the card (behind the rack's pocket)
    ic.solid(rrect(62, 18, 132, 188, 2), ic.lin([(0, "#fbf0d0"), (1, "#e4d2a0")], 0, 18, 0, 206), "#6a5a30", 1.2)
    ic.path("M64 20H192", stroke="#ffffff", sw=1.6, op=0.8)
    ic.add(L.label(LABEL, 128, 36, 22, "#2a2a33", 100))
    ic.path(rrect(70, 50, 116, 3, 0), fill="#8a2a22")
    # the grid: a day column and IN / OUT columns, stamped times as purple digit groups
    for i in range(7):
        y = 58 + i * 14
        ic.path(rrect(70, y + 13, 116, 1.6, 0), fill="#c8b480")
        ic.path(rrect(74, y + 4, 10, 6, 1), fill="#8a7a50")
        if i < 5:
            late = i == 3
            ic.add(L.paths("0802" if not late else "0917", 118, y + 7, 8.5, "#c0302a" if late else "#5a3a9a", 40))
            ic.add(L.paths("1704", 162, y + 7, 8.5, "#5a3a9a", 40))
    for x in (96, 140):
        ic.path(rrect(x, 56, 1.6, 98, 0), fill="#c8b480")
    # the rack's steel pocket over the card's foot, its rolled top edge
    ic.solid(rrect(40, 150, 176, 66, 3), ic.lin([(0, "#e8ebee"), (0.5, "#a9b0b8"), (1, "#5a6068")], 0, 150, 0, 216), "#1d1f22", 1.2)
    kit2.rod(ic, "M42 152H214", core=6, rim=1.5)
    for x in (54, 202):
        ic.solid(circle(x, 190, 4.4), ic.lin([(0, "#f4f6f8"), (1, "#5a6068")], x - 4, 186, x + 4, 194), "#1d1f22", 0.9)
        ic.path(f"M{x - 2.4} 190H{x + 2.4}", stroke="#3a3e44", sw=1.4)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(124, 214, 108, 8, 0.55)
    steel = lambda y0, y1: ic.lin([(0, "#f4f6f8"), (0.45, "#c0c6cc"), (1, "#5a6068")], 0, y0, 0, y1)
    # the reset knob on the right side (behind the housing's edge), knurled
    ic.solid(rrect(218, 100, 22, 46, 5), ic.lin([(0, "#e8ebee"), (0.5, "#9aa1a9"), (1, "#4a4f56")], 0, 100, 0, 146), "#1d1f22", 1.2)
    for y in range(104, 144, 5):
        ic.path(rrect(226, y, 14, 2.4, 0), fill="#5a6068")
    # the housing and its mounting flange
    ic.solid(rrect(10, 180, 222, 20, 3), steel(180, 200), "#1d1f22", 1.2)
    ic.solid(rrect(16, 66, 210, 120, 12), steel(66, 186), "#1d1f22", 1.2)
    ic.path("M28 69H214", stroke="#ffffff", sw=1.6, op=0.85)
    # the window: five number wheels, drums shaded top and bottom; every digit fits inside its wheel (no rolling digit
    # spilling past the window)
    ic.solid(rrect(34, 84, 174, 60, 4), "#0c0d10", "#000000", 1.0)
    drum = lambda: ic.lin([(0, "#0c0d10"), (0.3, "#3a3e46"), (0.5, "#4a4f58"), (0.7, "#3a3e46"), (1, "#0c0d10")], 0, 86, 0, 142)
    for i, ch in enumerate("00427"):
        x = 40 + i * 33.5
        ic.path(rrect(x, 86, 30, 56, 2), fill=drum())
        ic.add(L.paths(ch, x + 15, 114, 30, "#f4f4f0" if i < 4 else "#ff8a6a"))
    ic.path(rrect(36, 86, 170, 14, 3), fill="#ffffff", op=0.12)                          # glass glint
    D.plate(ic, 121, 163, 96, 30, LABEL)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
