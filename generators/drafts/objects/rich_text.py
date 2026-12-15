"""Rich text (RTF) — Mountain Lion file type, redrawn in round AC (IC2, 2026-11-25): three objects.
a  Printed page — formatted text: a blue heading, a subheading, paragraphs with a bold and a coloured word, a bulleted
   list and an underline; the type on a blue band.
b  Illuminated initial — a vellum leaf opening with a big gilded R on a blue panel framed in red, painted leaves round
   it, black text lines and a red rubric with the type.
c  Menu card — a restaurant menu standing in a brass card stand: the type as its heading, sections in bold, dotted
   leaders out to the prices.
d  Glossy magazine — the magazine planned first: a glossy cover with a full-bleed photo, the type as its masthead, cover lines and a barcode (XI2).
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse
from . import doc as D
from . import letters as L
from . import kit2

TITLES = {"a": "Printed page", "b": "Illuminated initial", "c": "Menu card", "d": "Glossy magazine"}
BLUE = "#3b8fe0"
LABEL = "RTF"


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    ink, grey = "#2a2a33", "#5a5a66"
    ic.path(rrect(58, 28, 92, 12, 2), fill=shade(BLUE, -0.1))
    ic.path(rrect(58, 48, 70, 7, 2), fill=ink)
    y = 64
    for i in range(4):
        ic.path(rrect(58, y + i * 9, 140 * (0.6 if i == 3 else 1), 3, 1.2), fill=grey)
    ic.path(rrect(84, y + 8, 30, 5, 1.5), fill=ink)                                    # a bold word
    ic.path(rrect(138, y + 17.5, 34, 4, 1.5), fill="#d04a3a")                          # a coloured word
    y = 108
    for i in range(3):
        ic.path(circle(64, y + i * 12 + 1.5, 3), fill=BLUE)
        ic.path(rrect(72, y + i * 12, (96, 72, 110)[i], 3, 1.2), fill=grey)
    y = 150
    for i in range(3):
        ic.path(rrect(58, y + i * 9, 140 * (0.5 if i == 2 else 1), 3, 1.2), fill=grey)
    ic.path(rrect(100, y + 12.5, 44, 2, 0), fill=BLUE)                                 # an underline
    ic.path(rrect(100, y + 8, 44, 3, 1.2), fill=BLUE)
    D.foot_label(ic, LABEL, BLUE, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 100, 7, 0.5)
    leaf = "M30 22Q80 16 128 20T226 18V226Q178 232 128 228T30 230Z"
    ic.solid(leaf, ic.lin([(0, "#fbf2dc"), (0.6, "#f0e2bc"), (1, "#d8c494")], 30, 20, 226, 230), "#6a5430", 1.2)
    # the initial: a blue panel framed in red, the R in gold
    ic.solid(rrect(42, 34, 100, 100, 2), "#b0302a", "#4a1008", 1.0)
    ic.path(rrect(48, 40, 88, 88, 1), fill=ic.lin([(0, "#3a5ab8"), (1, "#1a2a6a")], 48, 40, 136, 128))
    for x in range(56, 132, 14):                                                       # a row of white dots on the blue
        for y in (48, 120):
            ic.path(circle(x, y, 2), fill="#e8ecf8")
    ic.add(L.paths("R", 93, 85, 62, "#5a3a04"))
    ic.add(L.paths("R", 92, 84, 62, "#f4c840"))
    # painted leaves sprouting from the panel (filled shapes)
    for x, y, rot, col in ((152, 48, -30, "#3a8a4a"), (152, 72, 20, "#b0302a"), (152, 98, -20, "#3a8a4a"), (60, 146, 60, "#3a8a4a"),
                           (90, 148, -60, "#b0302a"), (122, 146, 60, "#3a8a4a")):
        ic.path(ellipse(x, y, 10, 4.5), fill=col, extra=f' transform="rotate({rot} {x} {y})"')
    # the text beside and under the initial, then the rubric with the type
    for i in range(8):
        y = 44 + i * 12
        x0 = 166 if y < 136 else 44
        ic.path(rrect(x0, y, 212 - x0 if y < 136 else 168, 4.5, 1), fill="#2a2018")
    for i in range(2):
        ic.path(rrect(44, 164 + i * 12, 168 * (0.7 if i else 1), 4.5, 1), fill="#2a2018")
    ic.add(L.label(LABEL, 128, 206, 24, "#b0302a", 100))
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 92, 7, 0.55)
    # the card, standing in the stand's clip
    ic.solid(rrect(52, 16, 152, 186, 2), ic.lin([(0, "#fffaf0"), (1, "#ece2cc")], 0, 16, 0, 202), "#5a4a30", 1.2)
    ic.path(rrect(58, 22, 140, 174, 1), fill="none", stroke="#8a2a3a", sw=4)
    ic.add(L.label(LABEL, 128, 44, 26, shade(BLUE, -0.25), 110))
    ic.path(rrect(96, 62, 64, 2.4, 0), fill="#8a2a3a")
    for s, y0 in enumerate((72, 124)):
        ic.path(rrect(70, y0, 52, 6, 1.5), fill="#2a2a33")
        for i in range(3):
            y = y0 + 14 + i * 11
            w = (44, 36, 50)[(i + s) % 3]
            ic.path(rrect(70, y, w, 3.6, 1.4), fill="#4a4a55")
            for x in range(int(70 + w + 4), 166, 5):
                ic.path(rrect(x, y + 1.2, 2, 2, 1), fill="#9a9aa4")
            ic.path(rrect(170, y, 16, 3.6, 1.4), fill="#8a2a3a")
    # the brass stand: a weighted oval foot and the clip gripping the card's foot
    ic.solid(rrect(60, 206, 136, 16, 8), ic.lin([(0, "#fff0b8"), (0.45, "#d8a83c"), (1, "#7a5418")], 0, 206, 0, 222), "#4a3208", 1.2)
    ic.solid(rrect(104, 188, 48, 22, 4), ic.lin([(0, "#fff0b8"), (0.5, "#c8962e"), (1, "#6a4810")], 104, 0, 152, 0), "#4a3208", 1.1)
    ic.path("M108 191H148", stroke="#fff8d8", sw=1.6, op=0.8)
    return ic.svg()



def d() -> str:
    """Round Answers XI2 (pack IC2 c-swaps): the glossy magazine planned first — the type is its masthead."""
    from .image import landscape
    ic = Icon()
    ic.contact(128, 230, 96, 7, 0.5)
    x0, y0, w, h = 48, 22, 154, 202
    # the page block: the magazine's thickness on the right and bottom (≥ 4 units, parallel), page edges as level lines
    ic.solid(poly([(x0 + w, y0 + 4), (x0 + w + 6, y0 + 8), (x0 + w + 6, y0 + h + 6), (x0 + 6, y0 + h + 6), (x0, y0 + h)]),
             "#e8e6e0", "#5a5a60", 1.0)
    for y in range(y0 + 14, y0 + h, 8):
        kit2.level_line(ic, x0 + w + 1, y, x0 + w + 5, y, "#b8b6b0", 1.0)
    # the cover: a full-bleed photo, a blue masthead band with the type, cover lines, a barcode
    ic.solid(rrect(x0, y0, w, h, 2), "#ffffff", "#2a2a30", 1.2)
    landscape(ic, x0, y0 + 46, w, h - 46)
    ic.path(rrect(x0, y0, w, 48, 2), fill=ic.lin([(0, shade(BLUE, 0.15)), (1, shade(BLUE, -0.25))], 0, y0, 0, y0 + 48))
    ic.add(L.label(LABEL, x0 + w / 2, y0 + 25, 34, "#ffffff", w - 24))
    for i, (ww, col) in enumerate(((84, "#ffd84a"), (60, "#ffffff"), (72, "#ffffff"))):
        ic.path(rrect(x0 + 10, y0 + 58 + i * 12, ww, 7, 3.5), fill=col)
    ic.solid(rrect(x0 + w - 44, y0 + h - 34, 36, 26, 1.5), "#ffffff", "#2a2a30", 0.8)
    for k, bw in enumerate((2, 1, 3, 1, 2, 2, 1, 3, 1, 2)):
        xx = x0 + w - 41 + sum((2, 1, 3, 1, 2, 2, 1, 3, 1, 2)[:k]) * 1.1 + k * 1.2
        ic.path(rrect(xx, y0 + h - 31, bw * 1.1, 16, 0), fill="#1a1a1e")
    # gloss: one wide soft band across the cover (filled, not a line), clipped by geometry to the cover
    ic.path(poly([(x0 + 2, y0 + 120), (x0 + 70, y0 + 48), (x0 + 96, y0 + 48), (x0 + 2, y0 + 148)]), fill="#ffffff", op=0.14)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c, "d": d}
