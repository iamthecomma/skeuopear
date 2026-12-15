"""Dialog information: three different objects that tell you something.
a  Information sign — a square blue enamel road sign with a raised white "i", bolted at the corners, on a galvanised post.
b  Paper tag — a kraft-paper shipping tag with a reinforced eyelet, a cotton string, ruled lines written in ink and a blue "i" stamp.
c  Folded map — a four-panel road map folded like an accordion, roads, river and park running over the folds, a red pin in it.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, circle, ring, poly, f
from .shapes import round_poly, offset_poly, ellipse, post, bolt, mix

TITLES = {"a": "Information sign", "b": "Paper tag", "c": "Folded map"}


def _i(cx, top, k=1.0):
    """A lower-case i with a flag serif and a foot: dot (cx, cy, r) and the stem outline."""
    dot = (cx, top + 13 * k, 13 * k)
    stem = [(cx - 20 * k, top + 36 * k), (cx + 11 * k, top + 36 * k), (cx + 11 * k, top + 88 * k), (cx + 22 * k, top + 88 * k),
            (cx + 22 * k, top + 102 * k), (cx - 24 * k, top + 102 * k), (cx - 24 * k, top + 88 * k), (cx - 13 * k, top + 88 * k),
            (cx - 13 * k, top + 50 * k), (cx - 20 * k, top + 50 * k)]
    return dot, stem


def a() -> str:
    ic = Icon()
    ic.contact(128, 220, 40, 6, 0.55)
    post(ic, 128, 160, 216)
    X, Y, S = 46, 14, 164
    ic.path(rrect(X - 1.5, Y - 1.5, S + 3, S + 3, 17.5), fill="#0b1426")
    ic.path(rrect(X, Y, S, S, 16), fill=ic.lin([(0, "#f5f6f7"), (0.5, "#b4b9bf"), (1, "#686e75")], X, Y, X + S, Y + S))
    ic.path(rrect(X + 5 - 0.9, Y + 5 - 0.9, S - 8.2, S - 8.2, 12), fill="#0d2348")
    ic.path(rrect(X + 5, Y + 5, S - 10, S - 10, 11.5), fill=ic.rad([(0, "#4f9df0"), (0.55, "#2468c4"), (1, "#123f86")], 96, 50, 190))
    (dx, dy, dr), stem = _i(128, 40)
    stem_d = round_poly(stem, 2.2)
    for d, col, op in ((2.4, "#0a2552", 0.8), (0, None, None)):
        if col:
            ic.path(circle(dx, dy + d, dr), fill=col, op=op)
            ic.path(stem_d, fill=col, op=op, extra=f' transform="translate(0 {d})"')
    white = ic.lin([(0, "#ffffff"), (1, "#dfe5ec")], 0, 40, 0, 142)
    ic.path(circle(dx, dy, dr + 0.9), fill="#1a3d78")
    ic.path(circle(dx, dy, dr), fill=white)
    ic.path(round_poly(offset_poly(stem, 0.9), 2.6), fill="#1a3d78")
    ic.path(stem_d, fill=white)
    ic.path(f"M{f(dx - 8)} {f(dy - 7)}A{f(dr - 2)} {f(dr - 2)} 0 0 1 {f(dx + 4)} {f(dy - dr + 2.2)}", stroke="#fff", sw=1.4, op=0.9,
            extra=' stroke-linecap="round"')
    for bx in (X + 18, X + S - 18):
        for by in (Y + 18, Y + S - 18):
            bolt(ic, bx, by, 4.3)
    # sheen across the upper left of the enamel
    ic.path(f"M{X + 6} {Y + 100}V{Y + 18}A12 12 0 0 1 {X + 18} {Y + 6}H{X + 118}C{X + 80} {Y + 30} {X + 40} {Y + 60} {X + 6} {Y + 100}Z",
            fill=ic.lin([(0, "#fff", 0.32), (1, "#fff", 0.02)], X, Y, X + 70, Y + 70))
    ic.path(f"M{X + 1.2} {Y + 140}V{Y + 16}A15 15 0 0 1 {X + 16} {Y + 1.2}H{X + 110}", stroke="#fff", sw=1.3, op=0.75)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 222, 70, 7, 0.5)
    tag = [(100, 30), (156, 30), (190, 64), (190, 212), (66, 212), (66, 64)]
    ex, ey = 128, 60
    with ic.group(transform="rotate(-7 128 128)"):
        # string: drawn behind the tag up to the eyelet, looping out over the top
        rope = f"M{ex + 5} {ey - 30}C{ex + 14} {ey - 44} {ex + 52} {ey - 52} {ex + 74} {ey - 34}C{ex + 92} {ey - 18} {ex + 78} {ey + 6} {ex + 60} {ey - 8}"
        ic.path(rope, stroke="#5e5444", sw=6.6, extra=' stroke-linecap="round"')
        ic.path(rope, stroke="#f3eee2", sw=4.2, extra=' stroke-linecap="round"')
        ic.path(rope, stroke="#c9bfa8", sw=4.2, extra=' stroke-dasharray="1.6 2.6"')
        # kraft card with a hole cut through it (even-odd)
        hole = circle(ex, ey, 6.5)
        ic.path(round_poly(offset_poly(tag, 1.4), 9) + " " + circle(ex, ey, 5.2), fill="#4a3417", extra=' fill-rule="evenodd"')
        ic.path(round_poly(tag, 8) + " " + hole, fill=ic.lin([(0, "#e8cc95"), (0.6, "#d6b376"), (1, "#bf9659")], 66, 30, 190, 212),
                extra=' fill-rule="evenodd"')
        ic.path(f"M{f(68)} {f(150)}V{f(66)}L{f(101)} {f(32)}H{f(155)}", stroke="#fff3d6", sw=1.3, op=0.75, extra=' stroke-linejoin="round"')
        # reinforcing ring round the eyelet
        ic.path(ring(ex, ey, 15.5, 6.5), fill="#7a5f37", extra=' fill-rule="evenodd"')
        ic.path(ring(ex, ey, 14.4, 7.4), fill=ic.lin([(0, "#fbf3df"), (1, "#c9b591")], ex - 14, ey - 14, ex + 14, ey + 14),
                extra=' fill-rule="evenodd"')
        ic.path(f"M{ex - 6.6} {ey + 2.8}A7.2 7.2 0 0 0 {ex + 6.6} {ey + 2.8}", stroke="#fff", sw=1, op=0.7)
        ic.path(f"M{ex} {ey}C{ex + 1.5} {ey - 10} {ex + 3} {ey - 20} {ex + 5} {ey - 30}", stroke="#5e5444", sw=6.6, extra=' stroke-linecap="round"')
        ic.path(f"M{ex} {ey}C{ex + 1.5} {ey - 10} {ex + 3} {ey - 20} {ex + 5} {ey - 30}", stroke="#f3eee2", sw=4.2, extra=' stroke-linecap="round"')
        # blue ink stamp: a ring and the i, a little faded
        sx, sy = 128, 104
        ink = "#2c5aa8"
        ic.path(ring(sx, sy, 19, 16.4), fill=mix(ink, "#d8b67a", 0.85), extra=' fill-rule="evenodd"')
        (dx, dy, dr), stem = _i(sx, sy - 13.5, 0.27)
        ic.path(circle(dx, dy, dr), fill=mix(ink, "#d8b67a", 0.85))
        ic.path(round_poly(stem, 0.8), fill=mix(ink, "#d8b67a", 0.85))
        # ruled lines and the writing on them
        words = [(84, 52, 22), (84, 30, 40), (84, 62), (84, 44, 18, 30), (84, 20)]
        for i, w in enumerate(words):
            y = 140 + i * 14
            ic.path(f"M78 {y + 0.5}H178", stroke=mix("#7a90b8", "#d4b073", 0.55), sw=0.9)
            x = w[0]
            for seg in w[1:]:
                ic.path(rrect(x, y - 5.5, seg, 3.4, 1.7), fill=mix("#1f2a44", "#d4b073", 0.9))
                x += seg + 5
    return ic.svg()


XS = [30, 79, 128, 177, 226]
TOP = [52, 38, 52, 38, 52]
BOT = [194, 208, 194, 208, 194]


def _m(u, v):
    """Map coordinates (u across 0..4 panels, v down 0..1) to the folded paper."""
    i = min(3, max(0, int(u)))
    t = u - i
    x = XS[i] + (XS[i + 1] - XS[i]) * t
    yt = TOP[i] + (TOP[i + 1] - TOP[i]) * t
    yb = BOT[i] + (BOT[i + 1] - BOT[i]) * t
    return x, yt + (yb - yt) * v


def _line(pts, step=0.05):
    """A path through map points, sampled finely and with a vertex on every fold so it bends with the paper."""
    out = []
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        n = max(2, int(abs(u1 - u0) / step) + 1)
        us = [u0 + (u1 - u0) * k / n for k in range(n)]
        for fold in (1, 2, 3):
            if min(u0, u1) < fold < max(u0, u1):
                us.append(fold)
        for u in sorted(us, reverse=u1 < u0):
            out.append(_m(u, v0 + (v1 - v0) * ((u - u0) / (u1 - u0) if u1 != u0 else 0)))
    out.append(_m(*pts[-1]))
    return "M" + " L".join(f"{f(x)} {f(y)}" for x, y in out)


def _area(pts):
    return _line(pts + [pts[0]]) + "Z"


def c() -> str:
    ic = Icon()
    ic.contact(128, 216, 102, 8, 0.5)
    outline = [(XS[i], TOP[i]) for i in range(5)] + [(XS[i], BOT[i]) for i in range(4, -1, -1)]
    ic.path(poly(outline), fill="#3d3a2c", stroke="#3d3a2c", sw=2.8, extra=' stroke-linejoin="round"')
    land = "#eef0d8"
    for i in range(4):
        q = [(XS[i], TOP[i]), (XS[i + 1], TOP[i + 1]), (XS[i + 1], BOT[i + 1]), (XS[i], BOT[i])]
        ic.path(poly(q), fill=land)
    # sea in the lower right, a park, the grid
    ic.path(_area([(2.7, 1.0), (2.9, 0.82), (3.3, 0.74), (3.6, 0.6), (4.0, 0.52), (4.0, 1.0)]), fill="#a9cfe8")
    ic.path(_area([(0.35, 0.18), (0.95, 0.12), (1.25, 0.3), (0.9, 0.46), (0.4, 0.4)]), fill="#bcdca0")
    for v in (0.25, 0.5, 0.75):
        ic.path(_line([(0.02, v), (3.98, v)]), stroke="#c9d6e2", sw=0.7)
    # river into the sea, then roads (white casing, coloured core)
    river = [(0.0, 0.62), (0.7, 0.7), (1.4, 0.62), (2.1, 0.78), (2.8, 0.9)]
    ic.path(_line(river), stroke="#7fb3dc", sw=4.2, extra=' stroke-linejoin="round" stroke-linecap="round"')
    roads = [([(0.0, 0.32), (1.0, 0.36), (2.0, 0.24), (3.0, 0.3), (4.0, 0.22)], "#f2a33a", 4.6),
             ([(1.6, 0.0), (1.8, 0.4), (1.65, 0.75), (1.9, 1.0)], "#f2c84a", 3.6),
             ([(0.2, 0.92), (1.0, 0.82), (2.4, 0.5), (3.4, 0.42), (4.0, 0.36)], "#ffffff", 3.0)]
    for pts, col, w in roads:
        ic.path(_line(pts), stroke="#8a7a5a", sw=w + 2, extra=' stroke-linejoin="round"')
        ic.path(_line(pts), stroke=col, sw=w, extra=' stroke-linejoin="round"')
    # the folds: panels facing left catch the light, panels facing right are in shade
    for i in range(4):
        q = [(XS[i], TOP[i]), (XS[i + 1], TOP[i + 1]), (XS[i + 1], BOT[i + 1]), (XS[i], BOT[i])]
        if i % 2 == 0:
            ic.path(poly(q), fill=ic.lin([(0, "#fff", 0.28), (1, "#fff", 0)], XS[i], 0, XS[i + 1], 0))
        else:
            ic.path(poly(q), fill=ic.lin([(0, "#000", 0.05), (1, "#000", 0.3)], XS[i], 0, XS[i + 1], 0))
    for i in (1, 3):
        ic.path(f"M{XS[i]} {TOP[i] + 1}V{BOT[i] - 1}", stroke="#fff", sw=1.4, op=0.9)
    for i in (2,):
        ic.path(f"M{XS[i]} {TOP[i] + 1}V{BOT[i] - 1}", stroke="#4d4836", sw=1.2, op=0.5)
    ic.path(poly([(XS[i], TOP[i]) for i in range(5)], close=False), stroke="#fff", sw=1.1, op=0.8)
    # the pin: a red teardrop standing in the map, its shadow falling to the right
    px, py = _m(2.55, 0.5)
    ic.path(ellipse(px + 9, py + 1, 11, 3.2), fill="#000", op=0.3)
    head = (f"M{f(px)} {f(py)}C{f(px - 4)} {f(py - 14)} {f(px - 19)} {f(py - 26)} {f(px - 19)} {f(py - 42)}"
            f"A19 19 0 1 1 {f(px + 19)} {f(py - 42)}C{f(px + 19)} {f(py - 26)} {f(px + 4)} {f(py - 14)} {f(px)} {f(py)}Z")
    ic.path(head, fill="#3a0806", stroke="#3a0806", sw=2.8, extra=' stroke-linejoin="round"')
    ic.path(head, fill=ic.rad([(0, "#ff8070"), (0.5, "#e2352a"), (1, "#8f140c")], px - 7, py - 50, 34))
    ic.path(circle(px, py - 42, 7.2), fill="#5a0c08")
    ic.path(circle(px, py - 42, 6), fill=ic.lin([(0, "#e9e4dc"), (1, "#ffffff")], 0, py - 48, 0, py - 36))
    ic.path(f"M{f(px - 14)} {f(py - 46)}A15 15 0 0 1 {f(px - 4)} {f(py - 57)}", stroke="#fff", sw=2.4, op=0.7, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
