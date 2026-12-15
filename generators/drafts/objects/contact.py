"""Contacts (VCF, vCard) — Mountain Lion file type, redrawn in round AC (IC2, 2026-11-25): three objects.
a  Printed page — a contact card printed on the page: portrait, name and title, phone / mail / address lines with their
   little marks; the type on a grey band.
b  Business card — a thick white business card with one corner bent over, showing its blue back; the type in the logo
   square, the name and details printed beside it.
c  Calling card on a salver — a cream calling card lying on an oval silver tray with a raised rim on little ball feet,
   the type engraved on the card.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse
from . import doc as D
from . import letters as L
from . import kit2

TITLES = {"a": "Printed page", "b": "Business card", "c": "Calling card on a salver"}
GREY = "#8a8f96"
LABEL = "VCF"
BLUEGREY = "#4a6a8a"


def person(ic: Icon, cx, cy, r, bg, fg):
    """A portrait: a round frame, head and shoulders (the shoulders cut by geometry along the circle's own arc)."""
    ic.path(circle(cx, cy, r), fill=bg)
    ic.path(circle(cx, cy - r * 0.22, r * 0.34), fill=fg)
    import math
    yb = cy + r * 0.28
    dx = math.sqrt(max(0.0, r * r - (yb - cy) ** 2)) * 0.98
    ic.path(f"M{f(cx - dx)} {f(yb + 8)}Q{f(cx)} {f(yb - r * 0.32)} {f(cx + dx)} {f(yb + 8)}"
            f"A{f(r)} {f(r)} 0 0 1 {f(cx - dx)} {f(yb + 8)}Z", fill=fg)


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    ic.solid(rrect(58, 64, 140, 78, 4), "#ffffff", "#8a8a94", 0.9)
    person(ic, 84, 92, 18, "#c8d4e0", "#6a7a8a")
    ic.path(rrect(110, 78, 74, 7, 2), fill="#2a2a33")
    ic.path(rrect(110, 90, 52, 4, 1.5), fill="#8a8a94")
    for i, col in enumerate(("#3fae5a", "#3b8fe0", "#e5534b")):
        y = 102 + i * 11
        ic.path(circle(114, y + 2, 3), fill=col)
        ic.path(rrect(121, y, (58, 66, 48)[i], 4, 1.5), fill="#5a5a66")
    for i in range(3):
        ic.path(rrect(60, 154 + i * 9, 130 * (0.55 if i == 2 else 1), 3, 1.2), fill="#8a8a94")
    D.foot_label(ic, LABEL, GREY, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 208, 110, 8, 0.55)
    # the card with its top-right corner bent down (the flap shows the back, its shadow on the front)
    x0, y0, x1, y1, k = 16, 58, 240, 196, 46
    ic.solid(f"M{x0 + 3} {y0}H{x1 - k}L{x1} {y0 + k}V{y1 - 3}Q{x1} {y1} {x1 - 3} {y1}H{x0 + 3}Q{x0} {y1} {x0} {y1 - 3}V{y0 + 3}"
             f"Q{x0} {y0} {x0 + 3} {y0}Z", ic.lin([(0, "#ffffff"), (1, "#e8e6e0")], 0, y0, 0, y1), "#4a4a50", 1.2)
    ic.path(f"M{x0 + 2} {y0 + 2}H{x1 - k - 2}", stroke="#ffffff", sw=1.6, op=0.9)
    # the logo square with the type, name, title, details
    ic.path(rrect(30, 76, 64, 64, 4), fill=ic.lin([(0, shade(BLUEGREY, 0.2)), (1, shade(BLUEGREY, -0.2))], 30, 76, 94, 140))
    ic.add(L.label(LABEL, 62, 108, 24, "#ffffff", 54, under=shade(BLUEGREY, -0.5)))
    ic.path(rrect(108, 84, 70, 9, 2), fill="#2a2a33")
    ic.path(rrect(108, 100, 50, 5, 2), fill="#8a8a94")
    for i in range(3):
        ic.path(rrect(108, 128 + i * 12, (96, 80, 108)[i], 4, 1.5), fill="#5a5a66")
    ic.path(rrect(30, 176, 196, 3, 0), fill=BLUEGREY)
    # the bent corner
    fx, fy = x1 - k, y0 + k
    ic.path(f"M{fx} {y0 + 2}L{fx} {fy}H{x1 - 2}Z", fill="#000000", op=0.22)
    ic.solid(f"M{fx} {y0}L{x1} {fy}H{fx + 6}Q{fx} {fy} {fx} {fy - 6}Z",
             ic.lin([(0, shade(BLUEGREY, 0.35)), (1, shade(BLUEGREY, -0.25))], fx, fy, fx + k * 0.6, fy - k * 0.6), "#1a2a3a", 1.0)
    return ic.svg()


def c() -> str:
    ic = Icon()
    cx, cy, rx, ry = 128, 148, 112, 58
    ic.contact(cx, cy + ry + 8, 104, 8, 0.5)
    for x in (cx - 70, cx, cx + 70):                                                    # ball feet
        ic.solid(circle(x, cy + ry - 2 + (6 if x == cx else 0), 7), ic.rad([(0, "#ffffff"), (0.5, "#b8bec6"), (1, "#4a4f56")],
                 x - 2, cy + ry - 4, 9), "#1d1f22", 1.0)
    # the salver: one dark rim, a raised band lit by a gradient (≥ 8), the dished face
    ic.path(ellipse(cx, cy, rx + 1.2, ry + 1.2), fill="#1d1f22")
    ic.path(ellipse(cx, cy, rx, ry), fill=ic.lin([(0, "#ffffff"), (0.4, "#c8ced4"), (1, "#5a6068")], cx - rx, cy - ry, cx + rx, cy + ry))
    ic.path(ellipse(cx, cy + 2, rx - 14, ry - 10), fill=ic.lin([(0, "#6a7078"), (0.5, "#c8ced4"), (1, "#f4f6f8")], 0, cy - ry, 0, cy + ry))
    ic.path(ellipse(cx - 30, cy - 18, 40, 8), fill="#ffffff", op=0.35)
    # the card lying on it (a trapezoid: the far edge shorter), its shadow first
    card = poly([(70, 112), (186, 112), (200, 170), (56, 170)])
    ic.path(poly([(74, 118), (190, 118), (204, 176), (60, 176)]), fill="#000000", op=0.25)
    ic.solid(card, ic.lin([(0, "#fffaf0"), (1, "#ece2c8")], 0, 112, 0, 170), "#6a5a3a", 1.1)
    ic.add(L.label(LABEL, 128, 136, 24, "#2a2a33", 90))
    ic.path(rrect(96, 154, 64, 3, 1.5), fill="#8a8070")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
