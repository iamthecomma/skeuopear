"""News feeds and podcasts (RSS, Atom, OPML …): three different objects.
a  Printed page — a newspaper front page: masthead, headline, a photo and three columns; the type on an orange band.
b  Rolled newspaper — the morning paper rolled up with a red rubber band, a delivery sticker with the type.
c  Table radio — a walnut radio with a cloth grille, a lit dial and two knobs, the type on a plate.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse
from . import doc as D
from . import letters as L

TITLES = {"a": "Printed page", "b": "Rolled newspaper", "c": "Table radio"}
ORANGE = "#d2602a"
LABEL = "RSS"


def a() -> str:
    ic = Icon()
    box = D.sheet(ic, paper=("#fbf9f2", "#f0ece0", "#e0dac8"))
    ink = "#22221f"
    # masthead between double rules
    ic.path("M58 28H160M58 50H198M58 52.6H198", stroke=ink, sw=1.2)
    ic.path(rrect(64, 33, 90, 12, 2), fill=ink)
    # headline, then a photo with two columns beside and one under
    ic.path(rrect(58, 58, 140, 8, 2), fill=ink)
    ic.path(rrect(58, 70, 100, 5, 2), fill="#55534c")
    ic.path(rrect(58, 82, 86, 58, 1), fill=ic.lin([(0, "#8a8a84"), (1, "#4a4a46")], 0, 82, 0, 140))
    ic.path("M58 128C76 112 92 118 104 126C116 116 132 116 144 124V140H58Z", fill="#2e2e2c")
    ic.path(circle(124, 98, 7), fill="#c8c8c0")
    for col, (x, w) in enumerate(((150, 48),)):
        D.lines(ic, x, 84, w, 7, 8, ink="#4a4842", h=2.4, short=0)
    D.lines(ic, 58, 148, 64, 4, 8, ink="#4a4842", h=2.4, short=0)
    D.lines(ic, 132, 148, 66, 4, 8, ink="#4a4842", h=2.4, short=0)
    ic.path("M126 146V178", stroke="#8a8880", sw=0.8)
    D.foot_label(ic, LABEL, ORANGE, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 204, 112, 10, 0.55)
    paper = lambda: ic.lin([(0, "#a8a498"), (0.3, "#f4f1e6"), (0.6, "#e2ddce"), (1, "#8a8678")], 0, 84, 0, 176)
    with ic.group(transform="rotate(-18 128 130)"):
        ic.solid(rrect(14, 84, 228, 92, 46), paper(), "#3a382f", 1.3)
        # printed columns running round the roll, slightly curved
        for k in range(9):
            y = 96 + k * 8.6
            ic.path(f"M60 {f(y)}Q130 {f(y - 2 + k * 0.4)} 210 {f(y)}", stroke="#5a5850", sw=2.2, op=0.75)
        ic.path(rrect(70, 100, 62, 8, 2), fill="#2a2a28")
        # the open end: the spiral of the rolled sheets
        ic.path(ellipse(232, 130, 16, 46), fill=ic.lin([(0, "#ffffff"), (1, "#c8c4b8")], 0, 84, 0, 176), stroke="#3a382f", sw=1.3)
        ic.path("M232 130m-2 0a2 4 0 1 1 4 0a5 10 0 1 1 -10 0a8 18 0 1 1 16 0a11 26 0 1 1 -22 0a14 34 0 1 1 28 0", stroke="#8a8678", sw=1)
        ic.path(rrect(40, 85.5, 170, 3, 1.5), fill="#fff", op=0.5)   # XI2: band, not a hairline (Q4)
        # the rubber band
        ic.path("M160 84Q166 130 160 176", stroke="#5a0a06", sw=7)
        ic.path("M160 84Q166 130 160 176", stroke="#d0402e", sw=4.6)
        ic.path("M159 88Q164 112 162 126", stroke="#ff9a8a", sw=1.2, op=0.7)
        # delivery sticker
        ic.solid(rrect(70, 128, 66, 34, 4), ic.lin([(0, "#ffffff"), (1, "#ece8dc")], 0, 128, 0, 162), "#6a6658", 0.8)
        ic.path("M70 136H136", stroke=ORANGE, sw=2)
        ic.add(L.label(LABEL, 103, 150, 14, "#2a2a28", 56))
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 220, 104, 8, 0.55)
    walnut = ic.lin([(0, "#b87a42"), (0.4, "#8a4e22"), (1, "#4a2408")], 0, 40, 0, 214)
    # cabinet with an arched top, on two little feet
    for x in (52, 190):
        ic.solid(rrect(x, 206, 16, 12, 3), "#2a1404", "#000", 0.8)
    ic.solid("M28 210V100C28 46 76 34 128 34C180 34 228 46 228 100V210Z", walnut, "#2a1404", 1.4)
    ic.path("M34 100C34 54 78 40 128 40C178 40 222 54 222 100", stroke="#e8b080", sw=1.4, op=0.55)
    for k in range(6):
        y = 120 + k * 15
        ic.path(f"M30 {y}Q128 {y - 4} 226 {y + 2}", stroke="#5a2e10", sw=0.8, op=0.5)
    # cloth grille in an arched opening, with three brass bars
    ic.solid("M50 142V100C50 66 84 58 128 58C172 58 206 66 206 100V142Z",
             ic.lin([(0, "#d8c49a"), (1, "#a88e5a")], 0, 58, 0, 142), "#2a1404", 1.2)
    for k in range(14):
        x = 58 + k * 10.5
        ic.path(f"M{f(x)} 66V140", stroke="#8a7244", sw=0.8, op=0.6)
    for k in range(9):
        y = 72 + k * 8
        ic.path(f"M52 {y}H204", stroke="#8a7244", sw=0.6, op=0.5)
    for x in (92, 128, 164):
        ic.solid(rrect(x - 3, 62, 6, 80, 3), ic.lin([(0, "#fbe6a0"), (0.5, "#d6a83a"), (1, "#8a6410")], x - 3, 0, x + 3, 0), "#4a3208", 0.8)
    # lit dial with a needle
    ic.solid(rrect(66, 152, 124, 26, 5), ic.lin([(0, "#fff0b8"), (1, "#f0c25a")], 0, 152, 0, 178), "#4a3208", 1)
    for k in range(13):
        x = 74 + k * 9
        ic.path(f"M{x} 156v{6 if k % 2 else 10}", stroke="#5a3a10", sw=1)
    ic.path("M134 154V176", stroke="#c8201a", sw=2)
    # knobs
    for x in (46, 210):
        ic.solid(circle(x, 166, 13), ic.rad([(0, "#f8e8c8"), (0.6, "#b88a4a"), (1, "#5a3410")], x - 4, 162, 16), "#2a1404", 1)
        ic.path(f"M{x} 156V164", stroke="#2a1404", sw=2, extra=' stroke-linecap="round"')
    D.plate(ic, 128, 196, 70, 18, LABEL, metal=("#fbe6a8", "#d6ac4a", "#8a6420"), ink="#3a2808", rim="#4a3208")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
