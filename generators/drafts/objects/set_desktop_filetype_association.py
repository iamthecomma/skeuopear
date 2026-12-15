"""Settings › File Associations (preferences-desktop-filetype-association): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a page chained to a small app square.
b  Coat check — a wooden hanger on a rail with a numbered brass tag, and its matching numbered ticket beside it.
c  Jigsaw pair — two chunky jigsaw pieces, one blue one orange, about to click together.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T
from .letters import paths as letter_paths

TITLES = {"a": "Tile", "b": "Coat check", "c": "Jigsaw pair"}


def a() -> str:
    return T.tile(Icon(), T.page_link)


def b() -> str:
    ic = Icon()
    ic.contact(128, 236, 100, 7, 0.5)
    # rail
    ic.solid(rrect(4, 22, 248, 12, 6), ic.lin([(0, "#ffffff"), (0.5, "#a8adb4"), (1, "#3a3d42")], 0, 22, 0, 34), "#14161a", 1.2)
    # hanger hook and wooden hanger
    ic.path("M128 34C128 22 140 18 146 26", stroke="#14161a", sw=6, extra=' stroke-linecap="round"')
    ic.path("M128 34C128 22 140 18 146 26", stroke="#c9ccd1", sw=3.6, extra=' stroke-linecap="round"')
    ic.path("M128 34V54", stroke="#14161a", sw=6)
    ic.path("M128 34V54", stroke="#c9ccd1", sw=3.6)
    ic.solid("M20 112C60 90 100 60 128 54C156 60 196 90 236 112C238 118 234 122 228 120C196 104 156 80 128 72C100 80 60 104 28 120C22 122 18 118 20 112Z",
             ic.lin([(0, "#e8b070"), (0.5, "#b07a40"), (1, "#6a4020")], 0, 54, 0, 122), "#2a1606", 1.3)
    ic.path("M30 112C64 94 100 70 128 62", stroke="#fff0d0", sw=1.6, op=0.7)
    # tag hanging from the hook on a string
    ic.path("M128 56C122 80 118 104 120 126", stroke="#6a4a2a", sw=2)
    ic.solid(circle(120, 162, 34), ic.lin([(0, "#fff0b0"), (0.4, "#d8a838"), (1, "#6a4a0a")], 86, 128, 154, 196), "#3a2a04", 1.4)
    ic.path(circle(120, 162, 28), stroke="#8a6410", sw=1.4)
    ic.solid(circle(120, 136, 5), "#2a1a04", "#2a1a04", 0.5)
    ic.add(letter_paths("42", 120, 166, 26, "#3a2a04"))
    # matching paper ticket lying at the bottom right
    with ic.group(transform="rotate(-12 200 200)"):
        ic.solid(f"M166 178H234V222H166V208A8 8 0 0 0 166 192Z", ic.lin([(0, "#f8e8a0"), (1, "#d8c070")], 0, 178, 0, 222), "#5a4a10", 1.2)
        ic.path("M180 182V218", stroke="#8a7a3a", sw=1.2, extra=' stroke-dasharray="3 3"')
        ic.add(letter_paths("42", 208, 200, 20, "#8a2a1e"))
    return ic.svg()


def _piece(ic, x, y, sz, col, tab_right=True, slot_left=False, rot=0):
    """A jigsaw piece: square with a round tab on its right side (and a slot on its left)."""
    r = sz * 0.18
    h = sz / 2
    d = f"M{f(x)} {f(y)}H{f(x + sz)}V{f(y + h - r * 0.9)}"
    if tab_right:
        d += f"A{f(r)} {f(r)} 0 1 1 {f(x + sz)} {f(y + h + r * 0.9)}"
    d += f"V{f(y + sz)}H{f(x)}V{f(y + h + r * 0.9)}"
    if slot_left:
        d += f"A{f(r)} {f(r)} 0 1 0 {f(x)} {f(y + h - r * 0.9)}"
    d += "Z"
    with ic.group(transform=f"rotate({rot} {f(x + h)} {f(y + h)})"):
        ic.path(d, fill="#000", op=0.3, extra=' transform="translate(3 5)"')
        ic.solid(d, ic.lin([(0, shade(col, 0.35)), (0.5, col), (1, shade(col, -0.45))], x, y, x + sz, y + sz), shade(col, -0.7), 1.4)
        ic.path(f"M{f(x + 4)} {f(y + 4)}H{f(x + sz - 6)}", stroke="#fff", sw=2, op=0.5)
        ic.path(f"M{f(x + 4)} {f(y + 6)}V{f(y + sz - 8)}", stroke="#fff", sw=1.4, op=0.35)


def c() -> str:
    ic = Icon()
    ic.contact(128, 214, 116, 8, 0.5)
    _piece(ic, 18, 72, 104, "#2f7ad8", tab_right=True, rot=-6)
    _piece(ic, 150, 84, 96, "#e8743a", tab_right=False, slot_left=True, rot=8)
    # a little gap arrow hint: two short motion lines
    for k in range(2):
        ic.path(f"M{140 - k * 4} {74 + k * 10}L{150 - k * 4} {80 + k * 10}", stroke="#c9ccd1", sw=2.4, op=0.7, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
