"""Databases (ODB, SQLite, Access …): three different objects.
a  Printed page — a schema printout: two tables with key fields, joined by a one-to-many line; the type on a plum band.
b  Data drum — three stacked steel platters with coloured bands, the classic database cylinder made solid; the type on a plate.
c  Filing cabinet — a three-drawer steel cabinet, the top drawer pulled out on its folders, the type in its label holder.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse
from . import doc as D
from . import letters as L

TITLES = {"a": "Printed page", "b": "Data drum", "c": "Filing cabinet"}
PLUM = "#8a3a6a"
LABEL = "ODB"


def key(ic: Icon, x, y, s, col):
    ic.path(circle(x + 2.6 * s, y, 2.6 * s) + " " + circle(x + 2.6 * s, y, 1.1 * s), fill=col, extra=' fill-rule="evenodd"')
    ic.path(f"M{f(x + 5 * s)} {f(y - 0.8 * s)}h{f(6 * s)}v{f(3 * s)}h{f(-1.4 * s)}v{f(-1.4 * s)}h{f(-1.4 * s)}v{f(1.4 * s)}"
            f"h{f(-1.4 * s)}v{f(-1.4 * s)}h{f(-1.8 * s)}Z", fill=col)


def table(ic: Icon, x, y, w, rows, head):
    h = 12 + rows * 10
    ic.solid(rrect(x, y, w, h, 3), "#ffffff", "#5a4a58", 0.9)
    ic.path(f"M{x} {y + 3}a3 3 0 0 1 3 -3h{w - 6}a3 3 0 0 1 3 3v9h-{w}Z", fill=head)
    ic.path(rrect(x + 8, y + 4.6, w * 0.45, 3, 1.5), fill="#ffffff")
    for r in range(rows):
        yy = y + 12 + r * 10
        if r:
            ic.path(f"M{x + 2} {yy}H{x + w - 2}", stroke="#d8d0d6", sw=0.8)
        if r == 0:
            key(ic, x + 5, yy + 5, 1, "#c89a1a")
        ic.path(rrect(x + 18, yy + 3.8, w * (0.5 if r % 2 else 0.38), 2.6, 1.3), fill="#4a4a55")
        ic.path(rrect(x + w - 22, yy + 3.8, 14, 2.6, 1.3), fill="#9a9aa4")
    return h


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    ic.path(rrect(60, 32, 76, 7, 2), fill="#2a2a33")
    h1 = table(ic, 60, 50, 74, 6, PLUM)
    h2 = table(ic, 120, 112, 76, 5, "#3a6fb0")
    # one-to-many: from the first table's key down and across to the second table, crow's foot at the end
    ic.path("M97 112V140H120", stroke="#3a3a44", sw=1.6)
    ic.path("M94 116H100", stroke="#3a3a44", sw=1.6)
    ic.path("M112 134L120 140L112 146M112 140H120", stroke="#3a3a44", sw=1.6, extra=' stroke-linejoin="round"')
    D.lines(ic, 60, 176, 50, 2, 8, short=0)
    D.foot_label(ic, LABEL, PLUM, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    cx, rx, ry = 128, 86, 24
    ic.contact(cx, 226, 100, 9, 0.55)
    steel = ic.lin([(0, "#5a6068"), (0.18, "#c8ced6"), (0.4, "#f4f6f8"), (0.7, "#9aa1a9"), (1, "#3a3e44")], cx - rx, 0, cx + rx, 0)
    bands = ("#3a78c8", "#3f9a5c", PLUM)
    tops = (60, 112, 164)
    for i, top in enumerate(reversed(tops)):          # bottom platter first
        k = 2 - i
        hgt = 44
        body = f"M{cx - rx} {top}V{top + hgt}A{rx} {ry} 0 0 0 {cx + rx} {top + hgt}V{top}Z"
        ic.solid(body, steel, "#16181b", 1.3)
        # a coloured band round the platter
        bt = top + 14
        band = f"M{cx - rx} {bt}V{bt + 12}A{rx} {ry} 0 0 0 {cx + rx} {bt + 12}V{bt}A{rx} {ry} 0 0 1 {cx - rx} {bt}Z"
        col = bands[k]
        ic.path(band, fill=ic.lin([(0, shade(col, -0.4)), (0.4, shade(col, 0.25)), (1, shade(col, -0.5))], cx - rx, 0, cx + rx, 0))
        ic.path(f"M{cx - rx} {bt}A{rx} {ry} 0 0 0 {cx + rx} {bt}", stroke="#fff", sw=1, op=0.35)
        ic.path(ellipse(cx, top, rx, ry), fill=ic.lin([(0, "#ffffff"), (0.6, "#d8dde2"), (1, "#aab1b8")], 0, top - ry, 0, top + ry),
                stroke="#16181b", sw=2.2)
        ic.path(ellipse(cx, top, rx - 14, ry - 5), fill="none", stroke="#9aa1a9", sw=1)
        ic.path(f"M{cx - rx + 10} {top - 4}A{rx} {ry} 0 0 1 {cx + 20} {top - ry + 1}", stroke="#fff", sw=2.4, op=0.55, extra=' stroke-linecap="round"')   # XI2: ≥ 2.4 (Q4)
    D.plate(ic, cx, 196, 80, 22, LABEL)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 240, 82, 7, 0.55)
    body = ic.lin([(0, "#8a9a7a"), (0.5, "#6e7e60"), (1, "#4a5840")], 54, 0, 202, 0)
    rim = "#1e2618"
    # cabinet body and its side (seen a little from the right)
    ic.solid("M198 34L222 24V226L198 238Z", ic.lin([(0, "#4a5840"), (1, "#323d2a")], 198, 0, 222, 0), rim, 1.2)
    ic.solid("M54 34L78 24H222L198 34Z", "#9aaa88", rim, 1.2)
    ic.solid(rrect(54, 34, 144, 204, 3), body, rim, 1.3)
    # lower two drawers (closed)
    for y in (106, 172):
        ic.solid(rrect(62, y, 128, 60, 3), ic.lin([(0, "#7e8e6e"), (1, "#5e6e52")], 0, y, 0, y + 60), rim, 1)
        ic.path(f"M64 {y + 1.3}H188", stroke="#c8d8b8", sw=1, op=0.6)
        ic.solid(rrect(100, y + 30, 52, 10, 5), ic.lin([(0, "#f4f6f8"), (1, "#7a8088")], 0, y + 30, 0, y + 40), "#2a2e34", 0.9)
        ic.solid(rrect(110, y + 10, 32, 14, 1.5), ic.lin([(0, "#e8d08a"), (1, "#a8862a")], 0, y + 10, 0, y + 24), "#4a3a0a", 0.8)
        ic.path(rrect(113, y + 12.5, 26, 9, 1), fill="#f8f4e8")
    # top drawer pulled out towards us: its sides, the folders inside, its front lower and wider
    ic.solid("M62 40H190V96H62Z", "#2a3324", rim, 0.8)
    ic.solid("M48 70L62 44H190L204 70Z", ic.lin([(0, "#3a4532"), (1, "#56664a")], 0, 44, 0, 70), rim, 1)
    for k in range(7):
        x = 66 + k * 17
        col = ("#e8c878", "#d8b860", "#f0d48a")[k % 3]
        ic.solid(f"M{x} 70L{x + 4} {50 - (k % 2) * 4}H{x + 26}L{x + 30} 70Z", ic.lin([(0, shade(col, 0.2)), (1, shade(col, -0.15))], 0, 46, 0, 70),
                 "#5a4a1a", 0.8)
        if k % 2:
            ic.solid(rrect(x + 8, 42 - (k % 2) * 4 + 4, 12, 6, 1), "#f4f0e0", "#5a4a1a", 0.6)
    ic.solid(rrect(46, 70, 160, 58, 3), ic.lin([(0, "#8e9e7e"), (1, "#66765a")], 0, 70, 0, 128), rim, 1.3)
    ic.path("M49 71.4H203", stroke="#d8e8c8", sw=1.2, op=0.7)
    ic.solid(rrect(102, 106, 48, 11, 5.5), ic.lin([(0, "#f4f6f8"), (1, "#7a8088")], 0, 106, 0, 117), "#2a2e34", 0.9)
    ic.solid(rrect(94, 78, 64, 24, 2), ic.lin([(0, "#f0d890"), (1, "#a8862a")], 0, 78, 0, 102), "#4a3a0a", 0.9)
    ic.path(rrect(98, 81.5, 56, 17, 1), fill="#fbf8ee")
    ic.add(L.label(LABEL, 126, 90, 11, "#2a2a33", 48))
    ic.path("M46 128H206", stroke="#000", sw=3, op=0.18)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
