"""Settings › Online Accounts (preferences-online-accounts / applications-internet setting): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a person in front of a cloud.
b  Card wallet — an open tan leather wallet with member cards fanned out of its slots, each a different colour.
c  Guest book — a hotel guest book lying open, columns of signatures, a black fountain pen on a chain beside it.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Card wallet", "c": "Guest book"}


def a() -> str:
    return T.tile(Icon(), T.person_cloud)


def b() -> str:
    ic = Icon()
    ic.contact(128, 214, 112, 10, 0.5)
    leather = lambda y0, y1: ic.lin([(0, "#d89a5a"), (0.5, "#a8642a"), (1, "#6a3a14")], 0, y0, 0, y1)
    # back of the wallet
    ic.solid(rrect(20, 96, 216, 112, 12), leather(96, 208), "#2a1406", 1.4)
    # cards fanned out of the slots: each rotated round a point low in the wallet
    cards = (("#2a5ab8", -26), ("#3a9a4a", -12), ("#e8b030", 2), ("#c8382a", 16), ("#7a4ab0", 30))
    for col, ang in cards:
        with ic.group(transform=f"rotate({ang} 128 200)"):
            ic.solid(rrect(84, 44, 88, 58, 6), ic.lin([(0, shade(col, 0.35)), (1, shade(col, -0.25))], 84, 44, 172, 102), "#0a0a0c", 1.2)
            ic.solid(rrect(94, 58, 18, 13, 2), ic.lin([(0, "#fff0b0"), (1, "#a07818")], 94, 58, 112, 71), "#3a2804", 0.8)
            ic.path("M94 84H150M94 92H130", stroke="#fff", sw=2.4, op=0.75)
            ic.path(circle(156, 60, 7), fill="#fff", op=0.5)
            ic.path("M90 45.5H166", stroke="#fff", sw=1.2, op=0.6)
    # front pocket: stitched leather, a little lower
    ic.solid("M20 132H236V196Q236 208 224 208H32Q20 208 20 196Z", leather(132, 208), "#2a1406", 1.4)
    ic.path("M28 140H228", stroke="#f4dcb0", sw=1.4, extra=' stroke-dasharray="5 4"')
    ic.path("M28 200H228", stroke="#f4dcb0", sw=1.4, extra=' stroke-dasharray="5 4"')
    ic.path("M128 132V208", stroke="#4a2410", sw=2)
    ic.path("M22 133.5H234", stroke="#f0b880", sw=1.2)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 214, 118, 10, 0.5)
    # cover (burgundy), then two pages bowed toward the gutter
    ic.solid(poly([(10, 66), (128, 76), (246, 66), (238, 206), (128, 216), (18, 206)]), "#5a1018", "#1a0204", 1.4)
    for sgn in (-1, 1):
        x0 = 128 + sgn * 110
        pg = f"M128 80Q{128 + sgn * 50} 66 {x0} 72L{x0 - sgn * 6} 198Q{128 + sgn * 50} 194 128 208Z"
        ic.solid(pg, ic.lin([(0, "#fbf6e8"), (1, "#e4d8bc")], 128, 0, x0, 0) if sgn > 0 else ic.lin([(0, "#e4d8bc"), (1, "#fbf6e8")], x0, 0, 128, 0), "#4a3e28", 1.1)
        # ruled columns and signatures
        for r in range(7):
            y = 96 + r * 15
            ic.path(f"M{128 + sgn * 10} {y + 4}L{x0 - sgn * 10} {y - 2}", stroke="#a8b8d0", sw=1)
            if r < 6:
                xs = 128 + sgn * 18
                sig = f"M{xs} {y}c{sgn * 4} -8 {sgn * 8} 2 {sgn * 12} -3c{sgn * 4} -6 {sgn * 6} 4 {sgn * 10} 0c{sgn * 5} -4 {sgn * 9} 2 {sgn * 16} -2"
                ic.path(sig, stroke="#1a2a6a" if r % 2 else "#2a2420", sw=1.6, extra=' stroke-linecap="round"')
                ic.path(f"M{128 + sgn * 70} {y - 1}h{sgn * 22}", stroke="#5a5040", sw=1.4)
        ic.path(f"M{128 + sgn * 60} 86L{128 + sgn * 60} 196", stroke="#c84a4a", sw=0.9, op=0.7)
    ic.path("M128 80V208", stroke="#8a7a5a", sw=1.4)
    # pen on a chain, lying across the right page
    ic.path("M246 120C238 140 232 150 214 152", stroke="#a8adb4", sw=1.8, extra=' stroke-dasharray="3 2"')
    ic.solid(poly([(150, 182), (156, 176), (216, 148), (220, 156)]), ic.lin([(0, "#3a3d44"), (1, "#0a0b0c")], 0, 148, 0, 182), "#000", 1)
    ic.solid(poly([(150, 182), (156, 176), (140, 190)]), ic.lin([(0, "#fff0b0"), (1, "#a07818")], 140, 0, 156, 0), "#3a2804", 0.8)
    ic.path("M190 160L210 151", stroke="#e8c050", sw=2)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
