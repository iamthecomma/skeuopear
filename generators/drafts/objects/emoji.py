"""Emoji selector: three different objects.
a  Smiley badge — a pin-back tin button printed with a yellow smiling face, its rolled metal edge and a glossy celluloid top.
b  Theatre masks — a gilt comedy mask over a pewter tragedy mask, tied together with a red silk ribbon.
c  Iced cookie — a round shortbread biscuit with a pink icing face piped on it and a scatter of sprinkles.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, polar, poly, f, shade
from .shapes import ellipse

TITLES = {"a": "Smiley badge", "b": "Theatre masks", "c": "Iced cookie"}


def face(ic, cx, cy, s, ink, cheek=None):
    """A smiling face drawn as filled shapes: oval eyes with a catch-light, a crescent smile with round ends."""
    for sx in (-1, 1):
        ic.path(ellipse(cx + sx * 0.3 * s, cy - 0.18 * s, 0.085 * s, 0.13 * s), fill=ink)
        ic.path(ellipse(cx + sx * 0.3 * s - 0.025 * s, cy - 0.24 * s, 0.03 * s, 0.04 * s), fill="#fff", op=0.9)
    w, y0 = 0.46 * s, cy + 0.12 * s
    ic.path(f"M{f(cx - w)} {f(y0)}Q{f(cx)} {f(cy + 0.78 * s)} {f(cx + w)} {f(y0)}"
            f"A{f(0.05 * s)} {f(0.05 * s)} 0 0 0 {f(cx + w - 0.1 * s)} {f(y0 + 0.02 * s)}"
            f"Q{f(cx)} {f(cy + 0.52 * s)} {f(cx - w + 0.1 * s)} {f(y0 + 0.02 * s)}"
            f"A{f(0.05 * s)} {f(0.05 * s)} 0 0 0 {f(cx - w)} {f(y0)}Z", fill=ink)
    if cheek:
        for sx in (-1, 1):
            ic.path(ellipse(cx + sx * 0.5 * s, cy + 0.12 * s, 0.11 * s, 0.07 * s), fill=cheek, op=0.6)


def a() -> str:
    ic = Icon()
    ic.contact(130, 228, 92, 8, 0.6)
    cx, cy, r = 126, 122, 100
    # the rolled edge seen as a thin band below and to the right (badge tilted a touch towards the viewer)
    ic.solid(circle(cx + 4, cy + 7, r), ic.lin([(0, "#e6e9ec"), (0.5, "#8a9098"), (1, "#3a3d42")], cx - r, cy - r, cx + r, cy + r),
             "#141517", 1.4)
    for k in range(18):
        x0, y0 = polar(cx + 4, cy + 7, r - 0.5, 10 + k * 8.6)
        x1, y1 = polar(cx + 4, cy + 7, r - 5, 10 + k * 8.6)
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#5a6067", sw=1)
    # printed face
    ic.solid(circle(cx, cy, r), ic.rad([(0, "#fff4a0"), (0.55, "#f8d21a"), (1, "#d89a0a")], cx - 30, cy - 36, r * 1.5), "#5a3a02", 1.4)
    ic.path(circle(cx, cy, r - 7), fill="none", stroke="#e0a80a", sw=1.6)
    face(ic, cx, cy + 2, r * 0.9, "#3a2406", cheek="#f07a2a")
    # celluloid gloss: a crescent reflection across the top-left, then a crisp rim light
    ic.path(f"M{cx - 86} {cy - 10}A{r - 12} {r - 12} 0 0 1 {cx + 46} {cy - 82}C{cx - 10} {cy - 70} {cx - 60} {cy - 48} {cx - 86} {cy - 10}Z",
            fill="#fff", op=0.4)
    ic.path(f"M{cx - 96} {cy - 22}A{r - 1.6} {r - 1.6} 0 0 1 {cx - 20} {cy - r + 2}", stroke="#fffbe0", sw=1.6, op=0.9,
            extra=' stroke-linecap="round"')
    return ic.svg()


MASK = "M0 -62C34 -62 56 -48 56 -18C56 22 32 62 0 66C-32 62 -56 22 -56 -18C-56 -48 -34 -62 0 -62Z"


def mask(ic, x, y, rot, metal, happy):
    """A theatre mask centred at (x, y): a moulded face, cut eye and mouth holes (dark shapes), raised brows and nose."""
    with ic.group(transform=f"translate({x} {y}) rotate({rot})"):
        ic.solid(MASK, ic.lin([(0, shade(metal, 0.6)), (0.4, metal), (1, shade(metal, -0.55))], -56, -62, 56, 66), shade(metal, -0.8), 1.5)
        # cheekbone and nose relief
        ic.path("M-6 -12C-8 6 -12 16 -6 20H6C12 16 8 6 6 -12Z", fill=shade(metal, -0.25))
        ic.path("M-4 -10C-6 6 -8 14 -4 17", stroke=shade(metal, 0.6), sw=1.4)
        hole = "#141210"
        if happy:
            for sx in (-1, 1):
                ic.path(f"M{-34 * sx} -10Q{-22 * sx} -28 {-8 * sx} -10Q{-22 * sx} -16 {-34 * sx} -10Z", fill=hole)
                ic.path(f"M{-40 * sx} -28Q{-24 * sx} -46 {-6 * sx} -32Q{-24 * sx} -40 {-40 * sx} -28Z", fill=shade(metal, -0.5))
            ic.path("M-32 22Q0 64 32 22Q0 38 -32 22Z", fill=hole)
        else:
            for sx in (-1, 1):
                ic.path(f"M{-34 * sx} -6Q{-22 * sx} -22 {-8 * sx} -16Q{-18 * sx} -4 {-34 * sx} -6Z", fill=hole)
                ic.path(f"M{-38 * sx} -36Q{-22 * sx} -38 {-8 * sx} -26Q{-24 * sx} -32 {-38 * sx} -36Z", fill=shade(metal, -0.5))
            ic.path("M-26 46Q0 14 26 46Q0 32 -26 46Z", fill=hole)
        ic.path("M-44 -40C-30 -56 -6 -60 14 -56", stroke="#fff", sw=1.6, op=0.7, extra=' stroke-linecap="round"')


def b() -> str:
    ic = Icon()
    ic.contact(128, 228, 100, 8, 0.55)
    # ribbon behind both masks, its two tails falling below
    rib = ic.lin([(0, "#f06a5a"), (0.5, "#c01e1e"), (1, "#6a0606")], 0, 120, 0, 230)
    ic.solid("M58 124C44 160 40 196 30 226L46 222L52 232C62 200 70 166 76 130Z", rib, "#3a0202", 1.2)
    ic.solid("M196 128C206 162 218 194 232 220L216 218L214 230C200 200 186 166 178 132Z", rib, "#3a0202", 1.2)
    mask(ic, 92, 106, -14, "#a8b4c4", False)
    mask(ic, 160, 128, 12, "#e8b42a", True)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 100, 9, 0.6)
    cx, cy, r = 128, 124, 100
    # biscuit edge (thickness below), then the top with a baked rim
    ic.solid(circle(cx, cy + 8, r), ic.lin([(0, "#c8803a"), (1, "#6a3410")], 0, cy - r, 0, cy + r + 8), "#2a1204", 1.4)
    ic.path(circle(cx, cy, r), fill=ic.rad([(0, "#f8d898"), (0.75, "#e0a858"), (1, "#b06a28")], cx - 20, cy - 24, r * 1.2))
    # docking holes around the rim
    for k in range(16):
        x, y = polar(cx, cy, r - 9, k * 22.5)
        ic.path(circle(x, y, 2.2), fill="#9a5a20")
    # pink icing with a scalloped edge
    sc = []
    n = 20
    for k in range(n):
        a0 = k * 360 / n
        x0, y0 = polar(cx, cy, 78, a0); x1, y1 = polar(cx, cy, 78, a0 + 360 / n)
        mx, my = polar(cx, cy, 86, a0 + 180 / n)
        sc.append((x0, y0, mx, my, x1, y1))
    d = f"M{f(sc[0][0])} {f(sc[0][1])}" + "".join(f"Q{f(mx)} {f(my)} {f(x1)} {f(y1)}" for _, _, mx, my, x1, y1 in sc) + "Z"
    ic.solid(d, ic.rad([(0, "#ffe0ea"), (0.6, "#f6a8c0"), (1, "#d8708e")], cx - 24, cy - 30, 110), "#8a2a4a", 1.1)
    # piped face in chocolate
    face(ic, cx, cy - 2, 62, "#4a2410")
    # sprinkles: little capsules at set angles
    cols = ("#2a9ae0", "#f2d21a", "#ffffff", "#3ab85a", "#ffffff", "#e0382a")
    for k, (rr, ang, rot) in enumerate(((70, 200, 30), (66, 230, -40), (70, 262, 70), (68, 300, 10), (70, 330, -60),
                                         (66, 20, 50), (70, 160, -20), (64, 130, 80), (68, 50, -30))):
        x, y = polar(cx, cy, rr, ang)
        ic.path(rrect(x - 6, y - 2, 12, 4, 2), fill=cols[k % len(cols)], extra=f' transform="rotate({rot} {f(x)} {f(y)})"')
    ic.path(f"M{cx - 80} {cy - 30}A86 86 0 0 1 {cx - 10} {cy - 86}", stroke="#fff", sw=2, op=0.6, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
