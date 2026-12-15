"""Mahjongg (KMahjongg solitaire): three different objects.
a  Tile pyramid — the solitaire layout: a stepped pile of ivory-and-jade tiles, three layers, dots faces up.
b  Two tiles — two big tiles standing side by side, a five of dots and a two of bamboo.
c  Tile box — a red lacquer box with a brass clasp, the lid up, rows of tiles packed inside, one tile leaning on it.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, f, shade

TITLES = {"a": "Tile pyramid", "b": "Two tiles", "c": "Tile box"}

LAYOUT = {1: [(0.5, 0.5)], 2: [(0.5, 0.28), (0.5, 0.72)], 3: [(0.25, 0.22), (0.5, 0.5), (0.75, 0.78)],
          4: [(0.3, 0.27), (0.7, 0.27), (0.3, 0.73), (0.7, 0.73)], 5: [(0.28, 0.24), (0.72, 0.24), (0.5, 0.5), (0.28, 0.76), (0.72, 0.76)],
          6: [(0.3, 0.2), (0.7, 0.2), (0.3, 0.5), (0.7, 0.5), (0.3, 0.8), (0.7, 0.8)]}


def dots(ic, x, y, w, h, n, big=False):
    r = min(w, h) * (0.15 if n > 3 else 0.2 if n > 1 else 0.3)
    for i, (u, v) in enumerate(LAYOUT[n]):
        cx, cy = x + u * w, y + v * h
        outer = ("#1e5aa8", "#2e8a48", "#c8282a")[(i + n) % 3] if not big or n != 5 or i != 2 else "#c8282a"
        ic.path(circle(cx, cy, r), fill=outer)
        ic.path(circle(cx, cy, r * 0.66), fill="#fbf6e6")
        ic.path(circle(cx, cy, r * 0.4), fill="#c8282a" if outer != "#c8282a" else "#1e5aa8")
        if big:
            for k in range(8):
                import math
                a = math.radians(k * 45)
                ic.path(circle(cx + r * 0.53 * math.cos(a), cy + r * 0.53 * math.sin(a), r * 0.07), fill=outer)


def bamboo(ic, x, y, w, h, n):
    """n bamboo sticks, each with three joints, green with a darker rim."""
    sw = w * 0.16
    xs = [x + w * (k + 1) / (n + 1) for k in range(n)]
    for cx in xs:
        for k in range(2):
            y0 = y + h * (0.12 + k * 0.4)
            ic.solid(rrect(cx - sw / 2, y0, sw, h * 0.34, sw / 2), ic.lin([(0, "#7ad08a"), (0.5, "#2e8a48"), (1, "#145a28")], cx - sw / 2, 0, cx + sw / 2, 0),
                     "#0a3a14", 0.8)
            ic.path(rrect(cx - sw * 0.6, y0 + h * 0.15, sw * 1.2, h * 0.04, h * 0.02), fill="#145a28")


def tile(ic, x, y, w, h, d, face=None):
    """A tile seen face-on with thickness d showing to the right and below: jade back layer, ivory body, bevelled face."""
    ic.solid(rrect(x + d * 0.5, y + d * 0.5, w + d * 0.5, h + d * 0.5, w * 0.12), ic.lin([(0, "#3ab86a"), (1, "#0e5a2a")], x, y, x + w, y + h),
             "#05200c", 1.2)
    ic.solid(rrect(x, y, w + d * 0.3, h + d * 0.3, w * 0.12), ic.lin([(0, "#f2e6c8"), (1, "#b8a880")], x, y, x + w, y + h), "#3a2e18", 1.1)
    ic.path(rrect(x, y, w, h, w * 0.12), fill=ic.lin([(0, "#fffcf2"), (1, "#e8dcc0")], x, y, x + w, y + h))
    ic.path(f"M{f(x + w * 0.14)} {f(y + 1.2)}H{f(x + w * 0.86)}", stroke="#ffffff", sw=1.1, op=0.9)
    if face:
        kind, n = face
        m = w * 0.12
        (dots if kind == "d" else bamboo)(ic, x + m, y + m, w - 2 * m, h - 2 * m, n)


def a() -> str:
    ic = Icon()
    ic.contact(132, 226, 112, 9, 0.6)
    w, h, d = 53, 68, 11
    faces = [("d", 2), ("b", 3), ("d", 4), ("b", 2), ("d", 6), ("d", 1), ("b", 4), ("d", 3)]
    x0, y0 = 20, 80
    i = 0
    # bottom layer 4 x 2, row by row from the back so each tile hides its neighbour's sides
    for row in range(2):
        for k in range(4):
            tile(ic, x0 + k * w, y0 + row * h, w - 2, h - 2, d, faces[i % 8]); i += 1
    # middle layer 2 x 2, raised: shifted up and left by the tile thickness
    for row in range(2):
        for k in range(2):
            tile(ic, x0 + w + k * w - 10, y0 + row * h - 12, w - 2, h - 2, d, faces[(i + 3) % 8]); i += 1
    # top tile
    tile(ic, x0 + 1.5 * w - 20, y0 + 0.5 * h - 24, w - 2, h - 2, d, ("d", 5))
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 228, 108, 8, 0.6)
    with ic.group(transform="rotate(-8 80 140)"):
        tile(ic, 24, 50, 100, 140, 18, None)
        bamboo(ic, 36, 64, 76, 112, 2)
    with ic.group(transform="rotate(6 170 150)"):
        tile(ic, 124, 64, 100, 140, 18, None)
        dots(ic, 136, 78, 76, 112, 5, big=True)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 228, 116, 9, 0.6)
    lac = lambda y0, y1: ic.lin([(0, "#e8584a"), (0.4, "#b81e14"), (1, "#5a0804")], 0, y0, 0, y1)
    # lid, raised behind the box (inner side visible, gold edging)
    ic.solid(poly([(36, 108), (60, 26), (226, 26), (210, 108)]), ic.lin([(0, "#7a0e08"), (1, "#3a0402")], 0, 26, 0, 108), "#1a0200", 1.4)
    ic.path(poly([(48, 100), (66, 36), (218, 36), (204, 100)]), fill="none", stroke="#e8c45a", sw=1.6)
    ic.path(poly([(52, 96), (68, 40), (214, 40), (200, 96)]), fill=ic.lin([(0, "#f6e8c0"), (1, "#c8b07a")], 0, 40, 0, 96))
    # box: top opening with rows of tile tops, then the lacquer front
    ic.solid(poly([(22, 112), (226, 112), (238, 140), (14, 140)]), "#2a0402", "#1a0200", 1.3)
    for row, (y, hh) in enumerate(((114, 11), (126, 12))):
        n = 12
        for k in range(n):
            x0 = 24 - row * 5 + k * (200 + row * 10) / n
            ww = (200 + row * 10) / n - 2
            ic.solid(rrect(x0, y, ww, hh, 1.5), ic.lin([(0, "#fffcf2"), (0.55, "#e8dcc0"), (0.56, "#3ab86a"), (1, "#0e5a2a")], 0, y, 0, y + hh),
                     "#3a2e18", 0.7)
    ic.solid(rrect(14, 140, 224, 76, 4), lac(140, 216), "#1a0200", 1.5)
    ic.path("M18 141.8H234", stroke="#ffb0a0", sw=1.3, op=0.7)
    # gold corner fittings and the clasp
    gold = ic.lin([(0, "#fff0a8"), (0.5, "#d8b040"), (1, "#6a4a0a")], 0, 140, 0, 216)
    for x, sx in ((14, 1), (238, -1)):
        for y, sy in ((140, 1), (216, -1)):
            ic.solid(poly([(x, y), (x + sx * 20, y), (x + sx * 20, y + sy * 6), (x + sx * 6, y + sy * 6), (x + sx * 6, y + sy * 20), (x, y + sy * 20)]),
                     gold, "#3a2a02", 0.9)
    ic.solid(rrect(112, 138, 32, 30, 4), gold, "#3a2a02", 1.1)
    ic.path(circle(128, 156, 4), fill="#5a3a02")
    # one tile leaning against the right side
    with ic.group(transform="rotate(14 214 200)"):
        tile(ic, 196, 140, 38, 52, 8, ("d", 3))
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
