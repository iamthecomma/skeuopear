"""Presentations (ODP, PPTX …): three different objects.
a  Handout — a page printed with the slides: one large slide with a pie chart, two small ones with notes; the type on an orange band.
b  Projection screen — a tripod screen showing a slide titled with the type, a pie chart and bullets.
c  Slide carousel — a round projector tray full of framed slides, the type on a plate on its rim.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, poly, circle, f, shade, mix, polar
from .shapes import ellipse
from . import doc as D
from . import letters as L
from . import kit2

TITLES = {"a": "Handout", "b": "Projection screen", "c": "Slide carousel"}
ORANGE = "#d9772b"
LABEL = "ODP"


def pie(ic: Icon, cx, cy, r, cols=("#d9772b", "#3a78c8", "#3f9a5c", "#e8c23a"), parts=(0.42, 0.26, 0.2, 0.12), rim="#3a2a1a"):
    a0 = -90.0
    ic.path(circle(cx, cy + r * 0.08, r), fill="#000", op=0.12)
    for col, p in zip(cols, parts):
        a1 = a0 + p * 360
        x0, y0 = polar(cx, cy, r, a0); x1, y1 = polar(cx, cy, r, a1)
        big = 1 if p > 0.5 else 0
        ic.path(f"M{f(cx)} {f(cy)}L{f(x0)} {f(y0)}A{f(r)} {f(r)} 0 {big} 1 {f(x1)} {f(y1)}Z",
                fill=ic.lin([(0, shade(col, 0.2)), (1, shade(col, -0.15))], cx - r, cy - r, cx + r, cy + r),
                stroke="#ffffff", sw=0.9, extra=' stroke-linejoin="round"')
        a0 = a1


def slide(ic: Icon, x, y, w, h, title=None, big=True):
    ic.solid(rrect(x, y, w, h, 2), ic.lin([(0, "#fdfcf8"), (1, "#ece8de")], 0, y, 0, y + h), "#5a564c", 0.8)
    ic.path(f"M{f(x)} {f(y + h * 0.2)}H{f(x + w)}", stroke=ORANGE, sw=max(1.0, h * 0.04))
    if title:
        ic.add(L.label(title, x + w * 0.3, y + h * 0.1, h * 0.12, "#2a2a33", w * 0.5))
    else:
        ic.path(rrect(x + w * 0.08, y + h * 0.07, w * 0.42, h * 0.07, h * 0.03), fill="#2a2a33")
    pie(ic, x + w * 0.3, y + h * 0.6, h * 0.27)
    for i in range(4 if big else 3):
        yy = y + h * (0.36 + i * 0.13)
        ic.path(circle(x + w * 0.6, yy + h * 0.02, h * 0.022), fill=ORANGE)
        ic.path(rrect(x + w * 0.64, yy, w * (0.28 if i % 2 else 0.24), h * 0.045, h * 0.02), fill="#55555f")


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    slide(ic, 60, 30, 104, 66)
    for k in range(2):
        y = 106 + k * 44
        slide(ic, 60, y, 56, 36, big=False)
        for i in range(4):
            ic.path(rrect(124, y + 4 + i * 8, 72 - (i % 2) * 14, 2.6, 1.3), fill="#7a7a84")
    D.foot_label(ic, LABEL, ORANGE, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 238, 80, 6, 0.5)
    steel = lambda x0, x1: ic.lin([(0, "#5a6068"), (0.4, "#e8ebee"), (1, "#3a3e44")], x0, 0, x1, 0)
    # tripod: centre pole and three legs
    # IC2 (2026-11-25, "Liked B … improve then save"): legs are kit2 rods (two thin-rimmed strokes made a pixel
    # ladder on the diagonals, guide Q3), rubber feet, the slide's title band carries the type at cap 20 (was 12)
    for d in ("M126 150L76 232", "M130 150L180 232", "M128 150V230"):
        kit2.rod(ic, d, core=4.4, rim=1.5, body="#a9b0b8")
    for x, y in ((76, 232), (180, 232), (128, 230)):
        ic.solid(rrect(x - 6, y - 2, 12, 6, 3), "#2a2c30", "#000", 0.8)
    ic.solid(rrect(124, 20, 8, 150, 3), steel(124, 132), "#1d1f22", 0.9)
    # the screen: a matte white sheet with a black border, its roller case at the top
    ic.solid(rrect(20, 30, 216, 132, 2), "#1e2024", "#000", 1.2)
    ic.path(rrect(26, 36, 204, 120, 1), fill=ic.rad([(0, "#ffffff"), (1, "#e2e0da")], 110, 80, 160))
    ic.solid(rrect(12, 18, 232, 16, 8), ic.lin([(0, "#2c2f34"), (0.4, "#6a7078"), (1, "#16181b")], 0, 18, 0, 34), "#000", 1.2)
    ic.path("M20 21.2H236", stroke="#c8ced6", sw=1, op=0.6)
    # the projected slide (a little warm, as light is)
    ic.path(f"M40 44H216V70H40Z", fill=ic.lin([(0, shade(ORANGE, 0.12)), (1, shade(ORANGE, -0.12))], 0, 44, 0, 70))
    ic.add(L.label(LABEL, 76, 57, 20, "#ffffff", 64, under=shade(ORANGE, -0.4)))
    ic.path(rrect(120, 54, 80, 5, 2.5), fill="#ffffff", op=0.7)
    pie(ic, 84, 112, 28)
    for i in range(4):
        y = 86 + i * 15
        ic.path(circle(132, y + 2.5, 3), fill=ORANGE)
        ic.path(rrect(140, y, 70 - (i % 2) * 16, 5, 2.5), fill="#55555f")
    # bottom bar with the pull handle
    ic.solid(rrect(20, 158, 216, 8, 3), steel(20, 236), "#1d1f22", 0.9)
    ic.solid(rrect(118, 164, 20, 8, 3), "#2a2c31", "#000", 0.8)
    return ic.svg()


def c() -> str:
    ic = Icon()
    cx, cy, rx, ry = 128, 132, 106, 56
    ic.contact(cx, cy + 74, 108, 10, 0.55)
    # the tray's side wall (a short cylinder), then its top face
    wall = f"M{cx - rx} {cy}V{cy + 34}A{rx} {ry} 0 0 0 {cx + rx} {cy + 34}V{cy}Z"
    ic.solid(wall, ic.lin([(0, "#16181b"), (0.25, "#4a4f56"), (0.5, "#2a2d31"), (1, "#0e0f11")], cx - rx, 0, cx + rx, 0), "#000", 1.2)
    ic.path(ellipse(cx, cy, rx, ry), fill=ic.lin([(0, "#3a3e44"), (1, "#1a1c1f")], 0, cy - ry, 0, cy + ry), stroke="#000", sw=2)
    # the framed slides standing in their slots, back half first, front half last (drawn as thin card tops)
    n = 28
    order = sorted(range(n), key=lambda k: math.sin(math.radians(k * 360 / n)))
    for k in order:
        a = math.radians(k * 360 / n)
        x, y = cx + (rx - 14) * math.cos(a), cy + (ry - 8) * math.sin(a)
        ox, oy = (rx - 38) * math.cos(a), (ry - 22) * math.sin(a)
        x2, y2 = cx + ox, cy + oy
        # a slide mount seen edge-on from above: a short white card standing radially, 10 high
        tw = 3.4
        nx, ny = -math.sin(a) * tw, math.cos(a) * tw * 0.55
        pts = [(x - nx, y - ny - 12), (x + nx, y + ny - 12), (x2 + nx, y2 + ny - 12), (x2 - nx, y2 - ny - 12)]
        shade_k = 0.5 + 0.5 * math.sin(a)
        if math.sin(a) > 0.15:            # front half: the mount's outer face shows below its top (IC2)
            face = [(x - nx, y - ny - 12), (x + nx, y + ny - 12), (x + nx, y + ny - 2), (x - nx, y - ny - 2)]
            ic.path(poly(face), fill=mix("#d8d4ca", "#8a877e", 0.4))
        ic.solid(poly(pts), mix("#ffffff", "#bfbcb2", 1 - shade_k * 0.6), "#3a3934", 0.6)
        # the film in the mount: a coloured strip along the middle of its top (cycling colours = the slides' pictures)
        col = ("#d8763a", "#3a78c8", "#4a9a5a", "#d8b03a")[k % 4]
        fx0, fy0 = x + (x2 - x) * 0.25, y + (y2 - y) * 0.25 - 12
        fx1, fy1 = x + (x2 - x) * 0.75, y + (y2 - y) * 0.75 - 12
        k2 = 0.75
        ic.path(poly([(fx0 - nx * k2, fy0 - ny * k2), (fx0 + nx * k2, fy0 + ny * k2), (fx1 + nx * k2, fy1 + ny * k2),
                      (fx1 - nx * k2, fy1 - ny * k2)]), fill=mix(col, "#000000", 0.25 * (1 - shade_k)))
    # hub
    ic.path(ellipse(cx, cy - 2, 30, 16), fill=ic.lin([(0, "#6a7078"), (1, "#2a2d31")], 0, cy - 18, 0, cy + 14), stroke="#000", sw=1.6)
    ic.path(ellipse(cx, cy - 4, 12, 6), fill="#101113")
    # the plate (IC2: no thin curved highlights on the rim or hub, guide Q2/Q4; bigger plate, cap ~19)
    D.plate(ic, cx, cy + 64, 100, 30, LABEL)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
