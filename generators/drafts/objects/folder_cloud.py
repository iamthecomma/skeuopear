"""Cloud folder (folder-cloud / network storage): three different objects.
a  Folder on a cloud — the approved manila folder resting on a soft white cumulus that rolls over its front.
b  Paper balloon — a striped hot-air balloon, its wicker basket full of documents, ropes taut.
c  Airship — a silver dirigible with red fins and a little gondola, a cumulus drifting behind it.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, f, shade
from .shapes import ellipse
from . import folder

TITLES = {"a": "Folder on a cloud", "b": "Paper balloon", "c": "Airship"}


def cloud(ic, puffs, base_y, top_y, rim="#5a6a80", base=None):
    """A cumulus as one silhouette: every puff's rim first, then every fill (same gradient), so only the outer edge shows.
    base = (x, y, w, h): a rounded slab that gives the cloud its flat underside."""
    g = ic.lin([(0, "#ffffff"), (0.6, "#eef3f8"), (1, "#b8c8da")], 0, top_y, 0, base_y)
    shapes = [circle(cx, cy, r) for cx, cy, r in puffs] + ([rrect(*base, base[3] / 2)] if base else [])
    for d in shapes:
        ic.path(d, fill=rim, stroke=rim, sw=2.6)
    for d in shapes:
        ic.path(d, fill=g)
    # light rims on the upper-left of the top puffs
    for cx, cy, r in puffs:
        if cy - r < top_y + 30:
            ic.path(f"M{f(cx - r * 0.8)} {f(cy - r * 0.3)}A{f(r - 2)} {f(r - 2)} 0 0 1 {f(cx + r * 0.1)} {f(cy - r + 2)}", stroke="#fff", sw=1.6,
                    op=0.9, extra=' stroke-linecap="round"')


def a() -> str:
    ic = Icon()
    puffs = [(44, 204, 24), (80, 190, 32), (122, 196, 30), (164, 180, 36), (206, 198, 26)]
    folder.manila_into(ic, False, front_extra=lambda ic, pts: cloud(ic, puffs, 232, 142, base=(14, 200, 228, 32)))
    return ic.svg()


def gores(ic, cx, top, bot, width, n, cols):
    """Balloon envelope split into n vertical gores (sampled outline; every gore lies inside the envelope by construction)."""
    import math
    def w(t):          # half width at t in 0..1 from top to bottom: round crown, tapering skirt
        return width * ((1 - (1 - t / 0.55) ** 2) ** 0.5 if t < 0.55 else 1 - ((t - 0.55) / 0.45) ** 1.3 * 0.72)
    ys = [top + (bot - top) * i / 40 for i in range(41)]
    for k in range(n):
        u0, u1 = -1 + 2 * k / n, -1 + 2 * (k + 1) / n
        left = [(cx + u0 * w((y - top) / (bot - top)), y) for y in ys]
        right = [(cx + u1 * w((y - top) / (bot - top)), y) for y in ys]
        col = cols[k % len(cols)]
        shade_k = -0.35 * abs((u0 + u1) / 2) + (0.15 if (u0 + u1) / 2 < 0 else -0.1)
        ic.path(poly(left + right[::-1]), fill=ic.lin([(0, shade(col, 0.3)), (0.5, shade(col, shade_k)), (1, shade(col, -0.45))], 0, top, 0, bot))
    outline = [(cx - w((y - top) / (bot - top)), y) for y in ys] + [(cx + w((y - top) / (bot - top)), y) for y in ys[::-1]]
    ic.path(poly(outline), fill="none", stroke="#2a0a04", sw=2.4)
    return w


def b() -> str:
    ic = Icon()
    ic.contact(128, 236, 50, 5, 0.45)
    top, bot, cx = 12, 162, 128
    w = gores(ic, cx, top, bot, 86, 8, ("#e0382a", "#f6f0e0", "#f2b81a", "#f6f0e0"))
    # ropes from the skirt to the basket
    sk = w(1.0)
    for x0, x1 in ((cx - sk, cx - 26), (cx - sk / 3, cx - 10), (cx + sk / 3, cx + 10), (cx + sk, cx + 26)):
        ic.path(f"M{f(x0)} {bot}L{x1} 194", stroke="#3a2a14", sw=1.6)
    # papers standing up out of the basket
    for x, y, rot, tone in ((106, 172, -17, "#fbf8ee"), (124, 166, 0, "#e2edf7"), (140, 172, 17, "#f6e39a")):
        with ic.group(transform=f"rotate({rot} {x + 12} {y + 30})"):
            ic.solid(rrect(x, y, 24, 32, 1.5), tone, "#6f6650", 0.9)
            for k in range(3):
                ic.path(rrect(x + 4, y + 6 + k * 6, 16, 2, 1), fill="#8a8a8a")
    # wicker basket with a woven pattern
    ic.solid("M98 192H158L152 232Q151 236 146 236H110Q105 236 104 232Z", ic.lin([(0, "#e0b070"), (0.5, "#b07a3a"), (1, "#6a4216")], 98, 0, 158, 0),
             "#2a1404", 1.3)
    for k in range(4):
        y = 200 + k * 9
        ic.path(f"M{99 + k * 1.4} {y}H{157 - k * 1.4}", stroke="#7a4a1a", sw=1.1)
    for k in range(9):
        x = 104 + k * 6
        ic.path(f"M{x} 193V235", stroke="#8a5a24", sw=0.9, op=0.7)
    ic.solid(rrect(94, 188, 68, 8, 4), ic.lin([(0, "#f0c890"), (1, "#8a5a24")], 0, 188, 0, 196), "#2a1404", 1.1)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 230, 96, 6, 0.4)
    cloud(ic, [(188, 168, 30), (214, 150, 26), (160, 176, 22), (232, 172, 18), (204, 182, 18)], 196, 124)
    # fins at the tail (right): top, bottom, and the far-side one peeking
    red = lambda y0, y1: ic.lin([(0, "#ff7a6a"), (0.5, "#c81e14"), (1, "#6a0604")], 0, y0, 0, y1)
    ic.solid("M196 92L236 56H246L234 100Z", red(56, 100), "#2a0402", 1.2)
    ic.solid("M196 128L236 160H246L234 120Z", red(120, 160), "#2a0402", 1.2)
    # the hull: a long ellipse-ish cigar, silver with panel lines
    hull = "M14 110C14 82 70 66 140 68C200 70 238 92 238 110C238 128 200 150 140 152C70 154 14 138 14 110Z"
    ic.solid(hull, ic.lin([(0, "#ffffff"), (0.3, "#d8dde2"), (0.7, "#8a9098"), (1, "#4a5056")], 0, 66, 0, 154), "#141517", 1.6)
    for k in range(1, 9):
        x = 14 + k * 25
        hh = 42 * (1 - ((x - 126) / 116) ** 2) ** 0.5 if abs(x - 126) < 116 else 0
        ic.path(f"M{x} {110 - hh + 1}Q{x + 8} 110 {x} {110 + hh - 1}", stroke="#8a9098", sw=1)
    ic.path("M30 96C60 78 120 72 180 78", stroke="#fff", sw=2.4, op=0.8, extra=' stroke-linecap="round"')
    # side fin (near side) over the hull
    ic.solid("M196 108L244 104L246 116L200 118Z", red(104, 118), "#2a0402", 1.1)
    # red band and a name stripe
    ic.path("M92 70.6C96 90 96 130 92 149.4L104 149.8C108 130 108 90 104 69.6Z", fill="#c81e14")
    # gondola with windows, slung under the hull
    ic.path("M100 150L104 162M150 150L146 162", stroke="#2a2d31", sw=1.6)
    ic.solid("M94 160H156Q160 160 158 166L152 176Q150 180 144 180H106Q100 180 98 176L92 166Q90 160 94 160Z",
             ic.lin([(0, "#e6e9ec"), (1, "#6a7077")], 0, 160, 0, 180), "#141517", 1.2)
    for k in range(5):
        ic.path(rrect(102 + k * 10, 164, 6, 7, 1.5), fill="#2a4a6a")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
