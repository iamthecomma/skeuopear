"""Menu category Languages: three different objects.
   (round 2, SKEUOPEAR SR4, 2026-12-01, the user: "Redo all three" — the open-book patch, the inscribed stone in three
   scripts and the thumb-index dictionary are rejected and kept in history; never reuse them.)
a  Patch — the embroidered merit-badge patch (catkit.py) with two speech bubbles, a Latin A in one and 文 in the other.
b  Flash cards — a fan of vocabulary cards on a chrome binder ring, the front one reading "hola" over "hello".
c  Talking parrot — a scarlet macaw on a wooden perch, a speech bubble saying "HOLA!": it learns words by repeating them.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, mix, f
from .shapes import ellipse
from . import catkit as K
from . import letters as L

TITLES = {"a": "Patch", "b": "Flash cards", "c": "Talking parrot"}
RIM = "#1a1410"


def a() -> str:
    return K.patch(Icon(), "#3a5a7a", "#d8b060", K.bubbles_two)


def b() -> str:
    ic = Icon()
    ic.contact(132, 226, 100, 8, 0.5)
    hx, hy = 62, 62
    # the cards behind, turned about the ring hole
    for ang, col in ((34, "#f0a8b8"), (17, "#a8d0f0")):
        with ic.group(transform=f"rotate({ang} {hx} {hy})"):
            ic.solid(rrect(40, 40, 184, 124, 10), ic.lin([(0, shade(col, 0.3)), (1, shade(col, -0.12))], 0, 40, 0, 164), RIM, 1.3)
            ic.path(circle(hx, hy, 8), fill="#2a2420")
    # the front card: ruled, the word and its translation
    ic.solid(rrect(40, 40, 184, 124, 10), ic.lin([(0, "#fffdf6"), (1, "#ece4d0")], 0, 40, 0, 164), RIM, 1.4)
    ic.path("M40 76H224", stroke="#d84a3a", sw=2.4)
    for y in (100, 124, 148):
        ic.path(f"M50 {y}H214", stroke="#a8c8e8", sw=1.6)
    ic.path(circle(hx, hy, 8), fill="#2a2420")
    ic.add(L.paths("hola", 140, 108, 34, "#1a2a5a", maxw=120))
    ic.add(L.paths("hello", 140, 140, 15, "#7a7468", maxw=80))
    # the binder ring through the holes
    ic.solid(ring(hx, hy - 8, 22, 15), ic.lin([(0, "#f4f6fa"), (0.5, "#a8acb4"), (1, "#4a4e56")], hx - 22, hy - 30, hx + 22, hy + 14), RIM, 1.2,
             extra=' fill-rule="evenodd"')
    ic.path(rrect(hx - 4, hy - 4, 8, 14, 3), fill=ic.lin([(0, "#e8eaf0"), (1, "#6a6e76")], hx - 4, 0, hx + 4, 0))
    return ic.svg()


def c() -> str:
    ic = Icon()
    lc = ' stroke-linecap="round" stroke-linejoin="round"'
    # perch
    ic.path("M84 176H244", stroke=RIM, sw=15, extra=lc)
    ic.path("M84 176H244", stroke="#8a5a2a", sw=11.6, extra=lc)
    ic.path("M88 172H240", stroke="#c89060", sw=3, extra=lc)
    # tail: long blue and red feathers hanging behind the perch
    ic.solid("M168 150L204 242H222L192 150Z", ic.lin([(0, "#c8221c"), (0.5, "#2a5ab8"), (1, "#1a3a8a")], 0, 150, 0, 244), RIM, 1.2)
    ic.solid("M178 150L222 236L234 228L194 150Z", ic.lin([(0, "#2a8ad8"), (1, "#1a3a8a")], 0, 146, 0, 236), RIM, 1.2)
    # body
    body = "M136 84C124 108 128 148 156 172C176 178 190 160 188 130C186 100 172 80 152 76Z"
    ic.solid(body, ic.rad([(0, "#ff6a4a"), (0.6, "#d8221a"), (1, "#7a0a06")], 144, 100, 90), RIM, 1.4)
    # wing: yellow coverts then blue flight feathers
    wing = "M160 104C182 108 194 132 192 160L198 196C182 186 166 164 160 140C156 126 154 112 160 104Z"
    ic.solid(wing, ic.lin([(0, "#f2c81a"), (0.4, "#3aa84a"), (0.6, "#2a8ad8"), (1, "#1a3a8a")], 160, 104, 196, 196), RIM, 1.2)
    for k in range(3):
        ic.path(f"M{168 + k * 8} {150 + k * 10}L{184 + k * 4} {186 + k * 4}", stroke="#0e2a6a", sw=2.4, extra=lc)
    # head, white face patch, eye
    ic.solid(circle(150, 70, 26), ic.rad([(0, "#ff7a5a"), (0.7, "#d8221a"), (1, "#8a0e08")], 142, 60, 30), RIM, 1.4)
    ic.solid(ellipse(140, 74, 13, 11), "#fff8f0", "#8a7a70", 0.8)
    ic.path(circle(143, 70, 4.6), fill="#f2c81a")
    ic.path(circle(143, 70, 2.6), fill="#0a0a0c")
    # beak: pale hooked upper, black lower
    ic.solid("M126 84C122 96 126 104 134 106C138 100 136 92 134 86Z", "#2a2a2e", RIM, 1.1)
    ic.solid("M132 58C114 56 104 70 108 90C110 98 116 102 120 96C118 86 122 80 132 82Z",
             ic.lin([(0, "#fffaf0"), (0.6, "#d8d0c0"), (1, "#8a8070")], 104, 58, 132, 100), RIM, 1.2)
    # feet gripping the perch
    for x in (150, 168):
        ic.path(f"M{x - 6} 168Q{x} 178 {x + 6} 168", stroke=RIM, sw=7.6, extra=lc)
        ic.path(f"M{x - 6} 168Q{x} 178 {x + 6} 168", stroke="#8a8a92", sw=4.4, extra=lc)
    # the speech bubble
    bub = "M24 20H112Q124 20 124 32V62Q124 74 112 74H96L104 92L80 74H24Q12 74 12 62V32Q12 20 24 20Z"
    ic.solid(bub, ic.lin([(0, "#ffffff"), (1, "#e4e8ee")], 0, 20, 0, 92), "#2a2e36", 1.4)
    ic.add(L.paths("HOLA!", 68, 47, 26, "#c8221c", maxw=96))
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
