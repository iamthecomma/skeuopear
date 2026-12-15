"""Settings › Touchscreen (preferences-desktop-touchscreen): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a fingertip touching a spot, rings spreading from the touch.
b  Lift buttons — a brushed-steel lift panel: round numbered buttons in two columns, one lit amber where it was pressed.
c  Counter bell — a chrome service bell on its black base, the plunger pressed, ring lines singing off the dome.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import letters
from . import setkit as T

TITLES = {"a": "Tile", "b": "Lift buttons", "c": "Counter bell"}


def a() -> str:
    return T.tile(Icon(), T.finger_tap)


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 70, 7, 0.45)
    ic.solid(rrect(58, 14, 140, 214, 10), ic.lin([(0, "#f0f2f4"), (0.3, "#b8bec6"), (0.6, "#d8dce2"), (1, "#7a8088")], 58, 14, 198, 228), "#1a1c20", 1.4)
    for k in range(40):
        ic.path(f"M62 {20 + k * 5.2}H194", stroke="#fff", sw=0.6, op=0.25)
    ic.path("M68 15.5H188", stroke="#fff", sw=1.4)
    # floor display at the top: amber digits on black
    ic.solid(rrect(84, 28, 88, 30, 4), "#0a0a0c", "#000", 1.2)
    ic.add(letters.paths("4", 128, 43, 18, "#ffb030"))
    ic.solid(poly([(150, 50), (160, 50), (155, 36)]), "#ffb030", "#000", 0.4)
    # buttons: two columns, numbers below
    nums = ("5", "6", "3", "4", "1", "2")
    for k, n in enumerate(nums):
        x = 100 + (k % 2) * 56
        y = 84 + (k // 2) * 42
        lit = n == "4"
        ic.solid(circle(x, y, 17), ic.lin([(0, "#5a5e66"), (1, "#e8eaee")], x - 17, y - 17, x + 17, y + 17), "#1a1c20", 1.2)
        face = ic.rad([(0, "#fff0b0"), (0.5, "#ffb030"), (1, "#c86a10")], x - 4, y - 4, 14) if lit else ic.rad([(0, "#fafbfc"), (1, "#a8aeb6")], x - 4, y - 4, 14)
        ic.solid(circle(x, y, 12.5), face, "#3a3e44", 0.8)
        ic.add(letters.paths(n, x, y, 11, "#7a3a00" if lit else "#3a3e44"))
        if lit:
            ic.path(circle(x, y, 22), fill=ic.rad([(0, "#ffb030", 0.4), (1, "#ffb030", 0)], x, y, 24))
    # open / close doors buttons at the foot
    for k, x in enumerate((100, 156)):
        ic.solid(circle(x, 202, 13), ic.rad([(0, "#fafbfc"), (1, "#a8aeb6")], x - 3, 199, 12), "#1a1c20", 1)
        sgn = -1 if k == 0 else 1
        for dx in (-1, 1):
            ic.path(poly([(x + dx * 2 + sgn * dx * 0, 202), (x + dx * 8, 197), (x + dx * 8, 207)]) if k == 0 else
                    poly([(x + dx * 8, 202), (x + dx * 2, 197), (x + dx * 2, 207)]), fill="#3a3e44")
    for x, y in ((70, 26), (186, 26), (70, 216), (186, 216)):
        ic.solid(circle(x, y, 3.4), "#c8ccd2", "#3a3e44", 0.8)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 214, 104, 10, 0.55)
    # the black base
    ic.solid("M30 186Q30 172 128 168Q226 172 226 186V196Q226 212 128 214Q30 212 30 196Z", ic.lin([(0, "#3a3d42"), (1, "#0a0b0c")], 0, 168, 0, 214), "#000", 1.4)
    ic.path("M40 182Q128 172 216 182", stroke="#6a6e76", sw=1.4)
    # the dome
    dome = "M44 180C44 120 82 88 128 88C174 88 212 120 212 180Q128 192 44 180Z"
    ic.solid(dome, ic.lin([(0, "#ffffff"), (0.18, "#c8ccd2"), (0.4, "#5a5f66"), (0.55, "#e8eaee"), (0.8, "#8a9098"), (1, "#3a3e44")], 44, 0, 212, 0), "#14161a", 1.4)
    ic.path("M70 150C72 124 90 104 116 98", stroke="#fff", sw=6, op=0.75, extra=' stroke-linecap="round"')
    ic.path(ellipse(128, 180, 84, 7), fill="#000", op=0.25)
    # the plunger pressed down: short stem and a ball top
    ic.solid(rrect(122, 74, 12, 18, 3), ic.lin([(0, "#e8eaee"), (1, "#4a4e56")], 122, 0, 134, 0), "#14161a", 1)
    ic.solid(ellipse(128, 72, 16, 9), ic.lin([(0, "#ffffff"), (0.5, "#a8adb4"), (1, "#3a3e44")], 112, 0, 144, 0), "#14161a", 1.2)
    # ring lines singing off both sides
    for sgn in (-1, 1):
        for k in range(3):
            r = 22 + k * 14
            x0 = 128 + sgn * 92
            ic.path(f"M{x0 + sgn * (k * 12 + 4)} {80 - k * 6}Q{x0 + sgn * (k * 12 + 16)} {106} {x0 + sgn * (k * 12 + 4)} {132 + k * 6}",
                    stroke="#f0c040", sw=3.6 - k * 0.8, op=0.95 - k * 0.2, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
