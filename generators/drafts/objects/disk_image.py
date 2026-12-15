"""Disk images (ISO, DMG, CD images) — Mountain Lion file type, redrawn in round AC (IC2, 2026-11-25): three objects.
a  Printed page — a disc's sector map printed on the page (three tracks of used and free sectors round the hub, a legend
   under it); the type on a grey band.
b  Boxed software — a tall retail software box in shrink-wrap, a disc pictured on its front, the type on its title band.
c  Disc wallet — a black padded nylon wallet lying open, one disc in its clear pocket, the other taken out and lying on top;
   the type on a woven label.
d  Paper mailer — a kraft CD mailer with a round die-cut window showing the disc, a red tear strip and the type on its address label (the concept planned first, XI2).
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, ring_sector, f, shade, mix
from . import doc as D
from . import letters as L
from . import kit2

TITLES = {"a": "Printed page", "b": "Boxed software", "c": "Disc wallet", "d": "Paper mailer"}
GREY = "#8a8f96"
LABEL = "ISO"


def disc_face(ic: Icon, cx, cy, r, hub=10, hole="#1d1f22"):
    """The recorded side of a disc: silver with a soft rainbow sheen, a clear clamping ring and the hole (which shows
    whatever is behind the disc: `hole`)."""
    face = kit2.round_rim(ic, cx, cy, r, band=8, dark="#1d1f22", lit="#ffffff", mid="#e6eaf0", shade_="#9aa2ac")
    ic.path(circle(cx, cy, face), fill=ic.lin([(0, "#e8eef6"), (0.3, "#f6e6f0"), (0.5, "#dfeee6"), (0.7, "#e6e2f6"),
                                               (1, "#b8c0ca")], cx - face, cy - face, cx + face, cy + face))
    kit2.crescent(ic, cx, cy, face - 1, 6, 200, 250, "#ffffff", 0.8)
    ic.path(circle(cx, cy, hub + 8), fill=ic.lin([(0, "#f8fafc"), (1, "#b8c0c8")], cx - hub, cy - hub, cx + hub, cy + hub))
    ic.path(circle(cx, cy, hub + 1.2), fill="#5a606a")
    ic.path(circle(cx, cy, hub), fill=hole)
    return face


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    ic.path(rrect(58, 28, 70, 8, 2), fill="#2a2a33")
    ic.path(rrect(58, 42, 92, 3, 1.5), fill="#8a8a94")
    cx, cy = 116, 114
    ic.path(circle(cx, cy, 60), fill="#e6e8ec")
    used, free = shade(GREY, -0.35), "#cdd2da"
    k = 0
    for (ri, ro, n) in ((14, 26, 8), (30, 42, 12), (46, 58, 16)):
        step = 360 / n
        for i in range(n):
            k += 1
            full = (k * 7) % 5 != 0
            ic.path(ring_sector(cx, cy, ro, ri, i * step - 90 + 2, (i + 1) * step - 90 - 2),
                    fill=used if full else free)
    ic.path(circle(cx, cy, 8), fill="#ffffff")
    # legend under the map: used / free
    for i, (col, w) in enumerate(((used, 40), (free, 30))):
        x = 60 + i * 72
        ic.path(rrect(x, 180, 8, 8, 1.5), fill=col)
        ic.path(rrect(x + 12, 182.5, w, 3, 1.5), fill="#5a5a66")
    D.foot_label(ic, LABEL, GREY, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(132, 224, 96, 8, 0.55)
    navy = ("#3a5aa8", "#22386e", "#141f40")
    front = rrect(44, 52, 136, 172, 3)
    side = "M180 55L212 34V202L180 224Z"
    top = "M47 52L79 30H212L180 52Z"
    ic.solid(side, ic.lin([(0, navy[1]), (1, navy[2])], 180, 0, 212, 0), "#0a1020", 1.2)
    ic.solid(top, ic.lin([(0, "#7a96d8"), (1, navy[0])], 0, 30, 0, 52), "#0a1020", 1.2)
    ic.solid(front, ic.lin([(0, navy[0]), (0.6, navy[1]), (1, navy[2])], 44, 52, 180, 224), "#0a1020", 1.2)
    # the art on the front: a disc rising like a sun, a title band with the type
    disc_face(ic, 112, 106, 40, hub=6, hole=navy[1])
    ic.solid("M44 162H180V206H44Z", ic.lin([(0, "#fbfbfd"), (1, "#dfe3ea")], 0, 162, 0, 206), "#0a1020", 0.8)
    ic.path("M44 166H180", stroke=shade(GREY, -0.2), sw=3)
    ic.add(L.label(LABEL, 112, 186, 26, "#2a2f3a", 110))
    # shrink-wrap: wide translucent sheens and puckered corners (filled shapes, never hairlines)
    ic.path(poly([(44, 120), (104, 52), (140, 52), (44, 160)]), fill="#ffffff", op=0.16)
    ic.path(poly([(118, 224), (180, 148), (180, 176), (146, 224)]), fill="#ffffff", op=0.12)
    ic.path("M79 32H210", stroke="#ffffff", sw=2.4, op=0.5)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 224, 112, 8, 0.55)
    nylon = ic.lin([(0, "#4a4e56"), (0.5, "#2e3138"), (1, "#1a1c20")], 0, 40, 0, 222)
    ic.solid(rrect(14, 40, 228, 182, 16), nylon, "#08090b", 1.2)
    # the padded spine: a plumb band with a stitched seam either side
    ic.path(rrect(122, 41.5, 12, 179, 0), fill=ic.lin([(0, "#16181c"), (0.5, "#3a3e46"), (1, "#16181c")], 122, 0, 134, 0))
    for x in (24, 232):
        for y in range(58, 206, 10):
            ic.path(rrect(x - 1, y, 2, 6, 1), fill="#6a6e78")
    for y in (50, 212):
        for x in range(32, 226, 10):
            if 118 < x < 136:
                continue
            ic.path(rrect(x, y - 1, 6, 2, 1), fill="#6a6e78")
    # two clear pockets, a disc in each
    for x0, dy in ((28, -40), (140, 8)):
        ic.solid(rrect(x0, 58, 88, 120, 4), ic.lin([(0, "#3e4249"), (1, "#24272c")], 0, 58, 0, 178), "#0c0d10", 0.8)
        if dy < 0:                                    # taken out, lying on top of its (empty) pocket
            ic.path(rrect(x0, 80, 88, 98, 4), fill="#ffffff", op=0.08)
            ic.path(f"M{x0 + 2} 81H{x0 + 86}", stroke="#ffffff", sw=2.4, op=0.4)
        disc_face(ic, x0 + 44, 124 + dy, 40, hub=6, hole="#3a3e46")
        if dy > 0:                                    # seated: under the pocket's clear front, below its welt
            ic.path(rrect(x0, 80, 88, 98, 4), fill="#ffffff", op=0.08)
            ic.path(f"M{x0 + 2} 81H{x0 + 86}", stroke="#ffffff", sw=2.4, op=0.4)
    # the woven label sewn on below the pockets
    ic.solid(rrect(86, 186, 84, 26, 2), ic.lin([(0, "#7a8290"), (1, "#4a505c")], 0, 186, 0, 212), "#16181c", 0.9)
    ic.add(L.label(LABEL, 128, 199, 24, "#ffffff", 64, under="#2a2e36"))
    return ic.svg()



def d() -> str:
    """Round Answers XI2 (pack IC2 c-swaps: "I'd like to have seen the versions"): the concept planned first."""
    ic = Icon()
    ic.contact(128, 232, 104, 7, 0.5)
    cx, cy, R = 128, 150, 54
    # the disc behind the window: its edge is hidden by the card, so only its face, sheen and hub show (no stacked rings)
    ic.path(circle(cx, cy, R + 8), fill=ic.lin([(0, "#eef2f8"), (0.3, "#f6e4ef"), (0.5, "#ddeee4"), (0.72, "#e4e0f6"),
                                                 (1, "#aab2be")], cx - R, cy - R, cx + R, cy + R))
    kit2.crescent(ic, cx, cy, R - 10, 7, 195, 255, "#ffffff", 0.75)
    ic.path(circle(cx, cy, 20), fill=ic.lin([(0, "#f8fafc"), (1, "#b8c0c8")], cx - 20, cy - 20, cx + 20, cy + 20))
    ic.path(circle(cx, cy, 11.2), fill="#5a606a")
    ic.path(circle(cx, cy, 10), fill="#6a4826")                       # the hole shows the mailer's inside
    # the kraft mailer with its round die-cut window (outline + hole subpath, even-odd: guide § Bins 10)
    x0, y0, w, h = 34, 30, 188, 198
    body = rrect(x0, y0, w, h, 5) + " " + circle(cx, cy, R)
    ic.solid(body, ic.lin([(0, "#e2b67e"), (0.55, "#c8955a"), (1, "#a6723c")], x0, y0, x0 + w, y0 + h), "#4a2e12", 1.2,
             extra=' fill-rule="evenodd"')
    # the card's shadow on the disc at the window's top-left (soft, merges with the cut edge: one contour)
    kit2.crescent(ic, cx, cy, R, 6, 170, 290, "#2a1806", 0.35)
    # the tuck flap across the top: a darker band with a level edge, its tuck slot in the middle
    ic.path(rrect(x0, y0, w, 40, 5), fill=ic.lin([(0, "#c8955a"), (1, "#a8763e")], 0, y0, 0, y0 + 40))
    kit2.level_line(ic, x0 + 1, y0 + 40, x0 + w - 1, y0 + 40, "#5a3a18", 1.6)
    kit2.level_line(ic, x0 + 1, y0 + 42, x0 + w - 1, y0 + 42, "#f0cc96", 1.2, op=0.8)
    # the red tear strip with its pull tab out of the right edge
    ic.solid(rrect(210, 77, 22, 14, 4), ic.lin([(0, "#e85a4a"), (1, "#a8261a")], 0, 77, 0, 91), "#4a0a04", 1.0)
    ic.path(rrect(x0, 80, w, 8, 0), fill=ic.lin([(0, "#e05444"), (1, "#a8261a")], 0, 80, 0, 88))
    for x in range(x0 + 6, x0 + w - 4, 8):                            # perforation dashes beside it (level, repeated)
        ic.path(rrect(x, 76, 4, 2, 1), fill=mix("#6a4420", "#c49050", 0.7))
        ic.path(rrect(x, 90, 4, 2, 1), fill=mix("#6a4420", "#c49050", 0.7))
    # the white address label on the flap carries the type
    ic.solid(rrect(46, 34, 100, 32, 3), ic.lin([(0, "#ffffff"), (1, "#e8e6e0")], 0, 34, 0, 66), "#6a5a46", 1.0)
    ic.add(L.label(LABEL, 96, 50, 22, "#a8261a", 84))
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c, "d": d}
