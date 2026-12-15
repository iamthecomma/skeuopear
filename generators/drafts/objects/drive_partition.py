"""Partition: three things divided into parts of one whole (the Partitions app already has a cheese wheel, a type case
and an open disk).
   (round 2, SKEUOPEAR SR3, 2026-12-01, the user: "Redo all three" — the divided drive label, the bento box and the seed
   tray are rejected and kept in history; never reuse them.)
a  Chocolate bar — a dark bar of moulded squares lying on its red paper and gold foil, a two-square piece snapped off
   and lying in front, its broken edge rough.
b  Folding rule — a yellow carpenter's folding rule opened into a zig-zag, each limb marked in black and red, brass
   rivets at the joints.
c  Sand bottle — a clear glass bottle filled with layers of coloured sand, each layer a different depth, the waves
   between them, a cork in the neck.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, circle, poly, shade, f
from .shapes import ellipse, round_poly
from . import kit2
from . import letters as L

TITLES = {"a": "Chocolate bar", "b": "Folding rule", "c": "Sand bottle"}
RIM = "#1a1410"
CHOC = "#5a321c"


# ---------------------------------------------------------------------------------------------------------------- a
def _cell(ic, o, u, v, i, j, inset=0.14):
    """One moulded square of the bar: the cell (grid i, j on the axes u, v from origin o), a raised tile with a lit
    top-left bevel and a shaded bottom-right bevel."""
    def P(a, b):
        return (o[0] + u[0] * a + v[0] * b, o[1] + u[1] * a + v[1] * b)
    a0, a1, b0, b1 = i, i + 1, j, j + 1
    ic.path(poly([P(a0, b0), P(a1, b0), P(a1, b1), P(a0, b1)]), fill="#2e180c")
    t = inset
    outer = [P(a0 + 0.05, b0 + 0.05), P(a1 - 0.05, b0 + 0.05), P(a1 - 0.05, b1 - 0.05), P(a0 + 0.05, b1 - 0.05)]
    inner = [P(a0 + t, b0 + t), P(a1 - t, b0 + t), P(a1 - t, b1 - t), P(a0 + t, b1 - t)]
    ic.path(poly([outer[0], outer[1], inner[1], inner[0]]), fill="#9a6040")      # far bevel: lit
    ic.path(poly([outer[0], inner[0], inner[3], outer[3]]), fill="#8a5434")      # left bevel: lit
    ic.path(poly([outer[1], outer[2], inner[2], inner[1]]), fill="#3a1e0e")      # right bevel: shade
    ic.path(poly([outer[3], inner[3], inner[2], outer[2]]), fill="#2a1408")      # near bevel: shade
    ic.path(poly(inner), fill=CHOC)


def a() -> str:
    ic = Icon()
    ic.contact(140, 206, 112, 12, 0.5)
    # the bar: origin at the near-left corner, u along the bar, v towards the back (oblique view); column 0 is the piece
    # that was snapped off, so the bar runs from column 1 with a rough broken edge
    o = (34, 178)
    u = (34, 0)
    v = (12, -32)
    rows, cols = 3, 5

    def P(a, b):
        return (o[0] + u[0] * a + v[0] * b, o[1] + u[1] * a + v[1] * b)
    T = 14                                                   # thickness
    rough = [P(1, rows)]
    for k in range(5, 0, -1):
        x, y = P(1, k * rows / 6)
        rough.append((x + (-3 if k % 2 else 3), y))
    rough.append(P(1, 0))
    near = [P(1, 0), P(cols, 0), (P(cols, 0)[0], P(cols, 0)[1] + T), (P(1, 0)[0] - 3, P(1, 0)[1] + T)]
    ic.solid(poly(near), ic.lin([(0, "#4a2614"), (1, "#2a140a")], 0, 176, 0, 176 + T), RIM, 1.2)
    ic.solid(poly([P(cols, 0), P(cols, rows)] + rough[:-1] + [P(1, 0)]), "#2e180c", RIM, 1.2)
    # the broken face: rough, lighter (the inside of the chocolate)
    ic.path(poly(rough + [(P(1, 0)[0] - 3, P(1, 0)[1] + T), (P(1, rows)[0] - 3, P(1, rows)[1] + 4)]), fill="#7a4428")
    for i in range(1, cols):
        for j in range(rows):
            _cell(ic, o, u, v, i, j)
    # the red paper sleeve round the right end, gold foil showing at its open edge
    s0, s1 = 3.4, cols + 0.06

    def S(a, b, lift=0.0):
        x, y = P(a, b)
        return (x, y - lift)
    foil = [S(s0 - 0.25, -0.04, 3), S(s0, -0.04, 4), S(s0, rows + 0.04, 4), S(s0 - 0.25, rows + 0.04, 3)]
    ic.solid(poly(foil), ic.lin([(0, "#fff0b0"), (0.4, "#e0b040"), (1, "#8a6010")], foil[0][0], 0, foil[2][0], 0), RIM, 1.0)
    for k in range(6):
        b = (k + 0.5) * rows / 6
        x, y = S(s0 - 0.25, b, 3)
        ic.path(poly([(x - 3, y - 3), (x, y + 3), (x + 2, y - 2)]), fill="#8a6010")
    top = [S(s0, -0.06, 5), S(s1, -0.06, 5), S(s1, rows + 0.06, 5), S(s0, rows + 0.06, 5)]
    ic.solid(poly([top[0], top[1], (top[1][0], top[1][1] + T + 6), (top[0][0], top[0][1] + T + 6)]),
             ic.lin([(0, "#a82018"), (1, "#6a0e0a")], 0, top[0][1], 0, top[0][1] + T + 6), RIM, 1.2)
    ic.solid(poly(top), ic.lin([(0, "#f06a4a"), (0.5, "#d8382a"), (1, "#a82018")], top[3][0], top[3][1], top[1][0], top[1][1]),
             RIM, 1.2)
    band = [S(s0, 1.1, 5), S(s1, 1.1, 5), S(s1, 1.9, 5), S(s0, 1.9, 5)]
    ic.path(poly(band), fill="#f2c040")
    ic.path(poly([S(s0, 1.3, 5), S(s1, 1.3, 5), S(s1, 1.7, 5), S(s0, 1.7, 5)]), fill="#c8901a")
    ic.path(poly([top[0], top[1], (top[1][0], top[1][1] + 4), (top[0][0], top[0][1] + 4)]), fill="#ffffff", op=0.25)
    # the snapped piece: one column of two squares lying apart in front, the same way up
    po = (6, 236)

    def Q(a, b):
        return (po[0] + u[0] * a + v[0] * b, po[1] + u[1] * a + v[1] * b)
    ic.solid(poly([Q(0, 0), Q(1, 0), (Q(1, 0)[0], Q(1, 0)[1] + 12), (Q(0, 0)[0], Q(0, 0)[1] + 12)]), "#3a1e0e", RIM, 1.1)
    ic.solid(poly([Q(0, 0), Q(1, 0), Q(1, 2), Q(0, 2)]), "#2e180c", RIM, 1.1)
    for j in range(2):
        _cell(ic, po, u, v, 0, j)
    ic.path(poly([Q(1, 0), Q(1, 2), (Q(1, 2)[0] + 3, Q(1, 2)[1] + 4), (Q(1, 0)[0] + 3, Q(1, 0)[1] + 12)]), fill="#7a4428")
    return ic.svg()


# ---------------------------------------------------------------------------------------------------------------- b
WOOD = "#f0c04a"


def _limb(ic, x, y, deg, n, L_=104, W=20):
    """One limb of the rule from its joint at (x, y), turned deg degrees: a yellow strip with tick marks and a number."""
    with ic.group(transform=f"translate({f(x)} {f(y)}) rotate({f(deg)})"):
        ic.solid(rrect(-W / 2, -W / 2, L_ + W, W, 3), ic.lin([(0, "#fff0a0"), (0.4, WOOD), (1, "#a8761a")], 0, -W / 2, 0, W / 2),
                 RIM, 1.2)
        for k in range(1, 20):
            t = k * L_ / 20
            h = 8 if k % 5 == 0 else 5
            ic.path(rrect(t - 0.9, -W / 2, 1.8, h, 0.4), fill="#1a1410")
        ic.add(L.paths(str(n), L_ * 0.5, 4, 7, "#c8201a"))
        ic.path(rrect(-W / 2 + 2, -W / 2 + 1.5, L_ + W - 4, 2.4, 1.2), fill="#ffffff", op=0.45)


def _rivet(ic, x, y):
    ic.path(circle(x, y, 7.4), fill=RIM)
    ic.path(circle(x, y, 6), fill=ic.rad([(0, "#fff0b8"), (0.5, "#c8981e"), (1, "#5a400e")], x - 2, y - 2, 8))


def b() -> str:
    ic = Icon()
    ic.contact(128, 226, 116, 9, 0.5)
    # a zig-zag of four limbs: joints low, high, low, high
    pts = [(24, 206), (80, 112), (136, 206), (192, 112), (236, 186)]
    for k in range(4):
        (x0, y0), (x1, y1) = pts[k], pts[k + 1]
        L_ = math.hypot(x1 - x0, y1 - y0)
        deg = math.degrees(math.atan2(y1 - y0, x1 - x0))
        _limb(ic, x0, y0, deg, (k + 1) * 20, L_)
    for p in pts[1:-1]:
        _rivet(ic, *p)
    _rivet(ic, *pts[0])
    return ic.svg()


# ---------------------------------------------------------------------------------------------------------------- c
SANDS = ["#e8e0cc", "#3aa8b8", "#e8a43a", "#c84a3a", "#7a4aa0", "#f2d890", "#2a6a9a"]


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 72, 8, 0.55)
    X0, X1, Y0, Y1, R = 66, 190, 76, 230, 20
    NX0, NX1 = 108, 148
    bottle = (f"M{NX0} 36V{Y0 - 14}C{NX0} {Y0 - 4} {X0} {Y0 - 8} {X0} {Y0 + 22}V{Y1 - R}Q{X0} {Y1} {X0 + R} {Y1}H{X1 - R}"
              f"Q{X1} {Y1} {X1} {Y1 - R}V{Y0 + 22}C{X1} {Y0 - 8} {NX1} {Y0 - 4} {NX1} {Y0 - 14}V36Z")
    ic.solid(bottle, ic.lin([(0, "#dfe8ec"), (0.5, "#b8c8d0"), (1, "#8aa0aa")], X0, 0, X1, 0), "#24343c", 1.3)
    # the sand: from the top layer down, each layer drawn from its wavy top to the floor (the next one covers the rest)
    gx0, gx1, gy1, gr = X0 + 5, X1 - 5, Y1 - 5, R - 5
    tops = [96, 118, 136, 160, 176, 194, 210]
    for k, (ytop, col) in enumerate(zip(tops, SANDS)):
        amp = 5 + (k % 3) * 2
        ph = k * 1.7
        n = 16
        wave = []
        for i in range(n + 1):
            x = gx0 + (gx1 - gx0) * i / n
            wave.append((x, ytop + amp * math.sin(i / n * math.pi * 2.2 + ph)))
        d = "M" + " L".join(f"{f(x)} {f(y)}" for x, y in wave)
        d += f"V{f(gy1 - gr)}Q{f(gx1)} {f(gy1)} {f(gx1 - gr)} {f(gy1)}H{f(gx0 + gr)}Q{f(gx0)} {f(gy1)} {f(gx0)} {f(gy1 - gr)}Z"
        ic.path(d, fill=ic.lin([(0, shade(col, 0.25)), (0.5, col), (1, shade(col, -0.35))], gx0, 0, gx1, 0))
    # glass in front: a sheen band on the left, a narrow one on the right, the neck's thickness
    ic.path(f"M{X0 + 8} {Y0 + 26}H{X0 + 18}V{Y1 - 24}H{X0 + 8}Z", fill="#ffffff", op=0.45)
    ic.path(f"M{X1 - 14} {Y0 + 34}H{X1 - 10}V{Y1 - 34}H{X1 - 14}Z", fill="#ffffff", op=0.3)
    ic.path(f"M{NX0 + 6} 40H{NX0 + 12}V{Y0 - 14}H{NX0 + 6}Z", fill="#ffffff", op=0.45)
    # the lip and the cork
    ic.solid(rrect(NX0 - 6, 34, NX1 - NX0 + 12, 12, 5), ic.lin([(0, "#e8f0f4"), (1, "#7a909a")], 0, 34, 0, 46), "#24343c", 1.1)
    ic.solid(round_poly([(NX0 + 2, 6), (NX1 - 2, 6), (NX1 - 4, 38), (NX0 + 4, 38)], 5),
             ic.lin([(0, "#e8c08a"), (0.5, "#c8945a"), (1, "#7a5430")], NX0, 0, NX1, 0), RIM, 1.2)
    for k in range(9):
        x = NX0 + 8 + (k * 13) % 26
        y = 12 + (k * 7) % 22
        ic.path(circle(x, y, 1.6), fill="#8a6038")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
