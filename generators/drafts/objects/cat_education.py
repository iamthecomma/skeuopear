"""Menu category Education: three different objects.
   (round 2, SKEUOPEAR SR4, 2026-12-01, the user: "Redo all three" — the graduation-cap patch, the leather school
   satchel and the books with an apple are rejected and kept in history; never reuse them.)
a  Patch — the embroidered merit-badge patch (catkit.py) with a brown owl perched on a yellow pencil.
b  School hand bell — a brass bell with a turned black handle, swung to ring the start of the lesson.
c  Crayon tin — a red tin opened, its lid labelled CRAYONS, a row of wax crayons in many colours standing in it, one
   lying in front.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, mix, f
from .shapes import ellipse
from . import catkit as K
from . import kit2
from . import letters as L

TITLES = {"a": "Patch", "b": "School hand bell", "c": "Crayon tin"}
RIM = "#1e1408"
BRASS = [(0, "#5a3e06"), (0.2, "#b8862a"), (0.45, "#fff0b0"), (0.65, "#d8a838"), (1, "#5a3e06")]


def a() -> str:
    return K.patch(Icon(), "#2a5a4a", "#d8b060", K.owl_pencil)


def b() -> str:
    ic = Icon()
    ic.contact(128, 228, 84, 8, 0.5)
    lc = ' stroke-linecap="round" stroke-linejoin="round"'
    # ring lines off the swinging bell
    for (r, op) in ((96, 0.9), (112, 0.6)):
        kit2.crescent(ic, 140, 150, r, 6, 300, 350, "#ffd060", op)
        kit2.crescent(ic, 140, 150, r, 6, 130, 170, "#ffd060", op)
    with ic.group(transform="rotate(-24 128 150)"):
        # handle: a turned black wooden grip on a brass collar
        ic.solid("M118 30C112 30 110 40 114 50C118 60 114 70 116 84H140C142 70 138 60 142 50C146 40 144 30 138 30Z",
                 ic.lin([(0, "#0a0a0c"), (0.35, "#5a5a62"), (0.6, "#1a1a1e"), (1, "#0a0a0c")], 110, 0, 146, 0), RIM, 1.3)
        ic.path(ellipse(128, 32, 10, 4), fill="#3a3a40")
        ic.solid(rrect(112, 82, 32, 14, 4), ic.lin(BRASS, 112, 0, 144, 0), RIM, 1.2)
        # the bell: a flared brass dome
        bell = "M114 96C96 98 90 120 88 150C86 176 70 190 62 198H194C186 190 170 176 168 150C166 120 160 98 142 96Z"
        ic.solid(bell, ic.lin(BRASS, 62, 0, 194, 0), RIM, 1.4)
        ic.solid(ellipse(128, 198, 66, 12), ic.lin([(0, "#3a2604"), (1, "#8a6010")], 0, 186, 0, 210), RIM, 1.3)
        ic.path(ellipse(128, 196, 58, 8), fill="#1a1004")
        ic.solid(circle(140, 206, 11), ic.rad([(0, "#c8ccd4"), (1, "#3a3e46")], 137, 203, 12), RIM, 1.2)
        for y, w in ((128, 40), (172, 56)):
            ic.path(f"M{128 - w} {y}Q128 {y + 6} {128 + w} {y}", stroke="#7a5408", sw=2.4)
        ic.path("M100 110C94 130 92 160 80 186", stroke="#fff8d8", sw=4, op=0.7, extra=lc)
    return ic.svg()


CRAYONS = ("#d82a22", "#f08a1a", "#f2c81a", "#3aa84a", "#2a8ad8", "#2a4ab0", "#8a3ab8", "#e85a9a")


def _crayon(ic, x, y, w, h, col):
    """An upright wax crayon: the cone tip, the paper wrapper with two dark bands."""
    ic.solid(f"M{x} {y + 18}C{x} {y + 8} {x + w * 0.3} {y} {x + w / 2} {y}C{x + w * 0.7} {y} {x + w} {y + 8} {x + w} {y + 18}Z",
             ic.lin([(0, shade(col, 0.35)), (1, shade(col, -0.3))], x, 0, x + w, 0), RIM, 1.1)
    ic.solid(rrect(x, y + 18, w, h, 1.5), ic.lin([(0, shade(col, 0.2)), (0.4, col), (1, shade(col, -0.45))], x, 0, x + w, 0), RIM, 1.1)
    for yy in (y + 24, y + h + 8):
        ic.path(rrect(x, yy, w, 4, 0), fill=shade(col, -0.55))


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 104, 8, 0.55)
    red = lambda y0, y1: ic.lin([(0, "#ff7a6a"), (0.35, "#c8221c"), (1, "#6a0a08")], 0, y0, 0, y1)
    # the lid, lifted and standing behind
    ic.solid(rrect(30, 28, 196, 74, 10), red(28, 102), RIM, 1.4)
    ic.path(rrect(38, 36, 180, 58, 6), stroke="#ffb0a0", sw=1.6)
    ic.solid(rrect(52, 44, 152, 42, 6), ic.lin([(0, "#fff8e0"), (1, "#e8d8b0")], 0, 44, 0, 86), "#5a4a28", 1)
    ic.add(L.paths("CRAYONS", 128, 65, 20, "#c8221c", maxw=132))
    # the crayons standing in the tin
    for k, col in enumerate(CRAYONS):
        _crayon(ic, 40 + k * 22.4, 88 + (k % 3) * 6, 19, 56, col)
    # the tin's front
    ic.solid(rrect(30, 140, 196, 72, 9), red(140, 212), RIM, 1.4)
    ic.path("M38 144H218", stroke="#ffb0a0", sw=1.8)
    ic.solid(rrect(58, 158, 140, 36, 5), ic.lin([(0, "#fff8e0"), (1, "#e8d8b0")], 0, 158, 0, 194), "#5a4a28", 1)
    for k, col in enumerate(CRAYONS):
        ic.path(rrect(70 + k * 15, 168, 10, 16, 3), fill=col)
    # one crayon lying in front
    with ic.group(transform="rotate(-90 0 0) translate(-224 58)"):
        _crayon(ic, 0, 0, 19, 80, "#2a8ad8")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
