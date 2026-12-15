"""Speakers: three different objects.
a  Bookshelf speaker — a walnut cabinet with a cream baffle: a black paper woofer in its rubber surround, a silk dome tweeter, a bass port.
b  Horn loudspeaker — a cream public-address horn flaring out of its driver can, bolted to a wall bracket.
c  Portable speaker — a teal fabric cylinder lying on its side, rubber end caps with a passive radiator, a strap loop and buttons.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from .devkit import lamp

TITLES = {"a": "Bookshelf speaker", "b": "Horn loudspeaker", "c": "Portable speaker"}
WALNUT = "#6e4126"
TEAL = "#2e8a8c"


def driver(ic: Icon, cx, cy, r):
    """A cone woofer seen head-on: frame ring, rubber surround, black cone with rings, a domed dust cap."""
    ic.path(circle(cx, cy, r + 3), fill="#1d1f22")
    ic.path(circle(cx, cy, r), fill=ic.rad([(0, "#5a5f66"), (0.85, "#2a2c30"), (1, "#121315")], cx - r * 0.3, cy - r * 0.3, r * 1.2))
    ic.path(circle(cx, cy, r * 0.82), fill=ic.rad([(0, "#2a2c30"), (1, "#0b0c0e")], cx, cy, r * 0.82))
    for k in (0.68, 0.54):
        ic.path(circle(cx, cy, r * k), stroke="#2a2c30", sw=1)
    ic.path(circle(cx, cy, r * 0.3), fill=ic.rad([(0, "#6a6f76"), (0.6, "#2a2c30"), (1, "#0b0c0e")], cx - r * 0.12, cy - r * 0.14, r * 0.36))
    ic.path(f"M{f(cx - r * 0.7)} {f(cy - r * 0.42)}A{f(r * 0.82)} {f(r * 0.82)} 0 0 1 {f(cx - r * 0.2)} {f(cy - r * 0.8)}", stroke="#fff", sw=1.2, op=0.35)


def a() -> str:
    ic = Icon()
    ic.contact(128, 232, 82, 7, 0.6)
    X, Y, W, H = 52, 18, 140, 210
    # side panel in perspective on the right, then the walnut box
    ic.solid(poly([(X + W, Y), (X + W + 16, Y + 10), (X + W + 16, Y + H - 6), (X + W, Y + H)]),
             ic.lin([(0, shade(WALNUT, -0.2)), (1, shade(WALNUT, -0.55))], 0, Y, 0, Y + H), "#1e0f05", 1.2)
    ic.solid(rrect(X, Y, W, H, 5), ic.lin([(0, shade(WALNUT, 0.25)), (1, shade(WALNUT, -0.25))], X, Y, X + W, Y + H), "#1e0f05", 1.3)
    for k in range(9):
        x = X + 4 + k * 4
        ic.path(f"M{x} {Y + 3}C{x + 2} {Y + 60} {x - 2} {Y + 140} {x + 1} {Y + H - 3}", stroke=shade(WALNUT, -0.18 if k % 2 else 0.1), sw=0.8)
    # cream baffle
    BX, BY, BW, BH = X + 10, Y + 10, W - 20, H - 20
    ic.path(rrect(BX, BY, BW, BH, 3), fill=ic.lin([(0, "#f2e8d0"), (1, "#d8c8a6")], 0, BY, 0, BY + BH))
    ic.path(rrect(BX, BY, BW, BH, 3), stroke="#5a3a1e", sw=1.1)
    cx = BX + BW / 2
    # tweeter: a silver plate with a silk dome
    ic.solid(circle(cx, BY + 34, 20), ic.lin([(0, "#f4f5f7"), (1, "#8f949b")], 0, BY + 14, 0, BY + 54), "#2a2c30", 1)
    ic.path(circle(cx, BY + 34, 12), fill="#1d1f22")
    ic.path(circle(cx, BY + 34, 10), fill=ic.rad([(0, "#8a8f96"), (0.6, "#3a3d42"), (1, "#16171a")], cx - 3, BY + 30, 12))
    driver(ic, cx, BY + 108, 46)
    for (sx, sy) in ((cx - 42, BY + 66), (cx + 42, BY + 66), (cx - 42, BY + 150), (cx + 42, BY + 150)):
        ic.path(circle(sx, sy, 2.6), fill="#2a2c30")
    # bass port slot
    ic.solid(rrect(cx - 30, BY + BH - 22, 60, 12, 6), "#0b0c0e", "#3a2a18", 1)
    ic.path(f"M{X + 6} {Y + 1.4}H{X + W - 6}", stroke="#fff", sw=1, op=0.4)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 70, 6, 0.45)
    CREAM = "#ebe0c4"
    # wall bracket: a steel U down to a plate
    ic.solid(rrect(52, 168, 40, 62, 4), ic.lin([(0, "#8f949b"), (1, "#4a4f55")], 0, 168, 0, 230), "#1d1f22", 1.2)
    for y in (180, 218):
        ic.path(circle(72, y, 3.4), fill="#2a2c30")
    ic.solid("M66 170V140Q66 132 74 132H110V144H78V170Z", ic.lin([(0, "#c9ccd1"), (1, "#6a6f76")], 66, 0, 110, 0), "#1d1f22", 1.1)
    # driver can at the back (left), the horn flaring to the right and up
    ic.solid(rrect(78, 104, 52, 64, 12), ic.lin([(0, shade(CREAM, -0.05)), (0.5, shade(CREAM, -0.25)), (1, shade(CREAM, -0.5))], 0, 104, 0, 168), "#3a3020", 1.3)
    for k in range(4):
        ic.path(f"M{86 + k * 10} 108V164", stroke=shade(CREAM, -0.4), sw=1)
    horn = "M126 116L204 34Q222 30 234 60Q244 96 238 140Q232 168 214 168L126 154Z"
    ic.solid(horn, ic.lin([(0, shade(CREAM, 0.3)), (0.5, CREAM), (1, shade(CREAM, -0.4))], 126, 34, 220, 170), "#3a3020", 1.4)
    # the horn's mouth: an ellipse seen at an angle, dark inside with ribs going in
    mouth = "M204 34Q222 30 234 60Q244 96 238 140Q232 168 214 168Q196 150 196 100Q196 50 204 34Z"
    ic.solid(mouth, ic.rad([(0, "#0b0c0e"), (0.7, "#2a2620"), (1, "#5a5040")], 200, 100, 46, sx=0.7), "#3a3020", 1.2)
    ic.path("M206 40Q226 40 234 74Q240 104 234 140Q228 162 214 162", stroke=shade(CREAM, -0.1), sw=4)
    for k in range(4):
        y = 64 + k * 22
        ic.path(f"M{214 + abs(1.5 - k) * 4} {y}Q{208} {100} 202 100", stroke="#4a4238", sw=1)
    ic.path("M132 118L200 44", stroke="#fff", sw=2, op=0.6, extra=' stroke-linecap="round"')
    # rim band around the mouth with bolts
    for (x, y) in ((206, 38), (232, 58), (240, 100), (234, 142), (216, 164)):
        ic.path(circle(x, y, 2.6), fill="#3a3020")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 204, 112, 9, 0.6)
    X0, X1, Y0, Y1 = 34, 222, 82, 196
    cy, ry = (Y0 + Y1) / 2, (Y1 - Y0) / 2
    # strap loop at the right end
    ic.path("M214 92Q246 92 246 120Q246 140 226 140", stroke="#050506", sw=9, extra=' stroke-linecap="round"')
    ic.path("M214 92Q246 92 246 120Q246 140 226 140", stroke="#3a3d42", sw=6, extra=' stroke-linecap="round"')
    # fabric body: a cylinder lying down, the weave drawn as rows of small opaque dashes
    ic.solid(rrect(X0 + 8, Y0, X1 - X0 - 16, Y1 - Y0, 8), ic.lin([(0, shade(TEAL, 0.35)), (0.35, TEAL), (1, shade(TEAL, -0.55))], 0, Y0, 0, Y1), "#06201f", 1.3)
    for k in range(18):
        y = Y0 + 6 + k * 6.2
        t = (y - Y0) / (Y1 - Y0)
        col = shade(TEAL, 0.18 - t * 0.6)
        ic.path(f"M{X0 + 14} {f(y)}H{X1 - 14}", stroke=col, sw=1.2, extra=' stroke-dasharray="2.2 1.8"')
    # rubber end caps: the left one seen a little, with its passive radiator
    ic.solid(ellipse(X0 + 8, cy, 22, ry + 2), ic.lin([(0, "#4a4d52"), (1, "#0d0e10")], 0, Y0, 0, Y1), "#000", 1.3)
    ic.path(ellipse(X0 + 6, cy, 15, ry - 12), fill=ic.rad([(0, "#5a5f66"), (1, "#1d1f22")], X0, cy - 20, ry))
    ic.path(ellipse(X0 + 6, cy, 8, ry - 34), fill="#2a2c30")
    ic.solid(rrect(X1 - 14, Y0 - 1, 20, Y1 - Y0 + 2, 9), ic.lin([(0, "#4a4d52"), (1, "#0d0e10")], 0, Y0, 0, Y1), "#000", 1.3)
    # rubber button strip on top with + / − pads and a lit lamp
    ic.solid(rrect(96, Y0 - 10, 64, 16, 8), ic.lin([(0, "#3a3d42"), (1, "#121315")], 0, Y0 - 10, 0, Y0 + 6), "#000", 1)
    for bx in (110, 128, 146):
        ic.path(circle(bx, Y0 - 2, 4.6), fill=ic.rad([(0, "#6a6f76"), (1, "#2a2c30")], bx - 1.5, Y0 - 4, 6))
    ic.path(f"M107.6 {Y0 - 2}h4.8", stroke="#d9dce0", sw=1.3)
    ic.path(f"M143.6 {Y0 - 2}h4.8M146 {Y0 - 4.4}v4.8", stroke="#d9dce0", sw=1.3)
    lamp(ic, 172, Y0 + 14, 2.6, "#58c8f2")
    ic.path(f"M{X0 + 30} {Y0 + 8}H{X1 - 30}", stroke="#fff", sw=2, op=0.3, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
