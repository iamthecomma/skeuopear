"""Settings › About this System (ktip, "tip of the day"): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a light bulb.
b  Fortune cookie — a golden folded cookie broken open, its paper slip with a printed line sticking out.
c  Pinned note — a yellow sticky note curling at the corner, held by a red thumbtack, with a few handwritten lines.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Fortune cookie", "c": "Pinned note"}


def a() -> str:
    return T.tile(Icon(), T.bulb)


def b() -> str:
    ic = Icon()
    ic.contact(128, 196, 104, 9, 0.55)
    # one cookie: two plump lobes folded over a crease, the slip coming out of the fold
    cookie = "M22 150C18 92 80 52 128 96C176 52 238 92 234 150C206 172 162 170 128 152C94 170 50 172 22 150Z"
    ic.solid(cookie, "#b8742a", "#3a1e06", 1.6)
    ic.path("M22 150C18 92 80 52 128 96C120 120 122 140 128 152C94 170 50 172 22 150Z",
            fill=ic.rad([(0, "#fff0c0"), (0.45, "#f0bc68"), (1, "#b06a24")], 64, 96, 110))
    ic.path("M234 150C238 92 176 52 128 96C136 120 134 140 128 152C162 170 206 172 234 150Z",
            fill=ic.rad([(0, "#f8d898"), (0.5, "#d89448"), (1, "#8a4c16")], 186, 104, 110))
    # the crease: a dark fold line with a lit lip
    ic.path("M128 96C120 120 122 140 128 152", stroke="#5a2e08", sw=4, extra=' stroke-linecap="round"')
    ic.path("M124 104C118 124 120 140 124 150", stroke="#ffe4a8", sw=1.6, op=0.8)
    # slip: out of the fold, down and right
    with ic.group(transform="rotate(14 128 150)"):
        ic.solid(rrect(124, 144, 112, 24, 2), ic.lin([(0, "#ffffff"), (1, "#e4ddd0")], 0, 144, 0, 168), "#5a5048", 1.1)
        for k, (x, w) in enumerate(((140, 36), (182, 26), (214, 12))):
            ic.path(rrect(x, 153, w, 5, 2.5), fill="#c8382a" if k == 2 else "#4a4d54")
    # toasted speckles and highlights
    for (x, y) in ((54, 120), (76, 98), (70, 146), (184, 100), (206, 128), (170, 140)):
        ic.path(circle(x, y, 2.4), fill="#9a5a1e", op=0.8)
    ic.path("M34 126C42 96 70 78 98 80", stroke="#fff8e0", sw=3.4, op=0.75, extra=' stroke-linecap="round"')
    ic.path("M160 80C186 74 210 88 220 108", stroke="#fff8e0", sw=2.4, op=0.5, extra=' stroke-linecap="round"')
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 96, 7, 0.5)
    # the note: a square with its bottom-right corner curling up
    note = "M36 40H220V180C212 200 200 214 176 222H36Z"
    ic.solid(note, ic.lin([(0, "#fff6a0"), (0.6, "#f8e060"), (1, "#e0c030")], 0, 40, 0, 222), "#5a4a08", 1.3)
    ic.path("M36 40H220V70H36Z", fill="#e8cc38", op=0.5)
    curl = "M220 180C212 200 200 214 176 222C186 206 192 196 220 180Z"
    ic.solid(curl, ic.lin([(0, "#fff8c8"), (1, "#c8a820")], 176, 222, 220, 180), "#5a4a08", 1.1)
    ic.path("M176 222C190 206 200 196 220 180", stroke="#000", sw=6, op=0.12)
    # handwriting: wavy ink lines
    for k, w in enumerate((140, 120, 150, 90)):
        y = 98 + k * 26
        d = f"M56 {y}" + "".join(f"Q{56 + j * 12 + 6} {y - 7 if j % 2 else y + 3} {56 + (j + 1) * 12} {y}" for j in range(int(w / 12)))
        ic.path(d, stroke="#2a4ab8", sw=3, extra=' stroke-linecap="round" stroke-linejoin="round"')
    ic.path("M50 196L64 188L84 200", stroke="#c8382a", sw=3.4, extra=' stroke-linecap="round" stroke-linejoin="round"')
    # thumbtack
    ic.path(ellipse(134, 56, 16, 5), fill="#000", op=0.25)
    ic.solid(ellipse(128, 44, 20, 8), ic.lin([(0, "#ff8a78"), (1, "#8a1008")], 0, 36, 0, 52), "#2a0402", 1.2)
    ic.solid("M116 44C116 30 120 20 128 20C136 20 140 30 140 44Z", ic.lin([(0, "#ff9a88"), (0.4, "#e0281e"), (1, "#6a0804")], 116, 0, 140, 0), "#2a0402", 1.2)
    ic.solid(ellipse(128, 22, 14, 6), ic.rad([(0, "#ffd0c8"), (1, "#c0201a")], 124, 19, 12), "#2a0402", 1.1)
    ic.path(ellipse(124, 21, 5, 2), fill="#fff", op=0.8)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
