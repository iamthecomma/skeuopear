"""Unknown files (unknown, octet-stream) — Mountain Lion file type, redrawn in round AC (IC2, 2026-11-25): three objects.
a  Printed page — a page printed so faintly the lines are only grey ghosts, a big question mark over them; the "?" on a
   grey band.
b  Gift box — a box wrapped in dotted paper, tied with a ribbon and bow, a tag with a "?": you find out when you open it.
c  Crystal ball — a violet glass ball on a carved walnut stand, mist turning inside it round a faint "?".
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse
from . import doc as D
from . import letters as L
from . import kit2

TITLES = {"a": "Printed page", "b": "Gift box", "c": "Crystal ball"}
GREY = "#8a8f96"
LABEL = "?"


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    for i in range(15):
        y = 30 + i * 11
        right = 160 if y < 60 else 198
        ic.path(rrect(58, y, (right - 58) * (0.95, 0.8, 0.9, 0.6)[i % 4], 3.5, 1.5), fill="#dcdce0")
    ic.add(L.paths("?", 128, 112, 84, "#9a9aa4"))
    D.foot_label(ic, LABEL, GREY, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(122, 226, 104, 8, 0.55)
    paper = ("#5a7ab8", "#3a5a98", "#24396a")
    front, side, top = rrect(30, 106, 160, 114, 3), "M190 108L222 84V196L190 220Z", "M33 106L62 82H222L190 106Z"
    ic.solid(side, ic.lin([(0, paper[1]), (1, paper[2])], 190, 0, 222, 0), "#0c1830", 1.2)
    ic.solid(top, ic.lin([(0, "#8aa4d8"), (1, paper[0])], 0, 82, 0, 106), "#0c1830", 1.2)
    ic.solid(front, ic.lin([(0, paper[0]), (1, paper[1])], 0, 106, 0, 220), "#0c1830", 1.2)
    # the paper's dots (a repeated print, opaque)
    for r in range(7):
        for c in range(9):
            x, y = 40 + c * 18 + (9 if r % 2 else 0), 116 + r * 15
            if x < 186:
                ic.path(circle(x, y, 2.6), fill="#c8d8f4")
    # the ribbon: down the front, across the top, down the side
    red = ("#f07070", "#c8303a", "#8a1820")
    ic.path(rrect(100, 106, 20, 114, 0), fill=ic.lin([(0, red[0]), (0.5, red[1]), (1, red[2])], 100, 0, 120, 0))
    ic.path("M112 82H132L110 106H90Z", fill=red[1])
    ic.path("M200 101L214 90V202L200 213Z", fill=red[2])
    ic.path("M48 94H204L192 102H38Z", fill=red[1])
    # the bow: two loops and two tails (filled shapes)
    ic.solid("M110 92C90 60 58 64 66 84C72 98 96 96 110 92Z", ic.lin([(0, red[0]), (1, red[2])], 60, 60, 110, 98), "#5a0e14", 1.0)
    ic.solid("M114 92C134 60 170 64 162 84C156 98 130 96 114 92Z", ic.lin([(0, red[0]), (1, red[2])], 114, 60, 168, 98), "#5a0e14", 1.0)
    ic.solid(circle(112, 92, 8), ic.rad([(0, red[0]), (1, red[2])], 109, 89, 10), "#5a0e14", 1.0)
    # the tag on its string, hanging down the front (gravity)
    # XI2: the tag swings from its hole on the string, right end down (gravity)
    D.tag(ic, 140, 146, 72, 32, LABEL, angle=20, string="M112 98L112 120")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 230, 84, 7, 0.55)
    # the stand: a carved walnut base and a brass collar
    ic.solid("M70 224L84 176H172L186 224Z", ic.lin([(0, "#8a5a32"), (0.5, "#5a3418"), (1, "#2a160a")], 70, 0, 186, 0), "#140a04", 1.2)
    for x in (98, 128, 158):
        ic.path(rrect(x - 3, 184, 6, 34, 3), fill="#3a200c")
    cx, cy, r = 128, 100, 76
    ic.path(circle(cx, cy, r + 1.2), fill="#140a24")
    ic.path(circle(cx, cy, r), fill=ic.rad([(0, "#c8a8f4"), (0.45, "#6a4ab0"), (1, "#24124a")], cx - 22, cy - 26, r * 1.15))
    # the mist inside (a few soft filled swirls) round a faint "?"
    ic.path(f"M{cx - 58} {cy + 20}C{cx - 30} {cy - 10} {cx + 10} {cy + 40} {cx + 56} {cy + 6}C{cx + 40} {cy + 40} {cx - 20} {cy + 50} {cx - 58} {cy + 20}Z",
            fill="#ffffff", op=0.18)
    ic.path(f"M{cx - 48} {cy - 18}C{cx - 20} {cy - 40} {cx + 20} {cy - 6} {cx + 50} {cy - 30}C{cx + 30} {cy - 2} {cx - 20} {cy - 10} {cx - 48} {cy - 18}Z",
            fill="#ffffff", op=0.14)
    ic.add(L.label(LABEL, cx, cy + 4, 60, "#f0e4ff", 60))
    kit2.crescent(ic, cx, cy, r - 4, 10, 195, 265, "#ffffff", 0.6)
    ic.path(ellipse(cx - 30, cy - 40, 12, 7), fill="#ffffff", op=0.55)
    # the collar the ball sits in (in front of the ball's foot)
    ic.solid(rrect(80, 166, 96, 16, 6), ic.lin([(0, "#fff0b8"), (0.45, "#d8a83c"), (1, "#7a5418")], 0, 166, 0, 182), "#4a3208", 1.2)
    ic.path("M86 169H170", stroke="#fff8d8", sw=1.6, op=0.8)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
