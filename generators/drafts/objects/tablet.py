"""Tablet: three different objects.
a  Tablet and stylus — a dark slate in landscape with a sketch of a bird on its screen, a white stylus lying across its corner.
b  Leather folio — a tablet standing in a tan leather case folded into a stand, a stitched edge and an elastic strap.
c  Rugged tablet — a tablet in a chunky orange bumper with big rubber corners and a carrying handle cut into the top.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, shade, f
from .devkit import screen_picture

TITLES = {"a": "Tablet and stylus", "b": "Leather folio", "c": "Rugged tablet"}
TAN = "#b07a46"
ORANGE = "#f08a2a"


def a() -> str:
    ic = Icon()
    ic.contact(128, 214, 116, 8, 0.6)
    X, Y, W, H = 14, 46, 228, 160
    ic.solid(rrect(X, Y, W, H, 18), ic.lin([(0, "#6a6f76"), (0.5, "#3a3d42"), (1, "#16171a")], X, Y, X + W, Y + H), "#000", 1.4)
    ic.path(rrect(X + 3, Y + 3, W - 6, H - 6, 15), fill="#0b0c0e")
    SX, SY, SW, SH = X + 14, Y + 14, W - 28, H - 28
    ic.path(rrect(SX, SY, SW, SH, 4), fill=ic.lin([(0, "#fbf8ef"), (1, "#ebe4d2")], 0, SY, 0, SY + SH))
    # a pencil sketch of a bird on a branch (opaque strokes of designed width)
    ic.path(f"M{SX + 20} {SY + 110}C{SX + 70} {SY + 96} {SX + 120} {SY + 104} {SX + 170} {SY + 92}", stroke="#5a4a3a", sw=3, extra=' stroke-linecap="round"')
    ic.path(f"M{SX + 74} {SY + 96}C{SX + 70} {SY + 60} {SX + 96} {SY + 40} {SX + 122} {SY + 50}C{SX + 140} {SY + 56} {SX + 146} {SY + 80} {SX + 128} {SY + 96}Z",
            fill="#e8a04a", stroke="#5a4a3a", sw=2)
    ic.path(f"M{SX + 118} {SY + 50}C{SX + 122} {SY + 36} {SX + 140} {SY + 34} {SX + 146} {SY + 46}L{SX + 158} {SY + 50}L{SX + 144} {SY + 56}Z", fill="#e8a04a", stroke="#5a4a3a", sw=2)
    ic.path(circle(SX + 138, SY + 44, 2.4), fill="#2a2018")
    ic.path(f"M{SX + 84} {SY + 66}C{SX + 96} {SY + 60} {SX + 112} {SY + 66} {SX + 118} {SY + 80}", stroke="#5a4a3a", sw=1.6)
    ic.path(circle(X + W / 2, Y + 8, 2.6), fill="#2a2c30")
    # stylus lying across the lower right corner
    with ic.group(transform="rotate(-28 196 196)"):
        ic.solid(rrect(130, 190, 120, 12, 6), ic.lin([(0, "#ffffff"), (0.5, "#e3e6e9"), (1, "#9aa0a7")], 0, 190, 0, 202), "#3a3d42", 1.1)
        ic.solid(poly([(130, 191.4), (112, 196), (130, 200.6)]), ic.lin([(0, "#c9ccd1"), (1, "#5a5f66")], 0, 191, 0, 201), "#3a3d42", 0.9)
        ic.path(rrect(214, 190, 4, 12, 1), fill="#9aa0a7")
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 222, 112, 8, 0.6)
    # the folded flap behind, forming the stand
    ic.solid(poly([(44, 214), (64, 120), (204, 120), (224, 214)]), ic.lin([(0, shade(TAN, -0.2)), (1, shade(TAN, -0.5))], 0, 120, 0, 214), "#2a1606", 1.2)
    # the cover the tablet leans in
    ic.solid(rrect(22, 46, 212, 156, 10), ic.lin([(0, shade(TAN, 0.3)), (0.5, TAN), (1, shade(TAN, -0.35))], 0, 46, 0, 202), "#2a1606", 1.4)
    ic.path(rrect(28, 52, 200, 144, 7), stroke="#f2dcb8", sw=1.4, extra=' stroke-dasharray="4.5 3"')
    # tablet sitting in it
    X, Y, W, H = 36, 60, 184, 128
    ic.solid(rrect(X, Y, W, H, 12), "#16171a", "#000", 1.2)
    screen_picture(ic, X + 10, Y + 10, W - 20, H - 20, 3, "sea")
    # elastic strap holding the corner
    ic.solid(poly([(196, 46), (210, 46), (234, 70), (234, 84)]), ic.lin([(0, "#3a2414"), (1, "#1a0f06")], 196, 46, 234, 84), "#0a0602", 1)
    # rail on the base where the tablet's foot rests
    ic.solid(rrect(26, 196, 204, 14, 5), ic.lin([(0, shade(TAN, 0.15)), (1, shade(TAN, -0.4))], 0, 196, 0, 210), "#2a1606", 1.2)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 108, 8, 0.6)
    X, Y, W, H = 22, 24, 212, 198
    # the bumper with a handle opening in the top
    d = (f"M{X + 30} {Y}H{X + W - 30}Q{X + W} {Y} {X + W} {Y + 30}V{Y + H - 30}Q{X + W} {Y + H} {X + W - 30} {Y + H}H{X + 30}"
         f"Q{X} {Y + H} {X} {Y + H - 30}V{Y + 30}Q{X} {Y} {X + 30} {Y}Z"
         f"M{X + 70} {Y + 10}H{X + W - 70}Q{X + W - 62} {Y + 10} {X + W - 62} {Y + 18}Q{X + W - 62} {Y + 26} {X + W - 70} {Y + 26}H{X + 70}"
         f"Q{X + 62} {Y + 26} {X + 62} {Y + 18}Q{X + 62} {Y + 10} {X + 70} {Y + 10}Z")
    ic.solid(d, ic.lin([(0, shade(ORANGE, 0.35)), (0.5, ORANGE), (1, shade(ORANGE, -0.4))], 0, Y, 0, Y + H), "#3a1a04", 1.4, extra=' fill-rule="evenodd"')
    ic.path(f"M{X + 30} {Y + 1.6}H{X + 66}M{X + W - 66} {Y + 1.6}H{X + W - 30}", stroke="#ffd8b0", sw=1.2)
    # rubber corners: darker pads
    for (cx, cy) in ((X + 20, Y + 20), (X + W - 20, Y + 20), (X + 20, Y + H - 20), (X + W - 20, Y + H - 20)):
        ic.path(circle(cx, cy, 14), fill=shade(ORANGE, -0.3))
        ic.path(circle(cx - 2, cy - 2, 11), fill=shade(ORANGE, -0.15))
    # tablet within
    TX, TY, TW, TH = X + 20, Y + 38, W - 40, H - 58
    ic.solid(rrect(TX, TY, TW, TH, 8), "#16171a", "#000", 1.2)
    ic.path(rrect(TX + 10, TY + 10, TW - 20, TH - 20, 2), fill=ic.lin([(0, "#fdf6e0"), (1, "#f2e6c4")], 0, TY, 0, TY + TH))
    # app tiles drawn on the screen: rounded squares in kid colours
    cols = ("#e2483c", "#3b8ed8", "#3fbf5a", "#f2c14a", "#8a5ad8", "#2ab0b0")
    for i in range(3):
        for j in range(2):
            x = TX + 24 + i * 46
            y = TY + 22 + j * 52
            ic.solid(rrect(x, y, 34, 34, 9), ic.lin([(0, shade(cols[i + 3 * j], 0.3)), (1, cols[i + 3 * j])], 0, y, 0, y + 34), shade(cols[i + 3 * j], -0.5), 0.9)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
