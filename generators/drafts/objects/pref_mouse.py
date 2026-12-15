"""Mouse (preferences-desktop-mouse) — round AC (IC3, 2026-11-25). The user picked a (the Glossy 10.8 mouse: "improve the
edges smoothness, and make it more depthy"); b and c were recolours of a, so they are two new objects (the mouse device
part already has a desk mouse, a trackball and a gaming mouse):
a  Glossy mouse — the white one-piece mouse of the earlier round with real depth: its grey side skirt under the shell,
   one soft gloss on the shell, a fine seam down the middle, its shadow on the desk.
b  Pointer on a pad — the arrow pointer itself, a thick white arrow with a black edge, standing on a round blue mouse
   mat: the setting moves this.
c  Ball mouse, upside down — a putty-coloured ball mouse on its back: the grey ball in its turning lock ring, four
   skid feet, a serial label, the cable leaving at the top.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse, bolt
from . import kit2

TITLES = {"a": "Glossy mouse", "b": "Pointer on a pad", "c": "Ball mouse, upside down"}
RIM = "#15181b"


def _shell(cx, cy, w, h):
    """A mouse seen from above: rounder at the back (bottom), a little narrower at the front (top)."""
    return (f"M{f(cx)} {f(cy - h / 2)}C{f(cx + w * 0.46)} {f(cy - h / 2)} {f(cx + w / 2)} {f(cy - h * 0.12)} {f(cx + w / 2)} {f(cy + h * 0.1)}"
            f"C{f(cx + w / 2)} {f(cy + h * 0.38)} {f(cx + w * 0.3)} {f(cy + h / 2)} {f(cx)} {f(cy + h / 2)}"
            f"C{f(cx - w * 0.3)} {f(cy + h / 2)} {f(cx - w / 2)} {f(cy + h * 0.38)} {f(cx - w / 2)} {f(cy + h * 0.1)}"
            f"C{f(cx - w / 2)} {f(cy - h * 0.12)} {f(cx - w * 0.46)} {f(cy - h / 2)} {f(cx)} {f(cy - h / 2)}Z")


def a() -> str:
    ic = Icon()
    cx, cy, w, h = 128, 116, 122, 200
    ic.contact(cx + 6, 222, 74, 10, 0.55)
    # the side skirt: the same outline 12 units lower, grey plastic (the mouse's thickness)
    ic.solid(_shell(cx, cy + 12, w, h - 6), ic.lin([(0, "#c8ccd2"), (0.6, "#8e949b"), (1, "#5c6168")], cx - w / 2, 0, cx + w / 2, 0), RIM, 1.3)
    # the shell: white, lit from the top-left, shading to grey at the right and the back
    ic.path(_shell(cx, cy, w, h), fill=ic.rad([(0, "#ffffff"), (0.55, "#f2f4f6"), (0.85, "#d2d7dc"), (1, "#b4bac1")],
                                             cx - 22, cy - 40, h * 0.62, sy=1.3))
    # the seam between the two buttons (plumb, short, low contrast) and the gloss as one filled crescent shape
    kit2.level_line(ic, cx, cy - h / 2 + 8, cx, cy - h * 0.12, "#b8bec5", 2.0)
    ic.path(f"M{cx - 44} {cy - 30}C{cx - 40} {cy - 76} {cx - 14} {cy - 92} {cx + 10} {cy - 94}"
            f"C{cx - 14} {cy - 80} {cx - 32} {cy - 60} {cx - 36} {cy - 24}Z", fill="#ffffff", op=0.9)
    # a soft reflection of the desk along the back edge of the shell
    ic.path(_shell(cx, cy, w, h), fill=ic.lin([(0, "#000", 0), (0.8, "#000", 0), (1, "#000", 0.12)], 0, cy - h / 2, 0, cy + h / 2))
    return ic.svg()


def b() -> str:
    ic = Icon()
    # the mat: a round blue cloth pad seen at an angle, its stitched rim as a level-lit band
    ic.contact(128, 214, 112, 10, 0.5)
    ic.path(ellipse(128, 196, 112, 30), fill=RIM)
    ic.path(ellipse(128, 194, 110.6, 28.6), fill=ic.lin([(0, "#2a5ea8"), (1, "#163a70")], 0, 166, 0, 222))
    ic.path(ellipse(128, 192, 100, 22), fill=ic.rad([(0, "#4a86d0"), (1, "#244e90")], 110, 184, 100, sy=0.25))
    # the arrow pointer, standing: its thickness (grey) as faces between the front outline and a copy 10 units to the right,
    # then the white face with its black edge
    pts = [(0, 0), (0, 150), (36, 116), (60, 170), (84, 160), (60, 108), (108, 108)]
    ox, oy = 70, 34
    P = [(ox + x, oy + y) for x, y in pts]
    D = [(x + 12, y + 4) for x, y in P]
    for i in range(len(P)):
        a1, a2 = P[i], P[(i + 1) % len(P)]
        b1, b2 = D[i], D[(i + 1) % len(P)]
        ic.path(poly([a1, a2, b2, b1]), fill="#15181b", stroke="#15181b", sw=2.4, extra=' stroke-linejoin="round"')
    for i in range(len(P)):
        a1, a2 = P[i], P[(i + 1) % len(P)]
        b1, b2 = D[i], D[(i + 1) % len(P)]
        nx = a2[1] - a1[1]
        col = "#9aa0a8" if nx >= 0 else "#6a7078"
        ic.path(poly([a1, a2, b2, b1]), fill=col)
    ic.path(poly(P), fill="#15181b", stroke="#15181b", sw=7, extra=' stroke-linejoin="round"')
    ic.path(poly(P), fill=ic.lin([(0, "#ffffff"), (1, "#e0e4e8")], ox, oy, ox + 100, oy + 170))
    # its shadow on the mat
    ic.path(ellipse(150, 200, 46, 8), fill="#0a1a38", op=0.45)
    return ic.svg()


def c() -> str:
    ic = Icon()
    cx, cy, w, h = 128, 128, 140, 196
    ic.contact(cx, 230, 76, 8, 0.5)
    # the cable, leaving the front (now at the top) and curling away
    kit2.rod(ic, f"M{cx} {cy - h / 2 + 6}C{cx} 6 {cx + 70} 4 {cx + 96} 24", core=6, rim=1.6, body="#d8d0bc", light="#fbf6ea")
    # the underside: putty plastic, flat, a lighter rim band showing the curved sides
    ic.solid(_shell(cx, cy, w, h), ic.lin([(0, "#e4dcc8"), (1, "#b8ae96")], cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), RIM, 1.3)
    ic.path(_shell(cx, cy + 2, w - 20, h - 22), fill=ic.lin([(0, "#cfc6b0"), (1, "#a89e86")], 0, cy - h / 2, 0, cy + h / 2))
    # four skid feet (dark smooth pads)
    for fx, fy in ((cx - 44, cy - 62), (cx + 44, cy - 62), (cx - 46, cy + 56), (cx + 46, cy + 56)):
        ic.path(rrect(fx - 9, fy - 6, 18, 12, 6), fill="#3a3830")
        ic.path(rrect(fx - 7, fy - 5, 10, 4, 2), fill="#6a675c")
    # the lock ring: one rim, a lit band, notches, the ball inside it
    bx, by, r = cx, cy + 6, 40
    face = kit2.round_rim(ic, bx, by, r, band=10, lit="#efe8d6", mid="#b8ae96", shade_="#6a6250")
    for k in range(8):
        a0 = math.radians(k * 45 + 22)
        nx_, ny_ = bx + (r - 5) * math.cos(a0), by + (r - 5) * math.sin(a0)
        ic.path(circle(nx_, ny_, 2.6), fill="#6a6250")
    ic.path(circle(bx, by, face), fill="#2a2a28")
    ic.path(circle(bx, by, face - 3), fill=ic.rad([(0, "#c8ccd0"), (0.5, "#7a7f85"), (1, "#3a3d41")], bx - 9, by - 10, face))
    kit2.crescent(ic, bx, by, face - 4, 5, 200, 260, "#ffffff", 0.7)
    # the label: a silver sticker with printed bars and a barcode (plumb bars)
    ic.solid(rrect(cx - 30, cy + 58, 60, 24, 2), "#e8eaec", RIM, 0.8)
    for k, w_ in enumerate((40, 30)):
        ic.path(rrect(cx - 26, cy + 62 + k * 5, w_, 2.4, 1), fill="#5a5e63")
    for k in range(10):
        ic.path(rrect(cx + 6 + k * 2.2, cy + 62, 1.2 if k % 3 else 2, 14, 0), fill="#2a2c30")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
