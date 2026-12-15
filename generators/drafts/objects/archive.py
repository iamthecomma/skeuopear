"""Archives (ZIP, TAR, 7Z, RAR …) — Mountain Lion file type, redrawn in round AC (IC2, 2026-11-25): three different objects.
a  Printed page — a page with a brass zipper sewn down its middle, the packed files listed either side; the type on an
   ochre band (the file-type set: design a of every file type is the printed page).
b  Vacuum brick — a foil pack sucked tight round its contents like a coffee brick: creased ends, a paper band with the type.
c  Bench vice — a blue cast-iron vice squeezing a ream of paper flat, the type on a plate cast into its body.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, f, shade, mix
from . import doc as D
from . import letters as L
from . import kit2

TITLES = {"a": "Printed page", "b": "Vacuum brick", "c": "Bench vice"}
OCHRE = "#b5834a"
LABEL = "ZIP"


def zipper(ic: Icon, cx, y0, y1, slider_y):
    """A closed brass zipper: two cloth tapes, interlocking teeth (a loop of identical crisp parts), slider and pull."""
    ic.path(rrect(cx - 13, y0, 26, y1 - y0, 2), fill=ic.lin([(0, "#5a4a36"), (1, "#3a2e20")], cx - 13, 0, cx + 13, 0))
    ic.path(f"M{f(cx - 13)} {f(y0)}V{f(y1)}M{f(cx + 13)} {f(y0)}V{f(y1)}", stroke="#2a2016", sw=1.2)
    y = y0 + 3
    k = 0
    while y < y1 - 4:
        x = cx - 8 if k % 2 == 0 else cx - 1
        ic.path(rrect(x, y, 9, 4, 1.6), fill=ic.lin([(0, "#fbe6a0"), (0.5, "#d0a040"), (1, "#8a6420")], 0, y, 0, y + 4))
        y += 4.4
        k += 1
    # slider: a shaped brass body, the pull tab hanging from it (gravity)
    s = slider_y
    ic.solid(f"M{f(cx - 11)} {f(s)}H{f(cx + 11)}L{f(cx + 8)} {f(s + 18)}H{f(cx - 8)}Z",
             ic.lin([(0, "#fff0b8"), (0.45, "#d8a83c"), (1, "#7a5418")], cx - 11, 0, cx + 11, 0), "#4a3208", 1.0)
    ic.solid(rrect(cx - 5, s + 14, 10, 30, 5), ic.lin([(0, "#fbe6a0"), (0.5, "#c8962e"), (1, "#7a5418")], cx - 5, 0, cx + 5, 0),
             "#4a3208", 1.0)
    ic.path(rrect(cx - 2, s + 32, 4, 8, 2), fill="#3a2a0e")


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    zipper(ic, 128, 26, 194, 72)
    # the packed files listed either side: a folder mark and a name per row
    for i in range(10):
        y = 32 + i * 15
        for x0, x1 in ((58, 108), (150, 198)):
            if x0 > 140 and y < 60:
                continue                                     # keep clear of the turned corner
            ic.path(rrect(x0, y, 7, 6, 1.2), fill=mix(OCHRE, "#ffffff", 0.2))
            ic.path(rrect(x0 + 10, y + 1.5, (x1 - x0 - 12) * (0.9 if i % 3 else 0.6), 3, 1.5), fill="#4a4a55")
    D.foot_label(ic, LABEL, OCHRE, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 214, 104, 9, 0.55)
    foil = ("#8a6a58", "#3e2c24", "#1a120e")
    # front face, top face, right end — a brick in a little perspective
    front, top, side = (30, 96, 186, 108), "M30 96L58 68H232L216 96Z", "M216 96L232 68V174L216 204Z"
    ic.solid(rrect(front[0], front[1], front[2], front[3], 4),
             ic.lin([(0, foil[0]), (0.5, foil[1]), (1, foil[2])], 0, 96, 0, 204), "#2a1a08", 1.2)
    ic.solid(top, ic.lin([(0, "#c8a890"), (0.5, "#6a5040"), (1, foil[1])], 0, 68, 0, 96), "#0e0806", 1.2)
    ic.solid(side, ic.lin([(0, foil[1]), (1, foil[2])], 216, 0, 232, 0), "#2a1a08", 1.2)
    # the vacuum creases: filled tapered wrinkles pulled towards the corners (never hairlines)
    for x, y, dx, dy in ((40, 104, 22, 10), (40, 196, 26, -12), (206, 104, -20, 12), (206, 196, -24, -10),
                         (78, 72, 18, 14), (180, 72, -14, 16)):
        ic.path(poly([(x, y), (x + dx, y + dy), (x + dx * 0.9, y + dy * 1.25)]), fill="#000000", op=0.45)
        ic.path(poly([(x + 2, y - 1), (x + dx, y + dy - 2), (x + dx * 0.5, y + dy * 0.3)]), fill="#f4d8c0", op=0.7)
    # a lit ridge along the top edge where the foil folds over (level)
    ic.path("M34 98H212", stroke="#e8c8b0", sw=2.4, op=0.6)
    # the one-way aroma valve of a coffee brick, on the top face
    kit2.round_rim(ic, 186, 82, 9, band=8, dark="#0e0806", lit="#d8c8b8", mid="#8a7a6a", shade_="#3a2e26")
    ic.path(circle(186, 82, 3), fill="#2a201a")
    # paper band round the middle with the type
    ic.solid("M30 124H216V178H30Z", ic.lin([(0, "#fffaf0"), (1, "#e8dcc0")], 0, 124, 0, 178), "#5a4420", 1.0)
    ic.solid("M216 124L232 98V150L216 178Z", ic.lin([(0, "#e0d4b4"), (1, "#bcae8a")], 216, 0, 232, 0), "#5a4420", 1.0)
    ic.path("M30 131H216M30 171H216", stroke=OCHRE, sw=3)
    ic.add(L.label(LABEL, 123, 151, 26, "#3a2a10", 120))
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 108, 8, 0.55)
    iron = lambda y0, y1: ic.lin([(0, "#6a9ad8"), (0.5, "#2f5ea8"), (1, "#173a72")], 0, y0, 0, y1)
    # the ream: a stack of sheets squeezed between the jaws (page edges repeated, level)
    ic.solid("M62 120H194V176H62Z", ic.lin([(0, "#fbf8f0"), (1, "#ddd6c4")], 0, 120, 0, 176), "#6f6a5c", 1.0)
    for k in range(1, 9):
        ic.path(f"M63 {120 + k * 6.2:.1f}H193", stroke="#bcb4a0", sw=1.0)
    # jaws: steel faces with hatched grip, the fixed jaw (right) and the moving jaw (left)
    for x0 in (44, 194):
        ic.solid(rrect(x0, 108, 18, 80, 2), ic.lin([(0, "#e8ebee"), (0.5, "#a9b0b8"), (1, "#5a6068")], x0, 0, x0 + 18, 0), "#1d1f22", 1.1)
        for k in range(8):
            ic.path(f"M{x0 + 3} {113 + k * 9}H{x0 + 15}", stroke="#5a6068", sw=1.4)
    # cast-iron body under it all, a bed and a foot
    ic.solid("M30 186H226V206Q226 214 218 214H38Q30 214 30 206Z", iron(186, 214), "#0c1e3a", 1.2)
    ic.solid("M20 214H236V228H20Z", iron(214, 228), "#0c1e3a", 1.2)
    ic.solid("M196 98Q196 92 202 92H224Q230 92 230 98V188H196Z", iron(92, 188), "#0c1e3a", 1.2)
    ic.solid("M26 98Q26 92 32 92H42Q48 92 48 98V188H26Z", iron(92, 188), "#0c1e3a", 1.2)
    # the screw and its sliding T-bar handle, out to the left
    kit2.rod(ic, "M26 140H16", core=6, rim=1.6)
    kit2.rod(ic, "M16 116V166", core=5, rim=1.6)
    ic.solid(circle(16, 116, 5), ic.lin([(0, "#f4f6f8"), (1, "#7a8088")], 11, 111, 21, 121), "#1d1f22", 1.0)
    ic.solid(circle(16, 166, 5), ic.lin([(0, "#f4f6f8"), (1, "#7a8088")], 11, 161, 21, 171), "#1d1f22", 1.0)
    # the plate cast into the bed with the type
    D.plate(ic, 128, 200, 92, 24, LABEL, metal=("#fbe6a8", "#d6ac4a", "#8a6420"), ink="#3a2808", rim="#4a3208")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
