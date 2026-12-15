"""Games folder (folder-games): three different objects.
a  Folder and cards — the approved manila folder with a fan of three playing cards (hearts, spades, diamonds) in front.
b  Red dice — two translucent red casino dice with rounded edges and white pips, one lying at an angle on the other's side.
c  Arcade joystick — a black arcade stick on a steel-edged base, a glossy red ball top and two fire buttons.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, f, shade
from .shapes import ellipse
from . import folder

TITLES = {"a": "Folder and cards", "b": "Red dice", "c": "Arcade joystick"}


def heart(cx, cy, s) -> str:
    return (f"M{f(cx)} {f(cy + s * 0.9)}C{f(cx - s * 1.1)} {f(cy + s * 0.15)} {f(cx - s * 0.95)} {f(cy - s * 0.85)} {f(cx)} {f(cy - s * 0.35)}"
            f"C{f(cx + s * 0.95)} {f(cy - s * 0.85)} {f(cx + s * 1.1)} {f(cy + s * 0.15)} {f(cx)} {f(cy + s * 0.9)}Z")


def spade(cx, cy, s) -> str:
    return (f"M{f(cx)} {f(cy - s * 0.95)}C{f(cx - s * 1.1)} {f(cy - s * 0.15)} {f(cx - s * 0.95)} {f(cy + s * 0.8)} {f(cx - s * 0.08)} {f(cy + s * 0.32)}"
            f"L{f(cx - s * 0.34)} {f(cy + s * 0.95)}H{f(cx + s * 0.34)}L{f(cx + s * 0.08)} {f(cy + s * 0.32)}"
            f"C{f(cx + s * 0.95)} {f(cy + s * 0.8)} {f(cx + s * 1.1)} {f(cy - s * 0.15)} {f(cx)} {f(cy - s * 0.95)}Z")


def diamond(cx, cy, s) -> str:
    return (f"M{f(cx)} {f(cy - s)}Q{f(cx + s * 0.3)} {f(cy - s * 0.3)} {f(cx + s * 0.72)} {f(cy)}Q{f(cx + s * 0.3)} {f(cy + s * 0.3)} {f(cx)} {f(cy + s)}"
            f"Q{f(cx - s * 0.3)} {f(cy + s * 0.3)} {f(cx - s * 0.72)} {f(cy)}Q{f(cx - s * 0.3)} {f(cy - s * 0.3)} {f(cx)} {f(cy - s)}Z")


def card(ic, x, y, w, h, rot, suit, col):
    with ic.group(transform=f"rotate({rot} {f(x + w / 2)} {f(y + h)})"):
        ic.path(rrect(x + 2, y + 3, w, h, 6), fill="#000", op=0.2)
        ic.solid(rrect(x, y, w, h, 6), ic.lin([(0, "#ffffff"), (1, "#e6e4dc")], 0, y, 0, y + h), "#4a4a44", 1.1)
        ic.path(rrect(x + 5, y + 5, w - 10, h - 10, 3), fill="none", stroke=col, sw=0.8, op=0.5)
        ic.path(suit(x + w / 2, y + h / 2, w * 0.26), fill=col)
        for cx, cy in ((x + 11, y + 13), (x + w - 11, y + h - 13)):
            ic.path(suit(cx, cy, 5.5), fill=col)


def a() -> str:
    ic = Icon()
    def front(ic, pts):
        card(ic, 150, 118, 54, 78, -18, diamond, "#d02a20")
        card(ic, 160, 112, 54, 78, 0, spade, "#1a1a22")
        card(ic, 170, 116, 54, 78, 17, heart, "#d02a20")
    folder.manila_into(ic, False, front_extra=front)
    return ic.svg()


def cube(ic, x, y, s, rot_faces):
    """An isometric die whose top corner is at (x, y): top rhombus, front-left and front-right faces."""
    c, h = s * 0.866, s * 0.5
    T, L, R, B = (x, y), (x - c, y + h), (x + c, y + h), (x, y + 2 * h)
    D = (0, s)
    red = "#d0141a"
    def face(o, a, b, n, tone, light):
        m = f"matrix({f(a[0])} {f(a[1])} {f(b[0])} {f(b[1])} {f(o[0])} {f(o[1])})"
        with ic.group(transform=m):
            ic.path(rrect(0, 0, 1, 1, 0.16), fill=ic.lin([(0, shade(red, tone + 0.2)), (1, shade(red, tone - 0.25))], 0, 0, 1, 1))
            spots = {1: [(0.5, 0.5)], 2: [(0.27, 0.27), (0.73, 0.73)], 3: [(0.25, 0.25), (0.5, 0.5), (0.75, 0.75)],
                     4: [(0.28, 0.28), (0.72, 0.28), (0.28, 0.72), (0.72, 0.72)],
                     5: [(0.25, 0.25), (0.75, 0.25), (0.5, 0.5), (0.25, 0.75), (0.75, 0.75)],
                     6: [(0.28, 0.22), (0.72, 0.22), (0.28, 0.5), (0.72, 0.5), (0.28, 0.78), (0.72, 0.78)]}[n]
            for u, v in spots:
                ic.path(circle(u + 0.015, v + 0.02, 0.1), fill=shade(red, -0.7))
                ic.path(circle(u, v, 0.09), fill=light)
    # silhouette rim first
    ic.path(poly([T, R, (R[0], R[1] + s), (B[0], B[1] + s), (L[0], L[1] + s), L]), fill="#3a0004", stroke="#3a0004", sw=2.8,
            extra=' stroke-linejoin="round"')
    face(T, (R[0] - T[0], R[1] - T[1]), (L[0] - T[0], L[1] - T[1]), rot_faces[0], 0.25, "#ffffff")
    face(L, (B[0] - L[0], B[1] - L[1]), D, rot_faces[1], -0.05, "#f2eee6")
    face(B, (R[0] - B[0], R[1] - B[1]), D, rot_faces[2], -0.3, "#d8d4cc")
    ic.path(f"M{f(L[0] + 3)} {f(L[1])}L{f(T[0])} {f(T[1] + 2)}L{f(R[0] - 3)} {f(R[1])}", stroke="#ffb0a8", sw=1.3, op=0.9,
            extra=' stroke-linecap="round" stroke-linejoin="round"')


def b() -> str:
    ic = Icon()
    ic.contact(124, 222, 108, 9, 0.6)
    with ic.group(transform="rotate(-17 80 150)"):
        cube(ic, 80, 82, 72, (5, 1, 3))
    cube(ic, 168, 98, 66, (6, 2, 4))
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 116, 9, 0.6)
    # base: a black wedge box with a steel top edge
    ic.solid("M18 150H238L230 214Q229 222 220 222H36Q27 222 26 214Z", ic.lin([(0, "#3a3d42"), (0.5, "#1a1c1f"), (1, "#050506")], 0, 150, 0, 222),
             "#000", 1.5)
    ic.solid("M30 130H226L238 150H18Z", ic.lin([(0, "#5a5f66"), (1, "#2a2d31")], 0, 130, 0, 150), "#000", 1.3)
    ic.path("M32 131.6H224", stroke="#c4cad0", sw=1.4, op=0.9)
    ic.path("M18 150H238", stroke="#8a9098", sw=1.2)
    # fire buttons on the top (ellipses in perspective, with their own collar)
    for x, col in ((166, "#2a9ae0"), (204, "#f2c21a")):
        ic.solid(ellipse(x, 142, 15, 6), "#0a0b0c", "#000", 1)
        ic.solid(f"M{x - 12} 140V134A12 5 0 0 1 {x + 12} 134V140A12 5 0 0 1 {x - 12} 140Z",
                 ic.lin([(0, shade(col, 0.2)), (1, shade(col, -0.45))], x - 12, 0, x + 12, 0), shade(col, -0.75), 1)
        ic.path(ellipse(x, 134, 12, 5), fill=ic.lin([(0, shade(col, 0.55)), (1, col)], 0, 129, 0, 139))
    # stick: dust washer, shaft, and the ball top
    ic.solid(ellipse(84, 140, 26, 8), ic.lin([(0, "#2a2d31"), (1, "#0a0b0c")], 0, 132, 0, 148), "#000", 1.1)
    with ic.group(transform="rotate(-17 84 140)"):
        ic.solid(rrect(78, 70, 12, 72, 4), ic.lin([(0, "#5a5f66"), (0.4, "#e6e9ec"), (1, "#2a2d31")], 78, 0, 90, 0), "#000", 1.1)
        ic.solid(circle(84, 54, 30), ic.rad([(0, "#ffb0a0"), (0.3, "#f0382a"), (0.8, "#a8100a"), (1, "#5a0402")], 74, 42, 40), "#2a0000", 1.4)
        ic.path(ellipse(74, 42, 11, 7), fill="#fff", op=0.7, extra=' transform="rotate(-30 74 42)"')
    # small label plate on the front
    ic.path(rrect(100, 182, 56, 10, 3), fill="#5a5f66")
    ic.path(rrect(104, 185, 30, 4, 2), fill="#c4cad0")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
