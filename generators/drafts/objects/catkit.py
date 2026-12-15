"""Menu categories, design a: one set of embroidered merit-badge patches (picking every a gives a matching menu).
A round felt patch with a satin-stitched twill border; the category's object is stitched flat in thread colours, each
piece with a darker thread outline and a row of fine satin stitches. The emblems here are simple, flat and opaque.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, ring_sector, poly, shade, f
from .shapes import ellipse, round_poly

CX, CY, R = 128, 124, 108


def patch(ic: Icon, felt: str, border: str, emblem, *args):
    ic.contact(CX, CY + R - 2, R * 0.86, 8, 0.5)
    ic.path(circle(CX, CY + 3, R), fill="#000", op=0.35)
    ic.path(circle(CX, CY, R), fill=shade(border, -0.55))
    ic.path(circle(CX, CY, R - 1.4), fill=ic.lin([(0, shade(border, 0.25)), (1, shade(border, -0.3))], 0, CY - R, 0, CY + R))
    # twill border: short slanted satin stitches all the way round
    for k in range(72):
        a = math.radians(k * 5)
        x0, y0 = CX + (R - 3) * math.cos(a), CY + (R - 3) * math.sin(a)
        x1, y1 = CX + (R - 15) * math.cos(a + 0.05), CY + (R - 15) * math.sin(a + 0.05)
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke=shade(border, 0.35), sw=1.6)
    ic.path(circle(CX, CY, R - 17), fill=shade(border, -0.6))
    ic.path(circle(CX, CY, R - 18), fill=ic.rad([(0, shade(felt, 0.25)), (0.7, felt), (1, shade(felt, -0.3))], CX - 30, CY - 40, R * 1.2))
    # felt fibres
    for k in range(70):
        a, rr = k * 2.39996, (R - 24) * math.sqrt((k + 0.5) / 70)
        ic.path(circle(CX + rr * math.cos(a), CY + rr * math.sin(a), 0.9), fill=shade(felt, -0.15 if k % 2 else 0.12))
    emblem(ic, CX, CY, 58, *args)
    return ic.svg()


def thread(ic: Icon, d, col, rule="nonzero", stitches=True, angle=35):
    """One stitched piece: dark outline thread, the fill, then fine satin stitches across it in a lighter shade."""
    ic.path(d, fill=shade(col, -0.55), stroke=shade(col, -0.55), sw=3.2, extra=f' stroke-linejoin="round" fill-rule="{rule}"')
    ic.path(d, fill=col, extra=f' fill-rule="{rule}"')
    ic.path(d, fill=ic.lin([(0, "#fff", 0.28), (0.5, "#fff", 0), (1, "#000", 0.15)], 0, 60, 0, 190), extra=f' fill-rule="{rule}"')


# -- the stitched objects (cx, cy, s = half size) ----------------------------------------------------------------------
def scissors(ic, cx, cy, s):
    for sgn in (-1, 1):
        blade = poly([(cx - 0.08 * s, cy + 0.05 * s), (cx + sgn * 0.12 * s - 0.0, cy - 0.95 * s), (cx + sgn * 0.26 * s, cy - 0.9 * s), (cx + sgn * 0.1 * s, cy + 0.1 * s)])
        thread(ic, blade, "#e3e6e9")
    for sgn in (-1, 1):
        thread(ic, ring(cx + sgn * 0.34 * s, cy + 0.5 * s, 0.3 * s, 0.16 * s), "#d8352a", "evenodd")
    thread(ic, circle(cx, cy + 0.05 * s, 0.08 * s), "#5a5f66")


def duck(ic, cx, cy, s):
    thread(ic, f"M{f(cx - 0.9 * s)} {f(cy + 0.2 * s)}C{f(cx - 0.9 * s)} {f(cy + 0.8 * s)} {f(cx + 0.7 * s)} {f(cy + 0.8 * s)} {f(cx + 0.8 * s)} {f(cy + 0.15 * s)}"
                f"C{f(cx + 0.5 * s)} {f(cy + 0.25 * s)} {f(cx + 0.2 * s)} {f(cy + 0.1 * s)} {f(cx + 0.25 * s)} {f(cy - 0.1 * s)}Z", "#f2c14a")
    thread(ic, circle(cx + 0.3 * s, cy - 0.35 * s, 0.38 * s), "#f2c14a")
    thread(ic, poly([(cx + 0.62 * s, cy - 0.42 * s), (cx + 1.0 * s, cy - 0.3 * s), (cx + 0.64 * s, cy - 0.2 * s)]), "#e8743a")
    thread(ic, circle(cx + 0.4 * s, cy - 0.45 * s, 0.07 * s), "#1d1f22")


def mortarboard(ic, cx, cy, s):
    thread(ic, poly([(cx - 0.5 * s, cy + 0.05 * s), (cx + 0.5 * s, cy + 0.05 * s), (cx + 0.46 * s, cy + 0.5 * s), (cx - 0.46 * s, cy + 0.5 * s)]), "#2a2c30")
    thread(ic, poly([(cx, cy - 0.55 * s), (cx + 0.95 * s, cy - 0.12 * s), (cx, cy + 0.3 * s), (cx - 0.95 * s, cy - 0.12 * s)]), "#3a3d42")
    thread(ic, f"M{f(cx)} {f(cy - 0.12 * s)}L{f(cx + 0.62 * s)} {f(cy + 0.05 * s)}V{f(cy + 0.55 * s)}H{f(cx + 0.7 * s)}V{f(cy)}L{f(cx + 0.02 * s)} {f(cy - 0.18 * s)}Z", "#f2c14a")
    thread(ic, rrect(cx + 0.58 * s, cy + 0.5 * s, 0.18 * s, 0.3 * s, 0.05 * s), "#f2c14a")


def open_book(ic, cx, cy, s, mark_col="#d8352a"):
    for sgn in (-1, 1):
        thread(ic, poly([(cx, cy - 0.45 * s), (cx + sgn * 0.95 * s, cy - 0.6 * s), (cx + sgn * 0.95 * s, cy + 0.55 * s), (cx, cy + 0.7 * s)]), "#f4efe2")
        for k in range(4):
            y = cy - 0.3 * s + k * 0.24 * s
            ic.path(f"M{f(cx + sgn * 0.18 * s)} {f(y)}L{f(cx + sgn * 0.8 * s)} {f(y - 0.1 * s)}", stroke="#8a8478", sw=2.2)
    thread(ic, rrect(cx - 0.05 * s, cy - 0.45 * s, 0.1 * s, 1.15 * s, 0.04 * s), mark_col)


def compass_tool(ic, cx, cy, s):
    """A protractor lying behind a pair of compasses standing open over it."""
    base = cy + 0.85 * s
    thread(ic, f"M{f(cx - 0.95 * s)} {f(base)}A{f(0.95 * s)} {f(0.95 * s)} 0 0 1 {f(cx + 0.95 * s)} {f(base)}Z", "#e8743a")
    for k in range(9):
        a = math.radians(180 + k * 22.5)
        ic.path(f"M{f(cx + 0.95 * s * math.cos(a))} {f(base + 0.95 * s * math.sin(a))}L{f(cx + 0.78 * s * math.cos(a))} {f(base + 0.78 * s * math.sin(a))}", stroke="#5a2a08", sw=1.6)
    thread(ic, poly([(cx - 0.05 * s, cy - 0.78 * s), (cx + 0.05 * s, cy - 0.78 * s), (cx + 0.62 * s, cy + 0.82 * s), (cx + 0.5 * s, cy + 0.85 * s)]), "#e3e6e9")
    thread(ic, poly([(cx - 0.05 * s, cy - 0.78 * s), (cx + 0.05 * s, cy - 0.78 * s), (cx - 0.5 * s, cy + 0.85 * s), (cx - 0.62 * s, cy + 0.82 * s)]), "#e3e6e9")
    thread(ic, circle(cx, cy - 0.8 * s, 0.17 * s), "#f2c14a")


def flask(ic, cx, cy, s, liquid="#3fbf5a"):
    body = f"M{f(cx - 0.18 * s)} {f(cy - 0.85 * s)}H{f(cx + 0.18 * s)}V{f(cy - 0.25 * s)}L{f(cx + 0.75 * s)} {f(cy + 0.75 * s)}H{f(cx - 0.75 * s)}L{f(cx - 0.18 * s)} {f(cy - 0.25 * s)}Z"
    thread(ic, body, "#d8ecf4")
    thread(ic, f"M{f(cx - 0.47 * s)} {f(cy + 0.25 * s)}H{f(cx + 0.47 * s)}L{f(cx + 0.7 * s)} {f(cy + 0.7 * s)}H{f(cx - 0.7 * s)}Z", liquid)
    for (bx, by, r) in ((0.1, 0.0, 0.08), (-0.05, -0.3, 0.06), (0.18, 0.45, 0.07)):
        thread(ic, circle(cx + bx * s, cy + by * s, r * s), "#ffffff")


def gear(ic, cx, cy, s, col="#c9ccd1", teeth=10, hole=True):
    pts = []
    for k in range(teeth * 4):
        a = math.radians(k * 360 / (teeth * 4))
        r = s * (0.95 if k % 4 in (1, 2) else 0.74)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d = poly(pts) + (" " + circle(cx, cy, s * 0.3) if hole else "")
    thread(ic, d, col, "evenodd")


def knight(ic, cx, cy, s, col="#f4efe2"):
    d = (f"M{f(cx - 0.55 * s)} {f(cy + 0.9 * s)}H{f(cx + 0.6 * s)}V{f(cy + 0.66 * s)}H{f(cx + 0.45 * s)}C{f(cx + 0.55 * s)} {f(cy + 0.1 * s)} {f(cx + 0.5 * s)} {f(cy - 0.5 * s)} {f(cx - 0.05 * s)} {f(cy - 0.88 * s)}"
         f"L{f(cx - 0.12 * s)} {f(cy - 0.62 * s)}C{f(cx - 0.4 * s)} {f(cy - 0.5 * s)} {f(cx - 0.65 * s)} {f(cy - 0.1 * s)} {f(cx - 0.68 * s)} {f(cy + 0.08 * s)}"
         f"L{f(cx - 0.48 * s)} {f(cy + 0.22 * s)}C{f(cx - 0.3 * s)} {f(cy + 0.05 * s)} {f(cx - 0.1 * s)} {f(cy + 0.02 * s)} {f(cx + 0.02 * s)} {f(cy + 0.12 * s)}"
         f"C{f(cx - 0.3 * s)} {f(cy + 0.35 * s)} {f(cx - 0.42 * s)} {f(cy + 0.55 * s)} {f(cx - 0.4 * s)} {f(cy + 0.66 * s)}H{f(cx - 0.55 * s)}Z")
    thread(ic, d, col)
    thread(ic, circle(cx - 0.08 * s, cy - 0.32 * s, 0.07 * s), "#1d1f22")


def globe(ic, cx, cy, s, sea="#2a7ad0", land="#3fbf5a"):
    thread(ic, circle(cx, cy, 0.85 * s), sea)
    thread(ic, f"M{f(cx - 0.55 * s)} {f(cy - 0.55 * s)}C{f(cx - 0.2 * s)} {f(cy - 0.7 * s)} {f(cx + 0.05 * s)} {f(cy - 0.45 * s)} {f(cx - 0.1 * s)} {f(cy - 0.15 * s)}"
                f"C{f(cx - 0.3 * s)} {f(cy + 0.1 * s)} {f(cx - 0.2 * s)} {f(cy + 0.5 * s)} {f(cx - 0.45 * s)} {f(cy + 0.55 * s)}C{f(cx - 0.75 * s)} {f(cy + 0.2 * s)} {f(cx - 0.8 * s)} {f(cy - 0.3 * s)} {f(cx - 0.55 * s)} {f(cy - 0.55 * s)}Z", land)
    thread(ic, f"M{f(cx + 0.2 * s)} {f(cy - 0.2 * s)}C{f(cx + 0.5 * s)} {f(cy - 0.35 * s)} {f(cx + 0.75 * s)} {f(cy - 0.1 * s)} {f(cx + 0.7 * s)} {f(cy + 0.25 * s)}"
                f"C{f(cx + 0.5 * s)} {f(cy + 0.5 * s)} {f(cx + 0.25 * s)} {f(cy + 0.3 * s)} {f(cx + 0.2 * s)} {f(cy - 0.2 * s)}Z", land)
    ic.path(ellipse(cx, cy, 0.85 * s, 0.32 * s), stroke="#e8f6ff", sw=1.6, op=0.7)
    ic.path(ellipse(cx, cy, 0.32 * s, 0.85 * s), stroke="#e8f6ff", sw=1.6, op=0.7)


def film_reel(ic, cx, cy, s):
    d = circle(cx, cy, 0.9 * s)
    holes = " ".join(circle(cx + 0.48 * s * math.cos(math.radians(k * 72 - 90)), cy + 0.48 * s * math.sin(math.radians(k * 72 - 90)), 0.2 * s) for k in range(5))
    thread(ic, d + " " + holes + " " + circle(cx, cy, 0.1 * s), "#3a3d42", "evenodd")
    thread(ic, f"M{f(cx + 0.6 * s)} {f(cy + 0.65 * s)}Q{f(cx + 0.95 * s)} {f(cy + 0.95 * s)} {f(cx + 1.0 * s)} {f(cy + 0.5 * s)}L{f(cx + 0.88 * s)} {f(cy + 0.42 * s)}Q{f(cx + 0.85 * s)} {f(cy + 0.75 * s)} {f(cx + 0.66 * s)} {f(cy + 0.55 * s)}Z", "#e8743a")


def nodes(ic, cx, cy, s):
    pts = [(cx - 0.6 * s, cy + 0.45 * s), (cx + 0.6 * s, cy + 0.45 * s), (cx, cy - 0.6 * s)]
    for i in range(3):
        a, b = pts[i], pts[(i + 1) % 3]
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        nx, ny = -math.sin(ang) * 0.06 * s, math.cos(ang) * 0.06 * s
        thread(ic, poly([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)]), "#e3e6e9")
    for (x, y), col in zip(pts, ("#58c8f2", "#f2c14a", "#3fbf5a")):
        thread(ic, circle(x, y, 0.24 * s), col)


def paperclip(ic, cx, cy, s):
    d = (f"M{f(cx - 0.25 * s)} {f(cy + 0.5 * s)}V{f(cy - 0.55 * s)}A{f(0.25 * s)} {f(0.25 * s)} 0 0 1 {f(cx + 0.25 * s)} {f(cy - 0.55 * s)}V{f(cy + 0.65 * s)}"
         f"A{f(0.35 * s)} {f(0.35 * s)} 0 0 1 {f(cx - 0.45 * s)} {f(cy + 0.65 * s)}V{f(cy - 0.35 * s)}")
    ic.path(d, stroke=shade("#c9ccd1", -0.55), sw=0.2 * s, extra=' stroke-linecap="round"')
    ic.path(d, stroke="#e3e6e9", sw=0.13 * s, extra=' stroke-linecap="round"')


def box(ic, cx, cy, s):
    thread(ic, poly([(cx - 0.75 * s, cy - 0.15 * s), (cx + 0.75 * s, cy - 0.15 * s), (cx + 0.7 * s, cy + 0.75 * s), (cx - 0.7 * s, cy + 0.75 * s)]), "#c8945a")
    thread(ic, poly([(cx - 0.75 * s, cy - 0.15 * s), (cx - 0.95 * s, cy - 0.55 * s), (cx - 0.1 * s, cy - 0.5 * s), (cx, cy - 0.15 * s)]), "#d8a868")
    thread(ic, poly([(cx + 0.75 * s, cy - 0.15 * s), (cx + 0.95 * s, cy - 0.55 * s), (cx + 0.1 * s, cy - 0.5 * s), (cx, cy - 0.15 * s)]), "#b8844a")
    thread(ic, circle(cx - 0.2 * s, cy - 0.3 * s, 0.16 * s), "#d8352a")
    thread(ic, rrect(cx + 0.05 * s, cy - 0.6 * s, 0.14 * s, 0.5 * s, 0.05 * s), "#3b8ed8")


def atom(ic, cx, cy, s):
    for ang in (0, 60, 120):
        ic.path(ellipse(cx, cy, 0.9 * s, 0.32 * s), stroke=shade("#58c8f2", -0.55), sw=0.12 * s, extra=f' transform="rotate({ang} {f(cx)} {f(cy)})"')
        ic.path(ellipse(cx, cy, 0.9 * s, 0.32 * s), stroke="#58c8f2", sw=0.07 * s, extra=f' transform="rotate({ang} {f(cx)} {f(cy)})"')
    thread(ic, circle(cx, cy, 0.2 * s), "#e8743a")


def monitor(ic, cx, cy, s):
    thread(ic, rrect(cx - 0.85 * s, cy - 0.65 * s, 1.7 * s, 1.15 * s, 0.1 * s), "#3a3d42")
    thread(ic, rrect(cx - 0.7 * s, cy - 0.5 * s, 1.4 * s, 0.85 * s, 0.05 * s), "#58c8f2")
    thread(ic, poly([(cx - 0.2 * s, cy + 0.5 * s), (cx + 0.2 * s, cy + 0.5 * s), (cx + 0.35 * s, cy + 0.85 * s), (cx - 0.35 * s, cy + 0.85 * s)]), "#9aa0a7")
    for k in range(3):
        ic.path(rrect(cx - 0.55 * s, cy - 0.35 * s + k * 0.22 * s, (0.8 - k * 0.2) * s, 0.08 * s, 0.04 * s), fill="#e8f6ff")


def wrench(ic, cx, cy, s, col="#c9ccd1"):
    d = (f"M{f(cx - 0.12 * s)} {f(cy - 0.35 * s)}A{f(0.38 * s)} {f(0.38 * s)} 0 1 1 {f(cx + 0.12 * s)} {f(cy - 0.35 * s)}V{f(cy - 0.75 * s)}H{f(cx - 0.12 * s)}Z")
    with ic.group(transform=f"rotate(40 {f(cx)} {f(cy)})"):
        thread(ic, circle(cx, cy - 0.62 * s, 0.34 * s) + " " + rrect(cx - 0.12 * s, cy - 1.0 * s, 0.24 * s, 0.4 * s, 0), col, "evenodd")
        thread(ic, rrect(cx - 0.13 * s, cy - 0.35 * s, 0.26 * s, 1.25 * s, 0.1 * s), col)


def chip(ic, cx, cy, s):
    for k in range(5):
        y = cy - 0.5 * s + k * 0.25 * s
        for x0 in (cx - 0.8 * s, cx + 0.55 * s):
            thread(ic, rrect(x0, y - 0.06 * s, 0.25 * s, 0.12 * s, 0.03 * s), "#e3e6e9")
    thread(ic, rrect(cx - 0.58 * s, cy - 0.75 * s, 1.16 * s, 1.5 * s, 0.1 * s), "#2a2c30")
    thread(ic, circle(cx - 0.32 * s, cy - 0.5 * s, 0.09 * s), "#9aa0a7")
    for k in range(3):
        ic.path(rrect(cx - 0.3 * s, cy - 0.1 * s + k * 0.22 * s, (0.6 - k * 0.15) * s, 0.08 * s, 0.04 * s), fill="#58c8f2")


# -- emblems added in round SKEUOPEAR SR4 (2026-12-01) for the cat-* parts the user sent back ("Redo all three") -------
def owl_pencil(ic, cx, cy, s):
    """A brown owl perched on a yellow pencil: learning."""
    P = lambda u, v: (cx + u * s, cy + v * s)
    # the pencil: eraser, ferrule, yellow body, sharpened wood and lead
    thread(ic, rrect(cx - 0.96 * s, cy + 0.56 * s, 0.18 * s, 0.26 * s, 0.06 * s), "#e88a9a")
    thread(ic, rrect(cx - 0.8 * s, cy + 0.56 * s, 0.14 * s, 0.26 * s, 0.02 * s), "#b8bcc4")
    thread(ic, rrect(cx - 0.66 * s, cy + 0.56 * s, 1.24 * s, 0.26 * s, 0.02 * s), "#f2c14a")
    thread(ic, poly([P(0.58, 0.56), P(0.86, 0.69), P(0.58, 0.82)]), "#e8c890")
    ic.path(poly([P(0.76, 0.64), P(0.88, 0.69), P(0.76, 0.74)]), fill="#3a3d42")
    # the owl: ear tufts, body, belly, eyes, beak, feet
    thread(ic, poly([P(-0.44, -0.5), P(-0.4, -0.86), P(-0.14, -0.6)]) + " " + poly([P(0.44, -0.5), P(0.4, -0.86), P(0.14, -0.6)]), "#7a4a22")
    thread(ic, ellipse(cx, cy - 0.06 * s, 0.52 * s, 0.66 * s), "#8a5a2a")
    thread(ic, ellipse(cx, cy + 0.18 * s, 0.32 * s, 0.36 * s), "#e8d0a0")
    thread(ic, circle(cx - 0.22 * s, cy - 0.32 * s, 0.2 * s) + " " + circle(cx + 0.22 * s, cy - 0.32 * s, 0.2 * s), "#f4efe2")
    ic.path(circle(cx - 0.2 * s, cy - 0.3 * s, 0.09 * s) + " " + circle(cx + 0.2 * s, cy - 0.3 * s, 0.09 * s), fill="#1d1f22")
    thread(ic, poly([P(-0.08, -0.16), P(0.08, -0.16), P(0, 0.0)]) + " " +
           rrect(cx - 0.26 * s, cy + 0.5 * s, 0.16 * s, 0.12 * s, 0.04 * s) + " " + rrect(cx + 0.1 * s, cy + 0.5 * s, 0.16 * s, 0.12 * s, 0.04 * s), "#e8743a")
    for k in range(3):
        ic.path(f"M{f(cx - 0.14 * s + k * 0.14 * s - 0.05 * s)} {f(cy + 0.1 * s + (k % 2) * 0.12 * s)}l{f(0.05 * s)} {f(0.06 * s)}l{f(0.05 * s)} {f(-0.06 * s)}",
                stroke="#a8885a", sw=2.4, extra=' stroke-linecap="round" stroke-linejoin="round"')


def bubbles_two(ic, cx, cy, s):
    """Two speech bubbles talking to each other, a Latin A in one and the brush-stroke sign for 'writing' in the other."""
    from . import letters as L
    P = lambda u, v: (cx + u * s, cy + v * s)
    thread(ic, rrect(cx - 0.96 * s, cy - 0.86 * s, 1.08 * s, 0.84 * s, 0.22 * s) + " " + poly([P(-0.74, -0.1), P(-0.82, 0.24), P(-0.44, -0.1)]), "#2a7ad0")
    ic.add(L.paths("A", cx - 0.42 * s, cy - 0.44 * s, 0.5 * s, "#f4efe2"))
    thread(ic, rrect(cx - 0.12 * s, cy - 0.18 * s, 1.08 * s, 0.84 * s, 0.22 * s) + " " + poly([P(0.66, 0.58), P(0.82, 0.92), P(0.4, 0.58)]), "#e8743a")
    # 文: a dot, a bar, two crossing sweeps
    x, y, h = cx + 0.42 * s, cy + 0.24 * s, 0.3 * s
    rc = ' stroke-linecap="round" stroke-linejoin="round"'
    ic.path(f"M{f(x)} {f(y - h)}V{f(y - h * 0.8)}", stroke="#f4efe2", sw=4.4, extra=rc)
    ic.path(f"M{f(x - h * 0.8)} {f(y - h * 0.52)}H{f(x + h * 0.8)}", stroke="#f4efe2", sw=3.6, extra=rc)
    ic.path(f"M{f(x - h * 0.5)} {f(y - h * 0.3)}C{f(x - h * 0.2)} {f(y + h * 0.3)} {f(x + h * 0.2)} {f(y + h * 0.6)} {f(x + h * 0.8)} {f(y + h * 0.8)}",
            stroke="#f4efe2", sw=3.6, extra=rc)
    ic.path(f"M{f(x + h * 0.5)} {f(y - h * 0.3)}C{f(x + h * 0.2)} {f(y + h * 0.3)} {f(x - h * 0.2)} {f(y + h * 0.6)} {f(x - h * 0.8)} {f(y + h * 0.8)}",
            stroke="#f4efe2", sw=3.6, extra=rc)
