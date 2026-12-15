"""Battery: three objects that store electricity, each in a different age.
   (round 2, SKEUOPEAR SR3, 2026-12-01, the user: "Redo all three" — the emerald big cell, the car battery and the tower
   UPS are rejected and kept in history; never reuse them.)
a  Voltaic pile — the first battery: a column of copper and zinc discs with brine-soaked felt between them, held by
   two glass rods between a walnut base and cap, a brass terminal knob at each end.
b  Lemon battery — a ripe lemon with a copper strip and a zinc nail pushed in, red and black wires rising to a little
   green LED that glows above it.
c  Lantern battery — a square 6-volt dry cell in a red and cream paper wrap, the 6V printed on its front, two coiled
   steel spring terminals on its top.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, circle, poly, shade, f
from .shapes import ellipse, round_poly
from . import kit2
from . import letters as L

TITLES = {"a": "Voltaic pile", "b": "Lemon battery", "c": "Lantern battery"}
RIM = "#1a1c1f"
WALNUT = "#7a4c2c"


def _band(x0, x1, y, h, ry):
    """The front face of a disc in the stack: a band whose top and bottom edges bow down (seen from a little above)."""
    rx = (x1 - x0) / 2
    return (f"M{f(x0)} {f(y)}A{f(rx)} {f(ry)} 0 0 0 {f(x1)} {f(y)}V{f(y + h)}"
            f"A{f(rx)} {f(ry)} 0 0 1 {f(x0)} {f(y + h)}Z")


def _knob(ic, cx, cy):
    """A brass terminal knob: a knurled cylinder with a domed top."""
    ic.solid(rrect(cx - 9, cy - 4, 18, 16, 3), ic.lin([(0, "#7a5a18"), (0.3, "#f2d88a"), (0.7, "#b8902e"), (1, "#5a400e")],
                                                     cx - 9, 0, cx + 9, 0), RIM, 1.0)
    for k in range(3):
        ic.path(rrect(cx - 6 + k * 5, cy - 2, 2, 12, 1), fill="#6a4c12")
    ic.solid(ellipse(cx, cy - 4, 11, 4.5), ic.lin([(0, "#fff0b8"), (1, "#a8801e")], cx - 11, 0, cx + 11, 0), RIM, 1.0)


# ---------------------------------------------------------------------------------------------------------------- a
def a() -> str:
    ic = Icon()
    ic.contact(128, 232, 110, 8, 0.55)
    wood = ic.lin([(0, "#4a2a16"), (0.25, "#a8744a"), (0.6, WALNUT), (1, "#3a2010")], 20, 0, 236, 0)
    wood_top = ic.lin([(0, "#b88456"), (1, "#8a5a36")], 0, 190, 0, 222)
    # the base: a walnut board seen a little from above
    ic.solid(_band(20, 236, 206, 16, 20), wood, RIM, 1.3)
    ic.path(ellipse(128, 206, 108, 20), fill=wood_top)
    kit2.level_line(ic, 60, 200, 196, 200, "#7a4c2c", 1.0, 0.6)
    kit2.level_line(ic, 44, 210, 212, 210, "#7a4c2c", 1.0, 0.6)
    X0, X1 = 70, 186
    rods = (52, 204)
    # the stack: felt, copper, zinc repeated from the base up
    copper = ic.lin([(0, "#6a3418"), (0.22, "#f0a878"), (0.5, "#c8703a"), (1, "#5a2810")], X0, 0, X1, 0)
    zinc = ic.lin([(0, "#5a6066"), (0.22, "#f0f2f4"), (0.5, "#a8b0b6"), (1, "#4a5056")], X0, 0, X1, 0)
    felt = ic.lin([(0, "#3a2416"), (0.3, "#8a6446"), (1, "#2e1c10")], X0, 0, X1, 0)
    ry = 12
    y = 196
    layers = []
    while y > 62:
        for name, h in (("felt", 4), ("copper", 6), ("zinc", 6)):
            y -= h
            layers.append((name, y, h))
    # dark core behind everything so no seam shows between bands
    ic.path(f"M{X0 - 1.3} {y - 1}V197A{(X1 - X0) / 2 + 1.3} {ry + 1} 0 0 0 {X1 + 1.3} 197V{y - 1}Z", fill=RIM)
    for name, yy, h in layers:
        ic.path(_band(X0, X1, yy, h, ry), fill={"felt": felt, "copper": copper, "zinc": zinc}[name])
    top = layers[-1][1]
    # the cap: a walnut disc with the top knob
    ic.solid(_band(X0 - 14, X1 + 14, top - 16, 14, ry + 2), wood, RIM, 1.2)
    ic.path(ellipse(128, top - 16, (X1 - X0) / 2 + 14, ry + 2), fill=wood_top)
    _knob(ic, 128, top - 22)
    # the two front glass rods, plumb, through the cap into the base
    for x in rods:
        ic.solid(rrect(x - 5, top - 10, 10, 210 - top + 10, 4), ic.lin([(0, "#6a8a96"), (0.3, "#f4fbff"), (0.55, "#bcd6e0"),
                                                                       (1, "#5a7a86")], x - 5, 0, x + 5, 0), RIM, 1.0)
        ic.path(ellipse(x, 210, 9, 3.6), fill="#3a2414")
        ic.path(ellipse(x, top - 12, 9, 3.6), fill="#3a2414")
    _knob(ic, 170, 218)
    # the copper's sheen: a filled band on the left of the stack
    ic.path(f"M{X0 + 12} {top + 4}H{X0 + 20}V{190}H{X0 + 12}Z", fill="#ffffff", op=0.25)
    return ic.svg()


# ---------------------------------------------------------------------------------------------------------------- b
def b() -> str:
    ic = Icon()
    ic.contact(122, 226, 98, 10, 0.55)
    # the wires first: red from the copper strip, black from the nail, rising to the LED legs
    kit2.rod(ic, "M92 128C86 96 96 70 118 62", core=5, rim=1.6, dark="#3a0a0a", body="#d0302a", light="#ff9a8a")
    kit2.rod(ic, "M170 124C176 94 162 70 138 62", core=5, rim=1.6, dark="#000000", body="#30343a", light="#8a9098")
    # the LED: two steel legs, a green dome glowing
    for x in (122, 134):
        ic.path(rrect(x - 1.6, 44, 3.2, 20, 1.2), fill="#5a6068")
        ic.path(rrect(x - 0.6, 44, 1.2, 20, 0.6), fill="#e8ecf0")
    ic.path(circle(128, 30, 34), fill=ic.rad([(0, "#a8ff90", 0.55), (0.45, "#5ae05a", 0.18), (1, "#5ae05a", 0)], 128, 30, 34))
    ic.solid(rrect(114, 38, 28, 8, 2), ic.lin([(0, "#c8ffb8"), (1, "#2a9a3a")], 114, 0, 142, 0), "#0a3a14", 1.0)
    ic.solid("M116 38V26A12 12 0 0 1 140 26V38Z", ic.rad([(0, "#f4ffe8"), (0.4, "#8aff70"), (1, "#1a9a2a")], 124, 22, 18),
             "#0a3a14", 1.0)
    ic.path("M120 34V27A7 7 0 0 1 126 20L127 23A5 5 0 0 0 123 28V34Z", fill="#ffffff", op=0.7)
    # the lemon: an oval with a nub at each end, lit from the top-left
    lem = ("M22 170C22 148 36 140 54 128C84 108 160 104 196 124C214 134 226 146 236 160C226 166 220 178 214 190"
           "C190 222 90 226 52 206C36 198 28 186 22 170Z")
    ic.solid(lem, ic.rad([(0, "#fff6a0"), (0.4, "#f8d830"), (0.8, "#d8a810"), (1, "#8a6408")], 96, 132, 150, sx=1, sy=0.7),
             "#3a2a04", 1.3)
    # pores: small darker dimples scattered (hashed, not in rows), each with a lit lip
    for k in range(90):
        x = 36 + (math.sin(k * 12.9898) * 43758.5453 % 1) * 190
        y = 118 + (math.sin(k * 78.233) * 12345.678 % 1) * 98
        dx, dy = (x - 128) / 100, (y - 166) / 52
        if dx * dx + dy * dy < 0.82:
            ic.path(circle(x + 0.7, y + 0.7, 1.5), fill="#fff2a0")
            ic.path(circle(x, y, 1.4), fill="#c09410")
    # nub ends and a little green leaf at the stem end
    ic.path(round_poly([(226, 154), (240, 158), (238, 166), (226, 168)], 3), fill="#c89810")
    ic.solid("M30 158C20 140 4 138 2 122C18 118 34 130 36 150Z", ic.lin([(0, "#7acc4a"), (1, "#2a6a1a")], 4, 120, 36, 156),
             "#143a0a", 1.0)
    ic.path("M6 124C16 128 28 136 33 150L31 151C26 138 16 130 5 126Z", fill="#c8f0a0", op=0.7)
    # sheen: a filled crescent-like band at the top-left of the skin
    ic.path("M58 138C84 120 130 114 168 120L166 126C130 120 88 128 62 144Z", fill="#ffffff", op=0.45)
    # the copper strip pushed in (its slot shadow first), then the zinc nail
    ic.path(ellipse(92, 132, 14, 4), fill="#6a4a06")
    ic.solid(rrect(84, 108, 16, 26, 2), ic.lin([(0, "#6a3418"), (0.3, "#f8b888"), (0.6, "#c8703a"), (1, "#5a2810")], 84, 0, 100, 0),
             "#2a1206", 1.0)
    ic.path(circle(92, 116, 3.4), fill="#3a1a08")
    ic.path(ellipse(170, 128, 8, 3), fill="#6a4a06")
    ic.solid(rrect(166, 104, 8, 26, 2), ic.lin([(0, "#4a5056"), (0.35, "#eef0f2"), (1, "#4a5056")], 166, 0, 174, 0), RIM, 1.0)
    ic.solid(ellipse(170, 104, 12, 4.5), ic.lin([(0, "#f4f6f8"), (1, "#6a7076")], 158, 0, 182, 0), RIM, 1.0)
    return ic.svg()


# ---------------------------------------------------------------------------------------------------------------- c
RED = "#c8302a"
CREAM = "#f2e6c8"


def _coil(ic, d, body, light):
    """One half-turn of the spring: rim, body, an offset light stripe, all opaque (24 half-turns would break the
    translucent-layer budget with kit2.rod's 0.85 stripe; same geometry otherwise)."""
    lc = ' stroke-linecap="round" stroke-linejoin="round"'
    ic.path(d, stroke="#1a1c1f", sw=7, extra=lc)
    ic.path(d, stroke=body, sw=4, extra=lc)
    ic.path(d, stroke=light, sw=1.6, extra=lc + ' transform="translate(-0.9 -0.9)" data-qa="hairline rod"')


def _spring(ic, cx, base_y, turns=6, rx=11, ry=3.6, pitch=7.0):
    """A steel coil spring standing on the battery top: back halves of each turn in shade, front halves lit."""
    top = base_y - turns * pitch
    for k in range(turns):
        y = base_y - k * pitch
        _coil(ic, f"M{f(cx - rx)} {f(y)}A{f(rx)} {f(ry)} 0 0 1 {f(cx + rx)} {f(y - pitch / 2)}", "#5a6068", "#8a9098")
    for k in range(turns):
        y = base_y - k * pitch
        _coil(ic, f"M{f(cx + rx)} {f(y - pitch / 2)}A{f(rx)} {f(ry)} 0 0 1 {f(cx - rx)} {f(y - pitch)}", "#b8bec6", "#ffffff")
    ic.solid(ellipse(cx - rx, top, 4, 4), "#c8ced6", "#1a1c1f", 1.0)


def c() -> str:
    ic = Icon()
    ic.contact(122, 232, 104, 10, 0.55)
    # the block in three-quarter view: front face, right side, top face
    FX0, FX1, FY0, FY1 = 30, 170, 96, 226
    DX, DY = 52, -30
    front = [(FX0, FY0), (FX1, FY0), (FX1, FY1), (FX0, FY1)]
    side = [(FX1, FY0), (FX1 + DX, FY0 + DY), (FX1 + DX, FY1 + DY), (FX1, FY1)]
    topf = [(FX0, FY0), (FX0 + DX, FY0 + DY), (FX1 + DX, FY0 + DY), (FX1, FY0)]
    ic.path(round_poly([(FX0, FY0), (FX0 + DX, FY0 + DY), (FX1 + DX, FY0 + DY), (FX1 + DX, FY1 + DY), (FX1, FY1),
                        (FX0, FY1)], 4), fill=RIM, stroke=RIM, sw=2.6, extra=' stroke-linejoin="round"')
    # front: cream wrap with a red band on top and at the foot, the 6V on it
    ic.path(poly(front), fill=ic.lin([(0, "#fffaf0"), (1, "#d8c8a0")], FX0, 0, FX1, 0))
    ic.path(poly([(FX0, FY0), (FX1, FY0), (FX1, FY0 + 34), (FX0, FY0 + 34)]),
            fill=ic.lin([(0, "#e8584a"), (1, "#a82018")], FX0, 0, FX1, 0))
    ic.path(poly([(FX0, FY1 - 22), (FX1, FY1 - 22), (FX1, FY1), (FX0, FY1)]),
            fill=ic.lin([(0, "#d8463a"), (1, "#8a1a12")], FX0, 0, FX1, 0))
    ic.add(L.paths("6V", (FX0 + FX1) / 2 + 1.4, 160 + 1.4, 46, "#7a1a12"))
    ic.add(L.paths("6V", (FX0 + FX1) / 2, 160, 46, RED))
    # a lightning bolt printed in the top band (filled, cream)
    ic.path(poly([(96, FY0 + 6), (84, FY0 + 20), (96, FY0 + 20), (88, FY0 + 30), (108, FY0 + 14), (96, FY0 + 14), (104, FY0 + 6)]),
            fill=CREAM)
    for k in range(5):
        ic.path(rrect(118 + k * 9, FY0 + 14, 5, 6, 1), fill=CREAM)
    # side: the wrap in shade, the bands carried round
    ic.path(poly(side), fill=ic.lin([(0, "#b8a880"), (1, "#7a6a48")], FX1, 0, FX1 + DX, 0))
    ic.path(poly([(FX1, FY0), (FX1 + DX, FY0 + DY), (FX1 + DX, FY0 + DY + 34), (FX1, FY0 + 34)]), fill="#8a2018")
    ic.path(poly([(FX1, FY1 - 22), (FX1 + DX, FY1 + DY - 22), (FX1 + DX, FY1 + DY), (FX1, FY1)]), fill="#6a140e")
    # top: a dark composition board with a rolled tin edge
    ic.path(poly(topf), fill=ic.lin([(0, "#5a5a56"), (1, "#2a2a28")], FX0, FY0 + DY, FX1 + DX, FY0))
    ic.path(poly([(FX0, FY0), (FX1, FY0), (FX1, FY0 + 4), (FX0, FY0 + 4)]), fill="#c8ccd0")
    ic.path(poly([(FX1, FY0), (FX1 + DX, FY0 + DY), (FX1 + DX, FY0 + DY + 4), (FX1, FY0 + 4)]), fill="#8a9096")
    # the two spring terminals, each on a brass washer
    for cx, cy in ((86, 82), (150, 76)):
        ic.solid(ellipse(cx, cy, 16, 6), ic.lin([(0, "#f2d88a"), (1, "#8a6a1e")], cx - 16, 0, cx + 16, 0), RIM, 1.0)
        _spring(ic, cx, cy - 2, turns=6)
    # sheen down the front-left edge of the wrap
    ic.path(poly([(FX0 + 6, FY0 + 38), (FX0 + 14, FY0 + 38), (FX0 + 14, FY1 - 26), (FX0 + 6, FY1 - 26)]), fill="#ffffff", op=0.3)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
