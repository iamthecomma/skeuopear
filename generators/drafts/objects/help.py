"""Help: three different objects.
a  Lifebuoy — a glossy red-and-white ring buoy with a grab line looped round it (nautical, the 10.8 idea redrawn).
b  Help book — a cloth-bound handbook standing up, its question mark stamped in gold foil, a satin ribbon marker.
c  Lighthouse — a striped tower whose lantern throws two beams: guidance as a landmark.
"""
from __future__ import annotations
from .kit import Icon, rrect, inset, circle, ring, ring_sector, polar, poly, f

TITLES = {"a": "Lifebuoy", "b": "Help book", "c": "Lighthouse"}


def a() -> str:
    ic = Icon()
    cx, cy, ro, ri = 128, 120, 90, 44
    ic.contact(cx, 220, 96, 9, 0.5)
    # grab line: sags between the four loops, behind the ring
    loops = [45, 135, 225, 315]
    rope = ""
    for i, a0 in enumerate(loops):
        a1 = loops[(i + 1) % 4] + (360 if i == 3 else 0)
        x0, y0 = polar(cx, cy, ro + 5, a0); x1, y1 = polar(cx, cy, ro + 5, a1)
        mx, my = polar(cx, cy, ro + 22, (a0 + a1) / 2)
        rope += f"M{f(x0)} {f(y0)}Q{f(mx)} {f(my)} {f(x1)} {f(y1)}"
    ic.path(rope, stroke="#6e5f40", sw=7.5, extra=' stroke-linecap="round"')
    ic.path(rope, stroke="#efe5cc", sw=5, extra=' stroke-linecap="round"')
    ic.path(rope, stroke="#b9a77c", sw=5, extra=' stroke-dasharray="2.2 3.2"')
    # the ring: white, four red bands, then the round shading of the tube over everything
    ic.path(circle(cx, cy, ro + 1.6) + " " + circle(cx, cy, ri - 1.6), fill="#3b1a14", op=0.85, extra=' fill-rule="evenodd"')
    ic.path(ring(cx, cy, ro, ri), fill=ic.lin([(0, "#ffffff"), (1, "#d9d9d6")], 0, cy - ro, 0, cy + ro), extra=' fill-rule="evenodd"')
    for a0 in loops:
        ic.path(ring_sector(cx, cy, ro, ri, a0 - 21, a0 + 21), fill=ic.lin([(0, "#f0574a"), (1, "#b8251c")], 0, cy - ro, 0, cy + ro))
        for e in (a0 - 21, a0 + 21):
            x0, y0 = polar(cx, cy, ro, e); x1, y1 = polar(cx, cy, ri, e)
            ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#000", sw=1, op=0.18)
    t = (ri + ro) / 2
    ic.path(ring(cx, cy, ro, ri), extra=' fill-rule="evenodd"', fill=ic.rad(
        [(0, "#000", 0), (ri / ro, "#000", 0.32), ((ri + 9) / ro, "#000", 0.06), (t / ro, "#fff", 0.10),
         ((ro - 12) / ro, "#000", 0.04), (1, "#000", 0.34)], cx, cy, ro))
    # light from above-left: one soft reflection along the tube, and a thin lit inner edge at the bottom of the hole
    x0, y0 = polar(cx, cy, t + 4, 196); x1, y1 = polar(cx, cy, t + 4, 286)
    ic.path(f"M{f(x0)} {f(y0)}A{f(t + 4)} {f(t + 4)} 0 0 1 {f(x1)} {f(y1)}", stroke=ic.lin([(0, "#fff", 0.05), (0.5, "#fff", 0.75), (1, "#fff", 0.05)], x0, y0, x1, y1),
            sw=9, extra=' stroke-linecap="round"')
    x0, y0 = polar(cx, cy, ri + 1.2, 30); x1, y1 = polar(cx, cy, ri + 1.2, 150)
    ic.path(f"M{f(x0)} {f(y0)}A{f(ri + 1.2)} {f(ri + 1.2)} 0 0 1 {f(x1)} {f(y1)}", stroke="#fff", sw=1.4, op=0.5)
    # the loops where the line is lashed to the ring
    for a0 in loops:
        for d in (-6, 6):
            xa, ya = polar(cx, cy, ro - 7, a0 + d * 0.55); xb, yb = polar(cx, cy, ro + 7, a0 + d * 0.55)
            ic.path(f"M{f(xa)} {f(ya)}L{f(xb)} {f(yb)}", stroke="#6e5f40", sw=6.5, extra=' stroke-linecap="round"')
            ic.path(f"M{f(xa)} {f(ya)}L{f(xb)} {f(yb)}", stroke="#efe5cc", sw=4.2, extra=' stroke-linecap="round"')
    return ic.svg()


def question(cx, top, s):
    """A question mark drawn for the book cover: a round hook into a straight stem, and the dot (size s ~ height)."""
    k = s / 100
    hook = (f"M{f(cx - 22 * k)} {f(top + 26 * k)}C{f(cx - 22 * k)} {f(top + 4 * k)} {f(cx + 24 * k)} {f(top)} {f(cx + 24 * k)} {f(top + 27 * k)}"
            f"C{f(cx + 24 * k)} {f(top + 46 * k)} {f(cx)} {f(top + 47 * k)} {f(cx)} {f(top + 66 * k)}V{f(top + 72 * k)}")
    return hook, (cx, top + 92 * k, 7.5 * k), 14 * k


def b() -> str:
    ic = Icon()
    ic.contact(128, 222, 92, 8, 0.5)
    X, Y, W, H = 50, 26, 150, 186
    # page block seen past the front board (right side), fine page lines
    ic.path(rrect(X + W - 10, Y + 6, 20, H - 12, 3), fill=ic.lin([(0, "#fbf7ea"), (1, "#ddd5bf")], X + W - 10, 0, X + W + 10, 0), stroke="#6d6450", sw=1.2)
    for i in range(1, 9):
        x = X + W - 6 + i * 1.7
        ic.path(f"M{f(x)} {Y + 9}V{Y + H - 9}", stroke="#a99f86", sw=0.5, op=0.6)
    # ribbon marker hanging below the book
    ic.path(f"M150 {Y + H - 4}H166V{Y + H + 18}L158 {Y + H + 11}L150 {Y + H + 18}Z", fill=ic.lin([(0, "#e0453f"), (1, "#8f1d1a")], 150, 0, 166, 0), stroke="#4b0d0b", sw=1)
    # cloth board
    board = rrect(X, Y, W, H, 7)
    ic.path(rrect(X - 1.5, Y - 1.5, W + 3, H + 3, 8.5), fill="#0e1a33")
    ic.path(board, fill=ic.lin([(0, "#3d6fbe"), (0.5, "#2b5498"), (1, "#1c3a70")], 0, Y, 0, Y + H))
    ic.path(inset(X, Y, W, H, 7, 1.2), stroke=ic.lin([(0, "#fff", 0.45), (1, "#fff", 0.08)], 0, Y, 0, Y + H), sw=1.4)
    # spine hinge: the groove where the board bends, and the raised bands across the spine edge
    ic.path(f"M{X + 16} {Y + 2}V{Y + H - 2}", stroke="#0b1730", sw=2.4, op=0.55)
    ic.path(f"M{X + 18} {Y + 2}V{Y + H - 2}", stroke="#fff", sw=1, op=0.18)
    ic.path(rrect(X, Y, 16, H, 7), fill=ic.lin([(0, "#000", 0.3), (1, "#000", 0)], X, 0, X + 16, 0))
    # gold foil: a fine frame and the question mark, each with its shadow pressed 1 unit lower
    gold = ic.lin([(0, "#fff1b8"), (0.45, "#e2b456"), (1, "#9a6c1e")], 0, Y + 20, 0, Y + H - 20)
    frame = rrect(X + 28, Y + 14, W - 42, H - 28, 5)
    ic.path(frame, stroke="#0a1428", sw=2.2, op=0.6, extra=' transform="translate(0 1)"')
    ic.path(frame, stroke=gold, sw=2)
    hook, (dx, dy, dr), sw = question(X + 16 + (W - 16) / 2, Y + 50, 96)
    ic.path(hook, stroke="#0a1428", sw=sw, op=0.6, extra=' stroke-linecap="round" transform="translate(0 1.4)"')
    ic.path(circle(dx, dy + 1.4, dr), fill="#0a1428", op=0.6)
    ic.path(hook, stroke=gold, sw=sw, extra=' stroke-linecap="round"')
    ic.path(circle(dx, dy, dr), fill=gold)
    ic.path(hook, stroke="#fff", sw=sw * 0.22, op=0.45, extra=' stroke-linecap="round" transform="translate(-1.6 -1.6)"')
    return ic.svg()


def _tower_x(y, top, bot, xt0, xt1, xb0, xb1):
    k = (y - top) / (bot - top)
    return xt0 + (xb0 - xt0) * k, xt1 + (xb1 - xt1) * k


def c() -> str:
    ic = Icon()
    ic.contact(128, 224, 72, 8, 0.55)
    lx, ly = 128, 74
    # beams behind everything: narrow at the lantern, widening and fading outwards
    for side in (-1, 1):
        far = lx + side * 124
        ic.path(poly([(lx, ly - 6), (far, ly - 34), (far, ly + 22), (lx, ly + 6)]),
                fill=ic.lin([(0, "#fff6c2", 0.85), (0.6, "#ffe27a", 0.25), (1, "#ffe27a", 0)], lx, 0, far, 0))
    top, bot = 96, 202
    xt0, xt1, xb0, xb1 = 108, 148, 90, 166
    tower = poly([(xt0, top), (xt1, top), (xb1, bot), (xb0, bot)])
    ic.path(poly([(xt0 - 1.5, top - 1), (xt1 + 1.5, top - 1), (xb1 + 1.8, bot + 1), (xb0 - 1.8, bot + 1)]), fill="#2b0e0c")
    bands = [top, top + 26, top + 53, top + 80, bot]
    for i in range(4):
        y0, y1 = bands[i], bands[i + 1]
        a0, a1 = _tower_x(y0, top, bot, xt0, xt1, xb0, xb1); b0, b1 = _tower_x(y1, top, bot, xt0, xt1, xb0, xb1)
        ic.path(poly([(a0, y0), (a1, y0), (b1, y1), (b0, y1)]), fill="#d63a2f" if i % 2 == 0 else "#f6f4ef")
    # roundness of the tower: light from the left, shade on the right
    ic.path(tower, fill=ic.lin([(0, "#000", 0.28), (0.3, "#fff", 0.28), (0.55, "#fff", 0), (1, "#000", 0.42)], xb0, 0, xb1, 0))
    # door and a window
    ic.path(f"M120 {bot}V184A8 8 0 0 1 136 184V{bot}Z", fill=ic.lin([(0, "#5a3a22"), (1, "#2c1a0e")], 0, 176, 0, bot), stroke="#1a0f08", sw=1)
    ic.path(rrect(122, 136, 12, 15, 6), fill="#26313d", stroke="#11171d", sw=1)
    ic.path(rrect(123.5, 137.5, 4, 6, 2), fill="#9fc6e8", op=0.6)
    # gallery deck with its railing
    ic.path(rrect(96, 90, 64, 8, 2.5), fill=ic.lin([(0, "#59616b"), (1, "#262a30")], 0, 90, 0, 98), stroke="#14171a", sw=1)
    for x in range(100, 158, 7):
        ic.path(f"M{x} 78V90", stroke="#2a2f35", sw=1.6)
    ic.path("M98 78H158", stroke="#2a2f35", sw=2.2, extra=' stroke-linecap="round"')
    # lantern room: glass lit from within, two mullions
    ic.path(rrect(110, 58, 36, 22, 2), fill=ic.rad([(0, "#fffbe0"), (0.45, "#ffd75a"), (1, "#e08a10")], lx, ly - 4, 24), stroke="#3a2a10", sw=1.2)
    for x in (122, 134):
        ic.path(f"M{x} 58V80", stroke="#3a2a10", sw=1.6)
    # dome and finial
    ic.path("M106 59C106 44 117 36 128 36C139 36 150 44 150 59Z", fill=ic.lin([(0, "#e0574b"), (1, "#7a1712")], 106, 0, 150, 0), stroke="#2b0e0c", sw=1.3)
    ic.path("M112 52C114 44 120 40 127 39", stroke="#fff", sw=2.2, op=0.55, extra=' stroke-linecap="round"')
    ic.path(circle(128, 32, 4), fill=ic.rad([(0, "#f2f2f2"), (1, "#5d6168")], 126.5, 30.5, 5), stroke="#22252a", sw=1)
    # rock base
    ic.path("M70 214C72 202 84 196 98 198C110 192 146 192 158 198C172 196 184 202 186 214Z",
            fill=ic.lin([(0, "#8a8f96"), (1, "#4a4f56")], 0, 192, 0, 214), stroke="#24272b", sw=1.3)
    ic.path("M84 203C92 199 104 199 112 201", stroke="#fff", sw=1.4, op=0.35, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
