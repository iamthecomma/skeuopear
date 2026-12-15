"""Trackpad (preferences-desktop-touchpad) — redone in round AC (IC3, 2026-11-25): the user said "Improve and be creative,
all three look the same". Not a trackpad (the touchpad device has three): three things played with finger movements:
a  Sand tray — a little walnut Zen garden tray, raked lines in the sand curving round a stone: gestures drawn by a hand.
b  Pinscreen — a pin-art toy in its clear frame, a hand's print pushed up out of the field of pins.
c  Theremin — a walnut theremin cabinet: the upright pitch antenna and the volume loop, played without touching.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse, bolt
from . import kit2

TITLES = {"a": "Sand tray", "b": "Pinscreen", "c": "Theremin"}
RIM = "#15181b"


def a() -> str:
    ic = Icon()
    ic.contact(128, 226, 110, 9, 0.5)
    # the tray seen from above at an angle: walnut walls, the sand inside
    ic.solid("M34 70H222L242 214H14Z", ic.lin([(0, "#8a5428"), (1, "#4a2a12")], 0, 70, 0, 214), RIM, 1.3)
    ic.path("M46 80H210L226 200H30Z", fill=ic.lin([(0, "#f2e6c8"), (1, "#d8c49a")], 0, 80, 0, 200))
    ic.path("M34 70H222L224 80H32Z", fill="#c89058")
    # raked lines: level grooves, bending round the stone (filled bands ≥ 2.4, low contrast)
    sx, sy = 150, 138
    for k in range(9):
        y = 92 + k * 12
        pts_top, pts_bot = [], []
        for i in range(41):
            x = 34 + (192) * i / 40
            d = math.hypot((x - sx) / 1.4, y - sy)
            bump = 0.0
            if d < 40:
                bump = (40 - d) * (1 if y < sy else -1) * 0.6
            yy = y - bump
            pts_top.append((x, yy))
            pts_bot.append((x, yy + 2.6))
        xl = 46 - (y - 80) * 16 / 120
        xr = 210 + (y - 80) * 16 / 120
        pts_top = [(x, yy) for x, yy in pts_top if xl + 2 < x < xr - 2]
        pts_bot = [(x, yy) for x, yy in pts_bot if xl + 2 < x < xr - 2]
        ic.path(poly(pts_top + pts_bot[::-1]), fill="#bfa878")
    # rings round the stone
    for r in (30, 40):
        ic.path(ellipse(sx, sy, r * 1.4, r * 0.8) + " " + ellipse(sx, sy, r * 1.4 - 2.8, r * 0.8 - 2.6), fill="#bfa878", extra=' fill-rule="evenodd"')
    ic.path(ellipse(sx, sy, 34, 20), fill="#e6d6b2")
    # the stone
    ic.solid("M128 140C126 124 140 112 156 114C172 116 180 128 176 140C172 150 132 152 128 140Z",
             ic.lin([(0, "#8a9098"), (1, "#3a3f45")], 128, 112, 176, 152), RIM, 1.2)
    ic.path("M136 128C140 120 150 118 158 119C150 122 144 126 140 132Z", fill="#ffffff", op=0.45)
    # the little rake resting on the rim (clearly diagonal)
    kit2.rod(ic, "M54 196L106 156", core=5, rim=1.5, body="#c89058", light="#f0d0a0")
    ic.solid("M96 150L122 170L114 178L88 158Z", "#a8703c", RIM, 1.0)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 230, 100, 8, 0.5)
    # the frame: clear plastic sides on a black base, the pin field in front
    ic.solid(rrect(26, 20, 204, 200, 10), ic.lin([(0, "#3a3d41"), (1, "#141517")], 0, 20, 0, 220), RIM, 1.3)
    ic.path(rrect(34, 28, 188, 184, 6), fill="#5c636a")
    # the hand print: pins pushed up are lit heads with a longer shaft-shadow; the rest are flat heads (repetition)
    def in_hand(x, y):
        palm = ((x - 130) / 42) ** 2 + ((y - 150) / 44) ** 2 < 1
        fingers = any(abs(x - fx) < 9 and fy < y < 150 for fx, fy in ((96, 92), (116, 66), (138, 60), (158, 74)))
        thumb = abs((x - 180) + (y - 150) * 0.7) < 10 and 120 < y < 170 and x < 196
        return palm or fingers or thumb
    step = 8
    for j in range(23):
        for i in range(23):
            x, y = 38 + i * step + (j % 2) * 4, 32 + j * step
            if x > 220:
                continue
            up = in_hand(x, y)
            if up:
                ic.path(circle(x + 2.4, y + 2.6, 3.4), fill="#24282c")
                ic.path(circle(x, y, 3.4), fill="#eef1f3")
            else:
                ic.path(circle(x, y, 2.6), fill="#8a9198")
    # the glass front: one broad soft reflection (filled)
    ic.path("M40 30H150L60 210H40Z", fill=ic.lin([(0, "#ffffff", 0.16), (1, "#ffffff", 0)], 40, 0, 150, 0))
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 230, 104, 8, 0.5)
    # legs and the cabinet
    for lx in (52, 196):
        ic.solid("M%d 168H%dL%d 228H%dZ" % (lx - 6, lx + 6, lx + 4, lx - 4), ic.lin([(0, "#6a4020"), (1, "#3a1c08")], 0, 168, 0, 228), RIM, 1.0)
    ic.solid(rrect(28, 112, 200, 62, 6), ic.lin([(0, "#c08850"), (0.5, "#8a5428"), (1, "#4a2a12")], 0, 112, 0, 174), RIM, 1.3)
    ic.path(rrect(34, 116, 188, 6, 3), fill="#e0b080", op=0.75)
    # the front: a speaker grille cloth and two knobs
    ic.path(rrect(48, 132, 104, 32, 4), fill="#c8b890")
    for x in range(52, 150, 6):
        kit2.level_line(ic, x, 134, x, 162, "#a89a74", 1.0)
    for kx in (176, 206):
        ic.path(circle(kx, 148, 11), fill=RIM)
        ic.path(circle(kx, 148, 9.6), fill=ic.rad([(0, "#5a5e63"), (1, "#141517")], kx - 3, 145, 12))
        ic.path(rrect(kx - 1.2, 140, 2.4, 7, 1), fill="#e8e8e0")
    # the pitch antenna: a tall chrome rod on the right, the volume loop on the left (rods)
    kit2.rod(ic, "M206 112V18", core=6, rim=1.6, body="#c9ced3", light="#ffffff")
    ic.path(circle(206, 16, 5), fill=RIM)
    ic.path(circle(206, 16, 3.8), fill="#eef1f3")
    kit2.rod(ic, "M42 120V92C42 62 98 62 98 92V102", core=6, rim=1.6, body="#c9ced3", light="#ffffff")
    # a hand's movement near the antenna: three filled arcs (waves)
    for k in range(3):
        kit2.crescent(ic, 206, 70, 22 + k * 14, 5, 150, 210, "#9ad0ff", 0.85 - k * 0.22)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
