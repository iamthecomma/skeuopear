"""PDF documents — Mountain Lion file type, redrawn in round AC (IC2, 2026-11-25): three objects.
a  Printed page — a magazine page: masthead, headline, a landscape photo across the top, two columns and a red pull-quote;
   the type on a red band.
b  Poster tube — a kraft mailing tube with a white end cap, a rolled poster poking out of the open end, the type on its
   shipping label.
c  Tri-fold leaflet — a glossy leaflet standing half open, seen straight on: a round photo on each wing, the inside spread
   with a photo and columns, the type on a red band at its foot.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse
from . import doc as D
from . import letters as L
from . import kit2

TITLES = {"a": "Printed page", "b": "Poster tube", "c": "Tri-fold leaflet"}
RED = "#e5534b"
LABEL = "PDF"


def photo(ic: Icon, x, y, w, h):
    """A little landscape photo: sky, sun, two hills."""
    ic.solid(rrect(x, y, w, h, 1.5), ic.lin([(0, "#5a8ad8"), (1, "#bcd8f4")], 0, y, 0, y + h), "#2a2a33", 0.8)
    ic.path(circle(x + w * 0.74, y + h * 0.32, h * 0.13), fill="#fff2b0")
    ic.path(f"M{f(x)} {f(y + h * 0.72)}Q{f(x + w * 0.3)} {f(y + h * 0.4)} {f(x + w * 0.58)} {f(y + h * 0.7)}"
            f"Q{f(x + w * 0.8)} {f(y + h * 0.55)} {f(x + w)} {f(y + h * 0.66)}V{f(y + h)}H{f(x)}Z", fill="#3a7a4a")
    ic.path(f"M{f(x)} {f(y + h * 0.86)}Q{f(x + w * 0.5)} {f(y + h * 0.7)} {f(x + w)} {f(y + h * 0.88)}V{f(y + h)}H{f(x)}Z",
            fill="#2a5a36")


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    ic.path(rrect(58, 26, 80, 12, 2), fill=RED)
    ic.path(rrect(58, 44, 100, 6, 2), fill="#2a2a33")
    photo(ic, 58, 62, 140, 54)
    for col, x in enumerate((58, 132)):
        for i in range(8):
            y = 124 + i * 8
            if col == 1 and 2 <= i <= 4:
                if i == 2:
                    ic.path(rrect(x, y + 1, 66, 20, 2), fill=mix(RED, "#ffffff", 0.18))
                    ic.path(rrect(x + 6, y + 6, 54, 4, 1.5), fill=RED)
                    ic.path(rrect(x + 6, y + 13, 38, 4, 1.5), fill=RED)
                continue
            ic.path(rrect(x, y, 66 * (0.6 if i % 4 == 3 else 1), 3, 1.2), fill="#55555f")
    D.foot_label(ic, LABEL, RED, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(124, 196, 110, 9, 0.55)
    y0, y1 = 80, 176
    cy, ry = (y0 + y1) / 2, (y1 - y0) / 2
    kraft = ic.lin([(0, "#e8c494"), (0.3, "#d4a868"), (0.7, "#a87a40"), (1, "#6a4a22")], 0, y0, 0, y1)
    # the rolled poster sticking out of the open end (behind the tube's rim), its spiral end facing us
    ic.solid(f"M196 {cy - 30}H232V{cy + 30}H196Z", ic.lin([(0, "#ffffff"), (0.4, "#f4f0e6"), (1, "#c8c0ae")], 0, cy - 30, 0, cy + 30),
             "#5a5448", 1.0)
    ic.path(f"M198 {cy - 30}H230V{cy - 24}H198Z", fill=RED)
    ic.path(ellipse(232, cy, 10, 30), fill="#f4f0e6", stroke="#5a5448", sw=2)
    ic.path(ellipse(232, cy, 4, 12), fill="#8a8070")
    # the tube body, its spiral-wound seams as wide filled bands
    ic.solid(f"M36 {y0}H204V{y1}H36Z", kraft, "#3a2410", 1.2)
    for x in (52, 112, 172):                                   # clearly slanted (≈ 24°), never near plumb (guide Q5)
        ic.path(poly([(x, y0 + 1), (x + 8, y0 + 1), (min(x + 50, 203), y1 - 1), (min(x + 42, 195), y1 - 1)]), fill="#6a4a22", op=0.3)
    # the open end's rim (an ellipse band), and the white cap on the far end
    ic.path(ellipse(204, cy, 12, ry), fill=ic.lin([(0, "#e8c494"), (1, "#6a4a22")], 0, y0, 0, y1), stroke="#3a2410", sw=2.4)
    ic.path(ellipse(204, cy, 4, ry - 10), fill="#2a1a0a")
    ic.solid(f"M20 {y0 - 4}H44V{y1 + 4}H20Z", ic.lin([(0, "#ffffff"), (0.35, "#eceef0"), (1, "#9aa0a8")], 0, y0 - 4, 0, y1 + 4),
             "#30343a", 1.2)
    ic.path(f"M44 {y0 - 2}V{y1 + 2}", stroke="#5a6068", sw=2.4)
    # the shipping label round the tube with the type
    ic.solid(f"M84 {y0 + 10}H164V{y1 - 10}H84Z", ic.lin([(0, "#ffffff"), (0.6, "#f2f0ea"), (1, "#c8c4b8")], 0, y0, 0, y1),
             "#5a5448", 1.0)
    ic.path(f"M84 {y0 + 14}H164", stroke=RED, sw=4)
    ic.add(L.label(LABEL, 124, cy - 4, 26, RED, 70, under=shade(RED, -0.4)))
    for k in range(2):
        ic.path(rrect(94, cy + 18 + k * 8, 60 - k * 18, 3, 1.2), fill="#55555f")
    ic.path(f"M48 {y0 + 6}H84M164 {y0 + 6}H196", stroke="#ffe8c4", sw=2.4, op=0.55)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 230, 106, 7, 0.55)
    gloss = lambda x0, x1, k: ic.lin([(0, shade("#ffffff", 0)), (1, shade("#e4e0d8", k))], x0, 0, x1, 0)
    left = poly([(20, 24), (76, 40), (76, 216), (20, 232)])
    right = poly([(180, 40), (236, 24), (236, 232), (180, 216)])
    ic.solid(left, ic.lin([(0, "#d8d4ca"), (1, "#b8b4aa")], 20, 0, 76, 0), "#4a4a50", 1.2)
    ic.solid(right, ic.lin([(0, "#ffffff"), (1, "#eae6dc")], 180, 0, 236, 0), "#4a4a50", 1.2)
    ic.solid(rrect(76, 40, 104, 176, 0), gloss(76, 180, -0.04), "#4a4a50", 1.2)
    # wings: a round photo each (ellipses: no near-level slanted edges on the foreshortened panels)
    for cx, k in ((48, -0.15), (208, 0.0)):
        ic.path(ellipse(cx, 112, 20, 30), fill=ic.lin([(0, shade("#5a8ad8", k)), (1, shade("#bcd8f4", k))], 0, 82, 0, 142),
                stroke="#2a2a33", sw=1.6)
        ic.path(f"M{cx - 19} 120Q{cx} 100 {cx + 19} 118L{cx + 16} 132Q{cx} 146 {cx - 16} 132Z", fill=shade("#3a7a4a", k))
    ic.path(poly([(28, 32), (68, 43.4), (68, 52), (28, 40.6)]), fill=RED)          # wing title, slope > 15°
    ic.path(poly([(188, 43.4), (228, 32), (228, 40.6), (188, 52)]), fill=RED)
    # the inside spread
    ic.path(rrect(86, 50, 60, 8, 2), fill="#2a2a33")
    photo(ic, 86, 64, 84, 40)
    for i in range(5):
        ic.path(rrect(86, 112 + i * 9, 84 * (0.6 if i == 4 else 1), 3, 1.2), fill="#55555f")
    ic.path(rrect(77.2, 172, 101.6, 42.8, 0), fill=ic.lin([(0, shade(RED, 0.16)), (0.5, RED), (1, shade(RED, -0.22))], 0, 172, 0, 215))
    ic.add(L.label(LABEL, 128, 193, 26, "#ffffff", 80, under=shade(RED, -0.35)))
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
