"""Filelight (disk usage as concentric rings): three different objects.
a  Log slice — a round of sawn oak standing on its edge, years of growth rings, a crack, bark around the rim.
b  Rose window — a gothic stone rose window, rings of stained glass sectors (the Filelight chart, made of glass and lead).
c  Planet model — a banded ringed planet on a brass desk stand with a walnut base, the ring passing in front of it.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, ring_sector, polar, poly, f, shade, mix
from .shapes import ellipse

TITLES = {"a": "Log slice", "b": "Rose window", "c": "Planet model"}


def a() -> str:
    ic = Icon()
    ic.contact(132, 228, 96, 8, 0.6)
    cx, cy, rx, ry = 120, 124, 96, 102
    # side of the log (bark visible to the right, the slice is turned slightly)
    side = f"M{cx} {cy - ry}H{cx + 18}A{rx} {ry} 0 0 1 {cx + 18} {cy + ry}H{cx}Z"
    ic.solid(side, ic.lin([(0, "#6a4424"), (0.5, "#4a2c14"), (1, "#2a1606")], cx, 0, cx + rx + 18, 0), "#140802", 1.5)
    for k in (5, 10, 14):
        ic.path(f"M{cx + k} {cy - ry + 1.5}A{rx} {ry - 1.5} 0 0 1 {cx + k} {cy + ry - 1.5}", stroke="#2a1606", sw=1.4)
    # bark ring on the face, then the wood
    ic.solid(ellipse(cx, cy, rx, ry), ic.lin([(0, "#7a5230"), (1, "#3a200a")], 0, cy - ry, 0, cy + ry), "#140802", 1.5)
    wood = ic.rad([(0, "#f6d8a6"), (0.6, "#e2b478"), (1, "#c08a4e")], cx - 10, cy - 14, rx)
    ic.path(ellipse(cx, cy, rx - 10, ry - 10), fill=wood)
    # growth rings: an opaque loop, slightly off-centre like real wood, denser towards the bark
    for k in range(1, 12):
        t = (k / 12) ** 0.85
        ic.path(ellipse(cx - 4 + 4 * t, cy - 3 + 3 * t, (rx - 12) * t, (ry - 12) * t), fill="none",
                stroke=mix("#8a5426", "#e2b478", 0.55 + 0.04 * k), sw=1.3 if k % 3 else 2.2)
    # sapwood band just inside the bark
    ic.path(ellipse(cx, cy, rx - 11, ry - 11), fill="none", stroke="#f2d8b0", sw=3)
    # pith and a radial check (crack) from it
    ic.path(ellipse(cx - 4, cy - 3, 4, 4), fill="#6a3c14")
    ic.path("M119 120L132 104L130 100L146 86L144 82L160 70L150 80L152 84L136 98L138 102Z", fill="#4a260a")
    ic.path("M30 96C40 62 74 32 116 26", stroke="#fff0d8", sw=1.6, op=0.65, extra=' stroke-linecap="round"')
    return ic.svg()


GLASS = ("#2a52b8", "#c8282a", "#e8b81a", "#2e8a48", "#7a3aa8", "#e0702a")


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 96, 7, 0.55)
    cx, cy = 128, 124
    # stone frame: an outer ring of dressed voussoirs
    stone = ic.lin([(0, "#efe6d2"), (0.5, "#c8bba0"), (1, "#7a6e58")], 20, 20, 236, 228)
    ic.solid(circle(cx, cy, 108), stone, "#2a2418", 1.5)
    for k in range(16):
        x0, y0 = polar(cx, cy, 108, k * 22.5); x1, y1 = polar(cx, cy, 92, k * 22.5)
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#6a5e48", sw=1.2)
    ic.path("M44 70A104 104 0 0 1 180 32", stroke="#fffaf0", sw=1.6, op=0.7, extra=' stroke-linecap="round"')
    # dark lead behind all the glass (shows between the panes as the tracery)
    ic.path(circle(cx, cy, 92), fill="#2a2418")
    # outer ring of 16 panes, then 8 petals, then the eye
    for k in range(16):
        col = GLASS[k % 4 if k % 2 == 0 else 4 + (k // 2) % 2]
        a0 = k * 22.5 - 90 + 1.6
        ic.path(ring_sector(cx, cy, 88, 62, a0, a0 + 22.5 - 3.2),
                fill=ic.rad([(0, shade(col, 0.55)), (0.6, col), (1, shade(col, -0.4))], cx - 30, cy - 40, 140))
    for k in range(8):
        col = GLASS[(k + 1) % 4]
        a0 = k * 45 - 90 + 2.4
        ic.path(ring_sector(cx, cy, 58, 30, a0, a0 + 45 - 4.8),
                fill=ic.rad([(0, shade(col, 0.6)), (0.7, col), (1, shade(col, -0.35))], cx - 20, cy - 26, 90))
    ic.path(circle(cx, cy, 26), fill=ic.rad([(0, "#fff6c8"), (0.5, "#f0c02a"), (1, "#a8700a")], cx - 6, cy - 8, 30))
    # stone tracery ring between the panes, light on top
    ic.solid(ring(cx, cy, 61, 58.6), "#d8ccb0", "#2a2418", 0.6, extra=' fill-rule="evenodd"')
    # sun glint on the glass, lit from the top-left
    ic.path("M62 92A72 72 0 0 1 96 58L104 70A58 58 0 0 0 76 98Z", fill="#fff", op=0.22)
    return ic.svg()


def half_ring(ro, ri, ry_o, ry_i, top=True) -> str:
    s = 1 if top else 0
    return (f"M{f(-ro)} 0A{f(ro)} {f(ry_o)} 0 0 {s} {f(ro)} 0L{f(ri)} 0A{f(ri)} {f(ry_i)} 0 0 {1 - s} {f(-ri)} 0Z")


def c() -> str:
    ic = Icon()
    ic.contact(128, 230, 74, 7, 0.6)
    # walnut base and a brass column
    ic.solid("M70 214Q70 202 82 202H174Q186 202 186 214V218Q186 226 178 226H78Q70 226 70 218Z",
             ic.lin([(0, "#c08450"), (0.5, "#7a4420"), (1, "#3a1c08")], 0, 202, 0, 226), "#1a0a02", 1.4)
    ic.path("M84 203.8H172", stroke="#ffe0b8", sw=1.2, op=0.7)
    brass = lambda x0, x1: ic.lin([(0, "#7a5a14"), (0.35, "#fff0a8"), (0.6, "#d8b040"), (1, "#6a4a0a")], x0, 0, x1, 0)
    ic.solid(rrect(122, 176, 12, 28, 2), brass(122, 134), "#2a1c02", 1.1)
    ic.solid("M108 204Q108 196 116 196H140Q148 196 148 204Z", brass(108, 148), "#2a1c02", 1.1)
    # the meridian arc holding the planet (behind it)
    arc = "M86 96C54 116 62 178 128 186"
    ic.path(arc, stroke="#2a1c02", sw=9, extra=' stroke-linecap="round"')
    ic.path(arc, stroke="#e8c45a", sw=6, extra=' stroke-linecap="round"')
    ic.path("M66 136C66 160 82 176 104 182", stroke="#fff6c8", sw=1.3, op=0.8)
    cx, cy, r = 128, 118, 54
    tilt = "translate(128 118) rotate(-16)"
    ring_fill = lambda: ic.lin([(0, "#8a6a3a"), (0.25, "#f2e0b8"), (0.5, "#c8a870"), (0.75, "#f6e8c8"), (1, "#8a6a3a")], -108, 0, 108, 0)
    with ic.group(transform=tilt):
        ic.solid(half_ring(108, 72, 34, 22, top=True), ring_fill(), "#2a1c08", 1.1, extra=' fill-rule="evenodd"')
    # the planet: bands, then a terminator shade
    ic.solid(circle(cx, cy, r), ic.lin([(0, "#f2d8a6"), (1, "#c8965a")], 0, cy - r, 0, cy + r), "#2a1406", 1.4)
    with ic.group(transform=f"rotate(-16 {cx} {cy})"):
        for y, h, col in ((-40, 10, "#d8a868"), (-22, 8, "#b07a42"), (-6, 14, "#e8c48a"), (12, 9, "#a06a36"), (30, 8, "#d4a870")):
            y1, y2 = y, y + h
            w1, w2 = (r * r - y1 * y1) ** 0.5, (r * r - y2 * y2) ** 0.5
            ic.path(f"M{f(cx - w1)} {f(cy + y1)}H{f(cx + w1)}A{r} {r} 0 0 1 {f(cx + w2)} {f(cy + y2)}H{f(cx - w2)}"
                    f"A{r} {r} 0 0 1 {f(cx - w1)} {f(cy + y1)}Z", fill=col)
    ic.path(circle(cx, cy, r - 0.5), fill=ic.rad([(0, "#fff", 0.55), (0.35, "#fff", 0), (0.75, "#000", 0.1), (1, "#000", 0.5)],
                                               cx - 22, cy - 24, r * 1.6))
    with ic.group(transform=tilt):
        ic.solid(half_ring(108, 72, 34, 22, top=False), ring_fill(), "#2a1c08", 1.1, extra=' fill-rule="evenodd"')
        ic.path("M-90 6A90 28 0 0 0 90 6", stroke="#7a5a2a", sw=1.2)
        ic.path("M-100 2A100 31 0 0 0 100 2", stroke="#fff8e0", sw=1, op=0.7)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
