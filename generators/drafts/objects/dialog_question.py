"""Dialog question: three different objects that ask (letters match the other dialogs: a signs, b objects, c lights).
a  Question sign — a round blue enamel sign with a raised white question mark, bolted to a galvanised post.
   (round 2, SKEUOPEAR SR, the user: "fix the question mark": the block-and-ring mark became a designed glyph outline,
   Inter Bold's "?" at true proportions, raised with a pressed shadow; the sheen is a filled crescent, not a hairline.)
b  Mystery crate — a slatted pine crate with its lid pushed aside, a big question mark stencilled on its front.
c  Marquee question mark — a question mark made of warm glowing bulbs set in a dark red theatre panel.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse, post, bolt, round_poly
from .emblems import mark
from . import letters as L
from .kit2 import round_rim, crescent

TITLES = {"a": "Question sign", "b": "Mystery crate", "c": "Marquee question mark"}
PINE = "#d8a868"


def enamel_round_sign(ic: Icon, cx, cy, R, col, mark_name, mark_scale=0.62):
    """A round enamel sign: steel rim, coloured enamel, a raised white mark with its shadow, bolts, a sheen."""
    ic.path(circle(cx, cy, R + 1.5), fill=shade(col, -0.75))
    ic.path(circle(cx, cy, R), fill=ic.lin([(0, "#f5f6f7"), (0.5, "#b4b9bf"), (1, "#686e75")], cx - R, cy - R, cx + R, cy + R))
    ic.path(circle(cx, cy, R - 5.9), fill=shade(col, -0.6))
    ic.path(circle(cx, cy, R - 5), fill=ic.rad([(0, shade(col, 0.3)), (0.55, col), (1, shade(col, -0.4))], cx - R * 0.4, cy - R * 0.5, R * 1.5))
    s = R * mark_scale
    for d, rule in mark(mark_name, cx, cy + 2.6, s):
        ic.path(d, fill=shade(col, -0.55), op=0.85, extra=f' fill-rule="{rule}"')
    for d, rule in mark(mark_name, cx, cy, s):
        ic.path(d, fill=ic.lin([(0, "#ffffff"), (1, "#dfe5ec")], 0, cy - s, 0, cy + s), extra=f' fill-rule="{rule}"')
    for a in (0, 180):
        bx, by = cx + (R - 16) * math.cos(math.radians(a)), cy + (R - 16) * math.sin(math.radians(a))
        bolt(ic, bx, by, 4.3)
    ic.path(f"M{f(cx - R + 8)} {f(cy - 10)}A{R - 8} {R - 8} 0 0 1 {f(cx - 10)} {f(cy - R + 8)}", stroke="#fff", sw=6, op=0.25, extra=' stroke-linecap="round"')
    ic.path(f"M{f(cx - R + 1.4)} {f(cy)}A{R - 1.4} {R - 1.4} 0 0 1 {f(cx)} {f(cy - R + 1.4)}", stroke="#fff", sw=1.3, op=0.75)


def question_glyph(cx, cy, h) -> str:
    """Inter Bold's "?" (SIL OFL, letters_inter.json) centred on (cx, cy) with cap height h, at its true width: a mark
    with designed curves and an even stroke, instead of the ring sector + block of emblems.mark("question")."""
    g = L._g3("?")
    k = h / 100
    x = cx - (g["x0"] + g["x1"]) / 2 * k
    return L._place(g["d"], x, cy - h / 2, k, k)


def a() -> str:
    ic = Icon()
    ic.contact(128, 220, 40, 6, 0.55)
    post(ic, 128, 160, 216)
    cx, cy, R, col = 128, 94, 84, "#2468c4"
    face = round_rim(ic, cx, cy, R, band=7, dark=shade(col, -0.75), lit="#f5f6f7", mid="#b4b9bf", shade_="#686e75")
    ic.path(circle(cx, cy, face), fill=ic.rad([(0, shade(col, 0.3)), (0.55, col), (1, shade(col, -0.4))],
                                             cx - R * 0.4, cy - R * 0.5, R * 1.5))
    h = 104
    ic.path(question_glyph(cx + 2.5, cy + 3.5, h), fill=shade(col, -0.6), op=0.8)          # pressed shadow
    ic.path(question_glyph(cx, cy, h), fill=ic.lin([(0, "#ffffff"), (1, "#d9e1ea")], 0, cy - h / 2, 0, cy + h / 2))
    for bx in (cx - R + 17, cx + R - 17):
        bolt(ic, bx, cy, 4.3)
    crescent(ic, cx, cy, face - 1, 7, 185, 265, "#ffffff", 0.32)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 226, 112, 8, 0.6)
    X, Y, W, H = 30, 84, 196, 138
    # lid pushed back and aside, sticking out at the top right
    with ic.group(transform="rotate(-12 200 70)"):
        ic.solid(poly([(70, 52), (238, 52), (232, 84), (64, 84)]), ic.lin([(0, shade(PINE, 0.25)), (1, shade(PINE, -0.3))], 0, 52, 0, 84), "#3a2410", 1.3)
        for k in range(3):
            ic.path(f"M{74 + k * 2} {60 + k * 8}H{230 - k * 2}", stroke=shade(PINE, -0.35), sw=1.2)
    # inside of the crate, dark straw
    ic.solid(poly([(X, Y), (X + W, Y), (X + W - 12, Y - 18), (X + 12, Y - 18)]), "#2a1a0a", "#1a0e04", 1.2)
    for k in range(9):
        ic.path(f"M{X + 20 + k * 18} {Y - 4}Q{X + 30 + k * 18} {Y - 18} {X + 40 + k * 18} {Y - 6}", stroke="#e8c870", sw=2, extra=' stroke-linecap="round"')
    # front: four horizontal slats with gaps, two vertical battens, nails
    for k in range(4):
        y = Y + k * 35
        ic.solid(rrect(X, y, W, 32, 2), ic.lin([(0, shade(PINE, 0.2 - k * 0.05)), (1, shade(PINE, -0.15 - k * 0.05))], 0, y, 0, y + 32), "#3a2410", 1.2)
        for j in range(3):
            ic.path(f"M{X + 4} {y + 8 + j * 8}C{X + 60} {y + 6 + j * 8} {X + 140} {y + 11 + j * 8} {X + W - 4} {y + 8 + j * 8}", stroke=shade(PINE, -0.12), sw=0.9)
    for x in (X + 6, X + W - 30):
        ic.solid(rrect(x, Y - 2, 24, H + 2, 2), ic.lin([(0, shade(PINE, 0.05)), (1, shade(PINE, -0.3))], x, 0, x + 24, 0), "#3a2410", 1.2)
        for y in (Y + 14, Y + H - 14):
            ic.path(circle(x + 12, y, 2.6), fill="#3a3d42")
    # stencilled question mark (ink with stencil bridges)
    for d, rule in mark("question", 128, Y + 70, 56):
        ic.path(d, fill="#2a1a10", op=0.85, extra=f' fill-rule="{rule}"')
    ic.path(f"M100 {Y + 34}L106 {Y + 46}", stroke=shade(PINE, 0.05), sw=3)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 104, 7, 0.6)
    X, Y, W, H = 24, 14, 208, 210
    ic.solid(rrect(X, Y, W, H, 12), ic.lin([(0, "#7a1a1e"), (1, "#3a0a0e")], 0, Y, 0, Y + H), "#1a0204", 1.4)
    ic.path(rrect(X + 10, Y + 10, W - 20, H - 20, 6), stroke="#d8a83a", sw=2.4)
    ic.path(rrect(X + 10, Y + 10, W - 20, H - 20, 6), fill="#2a0608")
    # bulbs along the question mark: an arc, the stem and the dot
    pts = []
    cx, cy, r = 128, 82, 44
    for k in range(13):
        a = math.radians(170 + k * 20.5)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    pts += [(128, 138), (128, 156)]
    dot = (128, 190)
    ic.path(circle(128, 120, 110), fill=ic.rad([(0, "#ffd070", 0.35), (1, "#ffd070", 0)], 128, 120, 110))
    for (x, y) in pts + [dot]:
        ic.path(circle(x, y, 12), fill=ic.rad([(0, "#ffd890", 0.7), (1, "#ffd890", 0)], x, y, 12))
        ic.path(circle(x, y, 6.2), fill="#3a2a10")
        ic.path(circle(x, y, 5.2), fill=ic.rad([(0, "#ffffff"), (0.4, "#fff2b8"), (1, "#f2a83a")], x - 1.2, y - 1.6, 6))
    for k in range(10):
        x = X + 22 + k * 18.4
        ic.path(circle(x, Y + H - 16, 2.4), fill="#f2c14a")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
