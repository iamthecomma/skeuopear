"""Accessibility (preferences-desktop-accessibility) — redone in round AC (IC3, 2026-11-25): the user said "the three look
almost the same, be creative". Three objects for seeing, hearing and touch:
a  Braille sign — an arched navy sign plate on two screws: the access figure (arms open, in a ring) raised in white,
   a line of Braille dots under it.
b  Ear trumpet — a brass hearing trumpet: a small ear tip, the tube curving round and flaring into a wide bell.
c  Eye chart — a white letter chart on a stand: one big E, rows of letters shrinking, a red line under the row read.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse, bolt
from . import kit2
from . import placekit as PK
from . import letters as L

TITLES = {"a": "Braille sign", "b": "Ear trumpet", "c": "Eye chart"}
RIM = "#15181b"


def _figure():
    """The access figure in a 100 box: head, open arms, body, legs — one outline (Qt union), inside a ring."""
    head = PK.disc(50, 25, 8)
    arms = PK.line([(22, 40), (50, 44), (78, 40)], 8)
    body = PK.line([(50, 42), (50, 62)], 10)
    legs = PK.U(PK.line([(50, 60), (38, 84)], 9), PK.line([(50, 60), (62, 84)], 9))
    ring = PK.D(PK.disc(50, 52, 46), PK.disc(50, 52, 40))
    return PK.U(head, arms, body, legs, ring)


def a() -> str:
    ic = Icon()
    ic.contact(128, 230, 88, 7, 0.5)
    X, Y, W, H = 44, 22, 168, 200
    plate = (f"M{X} {Y + H - 10}V{Y + W / 2}A{W / 2} {W / 2} 0 0 1 {X + W} {Y + W / 2}V{Y + H - 10}"
             f"A10 10 0 0 1 {X + W - 10} {Y + H}H{X + 10}A10 10 0 0 1 {X} {Y + H - 10}Z")
    ic.solid(plate, ic.lin([(0, "#3a5fa8"), (0.5, "#24427e"), (1, "#16294f")], 0, Y, 0, Y + H), RIM, 1.3)
    # a lit band just inside the arch (≥ 8 units, gradient: no second outline)
    kit2.crescent(ic, X + W / 2, Y + W / 2, W / 2 - 1, 7, 190, 300, "#ffffff", 0.3)
    # the raised figure: a dark offset under it (its shadow on the plate), then the white face
    fig = _figure()
    cx, cy, s = 128, 92, 112
    ic.path(PK.to_d(fig, cx, cy, s, 1.6, 2.4), fill="#0c1730", op=0.6, extra=PK.EO)
    ic.path(PK.to_d(fig, cx, cy, s), fill=ic.lin([(0, "#ffffff"), (1, "#d6deea")], 0, cy - s / 2, 0, cy + s / 2), extra=PK.EO)
    # Braille: three cells of raised dots (domes lit from the top-left), on a level line
    cells = ((1, 1, 0, 1, 1, 0), (1, 0, 1, 1, 0, 1), (1, 1, 1, 0, 0, 1), (0, 1, 1, 1, 1, 0))
    for ci, cell in enumerate(cells):
        x0 = 76 + ci * 30
        for k, on in enumerate(cell):
            dx, dy = x0 + (k // 3) * 11, 168 + (k % 3) * 11
            if on:
                ic.path(circle(dx + 0.8, dy + 1.2, 4.2), fill="#0c1730", op=0.7)
                ic.path(circle(dx, dy, 4), fill=ic.rad([(0, "#ffffff"), (0.5, "#e2e8f2"), (1, "#9fb0cc")], dx - 1.4, dy - 1.6, 5.4))
            else:
                ic.path(circle(dx, dy, 1.6), fill="#3a5592")
    for bx in (X + 14, X + W - 14):
        bolt(ic, bx, Y + H - 14, 4)
    return ic.svg()


def _cone(c0, c1, c2, c3, w0, w1, n=40):
    """A tube along a cubic Bézier, widening from w0 to w1: returns the outline points (left side, then right side back)."""
    def pt(t):
        u = 1 - t
        return (u ** 3 * c0[0] + 3 * u * u * t * c1[0] + 3 * u * t * t * c2[0] + t ** 3 * c3[0],
                u ** 3 * c0[1] + 3 * u * u * t * c1[1] + 3 * u * t * t * c2[1] + t ** 3 * c3[1])
    left, right = [], []
    for i in range(n + 1):
        t = i / n
        x, y = pt(t)
        x2, y2 = pt(min(1, t + 0.01)) if t < 1 else pt(t)
        x1, y1 = pt(max(0, t - 0.01))
        dx, dy = x2 - x1, y2 - y1
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        w = (w0 + (w1 - w0) * t ** 1.6) / 2
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    return left, right


def b() -> str:
    ic = Icon()
    ic.contact(140, 226, 90, 8, 0.5)
    c0, c1, c2, c3 = (44, 52), (60, 120), (120, 170), (186, 168)
    left, right = _cone(c0, c1, c2, c3, 16, 70)
    tube = poly(left + right[::-1])
    ic.solid(tube, ic.lin([(0, "#fbe7a6"), (0.4, "#d8aa44"), (0.75, "#a87a20"), (1, "#5e3e0c")], 30, 60, 90, 200), RIM, 1.3)
    # roundness: a lit strip along the upper/outer side (a narrower cone of the same curve), shade along the inner
    hl, hr = _cone((c0[0] - 3, c0[1]), (c1[0] - 8, c1[1] - 4), (c2[0] - 6, c2[1] - 12), (c3[0], c3[1] - 22), 4, 14)
    ic.path(poly(hl + hr[::-1]), fill="#fff4c8", op=0.7)
    # the bell: a wide ellipse opening facing right, its lip lit, its throat dark
    bx, by, rx, ry = 190, 166, 22, 40
    ic.path(ellipse(bx, by, rx + 2.6, ry + 2.6), fill=RIM)
    ic.path(ellipse(bx, by, rx, ry), fill=ic.lin([(0, "#fbe7a6"), (0.5, "#d8aa44"), (1, "#7a5214")], bx - rx, by - ry, bx + rx, by + ry))
    ic.path(ellipse(bx + 3, by + 2, rx - 9, ry - 10), fill=ic.rad([(0, "#1c1206"), (0.6, "#4a3008"), (1, "#8a6018")], bx + 6, by + 6, ry))
    # the ear tip: a small turned knob with its hole
    ic.solid(ellipse(44, 48, 13, 10), ic.lin([(0, "#fbe7a6"), (1, "#7a5214")], 31, 38, 57, 58), RIM, 1.1)
    ic.path(ellipse(43, 46, 5, 3.6), fill="#2a1a06")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 64, 7, 0.55)
    # the stand: a chrome pole on a round foot, the chart clamped on top
    ic.solid(rrect(122, 186, 12, 40, 3), ic.lin([(0, "#6d737a"), (0.3, "#eef1f3"), (1, "#4a4f55")], 122, 0, 134, 0), RIM, 1.0)
    ic.solid(ellipse(128, 226, 46, 8), ic.lin([(0, "#8a9198"), (1, "#2c3035")], 82, 0, 174, 0), RIM, 1.1)
    # the chart board
    X, Y, W, H = 52, 16, 152, 176
    ic.solid(rrect(X, Y, W, H, 4), ic.lin([(0, "#ffffff"), (1, "#e8e6df")], 0, Y, 0, Y + H), RIM, 1.3)
    ic.path(rrect(X + 6, Y + 6, W - 12, 4, 1), fill="#c8362c")                      # printed red top band
    rows = (("E", 52, 54), ("FP", 30, 100), ("TOZ", 20, 132), ("LPED", 14, 156))
    for text, h, cy in rows:
        ic.add(L.paths(text, 128, cy, h, "#1b1d20", maxw=W - 40))
    # the smallest rows: too small to read — level bars, as on a real chart
    for i, (w, y) in enumerate(((96, 170), (84, 178))):
        for k in range(6 + i):
            ic.path(rrect(128 - w / 2 + k * w / (6 + i), y, w / (6 + i) - 4, 4, 1), fill="#2a2c30")
    # the red line under the row being read (level, ≥ 2 units)
    ic.path(rrect(X + 16, 143, W - 32, 3, 1), fill="#d0403a")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
