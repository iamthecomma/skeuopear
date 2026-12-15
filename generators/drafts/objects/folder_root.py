"""Root folder (KDE Places › Root, folder-root): three different objects.
a  Cornerstone — the approved manila folder standing on a carved granite plinth: the base everything else stands on.
b  Lifted roots — a young tree held up out of the ground, its root system spreading below a clump of earth.
c  Master key — a heavy iron key with an open bow, tied to a red card tag: the key that opens every door (the superuser).
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, f, shade, mix
from .shapes import ellipse
from . import folder

TITLES = {"a": "Cornerstone", "b": "Lifted roots", "c": "Master key"}


def a() -> str:
    ic = Icon()
    ic.contact(128, 224, 116, 8, 0.6)
    # granite plinth: a top slab with a chamfer and a lower block, speckled (repetition), lit from the top-left
    granite = ic.lin([(0, "#b9bcc0"), (0.5, "#8d9196"), (1, "#5b5f64")], 0, 170, 0, 222)
    ic.solid(rrect(18, 192, 220, 30, 3), ic.lin([(0, "#9a9ea3"), (1, "#55595e")], 0, 192, 0, 222), "#1e2023", 1.4)
    ic.solid(poly([(10, 186), (20, 172), (236, 172), (246, 186), (246, 194), (10, 194)]), granite, "#1e2023", 1.4)
    ic.path("M21 173.6H235", stroke="#f2f4f6", sw=1.3, op=0.8)
    ic.path("M12 186.6H244", stroke="#d6d9dc", sw=1, op=0.6)
    import random
    rnd = random.Random(7)
    for _ in range(70):
        x, y = rnd.uniform(24, 232), rnd.choice((rnd.uniform(176, 191), rnd.uniform(196, 219)))
        ic.path(circle(x, y, rnd.uniform(0.6, 1.3)), fill=rnd.choice(("#3e4247", "#d8dbde", "#6f7378")))
    # a carved line on the block face (the cornerstone's inscription panel, no letters)
    ic.path(rrect(78, 199, 100, 16, 2), fill="none", stroke="#3e4247", sw=1.2)
    ic.path(rrect(79, 200.4, 100, 16, 2), fill="none", stroke="#c9ccd0", sw=0.8, op=0.7)
    # the folder standing on the slab (scaled so it sits on top)
    with ic.group(transform="translate(128 172) scale(0.78) translate(-128 -216)"):
        folder.manila_into(ic, False)
    return ic.svg()


def _root(ic, x, y, ang, length, w, depth, rnd, col):
    """A root as a tapered filled ribbon that forks; drawn as a quadratic band, its children start where it bends."""
    if depth == 0 or w < 0.7:
        return
    bend = rnd.uniform(-22, 22)
    a1 = math.radians(ang + bend)
    mx, my = x + math.cos(math.radians(ang)) * length * 0.5, y + math.sin(math.radians(ang)) * length * 0.5
    ex, ey = x + math.cos(a1) * length, y + math.sin(a1) * length
    nx, ny = -math.sin(math.radians(ang)), math.cos(math.radians(ang))
    w2 = w * 0.45
    ic.path(f"M{f(x + nx * w)} {f(y + ny * w)}Q{f(mx + nx * w * 0.7)} {f(my + ny * w * 0.7)} {f(ex + nx * w2)} {f(ey + ny * w2)}"
            f"L{f(ex - nx * w2)} {f(ey - ny * w2)}Q{f(mx - nx * w * 0.7)} {f(my - ny * w * 0.7)} {f(x - nx * w)} {f(y - ny * w)}Z",
            fill=col, stroke=shade(col, -0.55), sw=0.6)
    for d in (-1, 1):
        if rnd.random() < 0.85:
            _root(ic, ex, ey, ang + d * rnd.uniform(18, 38), length * rnd.uniform(0.55, 0.75), w2 * 1.05, depth - 1, rnd, col)


def b() -> str:
    import random
    ic = Icon()
    ic.contact(128, 226, 70, 6, 0.4)
    rnd = random.Random(11)
    root_col = "#c49a6c"
    # roots spread down and out under the clump
    for ang, ln, w in ((100, 30, 5.5), (80, 29, 5.5), (128, 30, 4.6), (52, 30, 4.6), (152, 26, 3.6), (28, 26, 3.6), (92, 32, 4)):
        _root(ic, 128 + (ang - 90) * 0.35, 176, ang, ln, w, 3, rnd, root_col)
    # earth clump around the root collar
    clump = "M86 170C84 156 98 146 114 150C122 140 140 140 146 150C162 146 176 156 170 172C176 184 160 192 146 186C136 194 118 194 110 186C96 192 80 184 86 170Z"
    ic.solid(clump, ic.rad([(0, "#7a5a3c"), (0.6, "#4e3420"), (1, "#2c1c10")], 116, 158, 50), "#1a0f07", 1.3)
    for k in range(14):
        x, y = rnd.uniform(94, 162), rnd.uniform(152, 184)
        ic.path(ellipse(x, y, rnd.uniform(1.4, 2.6), rnd.uniform(1, 1.8)), fill=rnd.choice(("#8e6c4c", "#3a2616", "#a07c58")))
    # trunk (a slim tapered stem) and a small crown of leaves
    ic.solid("M124 152C125 120 122 96 125 66H131C133 96 130 120 132 152Z",
             ic.lin([(0, "#8a6a4a"), (0.4, "#c09a72"), (1, "#5a4028")], 124, 0, 132, 0), "#2a1a0c", 1.1)
    ic.path("M128 104C118 96 110 94 100 96", stroke="#5a4028", sw=3, extra=' stroke-linecap="round"')
    ic.path("M129 90C140 82 150 80 160 82", stroke="#5a4028", sw=3, extra=' stroke-linecap="round"')
    leaves = ((128, 46, 34, 26, 0), (98, 86, 22, 15, -20), (160, 74, 22, 15, 18), (108, 60, 24, 18, -17), (150, 54, 24, 18, 17))
    for cx, cy, rx, ry, rot in leaves:
        with ic.group(transform=f"rotate({rot} {cx} {cy})"):
            ic.solid(ellipse(cx, cy, rx, ry), ic.rad([(0, "#a8e07a"), (0.55, "#5aa83c"), (1, "#2c6a1e")], cx - rx * 0.35, cy - ry * 0.5, rx * 1.3),
                     "#153a0e", 1.1)
            ic.path(f"M{f(cx - rx * 0.6)} {f(cy - ry * 0.45)}A{f(rx * 0.8)} {f(ry * 0.7)} 0 0 1 {f(cx + rx * 0.3)} {f(cy - ry * 0.72)}",
                    stroke="#e6ffc8", sw=2.4, op=0.45, extra=' stroke-linecap="round"')
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 222, 104, 8, 0.5)
    iron = lambda x0, y0, x1, y1: ic.lin([(0, "#9aa0a7"), (0.3, "#d9dde1"), (0.6, "#5d636a"), (1, "#2a2d31")], x0, y0, x1, y1)
    # red card tag on a string from the bow
    ic.path("M82 170Q70 178 69.8 192.2", stroke="#e9dfc6", sw=1.6)
    with ic.group(transform="translate(10 14) rotate(-17 70 186)"):
        tag = "M52 168H88L96 178V206H52Z"
        ic.path(poly([(54, 171), (90, 171), (98, 181), (98, 209), (54, 209)]), fill="#000", op=0.25)
        ic.solid(tag, ic.lin([(0, "#e0584a"), (1, "#8a1c14")], 0, 168, 0, 206), "#3a0806", 1.2)
        ic.solid(circle(62, 176, 3.6), "#f3ecd8", "#3a0806", 0.7)
        ic.path("M55 170.4H87", stroke="#ffb3a6", sw=2.4, op=0.5)
        for k in range(3):
            ic.path(rrect(58, 186 + k * 6, 30 if k < 2 else 20, 2.4, 1.2), fill="#f6d9d2", op=0.85)
    # the key lying diagonally: bow (a ring with three lobes), shaft with collars, bit with wards
    with ic.group(transform="rotate(-32 128 120)"):
        # shaft
        ic.solid(rrect(96, 112, 136, 16, 6), iron(0, 112, 0, 128), "#121315", 1.3)
        for cx in (104, 116):
            ic.solid(rrect(cx, 106, 7, 28, 3), iron(0, 106, 0, 134), "#121315", 1.1)
        # bit at the end: a block with notches (wards), drawn as one outline
        bit = "M196 128H234V160H226V150H218V160H210V146H202V160H196Z"
        ic.solid(bit, iron(0, 128, 0, 160), "#121315", 1.3)
        ic.path("M198 130.4H232", stroke="#f2f4f6", sw=2.4, op=0.5)
        # bow: a ring of three lobes (trefoil) around an open centre
        cx, cy = 68, 120
        lobes = ""
        for k in range(3):
            a0 = math.radians(k * 120 + 180)
            lobes += ring(cx + math.cos(a0) * 15, cy + math.sin(a0) * 15, 21, 11) + " "
        ic.path(lobes, fill="#121315", stroke="#121315", sw=2.6, extra=' fill-rule="nonzero"')
        for k in range(3):
            a0 = math.radians(k * 120 + 180)
            ic.path(ring(cx + math.cos(a0) * 15, cy + math.sin(a0) * 15, 21, 11), fill=iron(cx - 36, cy - 36, cx + 36, cy + 36),
                    extra=' fill-rule="evenodd"')
        ic.path(circle(cx, cy, 9), fill=iron(cx - 9, cy - 9, cx + 9, cy + 9), stroke="#121315", sw=1.1)
        ic.path("M100 114.4H228", stroke="#f6f8fa", sw=2.4, op=0.5, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
