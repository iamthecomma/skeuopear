"""Settings › Application Style (preferences-desktop-theme-applications): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a little window of widgets: a button, a check box, a slider.
b  Button card — a haberdasher's cream card with six different buttons sewn on (horn, brass, pearl, wood toggle …).
c  Tie rack — a walnut hanger bar on its hook with five neckties hanging from it, each a different pattern.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Button card", "c": "Tie rack"}


def a() -> str:
    return T.tile(Icon(), T.window_widgets)


def b() -> str:
    ic = Icon()
    ic.contact(128, 218, 108, 10, 0.5)
    with ic.group(transform="rotate(-6 128 128)"):
        ic.solid(rrect(26, 40, 204, 172, 8), ic.lin([(0, "#fbf6e8"), (1, "#e0d6bc")], 0, 40, 0, 212), "#4a3e28", 1.4)
        ic.path("M34 41.5H222", stroke="#fff", sw=1.4)
        # a printed border line and two hanging holes
        ic.path(rrect(36, 50, 184, 152, 4), stroke="#b84a3a", sw=1.6)
        for x in (110, 146):
            ic.path(circle(x, 60, 4), fill="#4a3e28")
        cells = ((70, 98), (128, 98), (186, 98), (70, 160), (128, 160), (186, 160))
        # 1 red four-hole
        x, y = cells[0]
        ic.solid(circle(x, y, 22), ic.rad([(0, "#ff7a6a"), (1, "#a8201a")], x - 6, y - 8, 26), "#3a0a08", 1.2)
        ic.path(ring(x, y, 16, 14), fill="#7a1410", extra=' fill-rule="evenodd"')
        for dx, dy in ((-5, -5), (5, -5), (-5, 5), (5, 5)):
            ic.path(circle(x + dx, y + dy, 2.4), fill="#3a0a08")
        ic.path(f"M{x - 5} {y - 5}L{x + 5} {y + 5}M{x + 5} {y - 5}L{x - 5} {y + 5}", stroke="#f4ecd8", sw=1.6)
        # 2 brass shank button with a star
        x, y = cells[1]
        ic.solid(circle(x, y, 20), ic.rad([(0, "#fff0b0"), (0.5, "#d8a838"), (1, "#7a5410")], x - 6, y - 8, 24), "#3a2804", 1.2)
        ic.path(T._star4(x, y, 11, 0.4), fill="#a07818")
        ic.path(ring(x, y, 16, 15), fill="#a07818", extra=' fill-rule="evenodd"')
        # 3 mother-of-pearl
        x, y = cells[2]
        ic.solid(circle(x, y, 20), ic.rad([(0, "#ffffff"), (0.4, "#e8eef4"), (0.7, "#f4e4f0"), (1, "#a8b8c8")], x - 6, y - 6, 24), "#3a4048", 1.2)
        for dx in (-4, 4):
            ic.path(circle(x + dx, y, 2.4), fill="#5a6470")
        ic.path(f"M{x - 4} {y}H{x + 4}", stroke="#2a2c30", sw=1.6)
        # 4 wooden toggle with a loop
        x, y = cells[3]
        ic.path(f"M{x} {y - 6}C{x - 14} {y - 30} {x + 14} {y - 30} {x} {y - 6}", stroke="#5a3a1a", sw=2.4)
        ic.solid(rrect(x - 26, y - 7, 52, 14, 7), ic.lin([(0, "#d89a5a"), (0.5, "#9a5a24"), (1, "#5a3010")], 0, y - 7, 0, y + 7), "#2a1406", 1.2)
        for dx in (-12, 0, 12):
            ic.path(f"M{x + dx} {y - 6}V{y + 6}", stroke="#5a3010", sw=1, op=0.6)
        # 5 navy square
        x, y = cells[4]
        ic.solid(rrect(x - 18, y - 18, 36, 36, 8), ic.lin([(0, "#4a6ab8"), (1, "#14285a")], x - 18, y - 18, x + 18, y + 18), "#060c20", 1.2)
        for dx, dy in ((-5, -5), (5, -5), (-5, 5), (5, 5)):
            ic.path(circle(x + dx, y + dy, 2.2), fill="#060c20")
        ic.path(f"M{x - 5} {y - 5}H{x + 5}M{x - 5} {y + 5}H{x + 5}", stroke="#f4ecd8", sw=1.6)
        # 6 green two-hole, slightly smaller
        x, y = cells[5]
        ic.solid(circle(x, y, 17), ic.rad([(0, "#8ad88a"), (1, "#1e6a2a")], x - 5, y - 6, 20), "#08200c", 1.2)
        for dx in (-4, 4):
            ic.path(circle(x + dx, y, 2.4), fill="#08200c")
        ic.path(f"M{x - 4} {y}H{x + 4}", stroke="#f4ecd8", sw=1.6)
        # a needle still threaded, lying at the foot
        ic.solid(poly([(60, 198), (196, 186), (196, 189), (60, 199.5)]), "#d8dce2", "#3a3e44", 0.8)
        ic.path("M196 187C214 186 222 196 210 204C200 210 186 206 176 200", stroke="#c83a2a", sw=1.8)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 96, 7, 0.45)
    # hook and bar
    ic.path("M128 52V30C128 18 144 18 144 28", stroke="#2a2c30", sw=6.4, extra=' stroke-linecap="round"')
    ic.path("M128 52V30C128 18 144 18 144 28", stroke="#c8ccd2", sw=4, extra=' stroke-linecap="round"')
    ic.solid(rrect(20, 50, 216, 18, 9), ic.lin([(0, "#c08050"), (0.5, "#7a4420"), (1, "#3a1e0a")], 0, 50, 0, 68), "#1a0c04", 1.4)
    ic.path("M30 52H226", stroke="#e0a878", sw=1.2)
    for x in (24, 232):
        ic.solid(circle(x, 59, 7), ic.rad([(0, "#d8a070"), (1, "#5a3010")], x - 2, 56, 8), "#1a0c04", 1)
    ties = (("#a8201a", "#e8c040", "stripe"), ("#1e3a78", "#e8e8f0", "dots"), ("#2a6a3a", "#2a6a3a", "plain"),
            ("#5a2a6a", "#e89ad8", "dots"), ("#d8a038", "#6a3a10", "stripe"))
    for k, (base, mark, kind) in enumerate(ties):
        x = 48 + k * 40
        L = 150 + (k % 2) * 14 - (k == 2) * 8
        # the fold over the bar (knot-like loop) then the blade with a pointed tip
        blade = poly([(x - 9, 66), (x + 9, 66), (x + 16, 66 + L - 16), (x, 66 + L), (x - 16, 66 + L - 16)])
        ic.solid(blade, ic.lin([(0, shade(base, 0.25)), (0.5, base), (1, shade(base, -0.4))], x - 16, 0, x + 16, 0), "#140808", 1.2)
        if kind == "stripe":
            for j in range(7):
                y = 84 + j * 20
                if y < 66 + L - 24:
                    ic.path(poly([(x - 16, y), (x + 16, y + 12), (x + 16, y + 17), (x - 16, y + 5)]), fill=mark, op=0.9)
        elif kind == "dots":
            for j in range(14):
                y = 82 + (j // 2) * 18
                xx = x + (-5 if j % 2 else 6) + ((j // 2) % 2) * 2
                if y < 66 + L - 22:
                    ic.path(circle(xx, y, 2.6), fill=mark)
        ic.path(f"M{x} 68V{66 + L - 2}", stroke="#000", sw=0.8, op=0.25)
        ic.solid(rrect(x - 11, 46, 22, 26, 6), ic.lin([(0, shade(base, 0.35)), (1, shade(base, -0.3))], 0, 46, 0, 72), "#140808", 1.2)
    # re-cover the bar's front so the loops look draped over it
    ic.path(rrect(20, 56, 216, 6, 3), fill="#000", op=0.18)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
