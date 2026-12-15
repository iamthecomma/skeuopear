"""Settings › Task Switcher (preferences-system-tabbox): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a row of four cards, the chosen one lifted and lit.
b  Points lever — a railway ground lever with its red-and-white target disc, the rails splitting into two tracks.
c  Contact sheet — a photographer's contact sheet of small frames, one ringed in red grease pencil, the pencil beside it.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Points lever", "c": "Contact sheet"}


def a() -> str:
    return T.tile(Icon(), T.cards_raised)


def b() -> str:
    ic = Icon()
    ic.contact(128, 226, 120, 8, 0.4)
    # ballast bed
    ic.path(poly([(30, 120), (226, 120), (252, 230), (4, 230)]), fill=ic.lin([(0, "#6a6458"), (1, "#8a8478")], 0, 120, 0, 230))
    for k in range(90):
        ic.path(circle(10 + (k * 41) % 236, 124 + (k * 29) % 104, 1.6), fill="#4a463e", op=0.8)
    # sleepers
    for k in range(7):
        y = 130 + k * 15
        w = 74 + k * 10
        ic.solid(rrect(128 - w, y, 2 * w, 7 + k * 0.6, 1), ic.lin([(0, "#7a5a3a"), (1, "#3a2814")], 0, y, 0, y + 8), "#1a1006", 1)
    # rails: straight pair, and a diverging pair curving left
    def rail(d):
        ic.path(d, stroke="#1a1c20", sw=6.4)
        ic.path(d, stroke="#c8ccd2", sw=3.6)
        ic.path(d, stroke="#fff", sw=1, op=0.7)
    rail("M116 122L78 226")
    rail("M140 122L178 226")
    rail("M116 122C108 170 60 190 10 216")
    rail("M140 122C128 176 84 208 40 230")
    # ground lever stand at the right, target disc on top
    ic.solid(rrect(196, 162, 40, 26, 3), ic.lin([(0, "#4a4e56"), (1, "#14161a")], 0, 162, 0, 188), "#000", 1.3)
    ic.path("M216 168L240 118", stroke="#000", sw=8, extra=' stroke-linecap="round"')
    ic.path("M216 168L240 118", stroke="#e8c030", sw=5, extra=' stroke-linecap="round"')
    ic.solid(rrect(212, 66, 8, 100, 2), ic.lin([(0, "#6a6e76"), (1, "#24262c")], 212, 0, 220, 0), "#000", 1.1)
    ic.solid(circle(216, 52, 26), "#f4f0e8", "#1a1c20", 1.4)
    ic.path(ring(216, 52, 22, 14), fill="#d82a2a", extra=' fill-rule="evenodd"')
    ic.path(circle(216, 52, 8), fill="#d82a2a")
    ic.path("M196 40A22 22 0 0 1 214 30", stroke="#fff", sw=3, op=0.7, extra=' stroke-linecap="round"')
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 224, 112, 9, 0.45)
    with ic.group(transform="rotate(-5 128 128)"):
        ic.solid(rrect(24, 24, 208, 196, 2), "#f8f6f0", "#3a3630", 1.3)
        # four strips of four frames, black film rebate with sprocket marks
        scenes = (("#7ab8e8", "#3a8a3a"), ("#f0b060", "#8a4a2a"), ("#a8c8e8", "#5a6a7a"), ("#e8d8a8", "#4a7a5a"))
        for r in range(4):
            y = 34 + r * 46
            ic.path(rrect(32, y, 192, 40, 1), fill="#14120e")
            for k in range(24):
                ic.path(rrect(35 + k * 8, y + 2, 4, 3, 0.6), fill="#d8c8a0", op=0.8)
                ic.path(rrect(35 + k * 8, y + 35, 4, 3, 0.6), fill="#d8c8a0", op=0.8)
            for k in range(4):
                x = 36 + k * 47
                sky, land = scenes[(r + k) % 4]
                ic.path(rrect(x, y + 7, 42, 26, 1), fill=ic.lin([(0, sky), (1, shade(sky, 0.4))], 0, y + 7, 0, y + 33))
                ic.path(f"M{x} {y + 33}V{y + 24 + (k % 2) * 2}Q{x + 14} {y + 16 + r % 2 * 3} {x + 26} {y + 24}T{x + 42} {y + 22}V{y + 33}Z", fill=land)
                if (r + k) % 3 == 0:
                    ic.path(circle(x + 32, y + 14, 3.4), fill="#fff4b0")
        # the chosen frame ringed in red grease pencil (row 1, frame 2)
        ic.path("M80 72C78 60 92 54 110 54C132 54 138 62 136 76C134 92 120 96 102 94C86 92 78 86 82 66", stroke="#d8201a", sw=4, extra=' stroke-linecap="round"')
    # grease pencil lying across the lower right
    ic.solid(poly([(132, 232), (138, 222), (250, 168), (254, 178)]), ic.lin([(0, "#e83a2a"), (1, "#8a0a08")], 0, 168, 0, 232), "#2a0402", 1.1)
    ic.solid(poly([(132, 232), (138, 222), (122, 234)]), "#f4e0c8", "#2a0402", 0.8)
    ic.path("M150 220L236 178", stroke="#fff", sw=1, op=0.5, extra=' stroke-dasharray="6 5"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
