"""Menu category Games: three different objects (the games folder already has cards, dice and an arcade joystick).
a  Patch — the embroidered merit-badge patch (catkit.py) with a chess knight stitched on.
b  Bowling — a glossy white pin with its red neck stripes, a dark marbled ball rolling in beside it.
c  Spinning top — a painted wooden top in red, yellow and blue rings, spinning on its point with a little shadow.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, shade, f
from .shapes import ellipse
from . import catkit as K

TITLES = {"a": "Patch", "b": "Bowling", "c": "Spinning top"}


def a() -> str:
    return K.patch(Icon(), "#2a6a3a", "#d8b060", K.knight)


def b() -> str:
    ic = Icon()
    ic.contact(128, 226, 104, 8, 0.6)
    # pin
    pin = ("M96 226C70 226 60 200 64 172C68 140 84 124 84 104C84 92 76 82 76 64C76 40 86 22 100 22C114 22 124 40 124 64C124 82 116 92 116 104"
           "C116 124 132 140 136 172C140 200 130 226 104 226Z")
    ic.solid(pin, ic.lin([(0, "#c9ccd1"), (0.3, "#ffffff"), (0.7, "#e3e6e9"), (1, "#8f949b")], 60, 0, 140, 0), "#2a2c30", 1.4)
    for y in (84, 96):
        ic.path(f"M79 {y}C88 {y + 4} 112 {y + 4} 121 {y}L120 {y + 6}C112 {y + 10} 88 {y + 10} 80 {y + 6}Z", fill="#d8352a")
    ic.path("M86 40C88 32 92 28 96 28", stroke="#fff", sw=4, op=0.9, extra=' stroke-linecap="round"')
    # ball
    cx, cy, R = 180, 178, 52
    ic.solid(circle(cx, cy, R), ic.rad([(0, "#5a6aa0"), (0.5, "#1e2a5a"), (1, "#05081a")], cx - 18, cy - 20, R * 1.4), "#000", 1.4)
    for k in range(5):
        ic.path(f"M{cx - 44 + k * 14} {cy - 20 + k * 9}C{cx - 20 + k * 10} {cy - 34 + k * 8} {cx + 10 + k * 6} {cy - 4 + k * 6} {cx + 36} {cy - 14 + k * 10}", stroke="#3a4a8a", sw=2, op=0.7)
    for (hx, hy, r) in ((cx - 12, cy - 22, 7), (cx + 8, cy - 26, 7), (cx - 2, cy - 4, 8)):
        ic.path(circle(hx, hy, r), fill="#020308")
    ic.path(ellipse(cx - 24, cy - 30, 12, 7), fill="#fff", op=0.5)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 230, 40, 5, 0.6)
    # handle
    ic.solid(rrect(118, 14, 20, 46, 8), ic.lin([(0, "#8a5a30"), (0.4, "#d8a868"), (1, "#6a4020")], 118, 0, 138, 0), "#2a1606", 1.2)
    # body: a wide wooden cone with painted rings, spinning (a few motion lines)
    body = "M40 96C40 76 80 60 128 60C176 60 216 76 216 96C216 130 160 190 132 226H124C96 190 40 130 40 96Z"
    ic.solid(body, ic.lin([(0, "#e8c890"), (1, "#a8783a")], 40, 0, 216, 0), "#3a2410", 1.4)
    # painted bands following the cone's curve: the strip between two lower half-ellipses
    def half_at(y):
        return max(6.0, 88 - (y - 92) * 0.78)
    for y, col in ((112, "#d8352a"), (134, "#f2c14a"), (156, "#3b6fd8"), (178, "#d8352a")):
        h0, h1 = half_at(y), half_at(y + 12)
        ic.path(f"M{f(128 - h0)} {y}A{f(h0)} {f(h0 * 0.3)} 0 0 0 {f(128 + h0)} {y}L{f(128 + h1)} {y + 12}A{f(h1)} {f(h1 * 0.3)} 0 0 1 {f(128 - h1)} {y + 12}Z",
                fill=ic.lin([(0, shade(col, -0.35)), (0.35, shade(col, 0.3)), (1, shade(col, -0.5))], 40, 0, 216, 0))
    ic.path(ellipse(128, 92, 88, 30), fill=ic.lin([(0, "#f2d8a8"), (1, "#c8945a")], 0, 62, 0, 122))
    ic.path(ellipse(128, 92, 88, 30), stroke="#3a2410", sw=1.4)
    for r in (20, 44, 66):
        ic.path(ellipse(128, 92, r, r * 0.34), stroke="#a8783a", sw=1.2)
    ic.path(ellipse(128, 92, 12, 4), fill="#6a4020")
    for k, y in enumerate((150, 172)):
        ic.path(f"M{40 - k * 6} {y}Q{20 - k * 6} {y + 6} {14} {y + 2}", stroke="#c9ccd1", sw=2, op=0.6, extra=' stroke-linecap="round"')
        ic.path(f"M{216 + k * 6} {y - 20}Q{236 + k * 6} {y - 14} {242} {y - 18}", stroke="#c9ccd1", sw=2, op=0.6, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
