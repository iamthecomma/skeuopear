"""Settings › Plasma Style (preferences-desktop-plasma-theme): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a paint roller and the stripe of colour it has just laid.
b  Wallpaper sample book — a fat sample book lying open, its pages fanned so each one shows a different pattern.
c  Dress form — a tailor's linen dress form on a turned walnut tripod, a yellow tape measure over its shoulders, pins in it.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Wallpaper sample book", "c": "Dress form"}


def a() -> str:
    return T.tile(Icon(), T.paint_roller)


def b() -> str:
    ic = Icon()
    ic.contact(128, 216, 118, 10, 0.5)
    # the back cover (dark green cloth) under everything
    ic.solid(poly([(20, 92), (196, 70), (238, 190), (54, 214)]), ic.lin([(0, "#2a5a3a"), (1, "#123222")], 0, 70, 0, 214), "#08140c", 1.4)
    pats = (("#e8d8b8", "#b8402a", "stripe"), ("#f0e8d8", "#2a6a8a", "dots"), ("#e0c8a8", "#5a3a20", "diamond"),
            ("#d8e0c8", "#4a7a3a", "stripe"), ("#f4e4e0", "#c86a7a", "dots"))
    # fanned pages: each rotated a little more around the spine's foot
    for k, (bg, fg, kind) in enumerate(pats):
        ang = -16 + k * 4.5
        with ic.group(transform=f"rotate({ang} 40 204)"):
            d = poly([(40, 84), (210, 84), (210, 204), (40, 204)])
            ic.solid(d, bg, "#3a3026", 1)
            if kind == "stripe":
                for j in range(9):
                    ic.path(rrect(48 + j * 18, 86, 7, 116, 0), fill=fg, op=0.85)
            elif kind == "dots":
                for j in range(40):
                    x, y = 50 + (j % 8) * 20 + (10 if (j // 8) % 2 else 0), 94 + (j // 8) * 24
                    if x < 204:
                        ic.path(circle(x, y, 4), fill=fg)
            else:
                for j in range(32):
                    x, y = 52 + (j % 8) * 20, 96 + (j // 8) * 28
                    ic.path(poly([(x, y - 9), (x + 7, y), (x, y + 9), (x - 7, y)]), fill=fg, op=0.8)
            ic.path("M40 85H210", stroke="#fff", sw=1, op=0.6)
    # the front: a damask-like top page with a paper label
    with ic.group(transform="rotate(8 40 204)"):
        ic.solid(poly([(40, 84), (210, 84), (210, 204), (40, 204)]), ic.lin([(0, "#f0e4c8"), (1, "#d8c8a4")], 0, 84, 0, 204), "#3a3026", 1.2)
        for j in range(15):
            x, y = 62 + (j % 5) * 34, 104 + (j // 5) * 38
            ic.path(f"M{x} {y - 12}C{x + 10} {y - 4} {x + 10} {y + 4} {x} {y + 12}C{x - 10} {y + 4} {x - 10} {y - 4} {x} {y - 12}Z", fill="#b89a5a")
            ic.path(circle(x, y, 3), fill="#8a6a2a")
        ic.solid(rrect(120, 176, 70, 20, 3), "#fbf6e8", "#5a4a30", 1)
        ic.path("M128 186H180", stroke="#8a7a5a", sw=2)
        ic.path("M41 86H209", stroke="#fff", sw=1.2, op=0.8)
    # the spine: dark green cloth with a brass corner
    ic.solid(rrect(26, 80, 22, 132, 6), ic.lin([(0, "#3a7a4a"), (1, "#123222")], 26, 0, 48, 0), "#08140c", 1.2)
    for y in (96, 194):
        ic.path(f"M28 {y}H46", stroke="#c8a040", sw=3)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 70, 7, 0.5)
    wood = lambda x0, x1: ic.lin([(0, "#c08050"), (0.5, "#7a4420"), (1, "#3a1e0a")], x0, 0, x1, 0)
    # tripod legs and the turned column
    for x1 in (70, 186):
        ic.solid(poly([(124, 186), (132, 186), (x1 + 4, 228), (x1 - 4, 228)]), wood(x1 - 6, x1 + 6), "#1a0c04", 1)
    ic.solid(poly([(126, 188), (130, 188), (132, 232), (124, 232)]), wood(124, 132), "#1a0c04", 1)
    ic.solid(rrect(122, 150, 12, 44, 4), wood(122, 134), "#1a0c04", 1.2)
    ic.solid(ellipse(128, 190, 12, 5), wood(116, 140), "#1a0c04", 1)
    # the torso: shoulders, waist, hips, in natural linen, round-cut neck cap
    body = ("M128 40C150 40 178 46 186 64C192 78 184 96 176 112C170 126 172 138 180 152C186 164 178 172 160 174H96"
            "C78 172 70 164 76 152C84 138 86 126 80 112C72 96 64 78 70 64C78 46 106 40 128 40Z")
    ic.solid(body, ic.lin([(0, "#f4ead6"), (0.45, "#e0d0b0"), (1, "#a8946e")], 66, 0, 192, 0), "#3a2e1e", 1.4)
    # princess seams
    for sgn in (-1, 1):
        x = 128 + sgn * 24
        ic.path(f"M{x} 48C{x + sgn * 4} 90 {x - sgn * 8} 120 {x - sgn * 2} 172", stroke="#8a7656", sw=1.6, op=0.8)
    ic.path("M128 44V172", stroke="#8a7656", sw=1.2, op=0.6)
    # the neck cap (walnut knob) and hem band
    ic.solid(ellipse(128, 40, 18, 7), wood(110, 146), "#1a0c04", 1.2)
    ic.solid(circle(128, 30, 8), ic.rad([(0, "#d8a070"), (1, "#5a3010")], 125, 27, 9), "#1a0c04", 1)
    ic.solid(rrect(94, 168, 68, 10, 4), "#2a2420", "#000", 1)
    # tape measure over the shoulders, hanging down both sides
    tape = "M84 58C100 50 112 66 128 66C144 66 156 50 172 58L176 64C162 60 152 76 128 76C104 76 94 60 80 64Z"
    ic.solid(tape, ic.lin([(0, "#ffe070"), (1, "#e8b020")], 0, 54, 0, 76), "#6a4a08", 1)
    for side, path in ((-1, "M80 62C72 90 76 120 70 150"), (1, "M176 62C186 96 180 126 188 146")):
        ic.path(path, stroke="#6a4a08", sw=10, extra=' stroke-linecap="butt"')
        ic.path(path, stroke="#f4c838", sw=7.4, extra=' stroke-linecap="butt"')
    for k in range(9):
        ic.path(f"M{90 + k * 10} {60 + abs(k - 4) * -1.5 + 4}v4", stroke="#3a2a08", sw=1)
    ic.solid(rrect(64, 148, 12, 12, 2), "#c8ccd2", "#2a2c30", 1)
    # pins with coloured heads in the left bust
    for x, y, col in ((106, 98, "#d82a2a"), (116, 106, "#2a7ad8"), (102, 116, "#3aa84a")):
        ic.path(f"M{x} {y}L{x + 8} {y + 6}", stroke="#c8ccd2", sw=1.4)
        ic.solid(circle(x, y, 3.4), col, "#000", 0.8)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
