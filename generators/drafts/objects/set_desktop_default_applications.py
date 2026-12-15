"""Settings › Default Applications (preferences-desktop-default-applications): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a check mark in a ring.
b  Place card — a folded "RESERVED" tent card standing on a white tablecloth beside a set place: plate, fork and knife.
c  Selector switch — a bakelite rotary selector on a steel plate, its pointer knob turned to one of four coloured positions.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f, polar
from .shapes import ellipse
from . import setkit as T
from .letters import paths as letter_paths

TITLES = {"a": "Tile", "b": "Place card", "c": "Selector switch"}


def a() -> str:
    return T.tile(Icon(), T.check_ring)


def b() -> str:
    ic = Icon()
    # tablecloth
    ic.contact(128, 238, 124, 10, 0.5)
    ic.solid("M4 196C4 160 60 140 128 140C196 140 252 160 252 196V214C252 224 200 236 128 236C56 236 4 224 4 214Z",
             ic.lin([(0, "#e4e0d8"), (1, "#a8a49a")], 0, 196, 0, 236), "#4a4640", 1.2)
    ic.path(ellipse(128, 194, 122, 48), fill=ic.lin([(0, "#ffffff"), (1, "#e0dcd2")], 0, 146, 0, 242))
    for k in range(5):
        x = 30 + k * 50
        ic.path(f"M{x} 220C{x - 4} 226 {x - 4} 230 {x - 2} 234", stroke="#8a867c", sw=1.4, op=0.7)
    # plate with fork and knife
    ic.path(ellipse(176, 206, 62, 22), fill="#000", op=0.18)
    ic.solid(ellipse(176, 200, 60, 22), ic.lin([(0, "#ffffff"), (1, "#d8d6d0")], 0, 178, 0, 222), "#6a6660", 1.1)
    ic.path(ellipse(176, 200, 40, 14), stroke="#c8c4ba", sw=1.6)
    ic.path(ellipse(176, 200, 56, 20), stroke="#3a6ab8", sw=1.6, op=0.8)
    ic.solid(rrect(102, 182, 8, 50, 3), ic.lin([(0, "#ffffff"), (1, "#8a8e96")], 102, 0, 110, 0), "#3a3d42", 1)
    for k in range(4):
        ic.solid(rrect(98 + k * 4.4, 168, 3, 18, 1.5), "#d8dbe0", "#3a3d42", 0.7)
    ic.solid(rrect(240, 176, 8, 60, 3), ic.lin([(0, "#ffffff"), (1, "#8a8e96")], 240, 0, 248, 0), "#3a3d42", 1)
    # the tent card: back face (dark) peeking above, front face slanting toward us
    ic.solid(poly([(28, 74), (148, 64), (154, 70), (34, 80)]), "#c8bfa8", "#4a4232", 1.1)
    ic.path(poly([(30, 170), (150, 162), (154, 70), (34, 80)]), fill="#000", op=0.15)
    front = poly([(18, 176), (160, 166), (154, 70), (34, 80)])
    ic.solid(front, ic.lin([(0, "#fffdf6"), (1, "#e8e0cc")], 0, 70, 0, 176), "#4a4232", 1.3)
    ic.path(poly([(30, 92), (150, 82), (152, 88), (31, 98)]), fill="#c8382a")
    ic.path(poly([(24, 160), (156, 151), (156, 156), (24, 165)]), fill="#c8382a")
    with ic.group(transform="rotate(-4.2 92 126)"):
        ic.add(letter_paths("RESERVED", 92, 126, 22, "#2a2c34", maxw=112))
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 236, 104, 8, 0.55)
    cx, cy = 128, 136
    # steel plate with screws
    ic.solid(rrect(20, 28, 216, 204, 18), ic.lin([(0, "#f4f6f8"), (0.4, "#c9ccd1"), (1, "#7a7f86")], 20, 28, 236, 232), "#1e2024", 1.5)
    for k in range(40):
        ic.path(f"M{24} {34 + k * 5}H{232}", stroke="#ffffff" if k % 2 else "#b8bcc2", sw=0.8, op=0.4)
    for (x, y) in ((40, 48), (216, 48), (40, 212), (216, 212)):
        ic.solid(circle(x, y, 7), ic.rad([(0, "#fff"), (1, "#6a6f76")], x - 2, y - 2, 8), "#1e2024", 1)
        ic.path(f"M{x - 5} {y + 2}L{x + 5} {y - 2}", stroke="#3a3d42", sw=1.6)
    # four coloured position lamps round the knob, one lit
    cols = ("#d8352a", "#f2c14a", "#3fbf5a", "#2f7ad8")
    for k, col in enumerate(cols):
        a = -150 + k * 40
        x, y = polar(cx, cy, 86, a)
        ic.solid(circle(x, y, 11), "#2a2c30", "#000", 1)
        lit = k == 2
        ic.path(circle(x, y, 8), fill=ic.rad([(0, "#ffffff"), (0.4, shade(col, 0.2)), (1, shade(col, -0.3))], x - 2, y - 2, 10) if lit else shade(col, -0.55))
        x0, y0 = polar(cx, cy, 58, a); x1, y1 = polar(cx, cy, 68, a)
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#1d1f22", sw=3)
    # knob: black bakelite skirt and a pointer bar, turned to position 3
    ic.path(circle(cx + 3, cy + 6, 54), fill="#000", op=0.3)
    ic.solid(circle(cx, cy, 52), ic.rad([(0, "#5a5e66"), (0.6, "#1e2024"), (1, "#0a0b0c")], cx - 16, cy - 20, 64), "#000", 1.4)
    for k in range(24):
        x0, y0 = polar(cx, cy, 52, k * 15); x1, y1 = polar(cx, cy, 46, k * 15)
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#3a3d42", sw=2)
    with ic.group(transform=f"rotate({-150 + 2 * 40 + 90} {cx} {cy})"):
        ic.solid(rrect(cx - 13, cy - 44, 26, 88, 10), ic.lin([(0, "#4a4d54"), (0.5, "#1e2024"), (1, "#0a0b0c")], cx - 13, 0, cx + 13, 0), "#000", 1.3)
        ic.path(rrect(cx - 3, cy - 40, 6, 26, 3), fill="#f4f2ec")
    ic.path(f"M{cx - 34} {cy - 30}A46 46 0 0 1 {cx + 4} {cy - 46}", stroke="#fff", sw=3, op=0.35, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
