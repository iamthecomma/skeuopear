"""Drawings and diagrams (ODG, AI, VSD, DWG, STL …): three different objects.
a  Printed page — overlapping vector shapes, one curve with its handles, a dashed selection box; the type on a purple band.
b  Drafting table — graph paper with a pencilled design, a clear acrylic set square and a yellow pencil; the type in the title block.
c  Blueprint roll — a blueprint partly unrolled from its roll, a house plan in white lines; the type in its title block.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse
from . import doc as D
from . import letters as L
from .kit2 import snap

TITLES = {"a": "Printed page", "b": "Drafting table", "c": "Blueprint roll"}
PURPLE = "#7a4fc8"
LABEL = "ODG"


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    # shapes: a blue circle, an orange triangle over it, a green rounded square
    ic.solid(circle(98, 96, 34), ic.lin([(0, "#6aa8f0"), (1, "#2f6ab8")], 64, 62, 132, 130), "#183a6a", 1)
    ic.solid(poly([(132, 64), (178, 140), (90, 140)]), ic.lin([(0, "#f6b04a"), (1, "#d06a1a")], 0, 64, 0, 140), "#6a3204", 1)
    ic.solid(rrect(64, 128, 46, 46, 8), ic.lin([(0, "#6ccf8a"), (1, "#2f8a4c")], 64, 128, 110, 174), "#123a1e", 1)
    # a Bezier curve with its two handles
    ic.path("M118 182C130 146 176 150 190 120", stroke="#2a2a33", sw=2.4, extra=' stroke-linecap="round"')
    for (ax, ay, hx, hy) in ((118, 182, 130, 146), (190, 120, 176, 150)):
        ic.path(f"M{ax} {ay}L{hx} {hy}", stroke=PURPLE, sw=1.2)
        ic.path(circle(hx, hy, 3.6), fill="#fff", stroke=PURPLE, sw=1.4)
        ic.path(f"M{ax - 4} {ay - 4}h8v8h-8Z", fill=PURPLE)
    # dashed selection box round the triangle, square handles at its corners
    for x0, y0, x1, y1 in ((86, 60, 182, 60), (86, 144, 182, 144), (86, 60, 86, 144), (182, 60, 182, 144)):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) // 8)
        for k in range(n):
            if x0 == x1:
                ic.path(f"M{x0 - 0.7} {y0 + k * 8 + 1}h1.4v4h-1.4Z", fill=PURPLE)
            else:
                ic.path(f"M{x0 + k * 8 + 1} {y0 - 0.7}h4v1.4h-4Z", fill=PURPLE)
    for x, y in ((86, 60), (182, 60), (86, 144), (182, 144)):
        ic.path(f"M{x - 3.5} {y - 3.5}h7v7h-7Z", fill="#ffffff", stroke=PURPLE, sw=1.4)
    D.foot_label(ic, LABEL, PURPLE, box)
    return ic.svg()


def b() -> str:
    """IC2 (2026-11-25, "Loved B and C. check for edge problems in b"): the paper lies straight (it was turned 5°: stair-steps
    along every edge, guide Q5), the grid snapped to whole pixels, the set square's bevel is a 4-unit band (a line 2.5 units
    inside its rim made a double edge, Q1), the pencil's body is three hex facets (its thin diagonal highlight, Q4), the
    title block carries the type at cap 20 (was 16)."""
    ic = Icon()
    ic.contact(128, 234, 104, 8, 0.5)
    # graph paper, straight
    ic.solid(rrect(24, 26, 208, 204, 1.5), ic.lin([(0, "#fbfdff"), (1, "#e8eef4")], 0, 26, 0, 230), "#5a6878", 1.1)
    for k in range(1, 26):
        x = snap(24 + k * 8) + 0.5
        ic.path(f"M{f(x)} 27.5V228.5", stroke="#a8c8e8" if k % 5 else "#78a8d8", sw=0.8 if k % 5 else 1.2)
    for k in range(1, 26):
        y = snap(26 + k * 8) + 0.5
        ic.path(f"M25.5 {f(y)}H230.5", stroke="#a8c8e8" if k % 5 else "#78a8d8", sw=0.8 if k % 5 else 1.2)
    # pencilled design: a flanged part, its bore, the centre lines
    ic.path("M66 72H152V96H132V144H86V96H66Z", stroke="#3a3d44", sw=2.4, extra=' stroke-linejoin="round"')
    ic.path(circle(109, 120, 12), stroke="#3a3d44", sw=2.4)
    ic.path("M109 58V162M52 120H166", stroke="#3a3d44", sw=1.0, extra=' stroke-dasharray="8 3 2 3"')
    # title block in the corner
    ic.solid("M144 178H228V226H144Z", "#ffffff", "#3a3d44", 1.0)
    ic.path("M144 191H228M186 178V191", stroke="#3a3d44", sw=1.2)
    ic.add(L.label(LABEL, 186, 209, 20, "#2a2a33", 74))
    # the set square: clear green acrylic, its inner cut-out, a 4-unit bevel band catching the light
    sq = poly([(34, 216), (34, 92), (158, 216)]) + " " + poly([(54, 198), (54, 138), (114, 198)])
    ic.path(sq, fill="#5ac8a0", op=0.35, extra=' fill-rule="evenodd"')
    ic.path(poly([(36, 96), (40, 100), (40, 210), (36, 214)]), fill="#ffffff", op=0.45)
    ic.path(sq, fill="none", stroke="#1f6a50", sw=1.8, extra=' stroke-linejoin="round"')
    for k in range(1, 12):
        ic.path(f"M{34 + k * 10} 216v-{6 if k % 2 else 10}", stroke="#1f6a50", sw=1.2)
    # pencil lying across (clearly turned), hexagonal yellow body as three facets, wood cone and graphite tip
    with ic.group(transform="rotate(-38 160 150)"):
        ic.solid("M96 143H218V157H96Z", "#d89a12", "#4a3002", 1.1)
        ic.path("M96 143H218V147.6H96Z", fill="#ffe486")
        ic.path("M96 147.6H218V152.4H96Z", fill="#f2b81e")
        ic.path("M96 152.4H218V157H96Z", fill="#b07408")
        ic.solid("M218 142H232V158H218Z", ic.lin([(0, "#e8eaec"), (0.5, "#9aa0a6"), (1, "#5a6068")], 0, 142, 0, 158), "#2a2c30", 1.0)
        ic.solid("M232 142H246Q251 150 246 158H232Z", ic.lin([(0, "#f08a8a"), (1, "#b04040")], 0, 142, 0, 158), "#4a1010", 1.0)
        ic.solid("M96 143L74 150L96 157Z", ic.lin([(0, "#f2d6a8"), (1, "#c89a5a")], 0, 143, 0, 157), "#4a3002", 1.0)
        ic.path("M80 148.2L74 150L80 151.8Z", fill="#2a2a2e")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 106, 8, 0.55)
    blue = ic.lin([(0, "#2f6cc0"), (1, "#1a4a92")], 0, 60, 0, 226)
    # the unrolled sheet
    ic.solid("M26 62H230V226H26Z", blue, "#0b2148", 1.2)
    for k in range(1, 20):
        ic.path(f"M{snap(26 + k * 10.7) + 0.5:.1f} 63V225", stroke="#3f7cca", sw=1.0)
    # the plan: outer walls, rooms, a door swing, dimension line
    w = "#eaf4ff"
    # IC2 (2026-11-25, "Improve C and save"): walls thicker, door swing and window ≥ 2 units (thin curves flicker, guide
    # Q4), a staircase (repeated level treads = detail), the title block's type at cap 20 (was 13)
    ic.path("M44 92H184V196H44Z", stroke=w, sw=4.4)
    ic.path("M112 92V150M44 150H140M140 150V196", stroke=w, sw=2.6)
    ic.path("M112 150A24 24 0 0 1 136 174", stroke=w, sw=2.2)
    ic.path("M112 150H136", stroke=w, sw=1.2, op=0.6)
    ic.path(rrect(60, 126, 36, 9, 1.5), stroke=w, sw=2)
    ic.path("M150 98H176V144H150Z", stroke=w, sw=1.6)
    for k in range(1, 7):
        ic.path(f"M150 {98 + k * 6.6:.1f}H176", stroke=w, sw=1.2)
    ic.path("M163 140V104M158 109L163 103L168 109", stroke=w, sw=1.6, extra=' stroke-linejoin="round" stroke-linecap="round"')
    ic.path("M44 82H184M44 77V87M184 77V87", stroke=w, sw=1.2)
    ic.path("M196 92V196M191 92H201M191 196H201", stroke=w, sw=1.2)
    # title block
    ic.path("M140 202H226V226H140Z", fill="#163e7c", stroke=w, sw=1.6)
    ic.add(L.label(LABEL, 183, 214, 18, w, 72))
    # the roll at the top: a paper cylinder, its spiral end on the left
    ic.solid(rrect(18, 26, 222, 40, 20), ic.lin([(0, "#3a7ad0"), (0.35, "#8ab8f0"), (0.6, "#2f6cc0"), (1, "#123a78")], 0, 26, 0, 66),
             "#0b2148", 1.2)
    ic.path("M30 30H228", stroke="#d8e8ff", sw=1.2, op=0.6)
    ic.path(ellipse(38, 46, 12, 20), fill=ic.lin([(0, "#e8f2ff"), (1, "#9ab8e0")], 26, 26, 50, 66), stroke="#0b2148", sw=1.2)
    ic.path("M38 46m-3 0a3 3 0 1 1 6 0a5.5 6.5 0 1 1 -11 0a8 10 0 1 1 16 0", stroke="#2f6cc0", sw=2.4, extra=' stroke-linecap="round"')
    # a rubber band round the roll
    ic.path("M176 26V66", stroke="#2a1a12", sw=6)
    ic.path("M176 26V66", stroke="#b8643a", sw=3.6)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
