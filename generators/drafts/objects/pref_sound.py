"""Sound (preferences-desktop-sound) — redone in round AC (IC3, 2026-11-25): the user said "horrible, be creative, all the
same". No speaker, horn, microphone or headphones (devices); three things about sound itself:
a  Tuning fork — a steel tuning fork standing on its little walnut resonance box, the sound hole in its side, the tines
   ringing.
b  Volume knob — a big knurled aluminium knob on a black plate, the scale of dots around it lighting up to 8 of 11.
c  Wind chimes — five brass tubes of falling length hanging from a round walnut top, the clapper and its sail below.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse, bolt
from . import kit2

TITLES = {"a": "Tuning fork", "b": "Volume knob", "c": "Wind chimes"}
RIM = "#15181b"


def a() -> str:
    ic = Icon()
    ic.contact(128, 228, 104, 8, 0.5)
    # the box: walnut, a sound hole in its front, a lit top edge
    ic.solid(rrect(22, 150, 212, 74, 6), ic.lin([(0, "#b07a46"), (0.5, "#8a5428"), (1, "#4a2a12")], 0, 150, 0, 224), RIM, 1.3)
    ic.path(rrect(28, 154, 200, 6, 3), fill="#e0b080", op=0.75)
    for gy in range(168, 220, 9):
        kit2.level_line(ic, 30, gy, 226, gy, "#7a4a22", 1.0)
    ic.path(ellipse(176, 190, 26, 16), fill=RIM)
    ic.path(ellipse(176, 190, 24.6, 14.6), fill=ic.rad([(0, "#0a0604"), (1, "#2a1608")], 178, 194, 26))
    # the fork: a stem in a turned foot on the box, two tines rising from a U
    steel = ic.lin([(0, "#6a7178"), (0.3, "#f4f6f8"), (0.6, "#b9c0c6"), (1, "#4a5056")], 0, 0, 1, 0)
    ic.solid(rrect(88, 136, 40, 16, 4), ic.lin([(0, "#e8ecef"), (1, "#6a7178")], 0, 136, 0, 152), RIM, 1.1)
    ic.solid(rrect(101, 108, 14, 34, 3), ic.lin([(0, "#6a7178"), (0.35, "#f4f6f8"), (1, "#4a5056")], 101, 0, 115, 0), RIM, 1.1)
    fork = "M78 22H94V86C94 96 100 100 108 100C116 100 122 96 122 86V22H138V86C138 104 126 116 108 116C90 116 78 104 78 86Z"
    ic.solid(fork, ic.lin([(0, "#5a6168"), (0.2, "#f4f6f8"), (0.45, "#aab1b7"), (0.7, "#e8ecef"), (1, "#4a5056")], 78, 0, 138, 0), RIM, 1.2)
    # ringing: filled arcs off both tines' tips
    for side, x in ((-1, 78), (1, 138)):
        for k in range(3):
            kit2.crescent(ic, x, 44, 16 + k * 12, 5, 150 if side < 0 else -30, 210 if side < 0 else 30, "#9ad0ff", 0.85 - k * 0.22)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 228, 100, 8, 0.5)
    # the plate: brushed black, four screws
    ic.solid(rrect(22, 22, 212, 200, 18), ic.lin([(0, "#3a3d41"), (1, "#121315")], 0, 22, 0, 222), RIM, 1.3)
    ic.path(rrect(30, 26, 196, 8, 4), fill="#5a5e63", op=0.8)
    for bx, by in ((40, 40), (216, 40), (40, 204), (216, 204)):
        bolt(ic, bx, by, 4)
    cx, cy = 128, 124
    # the scale: eleven dots on a 270° arc, eight lit (green → amber → red)
    for k in range(11):
        a0 = math.radians(135 + k * 27)
        x, y = cx + 86 * math.cos(a0), cy + 86 * math.sin(a0)
        lit = k < 8
        col = ("#3ad06a" if k < 5 else "#f0b030" if k < 8 else "#e0483a") if lit else "#3a3d41"
        if lit:
            ic.path(circle(x, y, 10), fill=ic.rad([(0, col, 0.5), (1, col, 0)], x, y, 10))
        ic.path(circle(x, y, 5), fill=RIM)
        ic.path(circle(x, y, 4), fill=col)
    # the knob: knurled skirt (repeated notches), then the top with its pointer line
    ic.path(circle(cx, cy, 64), fill=RIM)
    ic.path(circle(cx, cy, 62.6), fill=ic.lin([(0, "#f4f6f8"), (0.5, "#a8aeb5"), (1, "#5a6067")], cx - 50, cy - 50, cx + 50, cy + 50))
    for k in range(48):
        a0 = math.radians(k * 7.5)
        x0, y0 = cx + 56 * math.cos(a0), cy + 56 * math.sin(a0)
        x1, y1 = cx + 62 * math.cos(a0), cy + 62 * math.sin(a0)
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#5a6067", sw=2.4)
    face = kit2.round_rim(ic, cx, cy, 50, band=8, lit="#ffffff", mid="#c8ced4", shade_="#7a8188")
    ic.path(circle(cx, cy, face), fill=ic.rad([(0, "#ffffff"), (0.6, "#dfe3e7"), (1, "#b4bac1")], cx - 14, cy - 16, face * 1.3))
    ang = math.radians(135 + 7 * 27)
    px, py = cx + (face - 8) * math.cos(ang), cy + (face - 8) * math.sin(ang)
    ic.path(f"M{f(cx + 10 * math.cos(ang))} {f(cy + 10 * math.sin(ang))}L{f(px)} {f(py)}", stroke="#e0483a", sw=5, extra=' stroke-linecap="round"')
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 70, 6, 0.4)
    # the hanging cord and ring at the top
    kit2.rod(ic, "M128 6V34", core=4, rim=1.5, body="#c8b48a", light="#f4ead0")
    # the round top seen a little from below: a walnut disc
    ic.solid(ellipse(128, 40, 76, 14), ic.lin([(0, "#b07a46"), (0.5, "#8a5428"), (1, "#4a2a12")], 52, 0, 204, 0), RIM, 1.3)
    ic.path(ellipse(128, 36, 70, 8), fill="#c89058", op=0.8)
    # five brass tubes of falling length, on short strings (plumb)
    tubes = ((72, 150), (100, 176), (128, 196), (156, 168), (184, 140))
    for x, bot in tubes:
        ic.path(rrect(x - 1.2, 46, 2.4, 14, 1), fill="#6a5a3a")
        ic.solid(rrect(x - 9, 60, 18, bot - 60, 4), ic.lin([(0, "#7a5214"), (0.25, "#fbe7a6"), (0.5, "#d4a640"), (1, "#5e3e0c")], x - 9, 0, x + 9, 0), RIM, 1.1)
        ic.path(ellipse(x, 62, 7, 2.4), fill="#3a2608")
    # the clapper (a disc in the middle) and its sail below, on the centre string
    ic.path(rrect(127, 46, 2.4, 170, 1), fill="#6a5a3a")
    ic.solid(ellipse(128, 120, 22, 7), ic.lin([(0, "#c89058"), (1, "#5a3414")], 106, 0, 150, 0), RIM, 1.0)
    ic.solid("M114 206H142L136 236H120Z", ic.lin([(0, "#e8c890"), (1, "#a8703c")], 114, 0, 142, 0), RIM, 1.0)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
