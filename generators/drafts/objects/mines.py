"""Mines (KMines): three different objects.
a  Sea mine — a black iron contact mine, horns all round, a riveted band, moored by a short chain.
b  Game board — a wooden board of raised tiles, some cleared, two of them marked with little red flags.
c  Marked turf — a cut-away block of turf, a mine buried in the soil, an orange survey flag planted above it.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, poly, polar, f, shade
from .shapes import ellipse

TITLES = {"a": "Sea mine", "b": "Game board", "c": "Marked turf"}


def horn(ic, cx, cy, r, ang, ln=22, w=11):
    x0, y0 = polar(cx, cy, r - 6, ang)
    with ic.group(transform=f"translate({f(x0)} {f(y0)}) rotate({f(ang)})"):
        ic.solid(f"M0 {-w / 2}H{ln - 4}Q{ln + 2} {-w / 2} {ln + 2} 0Q{ln + 2} {w / 2} {ln - 4} {w / 2}H0Z",
                 ic.lin([(0, "#7a8088"), (0.4, "#2a2d31"), (1, "#0a0b0c")], 0, -w / 2, 0, w / 2), "#000", 1.1)
        ic.path(f"M2 {-w / 2 + 1.6}H{ln - 4}", stroke="#c4cad0", sw=1, op=0.7)


def a() -> str:
    ic = Icon()
    ic.contact(128, 232, 70, 6, 0.55)
    cx, cy, r = 128, 108, 66
    # mooring chain below
    for k in range(4):
        y = cy + r + 4 + k * 14
        if k % 2:
            ic.solid(rrect(124, y - 2, 8, 18, 4), "#3a3d42", "#000", 1)
        else:
            ic.path(ellipse(128, y + 7, 8, 9), fill="none", stroke="#000", sw=5.4)
            ic.path(ellipse(128, y + 7, 8, 9), fill="none", stroke="#5a5f66", sw=3)
    ic.solid(rrect(104, 216, 48, 14, 3), ic.lin([(0, "#6a6f76"), (1, "#1a1c1f")], 0, 216, 0, 230), "#000", 1.2)
    # back horns (silhouette behind the body)
    for ang in (-150, -30, 150, 30):
        horn(ic, cx, cy, r, ang, 18, 9)
    # body
    ic.solid(circle(cx, cy, r), ic.rad([(0, "#7a8088"), (0.35, "#2e3236"), (1, "#08090a")], cx - 24, cy - 28, r * 1.4), "#000", 1.5)
    # riveted equator band
    ic.path(f"M{cx - r} {cy}A{r} 14 0 0 0 {cx + r} {cy}V{cy + 8}A{r} 14 0 0 1 {cx - r} {cy + 8}Z", fill="#1a1c1f")
    ic.path(f"M{cx - r + 2} {cy + 1}A{r - 2} 13 0 0 0 {cx + r - 2} {cy + 1}", stroke="#8a9098", sw=1.2)
    for k in range(9):
        t = (k + 0.5) / 9
        x = cx - r + 2 * r * t
        y = cy + 4 + 13 * math.sin(math.pi * t)
        ic.path(circle(x, y, 1.8), fill="#a8aeb5")
    # front horns
    for ang in (-90, -60, -120, 0, 180, 60, 120):
        horn(ic, cx, cy, r, ang, 24, 12)
    # specular
    ic.path(ellipse(cx - 26, cy - 30, 18, 10), fill="#fff", op=0.35, extra=f' transform="rotate(-35 {cx - 26} {cy - 30})"')
    return ic.svg()


def flag(ic, x, y, s=1.0):
    """A little red flag on a black pole standing at (x, y) (pole foot), with a small base."""
    ic.solid(rrect(x - 1.6 * s, y - 34 * s, 3.2 * s, 34 * s, 1.2 * s), "#1a1c1f", "#000", 0.6)
    ic.solid(f"M{f(x + 1.6 * s)} {f(y - 34 * s)}L{f(x + 22 * s)} {f(y - 27 * s)}L{f(x + 1.6 * s)} {f(y - 18 * s)}Z",
             ic.lin([(0, "#ff7a6a"), (1, "#b8140a")], 0, y - 34 * s, 0, y - 18 * s), "#4a0402", 0.9)
    ic.solid(ellipse(x, y, 8 * s, 3 * s), "#2a2d31", "#000", 0.6)


def b() -> str:
    ic = Icon()
    ic.contact(128, 228, 116, 8, 0.6)
    # board: a slab with its front edge
    ic.solid(rrect(10, 46, 236, 168, 8), ic.lin([(0, "#c88a50"), (1, "#7a4a1e")], 0, 46, 0, 214), "#1f0e04", 1.5)
    ic.solid(rrect(10, 200, 236, 20, 6), ic.lin([(0, "#9a6232"), (1, "#4a2a0e")], 0, 200, 0, 220), "#1f0e04", 1.3)
    ic.path(rrect(20, 54, 216, 144, 3), fill="#5a3412")
    n, m = 6, 4
    cw, ch = 216 / n, 144 / m
    cleared = {(0, 2), (0, 3), (1, 2), (1, 3), (2, 3), (1, 1), (2, 2)}
    flagged = {(3, 1), (4, 3)}
    for r in range(m):
        for c in range(n):
            x, y = 20 + c * cw + 1.5, 54 + r * ch + 1.5
            w, h = cw - 3, ch - 3
            if (c, r) in cleared:
                ic.path(rrect(x, y, w, h, 2), fill=ic.lin([(0, "#c8b896"), (1, "#e8dcc0")], 0, y, 0, y + h))
                # count as little pips
                cnt = (c + r) % 3
                for k in range(cnt):
                    ic.path(circle(x + w / 2 + (k - (cnt - 1) / 2) * 9, y + h / 2, 3.2), fill=("#1e5aa8", "#2e8a48")[cnt - 1])
            else:
                ic.solid(rrect(x, y, w, h, 3), ic.lin([(0, "#f2f4f6"), (0.5, "#c4cad0"), (1, "#7a8088")], x, y, x + w, y + h), "#2a2d31", 0.9)
                ic.path(f"M{f(x + 3)} {f(y + 1.8)}H{f(x + w - 3)}", stroke="#fff", sw=1.1, op=0.9)
                if (c, r) in flagged:
                    flag(ic, x + w * 0.4, y + h * 0.82, 0.78)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 230, 116, 8, 0.6)
    # block: top (grass) face, front cut face (soil layers), right side
    top = [(18, 120), (186, 120), (240, 92), (72, 92)]
    ic.solid(poly([(186, 120), (240, 92), (240, 196), (186, 224)]), ic.lin([(0, "#6a4424"), (1, "#3a200c")], 186, 0, 240, 0), "#140802", 1.4)
    ic.solid(rrect(18, 120, 168, 104, 2), ic.lin([(0, "#8a5a30"), (0.5, "#6a4020"), (1, "#4a2a10")], 0, 120, 0, 224), "#140802", 1.4)
    # soil strata and pebbles on the cut face
    ic.path("M19 150C60 144 120 156 185 148V160C120 168 60 156 19 162Z", fill="#7a4e28")
    ic.path("M19 196C70 190 130 200 185 192V204C130 212 70 202 19 208Z", fill="#5a3818")
    for x, y, r_ in ((34, 178, 4), (166, 172, 3.4), (60, 212, 3), (150, 214, 4.4), (40, 138, 2.6), (172, 136, 3)):
        ic.solid(ellipse(x, y, r_ * 1.3, r_), ic.lin([(0, "#d8d4cc"), (1, "#7a766c")], 0, y - r_, 0, y + r_), "#2a2418", 0.7)
    # the buried mine in the soil (a dark half-sphere with stubby horns)
    mx, my, mr = 104, 186, 26
    for ang in (-150, -90, -30, 0, 180):
        x0, y0 = polar(mx, my, mr - 3, ang); x1, y1 = polar(mx, my, mr + 8, ang)
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#000", sw=8, extra=' stroke-linecap="round"')
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#3a3d42", sw=5, extra=' stroke-linecap="round"')
    ic.solid(circle(mx, my, mr), ic.rad([(0, "#7a8088"), (0.4, "#2e3236"), (1, "#08090a")], mx - 9, my - 10, mr * 1.4), "#000", 1.3)
    ic.path(ellipse(mx - 9, my - 10, 7, 4), fill="#fff", op=0.35)
    # grass top with blades along the front edge
    ic.solid(poly(top), ic.lin([(0, "#8ad85a"), (1, "#3a8a2a")], 0, 92, 0, 120), "#0e2a06", 1.3)
    for k in range(28):
        x = 20 + k * 6
        h = 6 + (k * 7) % 5
        ic.path(f"M{x} 122L{x + 2} {120 - h}L{x + 4} 122Z", fill=("#5ab83a", "#3a9a2a", "#7ad04a")[k % 3])
    ic.path("M76 93.6H236", stroke="#c8f0a0", sw=1.2, op=0.8)
    # survey flag on a wire stake above the mine
    ic.path("M112 108V40", stroke="#1a1c1f", sw=3)
    ic.path("M112 108V40", stroke="#9aa0a8", sw=1.4)
    ic.solid("M113 40C130 36 140 46 160 40V70C140 76 130 66 113 70Z", ic.lin([(0, "#ffb060"), (0.5, "#f47a14"), (1, "#c8500a")], 113, 0, 160, 0),
             "#4a1a02", 1.1)
    ic.path("M116 43C130 40 138 48 156 43", stroke="#ffd8b0", sw=1.1, op=0.8)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
