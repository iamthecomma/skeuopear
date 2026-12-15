"""Paint program (KolourPaint / Krita role): three different objects.
a  Palette and brush — a walnut artist's palette with a thumb hole, five fat blobs of oil paint, a brush laid across it.
b  Paint cans — two tin cans, the front one opened, red paint brimming and running down over its label, the lid leaning on it.
c  Easel — a wooden A-frame easel holding a stretched canvas with a small landscape half painted, a brush on the ledge.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, f, shade
from .shapes import ellipse

TITLES = {"a": "Palette and brush", "b": "Paint cans", "c": "Easel"}

PALETTE = "M34 150C26 104 84 58 150 60C214 62 240 102 232 142C224 184 178 204 128 198C100 195 98 176 80 180C58 185 40 178 34 150Z"


def blob(ic, cx, cy, r, col):
    """A fat dab of oil paint: a lumpy round body, darker underside, one crisp highlight."""
    d = (f"M{f(cx - r)} {f(cy + r * 0.2)}C{f(cx - r)} {f(cy - r * 0.8)} {f(cx - r * 0.2)} {f(cy - r)} {f(cx + r * 0.2)} {f(cy - r * 0.85)}"
         f"C{f(cx + r * 1.05)} {f(cy - r * 0.7)} {f(cx + r * 1.1)} {f(cy + r * 0.1)} {f(cx + r * 0.8)} {f(cy + r * 0.6)}"
         f"C{f(cx + r * 0.4)} {f(cy + r * 0.95)} {f(cx - r * 0.9)} {f(cy + r * 0.95)} {f(cx - r)} {f(cy + r * 0.2)}Z")
    ic.solid(d, ic.rad([(0, shade(col, 0.45)), (0.55, col), (1, shade(col, -0.45))], cx - r * 0.35, cy - r * 0.4, r * 1.5),
             shade(col, -0.7), 1.1)
    ic.path(ellipse(cx - r * 0.3, cy - r * 0.38, r * 0.32, r * 0.2), fill="#fff", op=0.85)


def brush(ic, tip_col, length=150, handle="#c8302a"):
    """A round artist's brush lying along +x from 0: bristles (with paint) at 0, ferrule, then a tapered lacquered handle."""
    ic.solid(f"M0 0C4 -6 12 -8 26 -7L26 7C12 8 4 6 0 0Z", ic.lin([(0, shade(tip_col, 0.35)), (0.5, tip_col), (1, shade(tip_col, -0.5))], 0, -8, 0, 8),
             shade(tip_col, -0.7), 1)
    ic.solid(rrect(25, -7.5, 24, 15, 2), ic.lin([(0, "#f4f6f8"), (0.4, "#b9bfc6"), (1, "#50565d")], 0, -7.5, 0, 7.5), "#1d1f22", 1)
    for x in (31, 37, 43):
        ic.path(f"M{x} -7V7", stroke="#6a7077", sw=0.9)
    ic.solid(f"M48 -6.5L{length} -3.2Q{length + 5} 0 {length} 3.2L48 6.5Z",
             ic.lin([(0, shade(handle, 0.45)), (0.45, handle), (1, shade(handle, -0.55))], 0, -6.5, 0, 6.5), shade(handle, -0.75), 1.1)
    ic.path(f"M52 -3.6L{length - 4} -1.6", stroke="#fff", sw=1.2, op=0.55, extra=' stroke-linecap="round"')


def a() -> str:
    ic = Icon()
    ic.contact(132, 214, 104, 9, 0.55)
    wood = ic.lin([(0, "#e0a868"), (0.45, "#b0703a"), (1, "#6a3812")], 60, 60, 200, 200)
    hole = circle(78, 146, 13)
    ic.solid(PALETTE + " " + hole, wood, "#2a1406", 1.5, extra=' fill-rule="evenodd"')
    # grain: a few long curves following the shape, opaque and thin
    for k, op in ((0, 0.5), (1, 0.4), (2, 0.35)):
        ic.path(f"M{108 + k * 8} {74 + k * 26}C{160 + k * 6} {70 + k * 24} {206 - k * 6} {96 + k * 20} {218 - k * 10} {132 + k * 16}",
                stroke="#7a4418", sw=1, op=op)
    ic.path("M44 128C58 90 104 64 150 63C196 62 226 86 230 118", stroke="#ffe2b8", sw=1.5, op=0.7, extra=' stroke-linecap="round"')
    # rim of the thumb hole, light on its lower-right inner edge
    ic.path("M88 154A13 13 0 0 1 68 156", stroke="#ffe2b8", sw=1.3, op=0.6)
    for cx, cy, r, col in ((114, 84, 13, "#f2f0ea"), (148, 80, 13, "#f2c21a"), (182, 88, 13, "#e0382a"),
                           (208, 112, 12, "#2a62c8"), (210, 146, 12, "#2e9a48")):
        blob(ic, cx, cy, r, col)
    # a smear of mixed paint where the brush was worked
    ic.path("M128 168C140 160 162 160 178 166C168 174 146 176 128 168Z", fill="#9a4ab0", op=0.9)
    with ic.group(transform="translate(70 176) rotate(-30)"):
        ic.path("M8 10L150 10", stroke="#000", sw=8, op=0.18, extra=' stroke-linecap="round"')
        brush(ic, "#9a4ab0", 156)
    return ic.svg()


def can(ic, x, y, w, h, body, label, open_=None):
    """A tin paint can: a cylinder (front face + elliptical top), a printed label band, rolled rims.
    open_ = paint colour shows the paint inside; otherwise the closed lid is drawn."""
    ry = w * 0.16
    tin = ic.lin([(0, "#6a7077"), (0.18, "#eef1f4"), (0.5, "#b4bac1"), (0.85, "#6a7077"), (1, "#3a3d42")], x, 0, x + w, 0)
    ic.solid(f"M{f(x)} {f(y)}V{f(y + h)}A{f(w / 2)} {f(ry)} 0 0 0 {f(x + w)} {f(y + h)}V{f(y)}Z", tin, "#1d1f22", 1.3)
    lb = ic.lin([(0, shade(label, -0.5)), (0.2, shade(label, 0.25)), (0.55, label), (1, shade(label, -0.6))], x, 0, x + w, 0)
    ly0, ly1 = y + h * 0.24, y + h * 0.82
    ic.path(f"M{f(x)} {f(ly0)}A{f(w / 2)} {f(ry)} 0 0 0 {f(x + w)} {f(ly0)}V{f(ly1)}A{f(w / 2)} {f(ry)} 0 0 1 {f(x)} {f(ly1)}Z", fill=lb)
    # a white stripe and a colour swatch on the label
    sy = (ly0 + ly1) / 2
    ic.path(f"M{f(x)} {f(sy - 7)}A{f(w / 2)} {f(ry)} 0 0 0 {f(x + w)} {f(sy - 7)}V{f(sy + 3)}A{f(w / 2)} {f(ry)} 0 0 1 {f(x)} {f(sy + 3)}Z",
            fill=ic.lin([(0, "#9a9a94"), (0.2, "#ffffff"), (0.6, "#e6e4de"), (1, "#7a7a74")], x, 0, x + w, 0))
    ic.path(ellipse(x + w * 0.42, sy - 2 + ry * 0.55, w * 0.12, 3.4), fill=body)
    # rolled bead at the bottom
    ic.path(f"M{f(x)} {f(y + h - 4)}A{f(w / 2)} {f(ry)} 0 0 0 {f(x + w)} {f(y + h - 4)}", stroke="#3a3d42", sw=1.2)
    # top: outer rim, then either paint or the lid
    ic.solid(ellipse(x + w / 2, y, w / 2, ry), ic.lin([(0, "#f4f6f8"), (1, "#7a8088")], 0, y - ry, 0, y + ry), "#1d1f22", 1.2)
    if open_:
        ic.path(ellipse(x + w / 2, y + 1, w / 2 - 5, ry - 3.4), fill="#3a3d42")
        ic.path(ellipse(x + w / 2, y + 1.6, w / 2 - 6.5, ry - 4.6),
                fill=ic.rad([(0, shade(open_, 0.4)), (0.6, open_), (1, shade(open_, -0.35))], x + w * 0.38, y - 1, w * 0.5, sy=0.32))
        ic.path(ellipse(x + w * 0.36, y - 1.4, w * 0.12, 2.2), fill="#fff", op=0.7)
    else:
        ic.path(ellipse(x + w / 2, y, w / 2 - 6, ry - 3.6), fill=ic.lin([(0, "#7a8088"), (1, "#e6e9ec")], 0, y - ry, 0, y + ry))
        ic.path(ellipse(x + w / 2, y, w / 2 - 14, ry - 7), fill="none", stroke="#5a6067", sw=1)


def b() -> str:
    ic = Icon()
    ic.contact(128, 220, 112, 9, 0.6)
    # back can, closed, blue label
    can(ic, 128, 70, 98, 128, "#2a62c8", "#2a62c8")
    # front can, open, red paint
    red = "#d8302a"
    can(ic, 34, 104, 112, 108, red, "#f2c21a", open_=red)
    # drips running from the rim down over the label (one wide river + two thin runs, round ends)
    rd = ic.lin([(0, shade(red, 0.25)), (0.5, red), (1, shade(red, -0.35))], 40, 0, 140, 0)
    for x0, w, ln in ((96, 14, 84), (118, 7, 34), (60, 8, 22)):
        ic.solid(f"M{x0} 112V{112 + ln}A{w / 2} {w / 2} 0 0 0 {x0 + w} {112 + ln}V112Z", rd, shade(red, -0.6), 1)
        ic.path(f"M{x0 + 2.2} 116V{108 + ln}", stroke="#fff", sw=1.2, op=0.55, extra=' stroke-linecap="round"')
    ic.solid(f"M50 112C70 122 116 124 132 112Z", rd, shade(red, -0.6), 1)
    # stir stick standing in the open can, painted at its tip
    with ic.group(transform="rotate(14 112 100)"):
        ic.solid(rrect(104, 28, 14, 80, 6), ic.lin([(0, "#f0d0a0"), (0.5, "#c89a60"), (1, "#8a5a2a")], 104, 0, 118, 0), "#3a2008", 1.1)
        ic.path("M107 32V100", stroke="#fff4e0", sw=1, op=0.7)
        ic.path(rrect(104, 82, 14, 26, 6), fill=red)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 100, 8, 0.6)
    wood = lambda x0, x1: ic.lin([(0, "#e8b47a"), (0.45, "#b07a42"), (1, "#5e3412")], x0, 0, x1, 0)
    # back leg (darker, behind)
    ic.solid(poly([(124, 20), (134, 20), (150, 222), (142, 222)]), ic.lin([(0, "#7a4a1e"), (1, "#4a2a0e")], 124, 0, 150, 0), "#1f0e04", 1.2)
    # front legs splayed from the top
    ic.solid(poly([(116, 16), (130, 16), (66, 226), (52, 226)]), wood(52, 130), "#1f0e04", 1.3)
    ic.solid(poly([(126, 16), (140, 16), (204, 226), (190, 226)]), wood(126, 204), "#1f0e04", 1.3)
    # canvas: stretched linen with a wood stretcher edge, a landscape painted on it
    cx0, cy0, cw, ch = 50, 36, 156, 120
    ic.solid(rrect(cx0, cy0, cw, ch, 2), ic.lin([(0, "#d8c8a8"), (1, "#a8946e")], 0, cy0, 0, cy0 + ch), "#3a2a12", 1.4)
    ix, iy, iw, ih = cx0 + 6, cy0 + 6, cw - 12, ch - 12
    ic.path(rrect(ix, iy, iw, ih, 1), fill="#f6f2e8")
    ic.path(rrect(ix, iy, iw, ih * 0.62, 1), fill=ic.lin([(0, "#4a8ad8"), (1, "#bfe0f6")], 0, iy, 0, iy + ih * 0.62))
    ic.path(circle(ix + iw * 0.74, iy + 26, 12), fill=ic.rad([(0, "#fff6c0"), (0.6, "#f8c82a"), (1, "#e8902a")], ix + iw * 0.72, iy + 24, 14))
    hills = (f"M{ix} {iy + 70}C{ix + 30} {iy + 48} {ix + 60} {iy + 52} {ix + 84} {iy + 64}C{ix + 104} {iy + 52} {ix + 128} {iy + 54} "
             f"{ix + iw} {iy + 66}V{iy + 82}H{ix}Z")
    ic.path(hills, fill=ic.lin([(0, "#6ab84a"), (1, "#2e7a2e")], 0, iy + 50, 0, iy + 82))
    # the lower part still bare: pencil lines of the field left to paint, a ragged brush edge
    ic.path(f"M{ix} {iy + 82}C{ix + 40} {iy + 86} {ix + 70} {iy + 80} {ix + 96} {iy + 86}L{ix + 96} {iy + 82}H{ix}Z", fill="#2e7a2e")
    for k in range(3):
        y = iy + 92 + k * 6
        ic.path(f"M{ix + 10 + k * 8} {y}C{ix + 50} {y - 3} {ix + 90} {y + 3} {ix + iw - 14 - k * 10} {y - 1}", stroke="#a8a294", sw=0.9)
    ic.path(f"M{cx0 + 1.5} {cy0 + 1.6}H{cx0 + cw - 1.5}", stroke="#fff6e0", sw=1.2, op=0.7)
    # top clamp holding the canvas
    ic.solid(rrect(112, 26, 32, 14, 3), wood(112, 144), "#1f0e04", 1.2)
    # ledge (tray) under the canvas with a brush on it
    ic.solid(rrect(36, 156, 184, 14, 3), ic.lin([(0, "#f0c08a"), (0.5, "#b07a42"), (1, "#6a3e16")], 0, 156, 0, 170), "#1f0e04", 1.3)
    ic.path("M40 157.8H216", stroke="#fff0d8", sw=1.2, op=0.7)
    with ic.group(transform="translate(70 152) rotate(-4)"):
        brush(ic, "#2e7a2e", 118, handle="#1f4a8a")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
