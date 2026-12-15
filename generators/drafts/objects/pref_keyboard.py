"""Keyboard (preferences-desktop-keyboard) — redone in round AC (IC3, 2026-11-25): the user said "horrible, and all three
look the same". Not a whole keyboard (the keyboard device has three) and no typewriter keys or piano (shortcuts pane):
a  Keycap and switch — one big cream keycap lifted off its switch: the red cross stem, the clear housing, the spring
   inside; the cap's dished top printed with a K.
b  Stenotype — a court reporter's black stenotype on its chrome pole: two rows of keys and the vowel keys, the folded
   paper tape rising out of its tray at the back.
c  Typing chart — a folded card typing chart standing on the desk: four rows of keys coloured by which finger types
   them, the home keys marked with bumps.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse, bolt
from . import kit2
from . import letters as L

TITLES = {"a": "Keycap and switch", "b": "Stenotype", "c": "Typing chart"}
RIM = "#15181b"


def a() -> str:
    ic = Icon()
    ic.contact(128, 232, 70, 7, 0.55)
    # the switch: a clear housing on a dark base, the red cross stem rising out of it, a spring seen through the clear top
    ic.solid("M76 190H180L188 222H68Z", ic.lin([(0, "#3a3d41"), (1, "#141517")], 0, 190, 0, 222), RIM, 1.2)
    ic.solid(rrect(84, 160, 88, 34, 4), ic.lin([(0, "#e8eef2"), (0.5, "#b8c4cc"), (1, "#8a96a0")], 84, 160, 172, 194), RIM, 1.2)
    ic.path(rrect(88, 164, 80, 6, 2), fill="#ffffff", op=0.6)
    for k in range(5):                                          # the spring: level coils seen through the housing
        ic.path(rrect(104, 170 + k * 4.4, 48, 2.4, 1.2), fill="#7a8088")
    ic.solid(rrect(120, 128, 16, 36, 2), "#d8382c", RIM, 1.0)          # stem post
    ic.solid(rrect(112, 132, 32, 8, 2), "#d8382c", RIM, 1.0)           # stem cross arm
    ic.path(rrect(122, 130, 4, 30, 1.5), fill="#f48a7a")
    # the keycap, lifted: sculpted sides (wider at its foot), a dished top
    cap = "M46 112L62 28C64 20 70 16 78 16H178C186 16 192 20 194 28L210 112C211 118 207 122 200 122H56C49 122 45 118 46 112Z"
    ic.solid(cap, ic.lin([(0, "#f4efe2"), (0.6, "#dcd4c0"), (1, "#b4aa92")], 0, 16, 0, 122), RIM, 1.4)
    top = rrect(72, 24, 112, 74, 14)
    ic.path(top, fill=ic.rad([(0, "#e4dccb"), (0.7, "#f6f2e8"), (1, "#fffdf6")], 128, 66, 70))
    ic.path(rrect(48, 108, 160, 12, 5), fill="#9a917c", op=0.55)        # the shaded foot of the sculpted skirt
    ic.add(L.paths("K", 128, 60, 40, "#2a2c30"))
    # the gap: a soft shadow of the cap falling on the switch
    ic.path(ellipse(128, 160, 52, 6), fill="#000", op=0.25)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 70, 7, 0.55)
    # the pole and its foot
    ic.solid(rrect(121, 150, 14, 76, 3), ic.lin([(0, "#6d737a"), (0.3, "#eef1f3"), (1, "#4a4f55")], 121, 0, 135, 0), RIM, 1.0)
    for d in ("M128 224L84 232", "M128 224L172 232"):
        kit2.rod(ic, d, core=5, rim=1.5, body="#5a6066", light="#c8ced4")
    # the paper tape: folded zig-zag stack rising out of the tray at the back (level folds)
    ic.solid(rrect(86, 22, 84, 62, 2), "#f6f4ec", RIM, 1.2)
    for k in range(1, 8):
        kit2.level_line(ic, 88, 22 + k * 7.6, 168, 22 + k * 7.6, "#b8b4a6", 1.0)
    for k in range(7):                                          # printed steno strokes: short level marks
        for j in range(4):
            ic.path(rrect(96 + j * 18 + (k % 2) * 6, 25 + k * 7.6, 8, 2.4, 1), fill="#4a4c55")
    # the machine body: black, a slanted front where the keys sit
    body = "M40 92H216C222 92 226 96 226 102L234 150C235 158 230 162 222 162H34C26 162 21 158 22 150L30 102C30 96 34 92 40 92Z"
    ic.solid(body, ic.lin([(0, "#4a4e54"), (0.25, "#2a2d31"), (1, "#0f1012")], 0, 92, 0, 162), RIM, 1.3)
    ic.path(rrect(40, 94, 176, 6, 3), fill="#6a7078", op=0.8)
    # two rows of consonant keys (left and right banks), the four vowel keys below in the middle
    for row, y in enumerate((106, 124)):
        for i in range(10):
            x = 42 + i * 17.6 + (8 if i >= 5 else 0)
            ic.path(rrect(x, y, 14, 14 if row == 0 else 16, 3), fill=RIM)
            ic.path(rrect(x + 1, y + 1, 12, 12 if row == 0 else 14, 2.4), fill=ic.lin([(0, "#f4f2ea"), (1, "#c8c4b6")], 0, y, 0, y + 16))
    for i in range(4):
        x = 88 + i * 22
        ic.path(rrect(x, 144, 18, 14, 3), fill=RIM)
        ic.path(rrect(x + 1, 145, 16, 12, 2.4), fill=ic.lin([(0, "#fff0c0"), (1, "#d8b860")], 0, 144, 0, 158))
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 220, 112, 9, 0.5)
    # a folded card: the back leaf peeks above the front (≥ 4 units, parallel), the front leaf carries the chart
    ic.solid(rrect(24, 44, 208, 12, 3), "#c8bfa8", RIM, 1.1)
    ic.solid(rrect(16, 52, 224, 162, 5), ic.lin([(0, "#fbf8ef"), (1, "#e6dfcc")], 0, 52, 0, 214), RIM, 1.3)
    # finger zones: little pinky, ring, middle, index (two columns), then mirrored
    zone = ("#e05a4a", "#f0a030", "#e8d040", "#5ab85a", "#5ab85a", "#4a9ad8", "#4a9ad8", "#e8d040", "#f0a030", "#e05a4a")
    rows = ((10, 0), (10, 6), (9, 10), (7, 16))
    k = 19.0
    for r, (n, off) in enumerate(rows):
        y = 70 + r * 30
        for i in range(n):
            x = 26 + off + i * k
            col = zone[min(i, 9)]
            ic.path(rrect(x, y, k - 3, 24, 3), fill=shade(col, -0.45))
            ic.path(rrect(x + 1, y + 1, k - 5, 21, 2.4), fill=ic.lin([(0, shade(col, 0.25)), (1, col)], 0, y, 0, y + 24))
            if r == 2 and i in (3, 6):                               # home keys F and J: a small bump
                ic.path(rrect(x + (k - 3) / 2 - 4, y + 17, 8, 3, 1.5), fill="#ffffff")
    # the space bar
    ic.path(rrect(70, 192, 116, 16, 4), fill="#6a6458")
    ic.path(rrect(71, 193, 114, 14, 3), fill=ic.lin([(0, "#f4f0e6"), (1, "#cfc8b4")], 0, 192, 0, 208))
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
