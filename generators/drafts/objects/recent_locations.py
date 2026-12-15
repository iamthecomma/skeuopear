"""Recent locations (KDE Places › Recent Locations, folder-open-recent): three different objects.
a  Open folder and pocket watch — the approved manila folder, opened, with the same gold watch as Recent Files.
b  Pinned road map — a map folded in four panels, three red pins joined by the dotted trail of the places visited.
c  Fingerpost — a wooden signpost with three painted arms pointing to the places you went last.
d  Open folder and compass — design a with a large brass compass instead of the watch, so it no longer reads as Recent
   Files at 16-32 px (IX1 decided-alone, 2026-12-12; the B4 rule of pack IC0: emblem >= 40 %, compass if still alike).
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, polar, poly, f, shade, mix
from .recent_files import GOLD
from . import kit2
from .shapes import ellipse
from . import folder, recent_files

TITLES = {"a": "Open folder and pocket watch", "b": "Pinned road map", "c": "Fingerpost", "d": "Open folder and compass"}


def a() -> str:
    ic = Icon()
    folder.manila_into(ic, True, front_extra=lambda ic, pts: recent_files.watch(ic, 178, 168, 32, hands=(-120, 60)))
    return ic.svg()


def pin(ic, x, y, col="#d8342a"):
    """A map pin pushed in at (x, y): shadow, needle, round glossy head."""
    ic.path(ellipse(x + 9, y + 1.5, 7, 2.4), fill="#000", op=0.3)
    ic.path(f"M{f(x - 0.9)} {f(y)}L{f(x + 4.6)} {f(y - 15)}L{f(x + 6.4)} {f(y - 14.2)}L{f(x + 0.9)} {f(y + 0.4)}Z", fill="#8c9299",
            stroke="#2a2d31", sw=0.6)
    hx, hy = x + 7, y - 20
    ic.solid(circle(hx, hy, 7.5), ic.rad([(0, shade(col, 0.6)), (0.45, col), (1, shade(col, -0.55))], hx - 2.5, hy - 3, 10), shade(col, -0.75), 1)
    ic.path(circle(hx - 2.4, hy - 2.6, 2), fill="#fff", op=0.75)


def b() -> str:
    ic = Icon()
    ic.contact(128, 218, 112, 9, 0.5)
    # four panels, folded like an accordion: tops and bottoms zigzag a little
    xs = (18, 74, 128, 184, 238)
    ytop = (54, 62, 54, 62, 54)
    ybot = (206, 198, 206, 198, 206)
    ic.path(poly([(xs[0], ytop[0])] + [(xs[i], ytop[i]) for i in range(1, 5)] + [(xs[i], ybot[i]) for i in range(4, -1, -1)]),
            fill="#3a3122", stroke="#3a3122", sw=2.6, extra=' stroke-linejoin="round"')
    paper = ("#f1ead2", "#d9d0b4", "#f1ead2", "#d9d0b4")
    for i in range(4):
        quad = [(xs[i], ytop[i]), (xs[i + 1], ytop[i + 1]), (xs[i + 1], ybot[i + 1]), (xs[i], ybot[i])]
        lit = i % 2 == 0
        ic.path(poly(quad), fill=ic.lin([(0, shade(paper[i], 0.25 if lit else 0)), (1, shade(paper[i], -0.06 if lit else -0.14))],
                                         xs[i], 0, xs[i + 1], 0))

    def ym(x, ys):         # the panel edge's y at x (top or bottom zigzag)
        for i in range(4):
            if xs[i] <= x <= xs[i + 1]:
                t = (x - xs[i]) / (xs[i + 1] - xs[i])
                return ys[i] + (ys[i + 1] - ys[i]) * t
        return ys[-1]

    # land features kept inside the panels by geometry: a park, a lake, a river band, roads
    ic.path(f"M34 96C44 80 70 82 72 98C76 114 54 124 42 118C32 114 28 106 34 96Z", fill="#9cc98a", stroke="#6c9a5c", sw=0.9)
    ic.path(f"M150 150C160 138 184 140 186 154C188 168 168 176 156 170C148 166 146 158 150 150Z", fill="#8ec0e6", stroke="#5c8fb8", sw=0.9)
    river = "M18 168C50 160 70 178 100 170C130 162 150 186 176 184C200 182 220 170 238 176"
    ic.path(river, stroke="#5c8fb8", sw=7, extra=' stroke-linecap="butt"')
    ic.path(river, stroke="#9fcdf0", sw=4.4, extra=' stroke-linecap="butt"')
    for d, w in (("M18 138C70 130 120 132 238 112", 6.4), ("M100 62V198", 5.4), ("M200 62C196 110 206 150 214 198", 5)):
        ic.path(d, stroke="#8a7140", sw=w + 2.2)
        ic.path(d, stroke="#f6d36a", sw=w)
    # fold shading over the content: each dark panel gets a soft band at its fold
    for i in (1, 3):
        ic.path(poly([(xs[i], ytop[i]), (xs[i] + 10, ym(xs[i] + 10, ytop)), (xs[i] + 10, ym(xs[i] + 10, ybot)), (xs[i], ybot[i])]),
                fill=ic.lin([(0, "#000", 0.16), (1, "#000", 0)], xs[i], 0, xs[i] + 10, 0))
    for i in (1, 2, 3):
        ic.path(f"M{xs[i]} {ytop[i]}V{ybot[i]}", stroke="#fff" if i % 2 == 0 else "#7a6a48", sw=0.9, op=0.7)
    ic.path(f"M20 {ytop[0] + 1.9}L72 {ytop[1] + 1.9}", stroke="#fff", sw=2.4, op=0.5)
    ic.path(f"M130 {ytop[2] + 1.9}L182 {ytop[3] + 1.9}", stroke="#fff", sw=2.4, op=0.5)
    # the trail and the pins
    ic.path("M56 98C80 120 110 96 140 122S190 110 196 86", stroke="#c8352b", sw=2.4, extra=' stroke-dasharray="5 4" stroke-linecap="round"')
    pin(ic, 56, 98, "#d8342a")
    pin(ic, 140, 122, "#e48a1c")
    pin(ic, 196, 86, "#2f7fd8")
    return ic.svg()


def arm(ic, x0, y0, length, h, direction, col):
    """One painted arm of the fingerpost: a plank with a pointed end, a darker painted band, two nail heads."""
    s = 1 if direction > 0 else -1
    tip = x0 + s * length
    pts = [(x0, y0), (tip - s * 14, y0), (tip, y0 + h / 2), (tip - s * 14, y0 + h), (x0, y0 + h)]
    ic.path(poly([(x + 1.5, y + 3) for x, y in pts]), fill="#000", op=0.25)
    ic.solid(poly(pts), ic.lin([(0, shade(col, 0.35)), (0.55, col), (1, shade(col, -0.4))], 0, y0, 0, y0 + h), shade(col, -0.75), 1.3)
    ic.path(f"M{f(x0 + s * 3)} {f(y0 + 1.7)}H{f(tip - s * 15)}", stroke=shade(col, 0.6), sw=1.3, op=0.8)
    # a cream band painted along the middle (where the name would be), shaped to the plank
    b0, b1 = x0 + s * 12, tip - s * 22
    ic.path(rrect(min(b0, b1), y0 + h * 0.34, abs(b1 - b0), h * 0.32, 2), fill=mix("#f6eed6", col, 0.85))
    for k in range(3):
        ic.path(rrect(min(b0, b1) + 6 + k * (abs(b1 - b0) - 12) / 3, y0 + h * 0.45, (abs(b1 - b0) - 12) / 3 - 6, h * 0.1, 1),
                fill=shade(col, -0.45))
    for nx in (x0 + s * 6,):
        for ny in (y0 + h * 0.22, y0 + h * 0.78):
            ic.path(circle(nx, ny, 1.9), fill="#2a2620")
            ic.path(circle(nx - 0.5, ny - 0.5, 0.8), fill="#c9c4b8")


def c() -> str:
    ic = Icon()
    ic.contact(128, 222, 70, 8, 0.55)
    # grass tuft at the foot
    ic.path(ellipse(128, 214, 48, 9), fill=ic.lin([(0, "#6aa84a"), (1, "#2f6a24")], 0, 205, 0, 223), stroke="#1c3c14", sw=1.2)
    for k in range(9):
        x = 92 + k * 9
        ic.path(f"M{x} 214Q{x + 2} 204 {x + 5} 198Q{x + 4} 206 {x + 7} 214Z", fill=mix("#8acb5c", "#3a7a2c", 0.5 + 0.05 * (k % 3)))
    # the post: a square timber, lit on the left face, with a little pyramid cap
    ic.solid("M118 52H138V212H118Z", ic.lin([(0, "#c9965a"), (0.45, "#a2703a"), (0.55, "#6e4520"), (1, "#5a3616")], 118, 0, 138, 0),
             "#24130a", 1.3)
    for k in range(5):
        ic.path(f"M{122 + k * 3} 60C{121 + k * 3} 110 {124 + k * 3} 160 {122 + k * 3} 208", stroke=mix("#5a3616", "#a2703a", 0.3), sw=0.8)
    ic.solid("M114 54L128 36L142 54Z", ic.lin([(0, "#b8854c"), (1, "#5a3616")], 114, 0, 142, 0), "#24130a", 1.2)
    ic.path("M117 52.4L128 38.6", stroke="#ffe0b5", sw=1.1, op=0.7)
    # three arms: two to the right, one to the left, painted in different colours
    arm(ic, 130, 62, 104, 30, +1, "#3d7fbf")
    arm(ic, 126, 100, 100, 30, -1, "#c2483a")
    arm(ic, 130, 138, 84, 28, +1, "#3f9a5a")
    return ic.svg()


def compass(ic, cx, cy, r):
    """A brass pocket compass seen from the front: a side lanyard ring (no crown on top, unlike the watch), cream card
    with the four points, a bold red/steel needle pointing north-east."""
    # lanyard ring on the left (the watch's bow is on top: different silhouette at 16-32 px)
    ic.solid(ring(cx - r - 9, cy - 2, 8.5, 4.8), ic.lin(GOLD, cx - r - 18, cy - 11, cx - r, cy + 7), "#3b2604", 1,
             extra=' fill-rule="evenodd"')
    ic.solid(rrect(cx - r - 3.5, cy - 6, 6, 12, 2), ic.lin(GOLD, cx - r - 4, 0, cx - r + 3, 0), "#3b2604", 0.9)
    # case
    ic.path(circle(cx + 2.5, cy + 4, r + 1), fill="#000", op=0.3)
    ic.solid(circle(cx, cy, r), ic.lin(GOLD, cx - r, cy - r, cx + r, cy + r), "#3b2604", 1.4)
    kit2.crescent(ic, cx, cy, r - 1.2, 3.4, 150, 300, "#fff6d2", 0.65)
    # card
    rd = r * 0.8
    ic.solid(circle(cx, cy, rd), ic.rad([(0, "#fffdf4"), (0.75, "#f3ead0"), (1, "#d8c9a2")], cx - rd * 0.3, cy - rd * 0.35, rd * 1.3),
             "#6d5a2e", 0.8)
    # compass rose: four long points + four short ones, dark navy, like a printed card
    for k in range(8):
        ang = k * 45 - 90
        ln = rd * (0.86 if k % 2 == 0 else 0.5)
        w = rd * (0.13 if k % 2 == 0 else 0.09)
        tx, ty = polar(cx, cy, ln, ang)
        lx, ly = polar(cx, cy, w, ang + 45)
        rx, ry = polar(cx, cy, w, ang - 45)
        ic.path(poly([(cx, cy), (lx, ly), (tx, ty), (rx, ry)]), fill="#2b3550" if k % 2 == 0 else "#7a8299")
    # N mark: a small red triangle at the top of the card
    nx, ny = polar(cx, cy, rd - 2, -90)
    ic.path(poly([(nx, ny - 1), (nx - 4.5, ny + 7), (nx + 4.5, ny + 7)]), fill="#c8352b")
    # needle: red half to the north-east, polished steel half opposite; wide enough to read at 32 px
    ang = -55
    w = rd * 0.2
    tip = polar(cx, cy, rd * 0.86, ang)
    tail = polar(cx, cy, rd * 0.86, ang + 180)
    sl = polar(cx, cy, w, ang + 90)
    sr = polar(cx, cy, w, ang - 90)
    ic.path(poly([tip, sl, (cx, cy), sr]), fill=ic.lin([(0, "#f05a48"), (1, "#a8231b")], sl[0], sl[1], sr[0], sr[1]), stroke="#5c120c", sw=0.8)
    ic.path(poly([tail, sl, (cx, cy), sr]), fill=ic.lin([(0, "#f4f6f8"), (1, "#8d959e")], sl[0], sl[1], sr[0], sr[1]), stroke="#3a3f46", sw=0.8)
    ic.path(circle(cx, cy, 3.4), fill=ic.lin(GOLD, cx - 3, cy - 3, cx + 3, cy + 3), stroke="#3b2604", sw=0.7)
    # glass reflection
    ic.path(f"M{f(cx - rd * 0.78)} {f(cy - rd * 0.12)}A{f(rd * 0.8)} {f(rd * 0.8)} 0 0 1 {f(cx - rd * 0.1)} {f(cy - rd * 0.79)}"
            f"A{f(rd * 0.95)} {f(rd * 0.95)} 0 0 0 {f(cx - rd * 0.78)} {f(cy - rd * 0.12)}Z", fill="#fff", op=0.45)


def d() -> str:
    ic = Icon()
    folder.manila_into(ic, True, front_extra=lambda ic, pts: compass(ic, 166, 148, 56))
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c, "d": d}
