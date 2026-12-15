"""Mail files (EML, MBOX, MSG …): three different objects.
a  Printed page — a printed message: From / To / Subject header, a rule, the text and a signature; the type on a red band.
b  Airmail envelope — red-and-blue striped edge, a perforated stamp, a wavy postmark and the type in an "air mail" box stamp.
c  Bundle of letters — upright envelopes tied crosswise with twine and a bow, the type on a tag hanging from the knot.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, f, shade, mix
from . import doc as D
from . import letters as L
from . import kit2

TITLES = {"a": "Printed page", "b": "Airmail envelope", "c": "Bundle of letters"}
RED = "#c23a30"
NAVY = "#1f3f8a"
LABEL = "EML"


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    # header block: three label/value rows on a pale panel
    ic.path(rrect(58, 28, 104, 46, 3), fill="#eef1f6")
    for i, w in enumerate((60, 48, 70)):
        y = 34 + i * 13
        ic.path(rrect(64, y, 18, 3.4, 1.7), fill="#8a8f9a")
        ic.path(rrect(88, y, w, 3.4, 1.7), fill="#2a2a33" if i == 2 else "#4a4a55")
    ic.path("M58 84H198", stroke=RED, sw=1.6)
    D.lines(ic, 60, 96, 136, 8, 8, short=4)
    # signature
    ic.path("M62 172C70 160 74 176 82 166C88 158 90 176 98 168C104 162 108 170 116 166", stroke=NAVY, sw=2,
            extra=' stroke-linecap="round" stroke-linejoin="round"')
    D.foot_label(ic, LABEL, RED, box)
    return ic.svg()


def envelope(ic: Icon, x, y, w, h, paper=("#fbf8f0", "#ece6d6"), stripes=True, rim="#6a6050"):
    ic.solid(rrect(x, y, w, h, 3), ic.lin([(0, paper[0]), (1, paper[1])], 0, y, 0, y + h), rim, 1)
    if stripes:
        n = int((w + h) * 2 // 12)
        # red/blue chevrons along the edge, kept inside by geometry (each a small parallelogram)
        for side in range(4):
            length = w if side % 2 == 0 else h
            for k in range(int(length // 12)):
                col = RED if k % 2 == 0 else NAVY
                t = 6 + k * 12
                if side == 0:
                    pts = [(x + t, y + 1.5), (x + t + 6, y + 1.5), (x + t + 1, y + 8), (x + t - 5, y + 8)]
                elif side == 2:
                    pts = [(x + t, y + h - 1.5), (x + t + 6, y + h - 1.5), (x + t + 11, y + h - 8), (x + t + 5, y + h - 8)]
                elif side == 1:
                    pts = [(x + w - 1.5, y + t), (x + w - 1.5, y + t + 6), (x + w - 8, y + t + 11), (x + w - 8, y + t + 5)]
                else:
                    pts = [(x + 1.5, y + t), (x + 1.5, y + t + 6), (x + 8, y + t + 1), (x + 8, y + t - 5)]
                if all(x + 1 <= px <= x + w - 1 and y + 1 <= py <= y + h - 1 for px, py in pts):
                    ic.path(poly(pts), fill=col)


def stamp(ic: Icon, x, y, w, h):
    # perforated edge: a white stamp with scalloped border (small bites drawn in the table colour would need clipping:
    # draw the stamp as a row of overlapping circles instead)
    for k in range(int(w // 5) + 1):
        for yy in (y, y + h):
            ic.path(circle(x + k * 5, yy, 2.6), fill="#ffffff")
    for k in range(int(h // 5) + 1):
        for xx in (x, x + w):
            ic.path(circle(xx, y + k * 5, 2.6), fill="#ffffff")
    ic.path(f"M{x} {y}h{w}v{h}h-{w}Z", fill="#ffffff")
    ic.path(f"M{x + 4} {y + 4}h{w - 8}v{h - 8}h-{w - 8}Z", fill=ic.lin([(0, "#7ab8e8"), (1, "#2f6ab8")], 0, y, 0, y + h))
    ic.path(f"M{x + 4} {y + h - 12}C{x + 12} {y + h - 22} {x + 20} {y + h - 16} {x + w - 4} {y + h - 24}V{y + h - 4}H{x + 4}Z", fill="#3f8a4a")
    ic.path(circle(x + w - 12, y + 12, 4), fill="#ffe27a")


def b() -> str:
    ic = Icon()
    ic.contact(128, 206, 112, 8, 0.5)
    envelope(ic, 10, 50, 236, 150)
    stamp(ic, 186, 64, 40, 48)
    # postmark: a ring and wavy cancel lines running into the stamp
    ic.path(circle(170, 96, 22) + " " + circle(170, 96, 19.6), fill="#3a3a48", op=0.75, extra=' fill-rule="evenodd"')
    for k in range(4):
        y = 84 + k * 8
        ic.path(f"M186 {y}c8 -4 12 4 20 0s12 4 20 0s12 4 20 0", stroke="#2a2a38", sw=2.2, op=0.85)
    # address lines
    for i, w in enumerate((80, 96, 64)):
        ic.path(rrect(90, 136 + i * 14, w, 4, 2), fill="#2a2a44")
    # "air mail" box stamp in blue with the type
    ic.path(rrect(26, 70, 66, 30, 3), fill="none", stroke=NAVY, sw=2.4)
    ic.add(L.label(LABEL, 59, 85, 15, NAVY, 54))
    return ic.svg()


def hanging_tag(ic: Icon, cx, top, w, h, text, card="#f4ecd8", rim="#6b5a3a", ink="#3a3a44"):
    """A manila tag hanging straight down (gravity) from its hole: portrait, clipped top corners, reinforced eyelet."""
    x0, x1, y1 = cx - w / 2, cx + w / 2, top + h
    c = w * 0.26
    shape = poly([(x0 + c, top), (x1 - c, top), (x1, top + c), (x1, y1), (x0, y1), (x0, top + c)])
    ic.solid(shape, ic.lin([(0, card), (1, shade(card, -0.12))], 0, top, 0, y1), rim, 1.1)
    ic.path(f"M{f(x0 + c)} {f(top + 1.6)}H{f(x1 - c)}", stroke="#fff", sw=1.4, op=0.7)
    ey = top + c * 0.9
    ic.path(circle(cx, ey, 7), fill=shade(card, -0.22))
    ic.path(circle(cx, ey, 3.6), fill="#2a2418")
    ic.add(L.label(text, cx, top + c + (h - c) * 0.55, 24, ink, w - 10))
    return ey


def c() -> str:
    """Round AC IC2 (the user: "rotate into vertical orientation, make the sticker coherent with gravity in the new
    orientation"): the bundle stands upright, the envelopes are parallel (no slight tilts, guide Q5), the twine and bow are
    rods (kit2.rod, Q3) and the tag hangs straight down from the knot on a plumb string."""
    ic = Icon()
    ic.contact(128, 238, 84, 7, 0.55)
    # two envelopes behind, offset up and right (parallel), then the front one seen from the back with its flap
    envelope(ic, 78, 10, 128, 212, paper=("#e8f0fa", "#c8d6e8"), stripes=True, rim="#4a5870")
    envelope(ic, 70, 16, 128, 212, paper=("#fbeed8", "#e6d2ae"), stripes=False, rim="#6a5a40")
    x0, y0, w, h = 56, 24, 132, 212
    envelope(ic, x0, y0, w, h, rim="#5e5444")
    # the flap: a filled triangle (its own shade, one rim; no shadow band beside its edges: guide Q1)
    tip = (x0 + w / 2, y0 + 92)
    ic.solid(poly([(x0 + 1, y0 + 1), tip, (x0 + w - 1, y0 + 1)]),
             ic.lin([(0, "#fffdf6"), (1, "#e6ddc8")], 0, y0, 0, tip[1]), "#8a7c62", 1.0)
    # twine: once across, once down, crossing below the flap's tip, then a bow (two loops and two tails)
    tw = dict(core=4.4, rim=1.5, dark="#5a4012", body="#b08a40", light="#ecd29a")
    ky = 132
    kit2.rod(ic, f"M{f(x0 - 2)} {ky}H{f(x0 + w + 2)}", cap="butt", **tw)
    kit2.rod(ic, f"M128 {f(y0 - 2)}V{f(y0 + h + 2)}", cap="butt", **tw)
    kit2.rod(ic, f"M128 {ky}C110 104 86 112 96 128C104 140 118 138 128 {ky}", **tw)
    kit2.rod(ic, f"M128 {ky}C146 104 170 112 160 128C152 140 138 138 128 {ky}", **tw)
    kit2.rod(ic, f"M126 {ky + 2}C120 148 112 156 104 166", **tw)
    ic.solid(rrect(121, ky - 7, 14, 14, 5), ic.lin([(0, "#d8b56e"), (1, "#8a6424")], 121, ky - 7, 135, ky + 7), "#5a4012", 1.0)
    # the tag hangs straight down from the knot on a plumb string (gravity)
    ic.path(f"M134 {ky + 6}V{ky + 40}", stroke="#5a4012", sw=2.2, extra=' data-qa="hairline plumb string"')
    ey = hanging_tag(ic, 134, ky + 32, 62, 74, LABEL)
    ic.path(f"M134 {ky + 6}V{f(ey)}", stroke="#5a4012", sw=2.2, extra=' data-qa="hairline plumb string"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
