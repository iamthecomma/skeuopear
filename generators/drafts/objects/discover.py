"""Discover (software centre): three different objects.
a  Shopping bag — a kraft-paper bag with twisted handles, bright software boxes sticking out of the top.
b  Delivery crate — a pine crate packed with straw, parcels and a boxed app inside, a shipping label on the side.
c  Vending machine — a red machine with a lit glass front, rows of coloured packets on spiral shelves, a coin slot.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, f, shade, mix
from .shapes import ellipse

TITLES = {"a": "Shopping bag", "b": "Delivery crate", "c": "Vending machine"}


def box(ic, x, y, w, h, d, col, rot=0, stripe="#ffffff"):
    """A software box in 3-D: front face, a lit top, a darker side, a band across the front."""
    with ic.group(transform=f"rotate({rot} {x + w / 2} {y + h / 2})"):
        ic.solid(poly([(x, y), (x + d, y - d * 0.6), (x + w + d, y - d * 0.6), (x + w, y)]), shade(col, 0.35), shade(col, -0.7), 1)
        ic.solid(poly([(x + w, y), (x + w + d, y - d * 0.6), (x + w + d, y + h - d * 0.6), (x + w, y + h)]), shade(col, -0.35), shade(col, -0.7), 1)
        ic.solid(rrect(x, y, w, h, 1), ic.lin([(0, shade(col, 0.15)), (1, shade(col, -0.2))], 0, y, 0, y + h), shade(col, -0.7), 1)
        ic.path(rrect(x, y + h * 0.58, w, h * 0.14, 0), fill=stripe, op=0.9)
        ic.path(circle(x + w * 0.5, y + h * 0.32, min(w, h) * 0.16), fill=stripe, op=0.85)


def a() -> str:
    ic = Icon()
    ic.contact(128, 224, 96, 8, 0.55)
    # boxes standing in the bag (drawn first, the bag front covers their lower part)
    box(ic, 62, 54, 48, 66, 10, "#2f80ed", -8)
    box(ic, 104, 40, 52, 76, 10, "#e5534b", 4)
    box(ic, 150, 62, 44, 56, 9, "#3fae5a", 10)
    # handles: twisted paper cord loops (behind front, in front of the back panel)
    for x0, x1 in ((80, 120), (136, 176)):
        ic.path(f"M{x0} 104C{x0 - 4} 56 {x1 + 4} 56 {x1} 104", stroke="#5a3a14", sw=6.4, extra=' stroke-linecap="round"')
        ic.path(f"M{x0} 104C{x0 - 4} 56 {x1 + 4} 56 {x1} 104", stroke="#c8965a", sw=4, extra=' stroke-linecap="round"')
        ic.path(f"M{x0} 104C{x0 - 4} 56 {x1 + 4} 56 {x1} 104", stroke="#e8c08a", sw=1.2, extra=' stroke-dasharray="2.4 2.4"')
    # the bag: front panel and a narrower side gusset on the right, a folded top edge
    ic.solid(poly([(196, 100), (224, 92), (228, 208), (200, 216)]), ic.lin([(0, "#9a6a34"), (1, "#6a4418")], 196, 0, 228, 0), "#3a2208", 1.3)
    ic.path("M210 96L214 212", stroke="#5a3a14", sw=1, op=0.6)
    ic.solid(poly([(44, 100), (196, 100), (200, 216), (40, 216)]), ic.lin([(0, "#d9a868"), (0.5, "#c4904c"), (1, "#a8743a")], 40, 100, 200, 216),
             "#3a2208", 1.4)
    ic.path(poly([(44, 100), (196, 100), (196.6, 112), (43.6, 112)]), fill="#e6bc82")
    ic.path("M45 101.6H195", stroke="#fff3d6", sw=1.2, op=0.8)
    ic.path("M44 112.6H196", stroke="#8a5a24", sw=1, op=0.7)
    for k in range(6):
        ic.path(f"M{56 + k * 26} 120C{58 + k * 26} 150 {54 + k * 26} 180 {56 + k * 26} 210", stroke="#b07c40", sw=0.7, op=0.6)
    # handle rivets on the front
    for x in (80, 120, 136, 176):
        ic.path(circle(x, 104, 2.6), fill="#5a3a14")
    # a printed mark on the bag: a simple shopping-tag shape with a hole, in deep blue
    ic.solid("M98 140H150L162 160L150 180H98Z", ic.lin([(0, "#3a6ac8"), (1, "#1c3a7a")], 0, 140, 0, 180), "#0c1a3a", 1)
    ic.path(circle(146, 160, 4), fill="#c4904c")
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 224, 110, 8, 0.6)
    pine = lambda y0, y1: ic.lin([(0, "#f0cf96"), (0.5, "#d9ac68"), (1, "#a87a3c")], 0, y0, 0, y1)
    # the crate's back wall (inside), then straw and the goods, then the front planks
    ic.solid(poly([(36, 92), (220, 92), (236, 76), (52, 76)]), "#8a6230", "#3a2208", 1.2)
    ic.path(poly([(36, 92), (220, 92), (236, 76), (52, 76)]), fill=ic.lin([(0, "#000", 0.35), (1, "#000", 0)], 0, 92, 0, 76))
    box(ic, 70, 56, 52, 60, 10, "#2f80ed", -6)
    box(ic, 132, 64, 46, 48, 9, "#f0a92a", 7)
    ic.solid(rrect(176, 70, 34, 30, 3), ic.lin([(0, "#d0a874"), (1, "#9a7240")], 0, 70, 0, 100), "#3a2208", 1)
    ic.path("M193 70V100M176 85H210", stroke="#7a3a1a", sw=2.2)
    # straw: a tangle of small yellow strokes along the rim (repetition)
    import random
    rnd = random.Random(5)
    for _ in range(46):
        x = rnd.uniform(40, 222)
        y = rnd.uniform(96, 108)
        dx, dy = rnd.uniform(-12, 12), rnd.uniform(-10, -2)
        ic.path(f"M{f(x)} {f(y)}q{f(dx / 2)} {f(dy - 4)} {f(dx)} {f(dy)}", stroke=rnd.choice(("#e8c04a", "#d0a030", "#f6dc7a")), sw=1.6,
                extra=' stroke-linecap="round"')
    # front: three planks with gaps, a darker right side panel
    ic.solid(poly([(220, 102), (236, 86), (236, 196), (220, 212)]), ic.lin([(0, "#a87a3c"), (1, "#6a4418")], 220, 0, 236, 0), "#3a2208", 1.3)
    for k in range(3):
        y0 = 102 + k * 37
        ic.solid(rrect(32, y0, 188, 34, 2), pine(y0, y0 + 34), "#3a2208", 1.3)
        ic.path(f"M35 {y0 + 1.8}H217", stroke="#fff2d6", sw=1.2, op=0.7)
        for g in range(3):
            ic.path(f"M{50 + g * 60 + k * 13} {y0 + 10 + g * 4}C{80 + g * 50} {y0 + 6} {110 + g * 40} {y0 + 18} {140 + g * 30} {y0 + 12 + g * 3}",
                    stroke=mix("#8a5a24", "#d9ac68", 0.35), sw=0.9)
    # corner posts and nails
    for x in (32, 206):
        ic.solid(rrect(x, 98, 14, 116, 2), ic.lin([(0, "#c8965a"), (1, "#8a5a24")], x, 0, x + 14, 0), "#3a2208", 1.2)
        for k in range(3):
            ic.path(circle(x + 7, 118 + k * 37, 2), fill="#3a3d42")
    # shipping label with a barcode (repetition)
    ic.solid(rrect(86, 144, 84, 46, 2), "#fbf8ee", "#5a5040", 0.8)
    ic.path(rrect(92, 150, 46, 4, 2), fill="#2a2a33")
    ic.path(rrect(92, 158, 30, 3, 1.5), fill="#5a5a66")
    for k in range(18):
        w = 1.2 if k % 3 else 2.4
        ic.path(rrect(94 + k * 4, 168, w, 16, 0), fill="#1a1a20")
    ic.path(rrect(146, 150, 18, 12, 1), fill="#e5534b")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 84, 7, 0.6)
    X, Y, W, H = 48, 18, 160, 204
    ic.solid(rrect(X, Y, W, H, 10), ic.lin([(0, "#f05a4a"), (0.5, "#cc2e22"), (1, "#7a120a")], X, 0, X + W, 0), "#2a0402", 1.5)
    ic.path(f"M{X + 10} {Y + 2}H{X + W - 10}", stroke="#ffd0c8", sw=1.4, op=0.8)
    # glass front with three shelves of packets
    gx, gy, gw, gh = X + 12, Y + 14, 104, 150
    ic.solid(rrect(gx, gy, gw, gh, 4), ic.lin([(0, "#1a2a3a"), (1, "#0a1018")], 0, gy, 0, gy + gh), "#000", 1.2)
    cols = ("#2f80ed", "#f0a92a", "#3fae5a", "#e5534b", "#9a5ad8", "#2aa19a")
    for r in range(4):
        sy = gy + 34 + r * 36
        ic.path(rrect(gx + 4, sy, gw - 8, 4, 1), fill=ic.lin([(0, "#e6e9ec"), (1, "#7a8088")], 0, sy, 0, sy + 4))
        for k in range(4):
            px = gx + 8 + k * 24
            col = cols[(r * 2 + k) % len(cols)]
            ic.solid(rrect(px, sy - 26, 18, 26, 2), ic.lin([(0, shade(col, 0.35)), (1, shade(col, -0.25))], px, 0, px + 18, 0), shade(col, -0.7), 0.7)
            ic.path(rrect(px + 3, sy - 18, 12, 4, 1), fill="#fff", op=0.85)
            # the spiral coil under each packet
            for c_ in range(4):
                ic.path(f"M{px + 2 + c_ * 4.4} {sy - 1}l2.2 -3", stroke="#c9cdd2", sw=0.9)
    ic.path(f"M{gx + 4} {gy + 4}L{gx + 44} {gy + 4}L{gx + 4} {gy + 90}Z", fill="#fff", op=0.14)
    ic.path(f"M{gx} {gy + 1}H{gx + gw}", stroke="#4a6a8a", sw=1)
    # control panel on the right: price display, keypad (repetition), coin slot
    cx = X + 124
    ic.solid(rrect(cx, Y + 16, 28, 16, 2), "#0c1a0c", "#000", 1)
    for k in range(3):
        ic.path(rrect(cx + 4 + k * 7.5, Y + 20, 5, 8, 1), fill="#5ae07a")
    for r in range(4):
        for k in range(3):
            ic.solid(rrect(cx + 1 + k * 9.4, Y + 42 + r * 11, 7.4, 8, 1.5), ic.lin([(0, "#f2f4f6"), (1, "#9aa1a9")], 0, Y + 42 + r * 11, 0,
                                                                                   Y + 50 + r * 11), "#1d1f22", 0.7)
    ic.solid(rrect(cx + 6, Y + 96, 16, 30, 3), ic.lin([(0, "#e6e9ec"), (1, "#7a8088")], 0, Y + 96, 0, Y + 126), "#1d1f22", 1)
    ic.path(rrect(cx + 12.5, Y + 100, 3, 14, 1.5), fill="#1a1c1f")
    # pickup flap at the bottom
    ic.solid(rrect(X + 12, Y + 172, 104, 22, 3), ic.lin([(0, "#1a1c1f"), (1, "#3a3d42")], 0, Y + 172, 0, Y + 194), "#000", 1.2)
    ic.path(rrect(X + 16, Y + 175, 96, 6, 2), fill="#5a5f66")
    ic.path(rrect(X + W - 34, Y + 176, 22, 14, 2), fill="#7a120a")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
