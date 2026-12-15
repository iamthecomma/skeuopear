"""Vector images (SVG) — Mountain Lion file type, redrawn in round AC (IC2, 2026-11-25): three objects.
a  Printed page — a straight-edged star being edited: square node handles on every corner (one selected), a dashed
   bounding box with its corner handles; the type on an orange band. (KDE's vector a has the curve with its handles.)
b  French curve — an amber acrylic drafting curve (a horn, a lobe, a crescent slot) with a ruled straight edge, the type
   printed on it.
c  Tangram tray — seven painted wooden tangram pieces fitted together in a beech tray: a picture made of nothing but
   shapes. The type on a brass plate on the tray's lip.
d  Anchor page — the page planned first: a pear outline being edited, square anchor points round it, the selected one with its handles; the type on an orange band (XI2).
e  Vinyl decal — the decal planned first: a round orange vinyl decal with the type cut in white, its edge peeled back off the gridded backing sheet (XI2).
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse
from . import doc as D
from . import letters as L
from . import kit2
from . import placekit as PK

TITLES = {"a": "Printed page", "b": "French curve", "c": "Tangram tray", "d": "Anchor page", "e": "Vinyl decal"}
ORANGE = "#d0884a"
LABEL = "SVG"


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    ink = "#2a2a33"
    cx, cy, R, r = 122, 114, 48, 20
    pts = []
    for k in range(10):
        a_ = math.radians(-90 + k * 36)
        rr = R if k % 2 == 0 else r
        pts.append((cx + rr * math.cos(a_), cy + rr * math.sin(a_)))
    ic.path(poly(pts), fill=ORANGE, stroke=ink, sw=2.4, extra=' stroke-linejoin="round"')
    # the dashed bounding box (level/plumb dashes) with its corner handles
    x0, y0, x1, y1 = 68, 62, 176, 166
    for x in range(int(x0), int(x1), 10):
        for y in (y0, y1):
            ic.path(rrect(x, y - 1, 6, 2, 0), fill="#3b6fd8")
    for y in range(int(y0), int(y1), 10):
        for x in (x0, x1):
            ic.path(rrect(x - 1, y, 2, 6, 0), fill="#3b6fd8")
    for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        ic.path(rrect(x - 4, y - 4, 8, 8, 0), fill="#3b6fd8")
    # node handles on every corner; the selected one filled
    for i, (x, y) in enumerate(pts):
        sel = i == 2
        ic.path(rrect(x - 4.5, y - 4.5, 9, 9, 0), fill=ink)
        ic.path(rrect(x - 3, y - 3, 6, 6, 0), fill="#3b6fd8" if sel else "#ffffff")
    for i in range(2):
        ic.path(rrect(60, 178 + i * 7, 90 - i * 30, 3, 1.5), fill="#8a8a94")
    D.foot_label(ic, LABEL, ORANGE, box)
    return ic.svg()


def _curve():
    """The French curve's outline (256 units): a level ruled edge at the bottom, a horn sweeping up on the left, a swelling
    lobe on the right, and one crescent slot (a single cut-out: two holes read as a face)."""
    p = PK.P()
    p.moveTo(28, 200)
    p.lineTo(176, 200)
    p.cubicTo(214, 200, 236, 172, 232, 136)
    p.cubicTo(228, 96, 196, 70, 164, 76)
    p.cubicTo(136, 82, 126, 108, 104, 104)
    p.cubicTo(76, 98, 76, 52, 52, 40)
    p.cubicTo(34, 32, 22, 60, 24, 100)
    p.cubicTo(25, 140, 28, 170, 28, 200)
    p.closeSubpath()
    slot = PK.D(PK.disc(184, 140, 30), PK.disc(198, 128, 26))
    return PK.D(p, slot)


def _d(path) -> str:
    out = []
    for i in range(path.elementCount()):
        e = path.elementAt(i)
        if e.isMoveTo():
            if out:
                out.append("Z")
            out.append(f"M{f(e.x)} {f(e.y)}")
        elif e.isLineTo():
            out.append(f"L{f(e.x)} {f(e.y)}")
        else:
            out.append(f"{'C' if e.type == 2 else ''}{f(e.x)} {f(e.y)} ")
    out.append("Z")
    return "".join(out)


def b() -> str:
    ic = Icon()
    ic.contact(124, 212, 104, 8, 0.5)
    d = _d(_curve())
    ic.path(d, fill="#4a2a08", stroke="#4a2a08", sw=2.4, extra=' stroke-linejoin="round" fill-rule="evenodd"')
    ic.path(d, fill=ic.lin([(0, "#ffd890"), (0.45, "#f0a440"), (1, "#a8601a")], 30, 40, 220, 200), extra=' fill-rule="evenodd"')
    # the ruled edge: ticks along the level bottom, long every fifth
    for i, x in enumerate(range(38, 206, 7)):
        h = 12 if i % 5 == 0 else 7
        ic.path(rrect(x, 196 - 2 - h, 2.4, h, 0), fill=mix("#fff4d8", "#c87a2a", 0.9))
    ic.path("M34 192H208", stroke="#fff4d8", sw=1.6, op=0.5)
    ic.add(L.label(LABEL, 112, 164, 26, "#fff4d8", 80, under="#8a4a10"))
    return ic.svg()


PIECES = [  # the classic seven, in a unit square
    ([(0, 0), (1, 0), (0.5, 0.5)], "#d84a3a"),
    ([(0, 0), (0.5, 0.5), (0, 1)], "#3b6fd8"),
    ([(1, 0.5), (1, 1), (0.5, 1)], "#f0c030"),
    ([(1, 0), (1, 0.5), (0.75, 0.75), (0.75, 0.25)], "#2e9a5a"),
    ([(0.5, 0.5), (0.75, 0.25), (0.75, 0.75)], "#e07a2a"),
    ([(0.5, 0.5), (0.75, 0.75), (0.5, 1), (0.25, 0.75)], "#8a5ad8"),
    ([(0, 1), (0.25, 0.75), (0.5, 1)], "#2aa19a"),
]


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 112, 7, 0.5)
    beech = lambda y0, y1, k=0.0: ic.lin([(0, shade("#f0d0a0", k)), (0.5, shade("#d4a868", k)), (1, shade("#a8783e", k))], 0, y0, 0, y1)
    ic.solid(rrect(20, 14, 216, 214, 8), beech(14, 228), "#3a2208", 1.2)
    ic.path(rrect(32, 22, 192, 168, 3), fill=beech(22, 190, -0.4))                     # the tray's well
    ic.path("M24 17H232", stroke="#fff0d0", sw=1.6, op=0.7)
    x0, y0, s = 40, 26, 160
    S = (s, s * 168 / 192 * 192 / 168)
    for pts, col in PIECES:
        P = [(x0 + u * s, y0 + v * (s - 0)) for u, v in pts]
        P = [(px, py * 0.98 + y0 * 0.02) for px, py in P]
        cxp = sum(p[0] for p in P) / len(P)
        cyp = sum(p[1] for p in P) / len(P)
        P = [(cxp + (px - cxp) * 0.93, cyp + (py - cyp) * 0.93) for px, py in P]
        ic.path(poly([(px, py + 5) for px, py in P]), fill=shade(col, -0.45))           # the piece's thickness
        ic.solid(poly(P), ic.lin([(0, shade(col, 0.25)), (1, shade(col, -0.12))], cxp - 30, cyp - 30, cxp + 30, cyp + 30),
                 shade(col, -0.6), 0.9)
    # the lip with the plate
    ic.path(rrect(22, 192, 212, 34, 6), fill=beech(192, 226, -0.1))
    ic.path("M24 194H232", stroke="#fff0d0", sw=1.6, op=0.6)
    D.plate(ic, 128, 209, 96, 30, LABEL, metal=("#fbe6a8", "#d6ac4a", "#8a6420"), ink="#3a2808", rim="#4a3208")
    return ic.svg()



def d() -> str:
    """Round Answers XI2 (pack IC2 c-swaps): the page planned first — anchor points and curves. A pear outline (the theme's
    own emblem) being edited: square nodes, the right one selected with its plumb handles (level/plumb: guide Q4)."""
    ic = Icon()
    box = D.sheet(ic)
    sel, ink = "#3b7be0", "#2a2a33"
    ic.path(rrect(58, 28, 70, 8, 2), fill=ink)
    pear = ("M126 64C144 64 148 86 154 102C162 124 184 132 184 156C184 176 158 186 126 186C94 186 68 176 68 156"
            "C68 132 90 124 98 102C104 86 108 64 126 64Z")
    ic.path(pear, fill=ic.lin([(0, "#e8f0a0"), (1, "#a8c050")], 68, 64, 184, 186))
    ic.path(pear, stroke=sel, sw=3)
    # the stem (a short brown bar) and a leaf, as filled shapes
    ic.solid("M124 66L128 46L134 47L131 66Z", "#7a5a2a", "#3a2a10", 0.8)
    # handles of the selected node (184, 156): plumb, to round knobs
    kit2.level_line(ic, 184, 128, 184, 184, "#7a7a86", 1.6)
    for y in (128, 184):
        ic.solid(circle(184, y, 4.5), "#ffffff", "#7a7a86", 1.0)
    for (x, y), on in (((126, 64), False), ((154, 102), False), ((184, 156), True), ((126, 186), False), ((68, 156), False),
                       ((98, 102), False)):
        ic.solid(rrect(x - 5, y - 5, 10, 10, 1), sel if on else "#ffffff", sel if on else ink, 1.0)
    D.foot_label(ic, LABEL, ORANGE, box)
    return ic.svg()


def _peel():
    """(remaining decal, the peeled-back flap, the bare patch of backing) for a round decal folded back along a chord."""
    from PySide6.QtGui import QTransform
    from . import placekit as PK
    cx, cy, r, dist = 124, 118, 74, 46
    disc = PK.disc(cx, cy, r)
    n = (math.sqrt(0.5), math.sqrt(0.5))                    # the chord's normal: towards the bottom-right
    far = PK.polygon([(cx + n[0] * dist - 300 * n[1], cy + n[1] * dist + 300 * n[0]),
                      (cx + n[0] * dist + 300 * n[1], cy + n[1] * dist - 300 * n[0]),
                      (cx + n[0] * 600, cy + n[1] * 600)])
    seg = PK.U(disc.intersected(far))
    rest = PK.D(disc, far)
    # mirror the segment across the chord: reflect over the line through c + n·dist with normal n
    px, py = cx + n[0] * dist, cy + n[1] * dist
    t = QTransform(0, -1, -1, 0, px + py, px + py)          # x' = P - J(x - P), n = (1, 1)/√2
    flap = t.map(seg)
    return PK, rest, flap, seg


def e() -> str:
    """Round Answers XI2 (pack IC2 c-swaps): the vinyl decal planned first."""
    ic = Icon()
    ic.contact(128, 226, 104, 7, 0.5)
    # the waxy backing sheet with its printed grid (level/plumb, faint, repeated)
    ic.solid(rrect(30, 34, 196, 186, 4), ic.lin([(0, "#fbfaf4"), (1, "#e2ded2")], 0, 34, 0, 220), "#6a6658", 1.2)
    for k in range(1, 8):
        kit2.level_line(ic, 31, 34 + k * 23, 225, 34 + k * 23, "#cfd8e4", 1.0)
        kit2.level_line(ic, 30 + k * 24.5, 35, 30 + k * 24.5, 219, "#cfd8e4", 1.0)
    PK, rest, flap, seg = _peel()
    # where the decal came off: the bare, glossier liner
    ic.path(PK.to_d(seg, 50, 50, 100), fill="#dde4ec")
    # the orange vinyl still stuck down, the type cut out of it in white vinyl
    ic.solid(PK.to_d(rest, 50, 50, 100), ic.lin([(0, "#f8b878"), (0.6, "#e8883a"), (1, "#c06a24")], 50, 44, 198, 192), "#5a2a08", 1.2)
    kit2.crescent(ic, 124, 118, 70, 6, 195, 255, "#ffffff", 0.4)
    ic.add(L.label(LABEL, 104, 100, 30, "#ffffff", 92))
    # the flap folded back over it: the white adhesive side, its shadow falling on the vinyl
    fd = PK.to_d(flap, 50, 50, 100)
    with ic.group(transform="translate(3 4)"):
        ic.path(fd, fill="#2a1404", op=0.3)
    ic.solid(fd, ic.lin([(0, "#ffffff"), (1, "#cfd2d6")], 130, 124, 170, 164), "#5a5a60", 1.2)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c, "d": d, "e": e}
