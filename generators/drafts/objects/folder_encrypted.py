"""Encrypted folder (folder-encrypted / Plasma Vaults): three different objects.
a  Sealed folder — the approved manila folder tied with a red ribbon, a blob of red sealing wax pressed with a keyhole.
b  Vault door — a round steel bank-vault door in its frame, bolts around the rim, a spoked wheel and a dial.
c  Cipher wheel — two engraved brass discs turning on one pin, the inner one copper, marks lined up at a pointer.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, polar, poly, f, shade
from .shapes import ellipse
from . import folder, kit2

TITLES = {"a": "Sealed folder", "b": "Vault door", "c": "Cipher wheel"}


def keyhole(cx, cy, s) -> str:
    return (f"M{f(cx - s * 0.32)} {f(cy + s * 0.9)}L{f(cx - s * 0.16)} {f(cy + s * 0.1)}A{f(s * 0.4)} {f(s * 0.4)} 0 1 1 {f(cx + s * 0.16)} "
            f"{f(cy + s * 0.1)}L{f(cx + s * 0.32)} {f(cy + s * 0.9)}Z")


def wax_seal(ic, cx, cy, r):
    pts = [polar(cx, cy, r * (1 + 0.07 * math.sin(k * 2.3) + 0.05 * math.cos(k * 1.7)), k * 360 / 26) for k in range(26)]
    ic.path(circle(cx + 3, cy + 4, r), fill="#3a0402", op=0.3)
    ic.solid(poly(pts), ic.rad([(0, "#f05a4a"), (0.6, "#b81414"), (1, "#6a0404")], cx - r * 0.3, cy - r * 0.35, r * 1.4), "#2a0000", 1.2)
    ic.path(circle(cx, cy, r * 0.68), fill=ic.lin([(0, "#7a0606"), (1, "#e0483a")], 0, cy - r, 0, cy + r))
    ic.path(circle(cx, cy, r * 0.6), fill=ic.rad([(0, "#d83226"), (1, "#a01010")], cx, cy, r * 0.6))
    ic.path(keyhole(cx, cy - r * 0.18, r * 0.36), fill="#6a0404")
    ic.path(keyhole(cx + 0.8, cy - r * 0.18 + 1, r * 0.36), fill="none", stroke="#f08070", sw=0.8, op=0.7)
    ic.path(f"M{f(cx - r * 0.8)} {f(cy - r * 0.3)}A{f(r * 0.85)} {f(r * 0.85)} 0 0 1 {f(cx - r * 0.1)} {f(cy - r * 0.86)}", stroke="#ffb0a0",
            sw=1.6, op=0.7, extra=' stroke-linecap="round"')


def a() -> str:
    ic = Icon()
    def front(ic, pts):
        rib = ic.lin([(0, "#e8483a"), (0.5, "#b81414"), (1, "#6a0404")], 0, 140, 0, 160)
        ic.solid(f"M{pts[0][0] + 1} 142H{pts[1][0] - 1}V158H{pts[0][0] + 1}Z", rib, "#2a0000", 1)
        ic.path(f"M{pts[0][0] + 3} 144.6H{pts[1][0] - 3}", stroke="#ffb0a0", sw=1, op=0.7)
        # two loose ends under the seal
        ic.solid("M148 156L136 206L146 200L152 210L160 158Z", rib, "#2a0000", 1)
        ic.solid("M168 156L190 202L178 200L176 212L158 158Z", rib, "#2a0000", 1)
        wax_seal(ic, 158, 150, 30)
    folder.manila_into(ic, False, front_extra=front)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 112, 7, 0.55)
    # square frame (wall plate) and the dark recess
    ic.solid(rrect(14, 14, 228, 216, 10), ic.lin([(0, "#c4cad0"), (0.5, "#8a9098"), (1, "#4a5056")], 14, 14, 242, 230), "#141517", 1.5)
    ic.path("M24 16.2H232", stroke="#fff", sw=1.2, op=0.8)
    ic.path(circle(128, 122, 100), fill="#16171a")
    # door: its thick edge (offset right-down), then the face
    cx, cy, r = 124, 118, 92
    ic.solid(circle(cx + 6, cy + 6, r), ic.lin([(0, "#8a9098"), (1, "#2a2d31")], cx - r, 0, cx + r, 0), "#000", 1.2)
    ic.solid(circle(cx, cy, r), ic.lin([(0, "#f2f4f6"), (0.45, "#b4bac1"), (1, "#5a6067")], cx - r, cy - r, cx + r, cy + r), "#141517", 1.5)
    ic.path(circle(cx, cy, r - 14), fill="none", stroke="#6a7077", sw=1.4)
    kit2.crescent(ic, cx, cy, r - 15.8, 3.4, 140, 320, "#ffffff", 0.6)      # filled light along the inner ring (was a 1.0 circle)
    # bolts round the rim
    for k in range(16):
        x, y = polar(cx, cy, r - 7, k * 22.5)
        ic.solid(circle(x, y, 3.4), ic.rad([(0, "#ffffff"), (1, "#5a6067")], x - 1, y - 1, 4), "#141517", 0.8)
    # hinge block on the left
    for y in (78, 150):
        ic.solid(rrect(20, y - 12, 22, 24, 4), ic.lin([(0, "#e6e9ec"), (1, "#5a6067")], 0, y - 12, 0, y + 12), "#141517", 1.1)
    # spoked wheel handle
    for k in range(3):
        a = k * 120 - 90
        x1, y1 = polar(cx, cy, 52, a)
        ic.path(f"M{cx} {cy}L{f(x1)} {f(y1)}", stroke="#141517", sw=9, extra=' stroke-linecap="round"')
        ic.path(f"M{cx} {cy}L{f(x1)} {f(y1)}", stroke="#d8dce0", sw=6, extra=' stroke-linecap="round"')
        ic.solid(circle(x1, y1, 7.5), ic.rad([(0, "#ffffff"), (1, "#6a7077")], x1 - 2, y1 - 2, 9), "#141517", 1)
    ic.solid(circle(cx, cy, 16), ic.lin([(0, "#fff0a8"), (0.5, "#d8b040"), (1, "#6a4a0a")], cx - 16, cy - 16, cx + 16, cy + 16), "#2a1c02", 1.2)
    # combination dial above the wheel
    dx, dy = cx + 44, cy - 50
    ic.solid(circle(dx, dy, 15), ic.lin([(0, "#3a3d42"), (1, "#0e0f11")], 0, dy - 15, 0, dy + 15), "#000", 1.1)
    for k in range(20):
        x0, y0 = polar(dx, dy, 13.5, k * 18); x1, y1 = polar(dx, dy, 10 if k % 5 == 0 else 11.5, k * 18)
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#e6e9ec", sw=1)
    ic.solid(circle(dx, dy, 6), ic.lin([(0, "#e6e9ec"), (1, "#6a7077")], 0, dy - 6, 0, dy + 6), "#000", 0.8)
    return ic.svg()


def marks(ic, cx, cy, r_out, r_in, n, ink, seed, turn=0.0):
    """Engraved cipher marks in each cell: short bars and dots in a fixed pattern (no letters)."""
    for k in range(n):
        a0 = k * 360 / n - 90 + turn
        x0, y0 = polar(cx, cy, r_out, a0); x1, y1 = polar(cx, cy, r_in, a0)
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke=ink, sw=1.1)
        am = a0 + 180 / n
        rm = (r_out + r_in) / 2
        kind = (k * 7 + seed) % 4
        mx, my = polar(cx, cy, rm, am)
        if kind == 0:
            ic.path(circle(mx, my, 1.9), fill=ink)
        elif kind == 1:
            px, py = polar(cx, cy, rm - 4, am); qx, qy = polar(cx, cy, rm + 4, am)
            ic.path(f"M{f(px)} {f(py)}L{f(qx)} {f(qy)}", stroke=ink, sw=2.2, extra=' stroke-linecap="round"')
        elif kind == 2:
            for d in (-3, 3):
                ic.path(circle(*polar(cx, cy, rm + d, am), 1.5), fill=ink)
        else:
            px, py = polar(cx, cy, rm, am - 360 / n * 0.25); qx, qy = polar(cx, cy, rm, am + 360 / n * 0.25)
            ic.path(f"M{f(px)} {f(py)}L{f(qx)} {f(qy)}", stroke=ink, sw=2.2, extra=' stroke-linecap="round"')


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 98, 8, 0.6)
    cx, cy = 128, 120
    brass = ic.lin([(0, "#fff0b0"), (0.4, "#d8b04a"), (1, "#6a4a0a")], cx - 104, cy - 104, cx + 104, cy + 104)
    ic.solid(circle(cx + 3, cy + 6, 104), "#5a3e06", "#1a1002", 1.3)                          # disc edge
    ic.solid(circle(cx, cy, 104), brass, "#2a1c02", 1.5)
    ic.path(circle(cx, cy, 98), fill="none", stroke="#8a6a14", sw=1.2)
    ic.path(circle(cx, cy, 72), fill="none", stroke="#8a6a14", sw=1.2)
    marks(ic, cx, cy, 98, 72, 24, "#4a3004", 1)
    # inner copper disc, raised, turned a little
    ic.path(circle(cx + 2, cy + 4, 70), fill="#2a1002", op=0.4)
    copper = ic.lin([(0, "#ffc8a0"), (0.4, "#c8703a"), (1, "#5a2406")], cx - 70, cy - 70, cx + 70, cy + 70)
    ic.solid(circle(cx, cy, 70), copper, "#2a0c02", 1.4)
    ic.path(circle(cx, cy, 66), fill="none", stroke="#7a3a14", sw=1.1)
    ic.path(circle(cx, cy, 42), fill="none", stroke="#7a3a14", sw=1.1)
    marks(ic, cx, cy, 66, 42, 24, "#4a1a04", 3, turn=7.5)       # the inner disc turned half a cell (marks placed there, no rotate())
    # central pin and the pointer arm from it to the outer ring
    ic.solid("M124 120L124 18Q128 10 132 18L132 120Z", ic.lin([(0, "#3a3d42"), (0.5, "#c4cad0"), (1, "#2a2d31")], 124, 0, 132, 0), "#141517", 1)
    ic.solid(circle(cx, cy, 14), ic.rad([(0, "#ffffff"), (0.5, "#b4bac1"), (1, "#3a3d42")], cx - 4, cy - 4, 16), "#141517", 1.2)
    ic.path(circle(cx, cy, 4), fill="#2a2d31")
    # polished highlight on the outer brass
    ic.path(f"M{cx - 96} {cy - 30}A100 100 0 0 1 {cx - 30} {cy - 96}", stroke="#fffbe0", sw=2, op=0.8, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
