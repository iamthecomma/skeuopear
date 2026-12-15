"""Dialog warning: three different objects that mean "careful".
a  Warning sign — a triangular amber enamel road sign with a black border and an exclamation mark, on a galvanised post.
b  Traffic cone — a tapered orange cone with two reflective collars on a square rubber base.
c  Barricade — a striped two-board road barrier on posts, an amber flashing lamp glowing on top.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, f
from .shapes import clip_poly, round_poly, offset_poly, ellipse, post, bolt, mix

TITLES = {"a": "Warning sign", "b": "Traffic cone", "c": "Barricade"}


def a() -> str:
    ic = Icon()
    ic.contact(128, 220, 40, 6, 0.55)
    post(ic, 128, 150, 216)
    tri = [(128, 16), (232, 176), (24, 176)]
    ic.path(round_poly(offset_poly(tri, 1.5), 15), fill="#1f1a10")
    ic.path(round_poly(tri, 14), fill=ic.lin([(0, "#f5f6f7"), (0.5, "#b4b9bf"), (1, "#686e75")], 40, 30, 216, 176))
    band = offset_poly(tri, -5)
    ic.path(round_poly(band, 10), fill=ic.lin([(0, "#3a3a3a"), (1, "#111")], 0, 30, 0, 170))
    face = offset_poly(tri, -14)
    ic.path(round_poly(face, 6), fill=ic.rad([(0, "#ffe27a"), (0.55, "#f6bd1f"), (1, "#d48e06")], 108, 70, 130))
    # exclamation mark: a tapered bar with round ends and a round dot, raised a little (shadow below, lit top edge)
    def mark(dx, dy):
        x, t, b_, wt, wb = 128 + dx, 76 + dy, 125 + dy, 10, 6
        bar = (f"M{f(x - wt)} {f(t)}A{f(wt)} {f(wt)} 0 0 1 {f(x + wt)} {f(t)}L{f(x + wb)} {f(b_)}"
               f"A{f(wb)} {f(wb)} 0 0 1 {f(x - wb)} {f(b_)}Z")
        return bar, circle(x, 145 + dy, 8.5)
    for d, col in ((2.2, "#9a6404"), (0, "#1b1712")):
        bar, dot = mark(0, d)
        ic.path(bar, fill=col); ic.path(dot, fill=col)
    bar, dot = mark(0, 0)
    sheen = ic.lin([(0, "#fff", 0.3), (0.3, "#fff", 0), (1, "#fff", 0)], 117, 55, 139, 55)
    ic.path(bar, fill=sheen); ic.path(dot, fill=sheen)
    # light from the top left: the lit edge of the steel rim and a soft sheen on the upper face
    ic.path(f"M{f(36)} {f(166)}L{f(118)} {f(32)}", stroke="#fff", sw=1.5, op=0.75, extra=' stroke-linecap="round"')
    f0 = offset_poly(tri, -16)
    ic.path(poly([f0[0], ((f0[0][0] + f0[1][0]) / 2 - 12, (f0[0][1] + f0[1][1]) / 2 - 6), ((f0[0][0] + f0[2][0]) / 2, (f0[0][1] + f0[2][1]) / 2)]),
            fill=ic.lin([(0, "#fff", 0.38), (1, "#fff", 0)], 120, 30, 120, 100))
    return ic.svg()


def _cone_w(y, y0=30, y1=184, w0=11, w1=66):
    return w0 + (w1 - w0) * (y - y0) / (y1 - y0)


def _bot(dx, y=184):
    """Where the cone's curved bottom edge is at dx from the axis (so shading wedges end exactly on it)."""
    w = _cone_w(y)
    return y + w * 0.17 * max(0.0, 1 - (dx / w) ** 2) ** 0.5 - 0.6


def _band(y0, y1):
    w0, w1 = _cone_w(y0), _cone_w(y1)
    r0, r1 = w0 * 0.17, w1 * 0.17
    return (f"M{f(128 - w0)} {f(y0)}A{f(w0)} {f(r0)} 0 0 0 {f(128 + w0)} {f(y0)}L{f(128 + w1)} {f(y1)}"
            f"A{f(w1)} {f(r1)} 0 0 1 {f(128 - w1)} {f(y1)}Z")


def b() -> str:
    ic = Icon()
    ic.contact(128, 214, 104, 8, 0.55)
    # square rubber base: front edge and the top face going back
    ic.path(poly([(28, 186), (46, 166), (210, 166), (228, 186), (228, 202), (224, 206), (32, 206), (28, 202)]), fill="#0a0a0a",
            stroke="#0a0a0a", sw=2.6, extra=' stroke-linejoin="round"')
    ic.path(rrect(28, 186, 200, 20, 3), fill=ic.lin([(0, "#3a3b3d"), (1, "#151516")], 0, 186, 0, 206))
    ic.path(poly([(28, 187), (46, 166), (210, 166), (228, 187)]), fill=ic.lin([(0, "#2a2b2d"), (1, "#4a4b4e")], 0, 166, 0, 187))
    ic.path("M47 167.2H209", stroke="#6a6c70", sw=1.1)
    for x in range(40, 222, 10):     # moulded ribs along the front edge
        ic.path(rrect(x, 190, 4, 12, 1.5), fill="#1f2022")
    ic.path(ellipse(128, 184, 76, 13), fill="#0c0c0c", op=0.6)
    # the cone
    cone = _band(30, 184)
    ic.path(_band(28.6, 185.6).replace("A", "A", 1), fill="#3b1402", stroke="#3b1402", sw=2.8, extra=' stroke-linejoin="round"')
    ic.path(cone, fill=ic.lin([(0, "#ff9a3d"), (0.45, "#f26a12"), (1, "#c2460a")], 0, 30, 0, 184))
    # reflective collars
    for y0, y1 in ((70, 96), (124, 152)):
        ic.path(_band(y0 - 1, y1 + 1), fill="#5a5f66")
        ic.path(_band(y0, y1), fill=ic.lin([(0, "#ffffff"), (1, "#d6d9dd")], 0, y0, 0, y1))
        w = _cone_w(y0)
        ic.path(f"M{f(128 - w + 1)} {f(y0 + 1)}A{f(w - 1)} {f(w * 0.17)} 0 0 0 {f(128 + w - 1)} {f(y0 + 1)}", stroke="#fff", sw=1.1)
    # roundness: light wedge on the left, shade on the right, both meeting at the tip
    for k, (l0, l1, op) in enumerate(((-58, -20, 0.10), (-52, -30, 0.12), (-46, -36, 0.12), (-42, -38, 0.10))):
        ic.path(poly([(126 + l0 * 0.04, 31), (126 + l1 * 0.04, 31), (128 + l1, _bot(l1)), (128 + l0, _bot(l0))]), fill="#fff", op=op)
    for k, (r0, r1, op) in enumerate(((14, 62, 0.10), (26, 62, 0.12), (38, 62, 0.14), (50, 62, 0.16))):
        ic.path(poly([(130 + r0 * 0.04, 31), (130 + r1 * 0.13, 31), (128 + r1, _bot(r1)), (128 + r0, _bot(r0))]), fill="#000", op=op)
    # the tip: a small flat top with a lit rim
    ic.path(ellipse(128, 30, 11, 2.6), fill=ic.lin([(0, "#ffb672"), (1, "#e2650f")], 0, 27, 0, 33))
    ic.path("M118 29.4A10 2.4 0 0 1 132 27.8", stroke="#fff", sw=1, op=0.7)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 216, 104, 8, 0.55)
    # glow of the lamp, behind everything
    ic.path(circle(128, 70, 84), fill=ic.rad([(0, "#ffc23a", 0.7), (0.35, "#ffb21e", 0.22), (1, "#ffb21e", 0)], 128, 70, 84))
    # posts with feet
    for px in (60, 196):
        ic.path(rrect(px - 6.5, 92, 13, 118, 2), fill="#141518")
        ic.path(rrect(px - 5.2, 93.3, 10.4, 115.4, 1.4), fill=ic.lin([(0, "#5b6068"), (0.3, "#c9cdd2"), (1, "#30343a")], px - 5, 0, px + 5, 0))
        ic.path(rrect(px - 22, 206, 44, 9, 3), fill="#141518")
        ic.path(rrect(px - 20.8, 207.2, 41.6, 6.6, 2.2), fill=ic.lin([(0, "#7a7f86"), (1, "#3a3e44")], 0, 207, 0, 214))
    # the two boards: orange with white diagonal stripes cut square at the ends
    for (y0, y1) in ((104, 136), (154, 178)):
        x0, x1 = 26, 230
        ic.path(rrect(x0 - 1.4, y0 - 1.4, x1 - x0 + 2.8, y1 - y0 + 2.8, 4.4), fill="#3a1503")
        ic.path(rrect(x0, y0, x1 - x0, y1 - y0, 3), fill=ic.lin([(0, "#ff8a2e"), (1, "#d9530b")], 0, y0, 0, y1))
        h = y1 - y0
        x = x0 - h
        while x < x1:
            pts = clip_poly([(x, y1), (x + 14, y1), (x + 14 + h, y0), (x + h, y0)], x0=x0 + 1.2, x1=x1 - 1.2, y0=y0 + 1.2, y1=y1 - 1.2)
            if len(pts) >= 3:
                ic.path(poly(pts), fill=ic.lin([(0, "#ffffff"), (1, "#d9dbde")], 0, y0, 0, y1))
            x += 30
        ic.path(f"M{x0 + 3} {y0 + 1.2}H{x1 - 3}", stroke="#fff", sw=1.2, op=0.6)
        ic.path(f"M{x0 + 3} {y1 - 1}H{x1 - 3}", stroke="#000", sw=1.2, op=0.25)
        for px in (60, 196):
            bolt(ic, px, (y0 + y1) / 2, 3.6)
    # the flasher: bracket, black housing, amber ribbed dome lit from within
    ic.path(rrect(121, 90, 14, 15, 2), fill="#18191b")
    ic.path(rrect(108, 80, 40, 13, 3), fill="#0d0d0e")
    ic.path(rrect(109.3, 81.3, 37.4, 10.4, 2.2), fill=ic.lin([(0, "#4a4c50"), (1, "#151618")], 0, 81, 0, 92))
    dome = "M110 82V64A18 18 0 0 1 146 64V82Z"
    ic.path("M108.6 82.6V64A19.4 19.4 0 0 1 147.4 64V82.6Z", fill="#5a2a00")
    ic.path(dome, fill=ic.rad([(0, "#fffbe0"), (0.35, "#ffd04a"), (1, "#e68400")], 124, 62, 26))
    for y in (68, 73, 78):
        ic.path(f"M111 {y}H145", stroke=mix("#a85400", "#ffb21e", 0.5), sw=0.9)
    ic.path("M114 68A14 14 0 0 1 124 50", stroke="#fff", sw=2.2, op=0.7, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
