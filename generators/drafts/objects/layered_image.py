"""Layered images (PSD) — Mountain Lion file type, redrawn in round AC (IC2, 2026-11-25): three objects.
a  Printed page — three picture layers stacked with an offset (sky, hills, a red ball), a layers list under them with
   the top one selected; the type on a blue band.
b  Animation cels — a painted background and two clear acetate cels hanging on a steel peg bar, each cel a little
   longer than the one under it, the type marked on masking tape on the front cel.
c  Terrain model — a stepped cardboard contour model of a hill, one cut layer per height band, on a base with a plate.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse
from . import doc as D
from . import letters as L
from . import kit2

TITLES = {"a": "Printed page", "b": "Animation cels", "c": "Terrain model"}
BLUE = "#3b6fd8"
LABEL = "PSD"


def checker(ic: Icon, x, y, w, h, cell=8):
    """The transparency checkerboard: light grey squares on white (opaque, snapped)."""
    ic.path(rrect(x, y, w, h, 0), fill="#ffffff")
    for r in range(int(h // cell)):
        for c in range(int(w // cell)):
            if (r + c) % 2:
                ic.path(rrect(x + c * cell, y + r * cell, cell, cell, 0), fill="#dcdce2")


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    ink = "#2a2a33"
    for k in range(3):
        x, y, w, h = 58 + k * 16, 62 + k * 14, 96, 72
        ic.path(rrect(x + 2, y + 3, w, h, 1), fill="#000000", op=0.18)
        ic.solid(rrect(x, y, w, h, 1), "#ffffff", "#5a5a66", 0.8)
        if k == 0:
            ic.path(rrect(x, y, w, h, 1), fill=ic.lin([(0, "#4a7ad0"), (1, "#bcd8f4")], 0, y, 0, y + h))
        else:
            checker(ic, x, y, w, h)
            if k == 1:
                ic.path(f"M{x} {y + 46}Q{x + 30} {y + 26} {x + 56} {y + 44}T{x + 96} {y + 40}V{y + h}H{x}Z", fill="#3a8a4a")
            else:
                ic.path(circle(x + 56, y + 40, 18), fill=ic.rad([(0, "#ff8a7a"), (1, "#b02a1a")], x + 50, y + 34, 22))
    for i in range(3):
        y = 164 + i * 9
        sel = i == 0
        if sel:
            ic.path(rrect(58, y - 1.5, 140, 8, 1), fill=mix(BLUE, "#ffffff", 0.25))
        ic.path(rrect(62, y, 6, 5, 1), fill="#ffffff" if sel else ink)
        ic.path(rrect(74, y + 1, 60 - i * 10, 3, 1.5), fill="#ffffff" if sel else "#5a5a66")
    D.foot_label(ic, LABEL, BLUE, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    # the painted background on paper, shortest
    ic.solid(rrect(40, 40, 176, 136, 1), ic.lin([(0, "#f0a070"), (0.6, "#f8d8a0"), (1, "#a8c8e8")], 0, 40, 0, 176), "#3a3a44", 1.2)
    ic.path(circle(160, 96, 16), fill="#fff4c0")
    # cel 1 (hills) and cel 2 (a bird), clear sheets each a little longer, their painting on top
    for k, bot in ((1, 198), (2, 228)):
        ic.path(rrect(38, 40, 180, bot - 40, 1), fill="#e8f4ff", op=0.1)
        ic.path(rrect(38, 176, 180, bot - 176, 0), fill="#cfe4f4", op=0.22)           # the clear sheet below the paper
        ic.path(rrect(38, 40, 180, bot - 40, 1), fill="none", stroke="#e8f4ff", sw=2.4, op=0.75)
        if k == 1:
            ic.path("M40 150Q80 112 118 140T216 128V176H40Z", fill="#3a7a4a")
            ic.path("M40 162Q100 140 150 160T216 156V176H40Z", fill="#2a5a36")
        else:
            # a bird in flight: body and two wings as filled shapes, a dark ink outline (painted cel)
            ic.path("M84 92Q100 74 122 88Q142 70 166 78Q146 86 136 100Q120 108 104 102Q92 104 84 92Z", fill="#ffffff",
                    stroke="#1a1a22", sw=2.4, extra=' stroke-linejoin="round"')
            ic.path(circle(92, 92, 2.6), fill="#1a1a22")
            ic.path("M82 90L74 94L84 96Z", fill="#f0a030")
    # a strip of masking tape on the front cel with the type marked on it
    ic.solid(rrect(84, 199, 88, 26, 1), ic.lin([(0, "#fbf2d8"), (1, "#e4d4a8")], 0, 199, 0, 225), "#8a7a50", 0.8)
    ic.add(L.label(LABEL, 128, 212, 22, shade(BLUE, -0.2), 76))
    # the peg bar over the top edges: steel with a round centre peg and two flat ones
    ic.solid(rrect(24, 26, 208, 16, 3), ic.lin([(0, "#f4f6f8"), (0.5, "#b8bec6"), (1, "#5a6068")], 0, 26, 0, 42), "#1d1f22", 1.2)
    ic.path("M28 28H228", stroke="#ffffff", sw=1.6, op=0.8)
    for x, w in ((56, 24), (128, 10), (200, 24)):
        ic.solid(rrect(x - w / 2, 40, w, 10, 3), ic.lin([(0, "#e8ebee"), (1, "#7a8088")], 0, 40, 0, 50), "#1d1f22", 0.9)
    return ic.svg()


def _blob(cx, cy, rx, ry, k, n=96):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        m = 1 + 0.07 * math.sin(3 * t + k * 1.3) + 0.04 * math.sin(5 * t + k)
        pts.append((cx + rx * m * math.cos(t), cy + ry * m * math.sin(t)))
    return pts


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 112, 7, 0.5)
    ic.solid(rrect(12, 176, 232, 50, 4), ic.lin([(0, "#6a5040"), (0.5, "#4a3424"), (1, "#2a1c12")], 0, 176, 0, 226), "#120a04", 1.2)
    D.plate(ic, 128, 208, 96, 30, LABEL, metal=("#fbe6a8", "#d6ac4a", "#8a6420"), ink="#3a2808", rim="#4a3208")
    cols = ("#6aa84a", "#9ac060", "#d8c890", "#b8946a", "#f4f4f0")
    for k in range(5):
        cx, cy = 124 + k * 3, 160 - k * 20
        rx, ry = 106 - k * 20, 30 - k * 3.6
        top = _blob(cx, cy, rx, ry, k)
        side = [(x, y + 9) for x, y in top]
        ic.path(poly(side), fill=shade(cols[k], -0.45), stroke="#1a120a", sw=2.4, extra=' stroke-linejoin="round"')
        ic.path(poly(top), fill=ic.lin([(0, shade(cols[k], 0.25)), (1, shade(cols[k], -0.1))], cx - rx, cy - ry, cx + rx, cy + ry))
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
