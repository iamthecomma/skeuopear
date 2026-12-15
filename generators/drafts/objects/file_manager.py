"""File manager: three different objects.
a  Card catalogue drawer — a light oak library drawer pulled open: index cards and coloured guide tabs, brass label and pull.
b  Expanding file — an oxblood pressboard accordion file: pleated side, a flap and an elastic cord holding it shut.
   (Swapped with the archiver's b on 2026-11-25 at the user's request: this was archiver b.)
c  Pigeonhole sorter — a mahogany cabinet of cubbyholes, each holding letters, rolled plans or a parcel: everything in its place.
"""
from __future__ import annotations
from .kit import Icon, rrect, rrect_top, inset, circle, poly, f, shade, mix

TITLES = {"a": "Card catalogue drawer", "b": "Expanding file", "c": "Pigeonhole sorter"}


def a() -> str:
    ic = Icon()
    ic.contact(128, 220, 100, 9, 0.55)
    # the open drawer seen from above the front: sides recede to the back edge
    BT, FT = 52, 122                       # back top edge, front panel top
    bx0, bx1, fx0, fx1 = 56, 200, 36, 220
    box = poly([(bx0, BT), (bx1, BT), (fx1, FT), (fx0, FT)])
    ic.solid(box, ic.lin([(0, "#6b4a2a"), (1, "#3c2614")], 0, BT, 0, FT), "#1f1207", 1.4)
    # cards standing in the drawer, back to front; every third card a coloured guide with a tab
    tabs = {1: ("#4a86c8", 0.18), 3: ("#d9533f", 0.5), 5: ("#e5b13b", 0.78), 7: ("#58a36a", 0.32)}
    n = 9
    for i in range(n):
        k = i / (n - 1)
        y = BT + 6 + k * (FT - BT - 10)
        x0 = bx0 + (fx0 - bx0) * (y - BT) / (FT - BT) + 7
        x1 = bx1 + (fx1 - bx1) * (y - BT) / (FT - BT) - 7
        if i in tabs:
            col, at = tabs[i]
            tx = x0 + (x1 - x0) * at
            ic.solid(rrect_top(tx, y - 9, 28, 12, 3), ic.lin([(0, shade(col, 0.25)), (1, col)], 0, y - 9, 0, y + 3), shade(col, -0.6), 0.9)
            ic.path(f"M{f(tx + 3)} {f(y - 7.4)}H{f(tx + 25)}", stroke=mix("#ffffff", col, 0.6), sw=1, extra=' stroke-linecap="round"')
        ic.solid(rrect(x0, y, x1 - x0, 14, 1.5), ic.lin([(0, "#fffdf6"), (1, "#e6dfcc")], 0, y, 0, y + 14), "#5a5240", 0.8)
        if i % 2 == 0:
            ic.path(f"M{f(x0 + 8)} {f(y + 4.5)}H{f(x0 + 8 + (x1 - x0) * 0.35)}", stroke=mix("#8b2c22", "#f8f4e8", 0.5), sw=1.1)
    # inside of the side walls, shaded, in front of the card ends
    ic.path(poly([(bx0, BT), (bx0 + 7, BT), (fx0 + 7, FT), (fx0, FT)]), fill="#2e1c0d", op=0.85)
    ic.path(poly([(bx1 - 7, BT), (bx1, BT), (fx1, FT), (fx1 - 7, FT)]), fill="#5a3d22", op=0.85)
    ic.path(f"M{bx0} {BT}H{bx1}", stroke="#f6d9ac", sw=1.6, op=0.7, extra=' stroke-linecap="round"')
    # front panel: light oak, end grain lines, lit top bevel
    X, Y, W, H = 30, FT - 2, 196, 92
    ic.solid(rrect(X, Y, W, H, 6), ic.lin([(0, "#e4b47a"), (0.5, "#c98f52"), (1, "#9a6332")], 0, Y, 0, Y + H), "#2a1709", 1.5)
    for i, yy in enumerate((Y + 22, Y + 47, Y + 71)):
        ic.path(f"M{X + 8} {yy}C{X + 60} {yy - 4} {X + 120} {yy + 5} {X + W - 8} {yy - 2}", stroke=mix("#8a5428", "#c99052", 0.35), sw=1)
    ic.path(inset(X, Y, W, H, 6, 1.2), stroke=ic.lin([(0, "#fff", 0.6), (0.5, "#fff", 0.1)], 0, Y, 0, Y + H), sw=1.4)
    # brass label holder with its card, and the cup pull below
    gold = ic.lin([(0, "#fff0bd"), (0.45, "#d4a54b"), (1, "#7a5313")], 0, Y + 16, 0, Y + 46)
    ic.solid(rrect(98, Y + 14, 60, 30, 3), gold, "#3b2606", 1.1)
    ic.path(rrect(103, Y + 19, 50, 20, 1.5), fill="#fbf7ea")
    for i, w_ in enumerate((34, 24)):
        ic.path(rrect(109, Y + 24 + i * 6.5, w_, 2.6, 1), fill=mix("#3b4048", "#fbf7ea", 0.7))
    for sx in (100.5, 155.5):
        ic.path(circle(sx, Y + 29, 1.4), fill="#5a3c0c")
    cup = f"M100 {Y + 56}H156C156 {Y + 74} 148 {Y + 80} 128 {Y + 80}C108 {Y + 80} 100 {Y + 74} 100 {Y + 56}Z"
    ic.solid(cup, ic.lin([(0, "#7a5313"), (0.35, "#e3b864"), (1, "#fff3c8")], 0, Y + 56, 0, Y + 80), "#3b2606", 1.2)
    ic.path(f"M106 {Y + 59}H150C149 {Y + 66} 142 {Y + 69} 128 {Y + 69}C114 {Y + 69} 107 {Y + 66} 106 {Y + 59}Z", fill="#3b2606", op=0.55)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 224, 104, 9, 0.55)
    X, Y, W, H = 34, 74, 176, 144
    ox = "#a8402f"
    # pleated side (the accordion), seen at the right
    folds = 6
    for i in range(folds):
        x0 = X + W - 2 + i * 3.4
        ic.path(poly([(x0, Y + 10 + i * 0.6), (x0 + 3.4, Y + 12 + i * 0.6), (x0 + 3.4, Y + H - 6 - i * 0.6), (x0, Y + H - 4 - i * 0.6)]),
                fill="#7a2a1e" if i % 2 else "#c4604b", stroke="#3a120c", sw=0.7)
    # papers standing up inside, behind the flap
    for i, (dx, tone) in enumerate(((52, "#f2ead6"), (96, "#dfe9f2"), (140, "#f7f4ea"))):
        ic.path(rrect(X + dx - 18, Y - 26 + i * 4, 40, 40, 3), fill=ic.lin([(0, tone), (1, "#cfc8b4")], 0, Y - 26, 0, Y + 10), stroke="#6d6450", sw=1.2)
    # body: pressboard with a soft fibre sheen
    body = rrect(X, Y, W, H, 8)
    ic.path(rrect(X - 1.5, Y - 1.5, W + 3, H + 3, 9.5), fill="#3a120c")
    ic.path(body, fill=ic.lin([(0, "#c45a45"), (0.55, ox), (1, "#7a2a1e")], 0, Y, 0, Y + H))
    ic.path(inset(X, Y, W, H, 8, 1.2), stroke=ic.lin([(0, "#fff", 0.4), (1, "#fff", 0.06)], 0, Y, 0, Y + H), sw=1.4)
    # flap folded down over the front, rounded lower edge, with its own shadow
    flap = f"M{X} {Y + 8}A8 8 0 0 1 {X + 8} {Y}H{X + W - 8}A8 8 0 0 1 {X + W} {Y + 8}V{Y + 44}C{X + W - 40} {Y + 62} {X + 40} {Y + 62} {X} {Y + 44}Z"
    ic.path(flap, fill="#000", op=0.28, extra=' transform="translate(0 4)"')
    ic.path(flap, fill=ic.lin([(0, "#cf6650"), (1, "#9a3828")], 0, Y, 0, Y + 58), stroke="#3a120c", sw=1.3)
    ic.path(f"M{X + 6} {Y + 2.5}H{X + W - 6}", stroke="#fff", sw=1.4, op=0.45, extra=' stroke-linecap="round"')
    # elastic cord round the file, and the flap's button it hooks on
    cx = X + W / 2
    ic.path(f"M{cx - 3} {Y - 2}V{Y + H + 2}", stroke="#0e0e10", sw=7, extra=' stroke-linecap="round"')
    ic.path(f"M{cx - 4.5} {Y}V{Y + H}", stroke="#fff", sw=1.2, op=0.35)
    ic.path(circle(cx, Y + 52, 9), fill=ic.rad([(0, "#fbe7b0"), (0.6, "#c9973f"), (1, "#7b5418")], cx - 3, Y + 49, 11), stroke="#3b2608", sw=1.2)
    ic.path(circle(cx, Y + 52, 3.4), fill="#5a3c10")
    # label holder on the front
    ic.path(rrect(X + 30, Y + 96, 50, 26, 3), fill=ic.lin([(0, "#e9edf1"), (1, "#a8afb7")], 0, Y + 96, 0, Y + 122), stroke="#3b3f45", sw=1.2)
    ic.path(rrect(X + 34, Y + 100, 42, 18, 1.5), fill="#fbf8ee")
    for i, w_ in enumerate((30, 22)):
        ic.path(rrect(X + 38, Y + 104 + i * 6, w_, 2.6, 1), fill="#6b6658", op=0.7)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 224, 108, 9, 0.6)
    X, Y, W, H = 30, 46, 196, 170
    wood = "#7a2f1e"
    # crown on top: a shaped pediment wider than the cabinet
    crown = f"M{X - 6} {Y + 6}H{X + W + 6}V{Y - 2}H{X + W - 4}C{X + W - 30} {Y - 4} {X + W - 50} {Y - 22} {X + W / 2} {Y - 22}C{X + 50} {Y - 22} {X + 30} {Y - 4} {X + 4} {Y - 2}H{X - 6}Z"
    ic.solid(crown, ic.lin([(0, "#b0573b"), (1, "#5e2213")], 0, Y - 22, 0, Y + 6), "#260b05", 1.3)
    ic.path(f"M{X + 40} {Y - 13}C{X + 70} {Y - 20} {X + W - 70} {Y - 20} {X + W - 40} {Y - 13}", stroke="#fff", sw=1.3, op=0.35, extra=' stroke-linecap="round"')
    # carcass with a 4 x 3 grid of cubbies (each an opening drawn inside the wood)
    ic.solid(rrect(X, Y + 4, W, H - 4, 4), ic.lin([(0, "#a54a32"), (0.5, wood), (1, "#4f1c10")], 0, Y, 0, Y + H), "#260b05", 1.5)
    ic.path(rrect(X, Y + 4, W, H - 4, 4), fill=ic.lin([(0, "#fff", 0.12), (0.4, "#fff", 0), (1, "#000", 0.2)], X, 0, X + W, 0))
    cols, rows = 4, 3
    gx0, gy0, gw, gh, t = X + 10, Y + 14, W - 20, H - 26, 7
    cw, ch = (gw - (cols - 1) * t) / cols, (gh - (rows - 1) * t) / rows
    contents = ["letters", "roll", "letters", "parcel", "roll", "letters", "empty", "letters", "letters", "parcel", "roll", "letters"]
    for r in range(rows):
        for c_ in range(cols):
            x, y = gx0 + c_ * (cw + t), gy0 + r * (ch + t)
            ic.path(rrect(x, y, cw, ch, 1.5), fill=ic.lin([(0, "#1c0904"), (1, "#3f170c")], 0, y, 0, y + ch))
            what = contents[r * cols + c_]
            if what == "letters":
                for j, (dx, tone, hh) in enumerate(((3, "#f4ecd8", 0.62), (8, "#dfe8f1", 0.52), (14, "#fbf7ee", 0.44))):
                    ex, ew, eh = x + dx, cw - dx - 4, ch * hh
                    ic.solid(rrect(ex, y + ch - eh - 2, ew, eh, 1), tone, "#4a3a28", 0.6)
                    ic.path(poly([(ex + 0.6, y + ch - eh - 1.4), (ex + ew / 2, y + ch - eh + eh * 0.42), (ex + ew - 0.6, y + ch - eh - 1.4)], close=False),
                            stroke=mix("#8a7a5e", tone, 0.8), sw=0.8)
            elif what == "roll":
                for j, (cx, tone) in enumerate(((x + cw * 0.36, "#f1e6c6"), (x + cw * 0.66, "#cfe0ee"))):
                    rr = ch * 0.2
                    cy = y + ch - rr - 2
                    ic.solid(circle(cx, cy, rr), ic.rad([(0, "#fffef6"), (0.7, tone), (1, shade(tone, -0.3))], cx - rr / 3, cy - rr / 3, rr * 1.3), "#4a3a28", 0.7)
                    ic.path(circle(cx, cy, rr * 0.45), stroke=mix("#8a7a5e", tone, 0.8), sw=0.8)
            elif what == "parcel":
                px, pw, ph = x + 4, cw - 8, ch * 0.6
                py = y + ch - ph - 2
                ic.solid(rrect(px, py, pw, ph, 1.5), ic.lin([(0, "#d8ad73"), (1, "#a8783e")], 0, py, 0, py + ph), "#3b2410", 0.7)
                ic.path(f"M{f(px + pw / 2)} {f(py)}V{f(py + ph)}M{f(px)} {f(py + ph / 2)}H{f(px + pw)}", stroke="#c0392b", sw=2)
            # shadow under the shelf above, lit lower lip
            ic.path(rrect(x, y, cw, 6, 0), fill=ic.lin([(0, "#000", 0.55), (1, "#000", 0)], 0, y, 0, y + 6))
            ic.path(f"M{f(x)} {f(y + ch + 0.9)}H{f(x + cw)}", stroke=mix("#ffcfb5", "#7a2f1e", 0.45), sw=1)
    # brass name plates under the bottom row, and the plinth
    for c_ in range(cols):
        x = gx0 + c_ * (cw + t) + cw / 2
        ic.solid(rrect(x - 9, Y + H - 9, 18, 5, 1), ic.lin([(0, "#fff0bd"), (1, "#8a6018")], 0, Y + H - 9, 0, Y + H - 4), "#3b2606", 0.6)
    ic.path(f"M{X + 6} {Y + 6.6}H{X + W - 6}", stroke="#fff", sw=1.2, op=0.35)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
