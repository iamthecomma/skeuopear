"""Word-processor documents (ODT, DOCX, DOC …): three different objects.
a  Printed page — a typeset page: a headline, a blue drop capital, justified paragraphs; the type on a blue band.
b  Manuscript — a thick typed manuscript held by a black bulldog clip, the type typed as the title on its cover page.
c  Report cover — the document inside a clear plastic sleeve with a red slide-binder spine and a white label sticker.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, f, shade, mix
from . import doc as D
from . import letters as L
from . import kit2

TITLES = {"a": "Printed page", "b": "Manuscript", "c": "Report cover"}
BLUE = "#2f63b8"
LABEL = "ODT"


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    ic.path(rrect(60, 32, 92, 9, 2.5), fill="#22232a")
    ic.path(rrect(60, 46, 64, 4, 2), fill="#8a8a94")
    # drop capital in a blue square, the paragraph flowing round it
    ic.solid(rrect(60, 60, 30, 30, 2), ic.lin([(0, shade(BLUE, 0.2)), (1, shade(BLUE, -0.2))], 0, 60, 0, 90), shade(BLUE, -0.5), 0.7)
    ic.add(L.paths("W", 75, 75, 18, "#ffffff"))
    for i in range(4):
        ic.path(rrect(96, 61 + i * 8, 100, 2.6, 1.3), fill="#55555f")
    D.lines(ic, 60, 95, 136, 5, 8, short=5)
    # a pulled quote between rules, then more text
    ic.path("M60 138H196M60 156H196", stroke=BLUE, sw=1.2)
    ic.path(rrect(70, 144, 116, 3.4, 1.7), fill=BLUE)
    ic.path(rrect(84, 150, 88, 2.6, 1.3), fill=mix(BLUE, "#ffffff", 0.6))
    D.lines(ic, 60, 162, 136, 4, 8, short=4)
    D.foot_label(ic, LABEL, BLUE, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 92, 7, 0.55)
    # the stack: a block of page edges, two loose sheets peeking, then the cover page
    for k in range(7):
        ic.path(f"M{f(44 + k * 0.4)} {f(222 + k * 1.6)}H{f(212 - k * 0.3)}", stroke="#cfcab9" if k % 2 else "#e8e4d6", sw=1.6)
    ic.solid(poly([(50, 30), (214, 34), (210, 226), (46, 222)]), "#ece8dc", D.RIM, 0.8)
    ic.solid(poly([(42, 34), (204, 28), (210, 222), (48, 228)]), "#f4f1e8", D.RIM, 0.8)
    ic.solid(rrect(44, 30, 166, 194, 1.5), ic.lin([(0, "#ffffff"), (1, "#efebe0")], 0, 30, 0, 224), D.RIM, 0.9)
    # typed title page: author line, the type as the title, a short rule, the date
    ic.path(rrect(96, 84, 64, 3, 1.5), fill="#4a4a55")
    ic.add(L.label(LABEL, 127, 120, 30, "#25262c", 120))
    ic.path("M100 146H156", stroke="#25262c", sw=1.4)
    ic.path(rrect(108, 156, 40, 3, 1.5), fill="#4a4a55")
    ic.path(rrect(112, 196, 32, 3, 1.5), fill="#8a8a94")
    # bulldog clip: black spring jaw, two nickel wings folded up
    wing = ic.lin([(0, "#f4f6f8"), (0.5, "#a9b0b8"), (1, "#5a6068")], 0, 0, 0, 30)
    # XI2: the clip's two wire wings as round rods (kit2.rod: core ≥ 4, rims ≥ 1.5; were two thin strokes, Q3)
    kit2.rod(ic, "M100 34Q100 4 128 4Q156 4 156 34", core=4.6, rim=1.5, dark="#2a2d31", body="#a9b0b8", light="#f4f6f8")
    kit2.rod(ic, "M106 32Q106 12 128 12Q150 12 150 32", core=4, rim=1.5, dark="#2a2d31", body="#a9b0b8", light="#f4f6f8")
    ic.solid("M88 22H168L174 50Q174 56 166 56H90Q82 56 82 50Z", ic.lin([(0, "#5a5e66"), (0.35, "#2a2c31"), (1, "#0e0f11")], 0, 22, 0, 56),
             "#000000", 1.3)
    ic.path("M90 24.4H166", stroke="#a0a6ae", sw=1.2, op=0.8)
    ic.path("M86 48H170", stroke="#000", sw=1, op=0.5)
    ic.path(f"M84 57H172", stroke="#000", sw=3, op=0.12)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 234, 92, 7, 0.55)
    # the document under the sleeve
    ic.solid(rrect(52, 20, 160, 210, 2), ic.lin([(0, "#ffffff"), (1, "#eeebe2")], 0, 20, 0, 230), D.RIM, 0.9)
    ic.path(rrect(78, 46, 104, 9, 2.5), fill=BLUE)
    ic.path(rrect(78, 60, 70, 4, 2), fill="#8a8a94")
    D.lines(ic, 78, 80, 112, 12, 8, short=6)
    # the clear sleeve: a faint blue tint and two diagonal glints
    ic.path(rrect(50, 18, 164, 214, 3), fill="#cfe2ff", op=0.18)
    ic.path("M120 18H170L94 232H50V196Z", fill="#ffffff", op=0.22)
    ic.path("M182 18H196L120 232H106Z", fill="#ffffff", op=0.16)
    ic.path("M214 20V230", stroke="#7a8ea8", sw=1.2, op=0.6)
    # the red slide binder along the left edge (a rolled plastic bar)
    ic.solid("M38 14H66Q70 14 70 18V232Q70 236 66 236H38Q34 236 34 232V18Q34 14 38 14Z",
             ic.lin([(0, "#7a1410"), (0.3, "#e24a3c"), (0.55, "#b8261c"), (1, "#5a0a06")], 34, 0, 70, 0), "#2a0402", 1.2)
    ic.path("M44 16V234", stroke="#ffb4a8", sw=1.6, op=0.6)
    ic.path("M60 16V234", stroke="#3a0604", sw=1, op=0.5)
    # a white label sticker on the sleeve
    ic.solid(rrect(118, 168, 80, 40, 5), ic.lin([(0, "#ffffff"), (1, "#eceae4")], 0, 168, 0, 208), "#8a8a86", 0.8)
    ic.path("M118 176H198", stroke="#d0403a", sw=1)
    ic.add(L.label(LABEL, 158, 190, 18, "#25262c", 66))
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
