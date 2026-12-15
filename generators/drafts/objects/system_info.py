"""System information: three different objects.
a  Ceramic processor — a white ceramic chip with a gold lid and rows of gold legs on all four sides: what's inside the machine.
b  Dial caliper — a steel caliper with a white dial and red needle, measuring: the machine's dimensions, read precisely.
c  Inventory clipboard — a hardboard clipboard with a steel clip and a checklist, items ticked off: the machine's spec sheet.
"""
from __future__ import annotations
from .kit import Icon, rrect, rrect_top, inset, circle, polar, poly, f, mix

TITLES = {"a": "Ceramic processor", "b": "Dial caliper", "c": "Inventory clipboard"}


def a() -> str:
    ic = Icon()
    ic.contact(128, 222, 96, 9, 0.55)
    X, Y, S = 52, 46, 152                 # the ceramic body
    n, pitch = 11, S / 12
    gold_h = ic.lin([(0, "#fff3c4"), (0.5, "#d9aa4a"), (1, "#8a6116")], 0, Y - 20, 0, Y)
    gold_v = ic.lin([(0, "#fff3c4"), (0.5, "#d9aa4a"), (1, "#8a6116")], X - 20, 0, X, 0)
    # legs: out of each side, bending down to the board (the lower part darker)
    for i in range(n):
        p = X + pitch * (i + 1) - 2.6
        ic.solid(rrect(p, Y - 18, 5.2, 22, 1.2), gold_h, "#4a3206", 0.7)                    # top
        ic.solid(rrect(p, Y + S - 4, 5.2, 24, 1.2), gold_h, "#4a3206", 0.7)                 # bottom
        q = Y + pitch * (i + 1) - 2.6
        ic.solid(rrect(X - 18, q, 22, 5.2, 1.2), gold_v, "#4a3206", 0.7)                    # left
        ic.solid(rrect(X + S - 4, q, 22, 5.2, 1.2), gold_v, "#4a3206", 0.7)                 # right
    # ceramic body with its thickness showing along the bottom
    ic.path(rrect(X, Y + 6, S, S, 10), fill="#8c8a82")
    ic.solid(rrect(X, Y, S, S, 10), ic.lin([(0, "#fbfaf6"), (0.6, "#e7e4da"), (1, "#c9c5b8")], 0, Y, 0, Y + S), "#3c3a34", 1.4)
    ic.path(inset(X, Y, S, S, 10, 1.2), stroke=ic.lin([(0, "#fff", 0.95), (0.5, "#fff", 0.2)], 0, Y, 0, Y + S), sw=1.4)
    ic.path(circle(X + 14, Y + 14, 4), fill="#b9b5a8")                                         # pin-1 dimple
    ic.path(circle(X + 14, Y + 14.8, 3.2), fill="#fff", op=0.7)
    # gold lid, stepped (outer seal ring, then the raised lid with a soft dome)
    L = 46
    ic.solid(rrect(X + L - 8, Y + L - 8, S - 2 * L + 16, S - 2 * L + 16, 6), ic.lin([(0, "#a07a2a"), (1, "#f3d58a")], 0, Y + L - 8, 0, Y + S - L + 8), "#4a3206", 1)
    lid = rrect(X + L, Y + L, S - 2 * L, S - 2 * L, 4)
    ic.solid(lid, ic.lin([(0, "#fff6d0"), (0.4, "#e9c46a"), (1, "#a77a1f")], X + L, Y + L, X + S - L, Y + S - L), "#4a3206", 0.9)
    ic.path(f"M{X + L + 4} {Y + L + 2.2}H{X + S - L - 4}", stroke="#fff", sw=1.4, op=0.85, extra=' stroke-linecap="round"')
    # fine bond lines from the lid to the edge contacts: the repeated detail
    for i in range(n):
        for side in range(4):
            t = (i + 1) / (n + 1)
            if side == 0:
                x0, y0, x1, y1 = X + L - 8 + t * (S - 2 * L + 16), Y + L - 8, X + t * S, Y + 10
            elif side == 1:
                x0, y0, x1, y1 = X + L - 8 + t * (S - 2 * L + 16), Y + S - L + 8, X + t * S, Y + S - 10
            elif side == 2:
                x0, y0, x1, y1 = X + L - 8, Y + L - 8 + t * (S - 2 * L + 16), X + 10, Y + t * S
            else:
                x0, y0, x1, y1 = X + S - L + 8, Y + L - 8 + t * (S - 2 * L + 16), X + S - 10, Y + t * S
            ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke=mix("#b38b3a", "#ece9df", 0.55), sw=0.9)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 226, 100, 7, 0.5)
    with ic.group(transform="rotate(-24 128 128)"):
        bx0, bx1, by, bh = 6, 250, 92, 24
        # the fixed jaw (left) and the sliding head's jaw, both reaching down
        sl_x = 98
        fixed = f"M{bx0 + 8} {by}H{bx0 + 34}V{by + bh + 56}L{bx0 + 30} {by + bh + 76}H{bx0 + 24}L{bx0 + 14} {by + bh + 40}Z"
        moving = f"M{sl_x} {by}H{sl_x + 26}L{sl_x + 30} {by + bh + 40}L{sl_x + 20} {by + bh + 76}H{sl_x + 14}L{sl_x + 2} {by + bh + 56}Z"
        # something being measured between the jaws: a small red-anodised part
        ic.solid(rrect(bx0 + 30, by + bh + 22, sl_x - bx0 - 26, 30, 4), ic.lin([(0, "#ff7a62"), (0.5, "#d23c2a"), (1, "#7d140b")], 0, by + bh + 22, 0, by + bh + 52), "#3b0d09", 1.1)
        ic.path(f"M{bx0 + 40} {by + bh + 26}H{sl_x - 2}", stroke="#fff", sw=2.4, op=0.4)
        for d in (fixed, moving):
            ic.solid(d, ic.lin([(0, "#f4f6f8"), (0.5, "#b9bec5"), (1, "#7c838b")], 0, by, 0, by + bh + 76), "#24272b", 1.2)
        # the inside jaws above the beam
        ic.solid(f"M{bx0 + 22} {by}V{by - 28}L{bx0 + 30} {by - 34}V{by}Z", "#c3c8ce", "#24272b", 1)
        ic.solid(f"M{sl_x + 4} {by}V{by - 28}L{sl_x - 4} {by - 34}V{by}Z", "#c3c8ce", "#24272b", 1)
        # the beam with its scale
        ic.solid(rrect(bx0, by, bx1 - bx0, bh, 3), ic.lin([(0, "#fbfcfd"), (0.5, "#d3d7dc"), (1, "#9aa1a9")], 0, by, 0, by + bh), "#24272b", 1.3)
        for i in range(0, 60):
            x = bx0 + 40 + i * 3.4
            if x > bx1 - 8:
                break
            hh = 9 if i % 10 == 0 else (6 if i % 5 == 0 else 4)
            ic.path(f"M{f(x)} {by + 3}V{by + 3 + hh}", stroke="#2a2d31", sw=0.8)
        ic.path(f"M{bx0 + 4} {by + 2.2}H{bx1 - 4}", stroke="#fff", sw=2.4, op=0.55)
        # sliding head with the dial
        ic.solid(rrect(sl_x - 6, by - 8, 92, bh + 16, 7), ic.lin([(0, "#f4f6f8"), (0.5, "#c3c8ce"), (1, "#848b93")], 0, by - 8, 0, by + bh + 8), "#24272b", 1.3)
        ic.path(f"M{sl_x} {by - 5.2}H{sl_x + 80}", stroke="#fff", sw=2.4, op=0.55, extra=' stroke-linecap="round"')
        # thumb roller: knurled
        ic.solid(circle(sl_x + 8, by + bh + 16, 9), "#6a7078", "#1c1e21", 1)
        for k in range(12):
            x0, y0 = polar(sl_x + 8, by + bh + 16, 8.6, k * 30); x1, y1 = polar(sl_x + 8, by + bh + 16, 5, k * 30)
            ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#d3d7dc", sw=1)
        cx, cy, r = sl_x + 52, by + 12, 30
        ic.solid(circle(cx, cy, r), ic.lin([(0, "#fbfcfd"), (1, "#8f969e")], 0, cy - r, 0, cy + r), "#1c1e21", 1.3)
        ic.path(circle(cx, cy, r - 4.5), fill=ic.rad([(0, "#ffffff"), (0.8, "#f4f1e8"), (1, "#c9c4b6")], cx - 6, cy - 8, r))
        for k in range(40):
            a = -90 + k * 9
            long_ = k % 5 == 0
            x0, y0 = polar(cx, cy, r - 6, a); x1, y1 = polar(cx, cy, r - (12 if long_ else 9), a)
            ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#25282c", sw=1 if long_ else 0.6)
        tip = polar(cx, cy, r - 7, 28); tail = polar(cx, cy, 7, 208)
        l1 = polar(cx, cy, 2.4, 118); l2 = polar(cx, cy, 2.4, -62)
        ic.path(poly([tip, l1, tail, l2]), fill="#d0281c", stroke="#6a0f08", sw=0.6)
        ic.path(circle(cx, cy, 3.4), fill=ic.rad([(0, "#f2f2f2"), (1, "#3a3d42")], cx - 1, cy - 1, 4))
        ic.path(f"M{cx - r + 7} {cy - 6}A{r - 7} {r - 7} 0 0 1 {cx + 6} {cy - r + 7}", stroke="#fff", sw=2.4, op=0.5, extra=' stroke-linecap="round"')
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 92, 8, 0.55)
    X, Y, W, H = 42, 30, 172, 192
    # hardboard
    ic.solid(rrect(X, Y, W, H, 10), ic.lin([(0, "#9c6a3e"), (0.5, "#83542e"), (1, "#5d3a1d")], 0, Y, 0, Y + H), "#24140a", 1.5)
    ic.path(inset(X, Y, W, H, 10, 1.2), stroke=ic.lin([(0, "#fff", 0.45), (0.5, "#fff", 0.06)], 0, Y, 0, Y + H), sw=1.4)
    # the sheet, its shadow on the board
    px, py, pw, ph = X + 12, Y + 22, W - 24, H - 32
    ic.path(rrect(px + 2, py + 3, pw, ph, 2), fill="#000", op=0.25)
    ic.solid(rrect(px, py, pw, ph, 2), ic.lin([(0, "#fffefa"), (1, "#eeeadf")], 0, py, 0, py + ph), "#6d6858", 0.8)
    # checklist rows: a box (ticked or not) and a printed line
    ink, green = "#2f3640", "#2f9a4e"
    for i in range(7):
        y = py + 38 + i * 19
        bx = px + 14
        ic.path(rrect(bx, y, 11, 11, 2), fill="#fff", stroke="#55606c", sw=1.1)
        if i in (0, 1, 2, 4):
            tick = f"M{bx + 1.5} {y + 5.6}L{bx + 4.6} {y + 4}L{bx + 6.4} {y + 6.4}L{bx + 12.6} {y - 2.4}L{bx + 15} {y - 0.4}L{bx + 6.6} {y + 10.6}Z"
            ic.path(tick, fill=green, stroke="#165a29", sw=0.6)
        w_ = (82, 64, 90, 56, 74, 88, 50)[i]
        ic.path(rrect(bx + 20, y + 3.5, w_, 4, 1.2), fill=mix(ink, "#f8f6f0", 0.62))
        ic.path(rrect(bx + 24 + w_, y + 3.5, 14, 4, 1.2), fill=mix("#3a76c4", "#f8f6f0", 0.75))
    ic.path(rrect(px + 14, py + 16, 66, 7, 1.5), fill=mix("#c0392b", "#fdfcf7", 0.85))
    ic.path(f"M{px + 10} {py + 30}H{px + pw - 10}", stroke=mix("#c0392b", "#fdfcf7", 0.5), sw=0.9)
    # steel clip: the plate riveted to the board, the curled lever on top
    cx = X + W / 2
    plate = f"M{cx - 44} {Y + 8}H{cx + 44}Q{cx + 48} {Y + 8} {cx + 46} {Y + 13}L{cx + 40} {Y + 34}Q{cx + 39} {Y + 37} {cx + 35} {Y + 37}H{cx - 35}Q{cx - 39} {Y + 37} {cx - 40} {Y + 34}L{cx - 46} {Y + 13}Q{cx - 48} {Y + 8} {cx - 44} {Y + 8}Z"
    ic.path(plate, fill="#000", op=0.3, extra=' transform="translate(1 4)"')
    ic.solid(plate, ic.lin([(0, "#fbfcfd"), (0.45, "#cfd3d8"), (0.55, "#a2a8b0"), (1, "#dfe2e6")], 0, Y + 8, 0, Y + 37), "#202326", 1.3)
    ic.path(f"M{cx - 40} {Y + 11}H{cx + 40}", stroke="#fff", sw=1.3, op=0.95, extra=' stroke-linecap="round"')
    for rx in (cx - 30, cx + 30):
        ic.path(circle(rx, Y + 27, 3.4), fill=ic.rad([(0, "#ffffff"), (1, "#6c737b")], rx - 1, Y + 26, 4), stroke="#2a2d31", sw=0.8)
    lever = f"M{cx - 22} {Y + 8}V{Y}C{cx - 22} {Y - 12} {cx + 22} {Y - 12} {cx + 22} {Y}V{Y + 8}"
    ic.path(lever, stroke="#202326", sw=9, extra=' stroke-linecap="round"')
    ic.path(lever, stroke=ic.lin([(0, "#f4f6f8"), (1, "#7d848c")], 0, Y - 10, 0, Y + 8), sw=6.4, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
