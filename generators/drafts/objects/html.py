"""Web pages (HTML) — Mountain Lion file type, redrawn in round AC (IC2, 2026-11-25): three objects.
a  Printed page — a web page printed in its browser frame: window buttons, address bar, a banner, a nav bar, two
   columns and a button; the type on an orange band.
b  Hand loom — a small wooden frame loom (the web): cream warp threads strung top to bottom, a band woven in orange and
   teal, a flat shuttle stick resting across; the type burned into the bottom bar.
c  Bracket bookends — orange enamel bookends shaped as < and >, a row of books held between them on a shelf, the type on
   a plate on the shelf's edge.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, f, shade, mix
from . import doc as D
from . import letters as L
from . import kit2
from . import placekit as PK

TITLES = {"a": "Printed page", "b": "Hand loom", "c": "Bracket bookends"}
ORANGE = "#d0884a"
LABEL = "HTML"


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    ink = "#2a2a33"
    ic.path(rrect(58, 28, 80, 8, 2), fill=ink)
    ic.path(rrect(58, 42, 60, 3, 1.5), fill="#8a8a94")
    # the browser frame
    ic.solid(rrect(58, 60, 140, 124, 3), "#ffffff", "#5a5a66", 0.9)
    ic.path(rrect(58, 60, 140, 16, 3), fill="#d8d8de")
    for k, c in enumerate(("#e5534b", "#e0a030", "#3fae5a")):
        ic.path(circle(66 + k * 9, 68, 3), fill=c)
    ic.path(rrect(96, 64, 94, 8, 4), fill="#ffffff")
    # the page inside: banner, nav, two columns, a button
    ic.path(rrect(64, 82, 128, 26, 1), fill=ic.lin([(0, shade(ORANGE, 0.1)), (1, shade(ORANGE, -0.2))], 64, 82, 192, 108))
    ic.path(rrect(70, 92, 54, 6, 2), fill="#ffffff")
    for k in range(4):
        ic.path(rrect(64 + k * 32, 114, 26, 5, 2), fill=ORANGE if k == 0 else "#8a8a94")
    for i in range(5):
        ic.path(rrect(64, 126 + i * 9, 80 * (0.6 if i == 4 else 1), 3, 1.2), fill="#5a5a66")
    ic.path(rrect(152, 126, 40, 30, 1), fill="#c8d8e8")
    ic.path(rrect(152, 162, 40, 12, 6), fill="#3b8fe0")
    D.foot_label(ic, LABEL, ORANGE, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 230, 110, 7, 0.5)
    wood = lambda x0, y0, x1, y1, k=0.0: ic.lin([(0, shade("#e0b07a", k)), (0.5, shade("#b07a42", k)), (1, shade("#7a4e22", k))], x0, y0, x1, y1)
    # the frame: side posts, top bar, a deep bottom bar
    ic.solid(rrect(24, 20, 20, 206, 3), wood(24, 0, 44, 0), "#2a1608", 1.2)
    ic.solid(rrect(212, 20, 20, 206, 3), wood(212, 0, 232, 0), "#2a1608", 1.2)
    ic.solid(rrect(24, 20, 208, 20, 3), wood(0, 20, 0, 40), "#2a1608", 1.2)
    ic.solid(rrect(24, 192, 208, 34, 3), wood(0, 192, 0, 226), "#2a1608", 1.2)
    ic.path("M28 23H228M28 195H228", stroke="#f8d8a8", sw=1.6, op=0.7)
    # warp threads (plumb), nails on the top bar
    xs = list(range(54, 204, 8))
    for x in xs:
        ic.path(rrect(x - 1.2, 36, 2.4, 158, 1.2), fill="#f4ead4")
        ic.path(circle(x, 31, 2.2), fill="#5a5a60")
    # the woven band: weft rows passing over and under the warp (opaque little blocks)
    for r in range(8):
        y = 134 + r * 7
        col = ORANGE if (r // 2) % 2 == 0 else "#2aa19a"
        ic.path(rrect(50, y, 158, 6, 1), fill=shade(col, -0.35))
        for k, x in enumerate(xs):
            if (k + r) % 2 == 0:
                ic.path(rrect(x - 3.6, y, 7.2, 6, 1.4), fill=col)
    # the shuttle stick resting across the warp
    ic.solid("M38 114H210L222 120L210 126H38L26 120Z", wood(0, 114, 0, 126, 0.1), "#2a1608", 1.1)
    ic.path(rrect(60, 117, 120, 2.4, 1.2), fill="#7a4e22")
    ic.add(L.label(LABEL, 128, 210, 22, "#3a1e08", 140, under="#f0c890"))
    return ic.svg()


def bracket(left: bool):
    pts = [(78, 66), (34, 124), (78, 182)] if left else [(178, 66), (222, 124), (178, 182)]
    return PK.line(pts, 26)


def c() -> str:
    ic = Icon()
    ic.contact(128, 230, 112, 6, 0.45)
    # the shelf
    ic.solid(rrect(10, 188, 236, 40, 3), ic.lin([(0, "#8a5a32"), (0.5, "#5a3418"), (1, "#3a200c")], 0, 188, 0, 228), "#1a0c04", 1.2)
    ic.path("M14 190H242", stroke="#c89a6a", sw=1.6, op=0.7)
    D.plate(ic, 128, 209, 100, 34, LABEL, metal=("#fbe6a8", "#d6ac4a", "#8a6420"), ink="#3a2808", rim="#4a3208")
    # the books between the ends: spines of different heights, gilt bands
    books = ((86, 20, 112, "#2a3a6a"), (108, 24, 96, "#8a2a2a"), (134, 18, 120, "#2e6a3a"), (154, 22, 104, "#c89a2a"))
    for x, w, h, col in books:
        ic.solid(rrect(x, 188 - h, w, h, 2), ic.lin([(0, shade(col, 0.25)), (0.5, col), (1, shade(col, -0.4))], x, 0, x + w, 0),
                 "#0c0a08", 1.1)
        for y in (188 - h + 10, 178):
            ic.path(rrect(x + 2, y, w - 4, 3, 0), fill="#e8c860")
        ic.path(rrect(x + 4, 188 - h + 26, w - 8, 20, 1), fill=shade(col, -0.25))
    # the two bracket bookends, each on its foot plate
    for left in (True, False):
        x0 = 26 if left else 154
        ic.solid(rrect(x0, 180, 76, 10, 2), ic.lin([(0, "#e8ebee"), (1, "#7a8088")], 0, 180, 0, 190), "#1d1f22", 1.0)
        d = PK.to_d(bracket(left), 50, 50, 100)            # already in 256 units: identity mapping
        ic.path(d, fill="#4a2008", stroke="#4a2008", sw=2.4, extra=' stroke-linejoin="round" fill-rule="nonzero"')
        ic.path(d, fill=ic.lin([(0, "#f8b878"), (0.5, ORANGE), (1, "#8a4a1a")], 30, 66, 90, 182) if left else
                ic.lin([(0, "#f8b878"), (0.5, ORANGE), (1, "#8a4a1a")], 170, 66, 230, 182), extra=' fill-rule="nonzero"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
