"""Calculator: three different objects.
a  Adding machine — a sage-green enamel desk machine: paper roll on top with the tape printed and torn, round keys, a crank.
b  Desk calculator — a warm brown 1970s wedge with a raised display hood and glowing green seven-segment digits.
c  Abacus — a walnut frame with brass rods and lacquered beads, some pushed across: a sum in progress.
"""
from __future__ import annotations
from .kit import Icon, rrect, rrect_top, inset, circle, poly, f, shade, mix

TITLES = {"a": "Adding machine", "b": "Desk calculator", "c": "Abacus"}


def a() -> str:
    ic = Icon()
    ic.contact(128, 220, 104, 9, 0.55)
    # printed tape rising from the roll, torn along the top
    tx0, tx1, tt, tb = 100, 156, 24, 84
    teeth = [(tx0, tt + 6)]
    n = 8
    for i in range(1, n + 1):
        teeth.append((tx0 + (tx1 - tx0) * (i - 0.5) / n, tt + (0 if i % 2 else 2)))
        teeth.append((tx0 + (tx1 - tx0) * i / n, tt + 6))
    tape = poly(teeth + [(tx1, tb), (tx0, tb)])
    ic.solid(tape, ic.lin([(0, "#fffdf5"), (1, "#e9e3d0")], 0, tt, 0, tb), "#6f6a58", 1.1)
    for i, (w_, dark) in enumerate(((34, False), (26, False), (38, False), (30, True))):
        y = 38 + i * 9
        ic.path(rrect(tx1 - 8 - w_, y, w_, 3.4, 0.8), fill=mix("#c0392b" if dark else "#3b4048", "#f6f2e4", 0.75))
    ic.path(f"M{tx0 + 3} {tb - 14}H{tx1 - 3}", stroke=mix("#7d7764", "#f1ecdc", 0.6), sw=0.9, extra=' stroke-dasharray="3 2.4"')
    # paper roll lying across the top, between two brackets
    for bx in (70, 176):
        ic.solid(rrect(bx, 66, 10, 30, 3), ic.lin([(0, "#e9ecef"), (1, "#7e848b")], bx, 0, bx + 10, 0), "#2a2d31", 1.1)
    roll = rrect(80, 68, 96, 26, 13)
    ic.solid(roll, ic.lin([(0, "#fffef8"), (0.45, "#f1ecdc"), (1, "#bfb79f")], 0, 68, 0, 94), "#5d584a", 1.2)
    for i in range(1, 6):
        ic.path(f"M{80 + i * 16} 70V92", stroke=mix("#a69e86", "#f1ecdc", 0.45), sw=0.6)
    # the crank on the right side: a lever with a red ball, behind the body
    ic.path("M206 150L232 78", stroke="#202326", sw=8.5, extra=' stroke-linecap="round"')
    ic.path("M206 150L232 78", stroke=ic.lin([(0, "#f5f6f8"), (1, "#8a9097")], 214, 0, 224, 0), sw=6, extra=' stroke-linecap="round"')
    ic.path(circle(233, 72, 10.5), fill="#3b0d09")
    ic.path(circle(233, 72, 9.4), fill=ic.rad([(0, "#ff9a86"), (0.4, "#d8382a"), (1, "#7a120b")], 229.5, 68, 12))
    ic.path(circle(229.8, 68.6, 2.6), fill="#fff", op=0.8)
    # body: enamelled steel, wider at the base
    body = "M60 90H196Q206 90 207.5 100L223 200Q225 214 211 214H45Q31 214 33 200L48.5 100Q50 90 60 90Z"
    ic.solid(body, ic.lin([(0, "#b9cfb4"), (0.45, "#93b08f"), (1, "#5f7d5d")], 0, 90, 0, 214), "#23331f", 1.5)
    ic.path(body, fill=ic.lin([(0, "#000", 0.16), (0.2, "#fff", 0.12), (0.6, "#fff", 0), (1, "#000", 0.22)], 33, 0, 223, 0))
    ic.path("M60 92.6H196Q203.5 92.6 205 100", stroke="#fff", sw=1.4, op=0.7, extra=' stroke-linecap="round"')
    # chrome tear bar where the tape leaves the machine, with its serrated edge
    ic.solid(rrect(66, 96, 124, 10, 3), ic.lin([(0, "#fbfbfc"), (0.5, "#c3c8cd"), (1, "#7c838a")], 0, 96, 0, 106), "#2a2d31", 1.1)
    ic.path(poly([(70 + i * 4, 106) if i % 2 == 0 else (70 + i * 4, 109) for i in range(30)], close=False), stroke="#5f666d", sw=0.8)
    # keyboard well, then three rows of domed keys and the long red total bar
    ic.solid(rrect(56, 116, 146, 88, 8), ic.lin([(0, "#3d4a3a"), (1, "#5b6d57")], 0, 116, 0, 204), "#1d281b", 1.1)
    ic.path("M62 202.6H196", stroke="#fff", sw=1.2, op=0.35)
    for r, y in enumerate((134, 160, 186)):
        for c in range(5):
            x = 72 + c * 22
            ic.path(circle(x, y + 1.6, 9.2), fill="#1f281d")
            ic.path(circle(x, y, 8.6), fill="#3a3528")
            ic.path(circle(x, y, 7.6), fill=ic.rad([(0, "#ffffff"), (0.6, "#efe8d4"), (1, "#b3a88b")], x - 2.5, y - 3, 9.5))
            ic.path(rrect(x - 2.6, y - 1, 5.2, 2, 1), fill=mix("#4a463a", "#efe8d4", 0.55))
    ic.solid(rrect(178, 124, 16, 72, 6), ic.lin([(0, "#f06a55"), (0.5, "#cf3424"), (1, "#8e1a10")], 178, 0, 194, 0), "#3b0d09", 1.1)
    ic.path("M181.5 129V190", stroke="#fff", sw=1.6, op=0.55, extra=' stroke-linecap="round"')
    return ic.svg()


def _seg_h(x0, x1, yc, t):
    return poly([(x0, yc), (x0 + t / 2, yc - t / 2), (x1 - t / 2, yc - t / 2), (x1, yc), (x1 - t / 2, yc + t / 2), (x0 + t / 2, yc + t / 2)])


def _seg_v(xc, y0, y1, t):
    return poly([(xc, y0), (xc + t / 2, y0 + t / 2), (xc + t / 2, y1 - t / 2), (xc, y1), (xc - t / 2, y1 - t / 2), (xc - t / 2, y0 + t / 2)])


DIGITS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc",
          "8": "abcdefg", "9": "abcdfg"}


def _digit(x, y, w, h, t):
    g = 0.8
    m = y + h / 2
    return {"a": _seg_h(x + g, x + w - g, y, t), "d": _seg_h(x + g, x + w - g, y + h, t), "g": _seg_h(x + g, x + w - g, m, t),
            "f": _seg_v(x, y + g, m - g, t), "b": _seg_v(x + w, y + g, m - g, t),
            "e": _seg_v(x, m + g, y + h - g, t), "c": _seg_v(x + w, m + g, y + h - g, t)}


def b() -> str:
    ic = Icon()
    ic.contact(128, 220, 104, 9, 0.55)
    # display hood: a raised block across the top
    ic.solid(rrect(56, 30, 144, 58, 10), ic.lin([(0, "#6a5446"), (0.5, "#4b3a2f"), (1, "#2f241c")], 0, 30, 0, 88), "#140d08", 1.4)
    ic.path(inset(56, 30, 144, 58, 10, 1.2), stroke=ic.lin([(0, "#fff", 0.5), (0.5, "#fff", 0.06)], 0, 30, 0, 88), sw=1.3)
    ic.solid(rrect(68, 40, 120, 36, 4), ic.lin([(0, "#05110d"), (1, "#0b211a")], 0, 40, 0, 76), "#000", 1.2)
    lit, ghost = "#7dfcd0", "#7dfcd0"
    shown = "  314"
    for i, ch in enumerate(shown):
        segs = _digit(80 + i * 20, 47, 11, 21, 3.4)
        for k, d in segs.items():
            ic.path(d, fill=mix(ghost, "#08170f", 0.08))
            if ch in DIGITS and k in DIGITS[ch]:
                ic.path(d, fill="#1d5446", extra=' stroke="#1d5446" stroke-width="2.4" stroke-linejoin="round"')
                ic.path(d, fill="#d9fff1")
    ic.path(circle(176, 69, 1.8), fill="#d9fff1")
    ic.path(rrect_top(68, 40, 120, 12, 4), fill=ic.lin([(0, "#fff", 0.16), (1, "#fff", 0)], 0, 40, 0, 52))
    # body: the wedge, widening towards the user
    body = "M58 82H198Q208 82 210 92L226 200Q228 214 214 214H42Q28 214 30 200L46 92Q48 82 58 82Z"
    ic.solid(body, ic.lin([(0, "#8a6a52"), (0.35, "#6e523f"), (1, "#3e2c20")], 0, 82, 0, 214), "#140d08", 1.5)
    ic.path("M58 84.6H198Q205.5 84.6 207.4 92", stroke="#fff", sw=1.4, op=0.45, extra=' stroke-linecap="round"')
    ic.path(body, fill=ic.lin([(0, "#000", 0.2), (0.25, "#fff", 0.07), (0.7, "#fff", 0), (1, "#000", 0.25)], 30, 0, 226, 0))
    # brushed plate under the keys
    ic.solid("M58 96H198L211 206H45Z", ic.lin([(0, "#d9cdb8"), (1, "#a8977a")], 0, 96, 0, 206), "#2a1d13", 1)
    # keys: 4 x 4, each a cap with a darker skirt below it; operators orange, clear red
    rows = (102, 128, 154, 180)
    for r, y in enumerate(rows):
        lx = 58 + (y - 96) * 13 / 110 + 6
        rx = 198 - (y - 96) * 13 / 110 - 6
        kw = (rx - lx - 3 * 7) / 4
        for c in range(4):
            x = lx + c * (kw + 7)
            if c == 3:
                top, bot, skirt = "#ffb562", "#e07a1c", "#8a4208"
            elif r == 0 and c == 0:
                top, bot, skirt = "#ff7a66", "#cf3a26", "#7a160b"
            else:
                top, bot, skirt = "#fffaf0", "#e4dac4", "#8d806a"
            ic.path(rrect(x - 0.8, y - 0.8, kw + 1.6, 22.6, 4.6), fill="#21160e")
            ic.path(rrect(x, y + 3, kw, 18.8, 4), fill=skirt)
            ic.path(rrect(x, y, kw, 17, 4), fill=ic.lin([(0, top), (1, bot)], 0, y, 0, y + 17))
            ic.path(f"M{f(x + 3.5)} {y + 1.6}H{f(x + kw - 3.5)}", stroke=mix("#ffffff", top, 0.75), sw=1.2, extra=' stroke-linecap="round"')
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 222, 108, 8, 0.55)
    X0, X1, T, B = 24, 232, 40, 204
    ix0, ix1, it, ib = 40, 216, 54, 190
    rows = [(68, "#c8372d", 3), (95, "#e3a03a", 6), (122, "#3e8a57", 2), (149, "#2f6aae", 8), (176, "#efe3c4", 4)]
    for y, col, left in rows:
        # brass rod
        ic.path(rrect(ix0 - 2, y - 1.8, ix1 - ix0 + 4, 3.6, 1.8), fill=ic.lin([(0, "#fff4c4"), (0.5, "#d2a347"), (1, "#7d5a17")], 0, y - 1.8, 0, y + 1.8))
        bw, n = 15.2, 10
        xs = [ix0 + 2 + bw / 2 + i * bw for i in range(left)] + [ix1 - 2 - bw / 2 - (n - 1 - i) * bw for i in range(left, n)]
        for x in xs:
            bead = f"M{f(x - 7.4)} {y}C{f(x - 7.4)} {y - 13} {f(x + 7.4)} {y - 13} {f(x + 7.4)} {y}C{f(x + 7.4)} {y + 13} {f(x - 7.4)} {y + 13} {f(x - 7.4)} {y}Z"
            ic.solid(bead, ic.rad([(0, shade(col, 0.6)), (0.3, col), (1, shade(col, -0.55))], x - 2.6, y - 4.6, 16), "#160808", 0.9)
            ic.path(f"M{f(x - 4.2)} {y - 4}C{f(x - 3.6)} {y - 7.4} {f(x - 1.2)} {y - 8.6} {f(x + 1)} {y - 8.8}", stroke=shade(col, 0.7), sw=1.6, extra=' stroke-linecap="round"')
    # walnut frame: one even-odd shape, with feet below the bottom rail
    for fx in (X0 + 2, X1 - 18):
        ic.solid(rrect(fx, B - 6, 16, 18, 4), ic.lin([(0, "#7a4a28"), (1, "#3d2210")], 0, B, 0, B + 12), "#1f1006", 1.2)
    frame = rrect(X0, T, X1 - X0, B - T, 8) + " " + rrect(ix0, it, ix1 - ix0, ib - it, 3)
    ic.solid(frame, ic.lin([(0, "#a8693c"), (0.5, "#8a5230"), (1, "#5c3218")], 0, T, 0, B), "#1f1006", 1.4, extra=' fill-rule="evenodd"')
    ic.path(frame, fill=ic.lin([(0, "#fff", 0.18), (0.3, "#fff", 0), (0.8, "#000", 0), (1, "#000", 0.22)], X0, 0, X1, 0), extra=' fill-rule="evenodd"')
    # bevels: lit top edges, shaded inner top edge
    ic.path(f"M{X0 + 8} {T + 2}H{X1 - 8}", stroke="#fff", sw=1.6, op=0.55, extra=' stroke-linecap="round"')
    ic.path(f"M{ix0} {ib + 1.6}H{ix1}", stroke="#fff", sw=1.4, op=0.4)
    ic.path(f"M{ix0} {it - 0.2}H{ix1}", stroke="#000", sw=1.6, op=0.35)
    # brass caps on the four corners
    for cx, cy in ((X0 + 8, T + 7), (X1 - 8, T + 7), (X0 + 8, B - 7), (X1 - 8, B - 7)):
        ic.path(circle(cx, cy, 4.2), fill=ic.rad([(0, "#fff6cf"), (0.5, "#d5a548"), (1, "#6b4a10")], cx - 1.4, cy - 1.4, 5.5), stroke="#2a1a05", sw=0.9)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
