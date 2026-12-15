"""Favourites folder (KDE Places › Favorites, folder-favorites / bookmarks): three different objects.
a  Starred folder — the approved manila folder with a faceted gold-foil star sticker pressed on its front.
b  Bookmarked book — a linen-bound book lying closed, gilt frame on the cover, a satin ribbon marker hanging out.
c  Prize rosette — a pleated blue first-prize rosette with a gilt centre and two notched ribbon tails.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, polar, poly, f, shade
from . import folder, kit2

TITLES = {"a": "Starred folder", "b": "Bookmarked book", "c": "Prize rosette"}


def star(ic, cx, cy, ro, ri=None, rot=-90):
    """A faceted five-point star: each point split along its ridge into a lit and a shaded facet (gold foil)."""
    ri = ri or ro * 0.45
    outer = [polar(cx, cy, ro, rot + k * 72) for k in range(5)]
    inner = [polar(cx, cy, ri, rot + 36 + k * 72) for k in range(5)]
    pts = [p for pair in zip(outer, inner) for p in pair]
    ic.solid(poly(pts), "#e2b54e", "#4a3002", 1.2)
    for k in range(5):
        o = outer[k]; il = inner[k - 1]; ir = inner[k]
        lit = ("#fff3c4", "#f2d27a", "#c8962a", "#a87418", "#e8c060")[k]
        dk = ("#d8a838", "#b8861e", "#8a5e0e", "#7a5008", "#c89a30")[k]
        ic.path(poly([(cx, cy), il, o]), fill=lit)
        ic.path(poly([(cx, cy), o, ir]), fill=dk)


def shadow_star(ic, cx, cy, ro):
    pts = []
    for k in range(5):
        pts += [polar(cx, cy, ro, -90 + k * 72), polar(cx, cy, ro * 0.45, -54 + k * 72)]
    ic.path(poly(pts), fill="#5a3a08", op=0.3)


def a() -> str:
    ic = Icon()
    folder.manila_into(ic, False, front_extra=lambda ic, pts: (
        shadow_star(ic, 181, 166, 36), star(ic, 178, 162, 36)))
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 220, 108, 9, 0.6)
    # page block (visible at the right and bottom), then the cover
    ic.solid(rrect(40, 40, 188, 172, 6), ic.lin([(0, "#fbf6e8"), (1, "#d8ccb0")], 40, 0, 228, 0), "#5a4a2a", 1.2)
    for k in range(5):
        ic.path(f"M{224 - k * 2.2} 46V{206 - k * 0.5}", stroke="#c8bc9e", sw=0.8)
        ic.path(f"M46 {208 - k * 2}H{222 - k * 1.5}", stroke="#c8bc9e", sw=0.8)
    cloth = ic.lin([(0, "#3a6aa8"), (0.5, "#1e4680"), (1, "#0e2448")], 28, 28, 220, 208)
    ic.solid(rrect(28, 28, 190, 176, 6), cloth, "#060e1e", 1.5)
    # spine band on the left with raised cords
    ic.path(rrect(28, 28, 26, 176, 6), fill=ic.lin([(0, "#0e2448"), (0.5, "#2a5a98"), (1, "#0e2448")], 28, 0, 54, 0))
    for y in (60, 116, 172):
        ic.path(rrect(30, y, 22, 6, 3), fill="#3a6aa8")
        ic.path(f"M32 {y + 1}H50", stroke="#8ab0e0", sw=1, op=0.8)
    # linen texture: a few long opaque threads
    for k in range(6):
        ic.path(f"M60 {44 + k * 28}H212", stroke="#2a5490", sw=0.8)
    # gilt frame and a small gilt ornament on the cover
    ic.path(rrect(70, 48, 132, 136, 3), fill="none", stroke="#e8c45a", sw=2)
    ic.path(rrect(76, 54, 120, 124, 2), fill="none", stroke="#e8c45a", sw=0.9)
    ic.solid("M136 104L146 116L136 128L126 116Z", ic.lin([(0, "#fff0a8"), (1, "#b8860a")], 0, 104, 0, 128), "#4a3002", 0.9)
    for sx in (-1, 1):
        ic.path(f"M{136 + sx * 14} 116H{136 + sx * 34}", stroke="#e8c45a", sw=1.6, extra=' stroke-linecap="round"')
    ic.path("M34 30.4H212", stroke="#8ab0e0", sw=1.3, op=0.8)
    # ribbon marker: out of the top of the page block, folding over the cover and hanging past the bottom
    rib = ic.lin([(0, "#ff7a6a"), (0.5, "#c8141e"), (1, "#7a040a")], 166, 0, 184, 0)
    ic.solid("M166 22H184V30H166Z", rib, "#3a0204", 1)
    ic.solid("M166 30H184V226L175 216L166 226Z", rib, "#3a0204", 1.2)
    ic.path("M169 32V214", stroke="#ffc0b8", sw=1.2, op=0.7)
    ic.path("M166 34H184", stroke="#000", sw=3, op=0.18)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 70, 6, 0.5)
    cx, cy = 128, 94
    blue = "#1e5ab8"
    # ribbon tails, behind the rosette
    for rot, x in ((18, 106), (-18, 150)):
        with ic.group(transform=f"rotate({rot} {x} 120)"):
            ic.solid(f"M{x - 18} 120H{x + 18}V226L{x} 210L{x - 18} 226Z", ic.lin([(0, "#5a8ae0"), (0.5, blue), (1, "#0e2a68")], x - 18, 0, x + 18, 0),
                     "#061436", 1.3)
            ic.path(f"M{x - 13} 124V218", stroke="#a8c4f0", sw=1.2, op=0.7)
            ic.path(f"M{x + 10} 124V216", stroke="#e8c45a", sw=2)
    # pleated ring: alternating light/dark wedges with a scalloped outer edge
    n = 24
    for k in range(n):
        a0, a1 = k * 360 / n, (k + 1) * 360 / n
        p0 = polar(cx, cy, 46, a0); p1 = polar(cx, cy, 46, a1)
        o0 = polar(cx, cy, 78, a0 + 2); o1 = polar(cx, cy, 78, a1 - 2); om = polar(cx, cy, 84, (a0 + a1) / 2)
        col = "#4a82e0" if k % 2 else "#16449a"
        ic.path(f"M{f(p0[0])} {f(p0[1])}L{f(o0[0])} {f(o0[1])}Q{f(om[0])} {f(om[1])} {f(o1[0])} {f(o1[1])}L{f(p1[0])} {f(p1[1])}Z",
                fill=col, stroke="#061436", sw=1)
    # inner ring of white satin
    for k in range(18):
        a0, a1 = k * 20, (k + 1) * 20
        p0 = polar(cx, cy, 33, a0); p1 = polar(cx, cy, 33, a1); o0 = polar(cx, cy, 50, a0); o1 = polar(cx, cy, 50, a1)
        ic.path(poly([p0, o0, o1, p1]), fill="#ffffff" if k % 2 else "#d8dce6", stroke="#5a6070", sw=0.7)
    # gilt centre button
    ic.solid(circle(cx, cy, 33), ic.rad([(0, "#fff6c8"), (0.5, "#e2b54e"), (1, "#8a5e0e")], cx - 10, cy - 12, 40), "#4a3002", 1.3)
    kit2.crescent(ic, cx, cy, 28, 3.6, 140, 310, "#fff0b0", 0.75)     # the button's bevel light: filled, tapering (was a 1.2 ring)
    ic.path(circle(cx, cy, 23), fill="none", stroke="#a87418", sw=1.4)
    ic.path(f"M{cx - 19} {cy - 12}A22 22 0 0 1 {cx + 5} {cy - 22}", stroke="#fff", sw=2, op=0.6, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
