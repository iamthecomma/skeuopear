"""Video editor (Kdenlive): three different objects.
a  Clapperboard — a slate with black-and-white striped clapper sticks, raised as if about to snap, chalk lines on the slate.
b  Film splicer — a steel splicing block holding two strips of film end to end, the blade lever lifted.
c  Rewinder reels — two aluminium reels on a wooden bench, a ribbon of film running from one to the other.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, polar, poly, f, shade, mix
from .shapes import ellipse

TITLES = {"a": "Clapperboard", "b": "Film splicer", "c": "Rewinder reels"}


def stripes(ic, pts, n, a_col, b_col, rim):
    """A clapper stick: a parallelogram filled with diagonal stripes cut to its edges by geometry."""
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pts      # TL, TR, BR, BL
    ic.solid(poly(pts), a_col, rim, 1.3)
    L = x1 - x0
    for k in range(n):
        if k % 2:
            continue
        t0, t1 = k / n, (k + 1) / n
        # each stripe: a slanted band whose top edge runs t0..t1 along the top and is shifted on the bottom
        sh = 10
        tl = (x0 + L * t0, y0 + (y1 - y0) * t0)
        tr = (x0 + L * t1, y0 + (y1 - y0) * t1)
        br = (x3 + L * t1 - sh, y3 + (y2 - y3) * t1)
        bl = (x3 + L * t0 - sh, y3 + (y2 - y3) * t0)
        q = [tl, tr, br, bl]
        xmin, xmax = x3, x1
        from .shapes import clip_poly
        q = clip_poly(q, x0=min(x0, x3), x1=max(x1, x2))
        if len(q) >= 3:
            ic.path(poly(q), fill=b_col)


def a() -> str:
    ic = Icon()
    ic.contact(128, 224, 104, 8, 0.6)
    # slate board
    ic.solid(rrect(28, 96, 200, 122, 6), ic.lin([(0, "#3a3d42"), (1, "#16171a")], 0, 96, 0, 218), "#000", 1.5)
    ic.path("M34 98.4H222", stroke="#7a7f86", sw=1.2, op=0.8)
    # chalk grid and lines (white, slightly soft)
    ic.path("M40 128H216M40 160H216M128 128V192M40 192H216", stroke="#e8e6e0", sw=2, op=0.9)
    for i, (x, w) in enumerate(((48, 60), (138, 50), (48, 42), (138, 64))):
        y = 140 if i < 2 else 172
        ic.path(rrect(x, y, w, 5, 2.5), fill="#f2f0ea", op=0.85)
    ic.path(rrect(48, 202, 120, 5, 2.5), fill="#f2f0ea", op=0.7)
    # lower stick fixed on the board, upper stick raised at an angle from the hinge on the left
    stripes(ic, [(28, 82), (228, 82), (228, 100), (28, 100)], 8, "#f6f6f2", "#1a1a1c", "#000")
    with ic.group(transform="rotate(-18 32 82)"):
        stripes(ic, [(28, 62), (228, 62), (228, 80), (28, 80)], 8, "#f6f6f2", "#1a1a1c", "#000")
        ic.path("M30 63.6H226", stroke="#fff", sw=1, op=0.6)
    # hinge
    ic.solid(circle(34, 84, 8), ic.rad([(0, "#ffffff"), (0.5, "#b5bbc2"), (1, "#4a5056")], 31, 81, 10), "#1d1f22", 1.1)
    ic.path(circle(34, 84, 2.6), fill="#2a2d31")
    return ic.svg()


def film(ic, x0, y0, x1, y1, h, frames, tint=0):
    """A strip of 35 mm film from (x0,y0) to (x1,y1): dark base, sprocket holes on both edges, small frames between them."""
    import math
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    ln = math.hypot(x1 - x0, y1 - y0)
    with ic.group(transform=f"translate({f(x0)} {f(y0)}) rotate({f(ang)})"):
        ic.solid(rrect(0, -h / 2, ln, h, 1), ic.lin([(0, "#4a3a2a"), (0.5, "#2a1e14"), (1, "#3a2c1e")], 0, -h / 2, 0, h / 2), "#0c0804", 1)
        n = int(ln // 9)
        for k in range(n):
            for sy in (-h / 2 + 2.5, h / 2 - 6.5):
                ic.path(rrect(3 + k * 9, sy, 5, 4, 1), fill="#e8dcc0")
        fw = (ln - 8) / frames
        for k in range(frames):
            fx = 4 + k * fw
            cols = (("#7ab8ee", "#3a7a2c"), ("#e0705a", "#2a5a8a"))[(k + tint) % 2]
            ic.path(rrect(fx + 2, -h / 2 + 9, fw - 4, h - 18, 1), fill=ic.lin([(0, cols[0]), (1, cols[1])], 0, -h / 2 + 9, 0, h / 2 - 9))


def b() -> str:
    ic = Icon()
    ic.contact(128, 222, 112, 8, 0.6)
    steel = lambda y0, y1: ic.lin([(0, "#f2f4f6"), (0.45, "#b5bbc2"), (1, "#5a6067")], 0, y0, 0, y1)
    # base block with a channel for the film, pins along the channel
    ic.solid(poly([(30, 140), (226, 140), (242, 200), (14, 200)]), steel(140, 200), "#1d1f22", 1.4)
    ic.solid("M14 200H242V212Q242 216 238 216H18Q14 216 14 212Z", ic.lin([(0, "#7a8088"), (1, "#3a3d42")], 0, 200, 0, 216), "#1d1f22", 1.2)
    ic.path(poly([(36, 154), (220, 154), (228, 186), (28, 186)]), fill="#3a3d42")
    # two film strips meeting at the cut line in the middle
    film(ic, 20, 170, 128, 170, 30, 3, 0)
    film(ic, 128, 170, 236, 170, 30, 3, 1)
    ic.path("M128 152V188", stroke="#f2f4f6", sw=1.4)
    ic.path("M32 141.6H224", stroke="#fff", sw=1.3, op=0.8)
    # the blade lever lifted from a hinge at the back
    ic.solid(rrect(116, 120, 24, 24, 4), steel(120, 144), "#1d1f22", 1.2)
    with ic.group(transform="rotate(-38 128 132)"):
        ic.solid(rrect(120, 40, 16, 96, 5), ic.lin([(0, "#5a6067"), (0.4, "#e6e9ec"), (1, "#4a5056")], 120, 0, 136, 0), "#1d1f22", 1.2)
        ic.solid(rrect(112, 26, 32, 22, 10), ic.lin([(0, "#ff8a7a"), (0.5, "#d8342a"), (1, "#7a120a")], 0, 26, 0, 48), "#2a0402", 1.2)
        ic.path("M118 30.6H138", stroke="#ffd0c8", sw=1.3, op=0.8, extra=' stroke-linecap="round"')
    ic.solid(circle(128, 132, 6), ic.rad([(0, "#fff"), (1, "#5a6067")], 126, 130, 8), "#1d1f22", 1)
    return ic.svg()


def reel(ic, cx, cy, r, film_r):
    """An aluminium film reel: the wound film, a flange with six cut-outs (drawn as separate dark shapes), a hub."""
    ic.path(circle(cx + 3, cy + 5, r + 1), fill="#000", op=0.3)
    ic.solid(circle(cx, cy, film_r), ic.rad([(0, "#5a4632"), (0.9, "#2a1e14"), (1, "#14100a")], cx, cy, film_r), "#0c0804", 1)
    for k in range(1, 4):
        ic.path(circle(cx, cy, film_r * (0.4 + k * 0.18)), fill="none", stroke="#4a3a28", sw=0.8)
    flange = ic.lin([(0, "#f6f8fa"), (0.45, "#b9bfc6"), (1, "#5d636a")], cx - r, cy - r, cx + r, cy + r)
    ic.solid(ring(cx, cy, r, r - 7), flange, "#1d1f22", 1.2, extra=' fill-rule="evenodd"')
    for k in range(3):
        a0 = k * 120 - 90
        x0, y0 = polar(cx, cy, r - 5, a0 - 12); x1, y1 = polar(cx, cy, r - 5, a0 + 12)
        ic.solid(poly([(cx, cy), (x0, y0), (x1, y1)]), flange, "#1d1f22", 1)
    ic.solid(circle(cx, cy, r * 0.28), flange, "#1d1f22", 1.1)
    ic.path(circle(cx, cy, r * 0.1), fill="#2a2d31")


def c() -> str:
    ic = Icon()
    ic.contact(128, 224, 116, 8, 0.6)
    # bench
    ic.solid(rrect(8, 188, 240, 28, 3), ic.lin([(0, "#d9a066"), (0.5, "#a8703c"), (1, "#6a3d18")], 0, 188, 0, 216), "#1f1006", 1.4)
    ic.path("M12 190H244", stroke="#ffe0b5", sw=1.2, op=0.6)
    # two posts with cranks
    for x in (64, 192):
        ic.solid(rrect(x - 6, 116, 12, 74, 2), ic.lin([(0, "#5a6067"), (0.4, "#e6e9ec"), (1, "#4a5056")], x - 6, 0, x + 6, 0), "#1d1f22", 1.1)
    # the film ribbon between the reels (under them), with sprocket holes
    ic.path("M64 74C110 60 150 60 192 82", stroke="#14100a", sw=13)
    ic.path("M64 74C110 60 150 60 192 82", stroke="#3a2c1e", sw=10)
    ic.path("M64 74C110 60 150 60 192 82", stroke="#e8dcc0", sw=8, extra=' stroke-dasharray="3 5"', op=0.0)
    for s in (-3.2, 3.2):
        ic.path(f"M64 {74 + s}C110 {60 + s} 150 {60 + s} 192 {82 + s}", stroke="#e8dcc0", sw=1.6, extra=' stroke-dasharray="2.4 4"')
    reel(ic, 64, 112, 50, 30)
    reel(ic, 192, 118, 44, 40)
    # crank handle on the right reel
    ic.path("M192 118L230 150", stroke="#1d1f22", sw=6, extra=' stroke-linecap="round"')
    ic.path("M192 118L230 150", stroke="#c9cdd2", sw=3.6, extra=' stroke-linecap="round"')
    ic.solid(rrect(224, 144, 14, 22, 6), ic.lin([(0, "#2a1206"), (0.4, "#8a4a20"), (1, "#2a1206")], 224, 0, 238, 0), "#120602", 1)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
