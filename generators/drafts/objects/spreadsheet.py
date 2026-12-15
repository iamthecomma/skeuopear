"""Spreadsheet files (ODS, XLSX, CSV …): three different objects.
a  Printed sheet — a page printed with a ruled grid of figures, a selected cell and a small bar chart; the type on a green band.
b  Ledger — an open clothbound account book, red and blue ruled columns of figures, the type on a tag at the ribbon.
c  Chart blocks — painted wooden blocks standing as a bar chart on a green gridded cutting mat, the type on a brass plate.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, f, shade, mix
from .kit2 import snap
from . import doc as D

TITLES = {"a": "Printed sheet", "b": "Ledger", "c": "Chart blocks"}
GREEN = "#2f8a4c"
LABEL = "ODS"


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    ic.path(rrect(60, 32, 84, 7, 2), fill="#2a2a33")
    ic.path(rrect(60, 43, 56, 3, 1.5), fill="#8a8a94")
    x0, y0, rows, rh = 60, 54, 9, 11
    cols = [60, 76, 107, 138, 169, 196]
    # header row + row-number column, then zebra rows
    ic.path(f"M{x0} {y0}H196V{y0 + rh}H{x0}Z", fill="#d6e8d8")
    for r in range(1, rows):
        ic.path(f"M{x0} {y0 + r * rh}H196V{y0 + (r + 1) * rh}H{x0}Z", fill="#ffffff" if r % 2 else "#eef6ef")
    ic.path(f"M{x0} {y0}H76V{y0 + rows * rh}H{x0}Z", fill="#d6e8d8")
    for r in range(rows + 1):
        ic.path(f"M{x0} {y0 + r * rh}H196", stroke="#a9bfac", sw=0.9)
    for c in cols:
        ic.path(f"M{c} {y0}V{y0 + rows * rh}", stroke="#a9bfac", sw=0.9)
    # figures, right-aligned in each cell
    widths = (14, 20, 10, 17, 22, 12, 18, 15)
    for r in range(1, rows):
        ic.path(rrect(64, y0 + r * rh + 4.2, 7, 2.6, 1.3), fill="#6c7a6e")
        for k in range(4):
            w = widths[(r * 3 + k) % len(widths)]
            ic.path(rrect(cols[k + 2] - 4 - w, y0 + r * rh + 4.2, w, 2.6, 1.3), fill="#3a3d44" if r != rows - 1 else "#1b5e33")
    # the selected cell
    sx, sy = cols[3], y0 + 5 * rh
    ic.path(f"M{sx} {sy}H{cols[4]}V{sy + rh}H{sx}Z", fill="none", stroke=GREEN, sw=2.4)
    ic.path(f"M{cols[4] - 2.5} {sy + rh - 2.5}h5v5h-5Z", fill=GREEN)
    # a small bar chart under the grid
    base = 186
    ic.path(f"M62 {base}H194", stroke="#8a8f96", sw=1)
    for k, (h, col) in enumerate(zip((14, 22, 18, 28, 24), ("#e0a03a", "#3f9a5c", "#3a7fc8", "#3f9a5c", "#c8503a"))):
        x = 70 + k * 25
        ic.solid(rrect(x, base - h, 15, h, 1), ic.lin([(0, shade(col, 0.25)), (1, shade(col, -0.15))], x, 0, x + 15, 0), shade(col, -0.5), 0.6)
    D.foot_label(ic, LABEL, GREEN, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 214, 106, 8, 0.5)
    # cloth cover (dark green) with oxblood leather corners and spine
    cover = "M16 76Q16 66 26 66H230Q240 66 240 76V196Q240 206 230 206H26Q16 206 16 196Z"
    ic.solid(cover, ic.lin([(0, "#2f5e44"), (1, "#1b3a29")], 0, 66, 0, 206), "#0d1f15", 1.4)
    for (x, y, dx, dy) in ((16, 206, 1, -1), (240, 206, -1, -1), (16, 66, 1, 1), (240, 66, -1, 1)):
        ic.solid(poly([(x, y), (x + dx * 28, y), (x, y + dy * 28)]), ic.lin([(0, "#8a2c22"), (1, "#5a140e")], x, y, x + dx * 28, y), "#2a0604", 0.8)
    ic.solid("M118 64H138V208H118Z", ic.lin([(0, "#5a140e"), (0.5, "#8e3428"), (1, "#5a140e")], 118, 0, 138, 0), "#2a0604", 1)
    # IC2 (2026-11-25, "Liked B, needs to be improved and saved"): the page block = ONE filled band (were 4 thin curved
    # hairlines, guide Q4), the outer page edges plumb (they leaned ~2°: stair-steps, Q5)
    ic.path("M28 198Q76 190 126 200H130Q180 190 228 198V190Q180 182 130 192H126Q76 182 28 190Z",
            fill=ic.lin([(0, "#efe6cc"), (1, "#b8ab88")], 0, 186, 0, 200))
    left = "M32 188Q76 180 126 190V62Q78 52 32 60Z"
    right = "M130 190Q180 180 224 188V60Q178 52 130 62Z"
    ic.solid(left, ic.lin([(0, "#fffaf0"), (0.8, "#f6eed8"), (1, "#d8ccab")], 34, 0, 126, 0), "#6f6448", 1.0)
    ic.solid(right, ic.lin([(0, "#d8ccab"), (0.2, "#f6eed8"), (1, "#fffaf0")], 130, 0, 226, 0), "#6f6448", 1.0)
    # blue rules across, double red money columns down, figures between them
    for side, (xa, xb) in enumerate(((38, 124), (132, 220))):
        for i in range(13):
            y = 72 + i * 8.8
            ic.path(f"M{xa} {f(snap(y) + 0.5)}H{xb}", stroke="#9cb6d8", sw=1.0)
        for cx in ((84, 104) if side == 0 else (176, 198)):
            ic.path(f"M{cx + 0.5} 66V186M{cx + 4.5} 66V186", stroke="#d0504a", sw=1.0)
        for i in range(12):
            y = 74 + i * 8.8
            ic.path(rrect(xa + 3, y, 28 + (i * 7) % 14, 2.4, 1.2), fill="#4a4a58")
            nx = (88 if side == 0 else 180)
            w = 8 + (i * 5) % 9
            ic.path(rrect(nx + 13 - w, y, w, 2.4, 1.2), fill="#2a3a6a" if i % 4 else "#b0302a")
            if i % 3 == 0:
                w2 = 6 + (i * 3) % 7
                ic.path(rrect((108 if side == 0 else 202) + 13 - w2, y, w2, 2.4, 1.2), fill="#2a3a6a")
    ic.path("M128 62V190", stroke="#9a8d6a", sw=1.4)
    # ribbon from the gutter down over the page block, a tag on it
    ic.solid("M124 188L131 188L133 220L127.5 214L122 220Z", ic.lin([(0, "#d0403a"), (1, "#8a1a14")], 122, 0, 133, 0), "#3a0604", 0.7)
    D.tag(ic, 182, 220, 86, 36, LABEL, angle=-18, string="M131 214Q136 222 141 222")   # lies on the page at a swing (XI2)
    return ic.svg()


def _block(ic: Icon, x, base, w, h, col, dx=12, dy=9):
    rim = shade(col, -0.55)
    ic.solid(poly([(x + w, base), (x + w + dx, base - dy), (x + w + dx, base - dy - h), (x + w, base - h)]),
             ic.lin([(0, shade(col, -0.25)), (1, shade(col, -0.45))], x + w, 0, x + w + dx, 0), rim, 0.8)
    ic.solid(poly([(x, base - h), (x + dx, base - h - dy), (x + w + dx, base - h - dy), (x + w, base - h)]),
             ic.lin([(0, shade(col, 0.45)), (1, shade(col, 0.2))], 0, base - h - dy, 0, base - h), rim, 0.8)
    ic.solid(f"M{f(x)} {f(base)}V{f(base - h)}H{f(x + w)}V{f(base)}Z",
             ic.lin([(0, shade(col, 0.18)), (0.5, col), (1, shade(col, -0.12))], x, 0, x + w, 0), rim, 0.8)
    ic.path(f"M{f(x + 1)} {f(base - h + 1)}H{f(x + w - 1)}", stroke="#fff", sw=1, op=0.55)
    # wood grain on the painted face: two faint repeated lines
    for k in range(int(h // 14)):
        y = base - 7 - k * 14
        ic.path(f"M{f(x + 3)} {f(y)}Q{f(x + w / 2)} {f(y - 2)} {f(x + w - 3)} {f(y)}", stroke=shade(col, -0.2), sw=0.8)


def c() -> str:
    ic = Icon()
    ic.contact(128, 222, 108, 8, 0.5)
    # the cutting mat: top face (a parallelogram), its front edge, the grid printed on it
    top = poly([(16, 200), (204, 200), (240, 150), (52, 150)])
    ic.solid(f"M16 200H204V210H16Z", ic.lin([(0, "#1f5a3a"), (1, "#123a24")], 0, 200, 0, 210), "#081a10", 1)
    ic.solid(f"M204 200L240 150V160L204 210Z", "#16452c", "#081a10", 1)
    ic.solid(top, ic.lin([(0, "#3f8a5e"), (1, "#2c6e48")], 0, 150, 0, 200), "#081a10", 1.2)
    for k in range(1, 5):
        t = k / 5
        ic.path(f"M{f(16 + 36 * t)} {f(200 - 50 * t)}H{f(204 + 36 * t)}", stroke="#8fd0a8", sw=0.8, op=0.7)
    for k in range(1, 10):
        x = 16 + k * 18.8
        ic.path(f"M{f(x)} 200L{f(x + 36)} 150", stroke="#8fd0a8", sw=0.8, op=0.7)
    ic.path("M17.5 199H203", stroke="#c8f0d8", sw=1, op=0.5)
    # the blocks, a rising bar chart (drawn left to right)
    for x, h, col in ((40, 44, "#c8453a"), (78, 78, "#e39a2e"), (116, 60, "#3a78c8"), (154, 112, "#3f9a5c")):
        _block(ic, x, 186, 28, h, col)
    D.plate(ic, 84, 228, 92, 22, LABEL, metal=("#fbe6a8", "#d6ac4a", "#8a6420"), ink="#3a2808", rim="#4a3208")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
