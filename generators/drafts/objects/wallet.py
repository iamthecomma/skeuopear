"""Wallet (passwords and keys): three different objects.
a  Leather wallet — a cognac leather bifold, cards peeking out of the top, saddle stitching and a snap strap.
b  Key ring — a steel split ring carrying an old brass bit key, a modern key with a blue head and a small red one.
c  Strongbox — a little bottle-green safe with gold pinstripes, a brass combination dial and a chrome handle.
"""
from __future__ import annotations
from .kit import Icon, rrect, rrect_top, inset, circle, ring, polar, poly, f, shade

TITLES = {"a": "Leather wallet", "b": "Key ring", "c": "Strongbox"}


def a() -> str:
    ic = Icon()
    ic.contact(128, 220, 104, 9, 0.55)
    # cards standing in the wallet, slightly fanned
    cards = [("#2f6fb5", -4, 70), ("#e0a93a", -10, 112), ("#c8372d", -6, 152)]
    for col, dy, cx in cards:                 # straight (Q5), stepped in height instead of tilted
        with ic.group(transform=f"translate(0 {dy})"):
            ic.solid(rrect(cx - 36, 52, 72, 64, 6), ic.lin([(0, shade(col, 0.3)), (1, shade(col, -0.2))], 0, 52, 0, 116), shade(col, -0.65), 1.1)
            ic.path(rrect(cx - 28, 62, 16, 12, 2.5), fill=ic.lin([(0, "#fff3c4"), (1, "#b88a2a")], 0, 62, 0, 74), stroke="#5a3e08", sw=0.7)
            ic.path(f"M{cx - 31} 55.6H{cx + 31}", stroke="#fff", sw=1.2, op=0.6, extra=' stroke-linecap="round"')
            ic.path(rrect(cx - 4, 64, 30, 3.4, 1.2), fill="#fff", op=0.55)
    # wallet body: soft leather, darker edges
    X, Y, W, H = 30, 84, 196, 126
    body = rrect(X, Y, W, H, 14)
    ic.solid(body, ic.lin([(0, "#c9844a"), (0.5, "#a8642f"), (1, "#74401a")], 0, Y, 0, Y + H), "#2a1407", 1.5)
    ic.path(body, fill=ic.rad([(0, "#fff", 0.18), (0.6, "#fff", 0), (1, "#000", 0.28)], 108, 120, 130, sy=0.7))
    # the inner pocket's lip along the top, casting a shadow on the leather below
    ic.path(rrect(X + 1, Y + 1, W - 2, 16, 13), fill=ic.lin([(0, "#7a4219"), (1, "#a05d2b")], 0, Y, 0, Y + 16))
    ic.path(f"M{X + 10} {Y + 17}H{X + W - 10}", stroke="#3a1c08", sw=1.6, op=0.6)
    ic.path(f"M{X + 10} {Y + 18.6}H{X + W - 10}", stroke="#ffd2a3", sw=1, op=0.45)
    # saddle stitching inside the edge
    st = inset(X, Y + 20, W, H - 20, 10, 8)
    ic.path(st, stroke="#3d1d08", sw=2.4, op=0.5, extra=' stroke-dasharray="5 3.4" transform="translate(0 1)"')
    ic.path(st, stroke="#f6dcb3", sw=1.9, extra=' stroke-dasharray="5 3.4"')
    # the snap strap coming round from the back, with its brass snap
    strap = f"M{X + W + 2} {Y + 44}H{X + W - 54}C{X + W - 66} {Y + 44} {X + W - 70} {Y + 52} {X + W - 70} {Y + 62}C{X + W - 70} {Y + 72} {X + W - 66} {Y + 80} {X + W - 54} {Y + 80}H{X + W + 2}Z"
    ic.path(strap, fill="#000", op=0.3, extra=' transform="translate(0 4)"')
    ic.solid(strap, ic.lin([(0, "#b8723b"), (1, "#7d4519")], 0, Y + 44, 0, Y + 80), "#2a1407", 1.2)
    ic.path(f"M{X + W - 54} {Y + 47}H{X + W - 2}", stroke="#fff", sw=1.2, op=0.35)
    sx, sy = X + W - 50, Y + 62
    ic.solid(circle(sx, sy, 9), ic.rad([(0, "#fff3c4"), (0.55, "#d6a64a"), (1, "#6e4c10")], sx - 3, sy - 3, 11), "#3b2606", 1)
    ic.path(circle(sx, sy, 4.4), stroke="#7a5313", sw=1.2)
    ic.path(circle(sx - 2.6, sy - 2.8, 2), fill="#fff", op=0.75)
    return ic.svg()


def _key_modern(ic, head_col, k=1.0):
    """A key drawn lying along +x from its head at the origin (the caller rotates/places it)."""
    blade = ("M24 -7H118L124 -3V-1L118 0L114 4L108 0L102 5L96 0L90 3L84 -1L80 5L74 7H24Z")
    ic.solid(blade, ic.lin([(0, "#fafbfc"), (0.5, "#c9ced4"), (1, "#7d848c")], 0, -7, 0, 7), "#25282c", 1)
    # k = the group's scale: widths are divided by it so the lines keep the same real width on the small key
    ic.path("M30 -1.6H112", stroke="#5d646c", sw=round(2.4 / k, 2), op=0.3)
    ic.path("M30 -4.6H116", stroke="#fff", sw=round(2.4 / k, 2), op=0.55)
    head = rrect(-24, -20, 52, 40, 14) + " " + circle(-10, 0, 6)
    ic.solid(head, ic.lin([(0, shade(head_col, 0.35)), (0.5, head_col), (1, shade(head_col, -0.45))], 0, -20, 0, 20), shade(head_col, -0.7), 1.1,
             extra=' fill-rule="evenodd"')
    ic.path("M-14 -15.8H18", stroke="#fff", sw=round(2.4 / k, 2), op=0.5, extra=' stroke-linecap="round"')


def b() -> str:
    ic = Icon()
    ic.contact(140, 222, 92, 9, 0.55)
    rx, ry = 74, 70
    # old brass bit key hanging straight down from the ring
    with ic.group(transform=f"translate({rx + 20} {ry + 34}) rotate(70)"):
        bow = circle(-6, 0, 20) + " " + circle(-6, 0, 11)
        brass = ic.lin([(0, "#fff0bd"), (0.45, "#d6a54a"), (1, "#7a5313")], 0, -20, 0, 20)
        ic.solid(f"M10 -5H128V5H10Z", ic.lin([(0, "#fff0bd"), (0.5, "#cf9c41"), (1, "#6e4a10")], 0, -5, 0, 5), "#3b2606", 1)
        ic.solid("M106 5H126V26H118V18H112V26H106Z", brass, "#3b2606", 1)
        for x in (24, 30):
            ic.solid(rrect(x, -8, 3.2, 16, 1.2), brass, "#3b2606", 0.6)
        ic.solid(bow, brass, "#3b2606", 1.1, extra=' fill-rule="evenodd"')
        ic.path("M-20 -9A16 16 0 0 1 2 -14", stroke="#fff", sw=2.6, op=0.55, extra=' stroke-linecap="round"')
    # modern keys fanned out to the right
    with ic.group(transform=f"translate({rx + 26} {ry + 6}) rotate(22)"):
        _key_modern(ic, "#2f73c4")
    with ic.group(transform=f"translate({rx + 22} {ry + 22}) rotate(47) scale(0.82)"):
        _key_modern(ic, "#d2402f", 0.82)
    # the split ring, in front of the keys' holes: two turns of round steel wire
    for d, op in ((0, 1), (3, 1)):
        ic.path(circle(rx + d * 0.6, ry + d, 30), stroke="#1d1f22", sw=9.2, op=op)
        ic.path(circle(rx + d * 0.6, ry + d, 30), stroke=ic.lin([(0, "#fbfcfd"), (0.5, "#a9afb6"), (1, "#5c636b")], rx - 30, ry - 30, rx + 30, ry + 30), sw=6)
    ic.path(f"M{rx - 26} {ry - 14}A30 30 0 0 1 {rx - 4} {ry - 30}", stroke="#fff", sw=2.6, op=0.8, extra=' stroke-linecap="round"')
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 224, 98, 8, 0.6)
    X, Y, W, H = 36, 34, 184, 178
    green = "#2c5a3f"
    # feet
    for fx in (X + 10, X + W - 30):
        ic.solid(rrect(fx, Y + H - 8, 20, 16, 3), ic.lin([(0, "#3a3d42"), (1, "#111214")], 0, Y + H, 0, Y + H + 8), "#060708", 1)
    # cabinet
    ic.solid(rrect(X, Y, W, H, 12), ic.lin([(0, "#4f8a66"), (0.4, green), (1, "#16301f")], 0, Y, 0, Y + H), "#08140c", 1.5)
    ic.path(inset(X, Y, W, H, 12, 1.2), stroke=ic.lin([(0, "#fff", 0.55), (0.4, "#fff", 0.08)], 0, Y, 0, Y + H), sw=1.4)
    # door: inset, raised, with a gold pinstripe frame
    dx, dy, dw, dh = X + 14, Y + 14, W - 28, H - 28
    ic.path(rrect(dx - 2, dy - 2, dw + 4, dh + 4, 8), fill=ic.lin([(0, "#0c1e13"), (1, "#5d9a74")], 0, dy - 2, 0, dy + dh + 2))
    ic.path(rrect(dx, dy, dw, dh, 6), fill=ic.lin([(0, "#3f7556"), (1, "#1c3a27")], 0, dy, 0, dy + dh))
    gold = ic.lin([(0, "#fff0bd"), (0.5, "#d6a54a"), (1, "#8a6018")], 0, dy, 0, dy + dh)
    ic.path(rrect(dx + 8, dy + 8, dw - 16, dh - 16, 4), stroke=gold, sw=1.6)
    ic.path(rrect(dx + 12, dy + 12, dw - 24, dh - 24, 2.5), stroke=gold, sw=0.8, op=0.8)
    # hinges on the left
    for hy in (dy + 22, dy + dh - 40):
        ic.solid(rrect(X - 4, hy, 10, 18, 3), ic.lin([(0, "#fbfcfd"), (1, "#6c737b")], X - 4, 0, X + 6, 0), "#1d1f22", 1)
    # combination dial: knurled rim, numbered ticks, index mark above
    cx, cy, r = 128, 100, 33
    ic.path(circle(cx + 1.5, cy + 3, r + 2), fill="#000", op=0.35)
    ic.solid(circle(cx, cy, r), ic.lin([(0, "#fff0bd"), (0.45, "#cf9c41"), (1, "#5e400c")], 0, cy - r, 0, cy + r), "#2a1a04", 1.3)
    for k in range(48):
        x0, y0 = polar(cx, cy, r - 0.5, k * 7.5); x1, y1 = polar(cx, cy, r - 4, k * 7.5)
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#5e400c", sw=1)
    ic.path(circle(cx, cy, r - 6), fill=ic.lin([(0, "#2c2f33"), (1, "#0f1012")], 0, cy - r, 0, cy + r))
    for k in range(50):
        long_ = k % 5 == 0
        x0, y0 = polar(cx, cy, r - 8, -90 + k * 7.2 + 20); x1, y1 = polar(cx, cy, r - (15 if long_ else 11.5), -90 + k * 7.2 + 20)
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#f2e6c4", sw=1.2 if long_ else 0.7)
    ic.solid(circle(cx, cy, 11), ic.rad([(0, "#fff6d0"), (0.6, "#d6a54a"), (1, "#6e4a10")], cx - 3, cy - 4, 13), "#2a1a04", 1)
    ic.path(poly([(cx - 4, cy - r - 9), (cx + 4, cy - r - 9), (cx, cy - r - 2)]), fill=gold, stroke="#3b2606", sw=0.8)
    ic.path(f"M{cx - r + 6} {cy - 10}A{r - 6} {r - 6} 0 0 1 {cx - 6} {cy - r + 6}", stroke="#fff", sw=2, op=0.35, extra=' stroke-linecap="round"')
    # chrome three-spoke handle below the dial
    hx, hy = 128, 166
    for a in (-90, 30, 150):
        x1, y1 = polar(hx, hy, 22, a)
        ic.path(f"M{hx} {hy}L{f(x1)} {f(y1)}", stroke="#1d1f22", sw=7, extra=' stroke-linecap="round"')
        ic.path(f"M{hx} {hy}L{f(x1)} {f(y1)}", stroke=ic.lin([(0, "#fbfcfd"), (1, "#7d848c")], hx - 20, hy - 20, hx + 20, hy + 20), sw=4.6, extra=' stroke-linecap="round"')
        ic.path(circle(x1, y1, 5), fill=ic.rad([(0, "#ffffff"), (1, "#6c737b")], x1 - 1.6, y1 - 1.6, 6), stroke="#1d1f22", sw=1)
    ic.path(circle(hx, hy, 7.5), fill=ic.rad([(0, "#ffffff"), (1, "#6c737b")], hx - 2, hy - 2, 9), stroke="#1d1f22", sw=1.1)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
