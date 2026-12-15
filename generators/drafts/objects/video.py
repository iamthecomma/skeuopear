"""Video files (MP4, MKV, MOV, WEBM …) — Mountain Lion file type, redrawn in round AC (IC2, 2026-11-25): three objects.
a  Printed page — a storyboard: six numbered frames of one scene (sky, hills, a figure walking across), notes under them;
   the type on a violet band.
b  Film can — a round steel film can with its lid on, a paper label with the type, the film's leader curling out.
c  VHS cassette — a black video cassette seen from the front: the two tape spools in the window, a white label with the type.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse
from . import doc as D
from . import letters as L
from . import kit2

TITLES = {"a": "Printed page", "b": "Film can", "c": "VHS cassette"}
VIOLET = "#8a5ad8"
LABEL = "MP4"


def scene(ic: Icon, x, y, w, h, t):
    """One storyboard frame: dusk sky, a hill line, the walker at position t (0..1)."""
    ic.solid(rrect(x, y, w, h, 2), ic.lin([(0, "#6a7ad8"), (1, "#f0b07a")], 0, y, 0, y + h), "#2a2a33", 1.0)
    ic.path(f"M{f(x + 1)} {f(y + h * 0.7)}Q{f(x + w * 0.35)} {f(y + h * 0.5)} {f(x + w * 0.7)} {f(y + h * 0.66)}"
            f"T{f(x + w - 1)} {f(y + h * 0.6)}V{f(y + h - 1)}H{f(x + 1)}Z", fill="#3a4a3a")
    px = x + 6 + (w - 12) * t
    py = y + h * 0.62
    ic.path(circle(px, py - 6, 2.6), fill="#1a1a22")
    ic.path(rrect(px - 2, py - 3.4, 4, 9, 2), fill="#1a1a22")


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    ic.path(rrect(58, 28, 70, 8, 2), fill="#2a2a33")
    ic.path(rrect(58, 42, 92, 3, 1.5), fill="#8a8a94")
    for i in range(6):                                        # the grid starts below the turned corner
        col, row = i % 2, i // 2
        x, y = 58 + col * 72, 60 + row * 44
        scene(ic, x, y, 64, 30, i / 5)
        ic.path(rrect(x, y + 34, 44 - (i % 3) * 8, 3, 1.5), fill="#5a5a66")
    D.foot_label(ic, LABEL, VIOLET, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    cx, cy, rx, ry, depth = 124, 112, 100, 46, 34
    ic.contact(cx, cy + depth + ry - 4, 104, 10, 0.55)
    steel = ic.lin([(0, "#5a6068"), (0.3, "#d8dde2"), (0.55, "#f4f6f8"), (0.8, "#9aa1a9"), (1, "#4a4f56")], cx - rx, 0, cx + rx, 0)
    # the can's wall, then its lid (a raised rim and a recessed centre)
    ic.solid(f"M{cx - rx} {cy}V{cy + depth}A{rx} {ry} 0 0 0 {cx + rx} {cy + depth}V{cy}Z", steel, "#1d1f22", 1.2)
    ic.path(f"M{cx - rx} {cy + 14}A{rx} {ry} 0 0 0 {cx + rx} {cy + 14}", stroke="#5a6068", sw=2.4, op=0.7)
    ic.path(ellipse(cx, cy, rx, ry), fill=ic.lin([(0, "#f4f6f8"), (0.5, "#b8bec6"), (1, "#6a7078")], 0, cy - ry, 0, cy + ry),
            stroke="#1d1f22", sw=2.4)
    ic.path(ellipse(cx, cy + 2, rx - 12, ry - 6), fill=ic.lin([(0, "#8a9098"), (1, "#d8dde2")], 0, cy - ry, 0, cy + ry))
    # pressed rings on the lid (filled bands, ≥ 2.4)
    ic.path(ellipse(cx, cy + 2, rx - 26, ry - 13), fill="none", stroke="#9aa1a9", sw=3)
    # the label on the lid with the type
    ic.solid(rrect(cx - 50, cy - 18, 100, 40, 3), ic.lin([(0, "#fbf6e8"), (1, "#e8dcc0")], 0, cy - 18, 0, cy + 22), "#6a5a3a", 1.0)
    ic.path(f"M{cx - 49} {cy - 10}H{cx + 49}", stroke=VIOLET, sw=3)
    ic.add(L.label(LABEL, cx, cy + 7, 22, "#2a2440", 84))
    # the leader curling out from under the lid on the right: a band with sprocket holes, then curling over
    lead = "M216 128C238 130 246 150 236 168C226 186 202 188 194 206"
    ic.path(lead, stroke="#1a1410", sw=16, extra=' stroke-linecap="butt"')
    ic.path(lead, stroke="#4a3a2a", sw=12.6, extra=' stroke-linecap="butt"')
    for t in range(9):
        u = 0.06 + t * 0.11
        # a point and tangent along the cubic pair, approximated: sample the two segments
        if u < 0.5:
            s = u * 2
            p0, p1, p2, p3 = (216, 128), (238, 130), (246, 150), (236, 168)
        else:
            s = (u - 0.5) * 2
            p0, p1, p2, p3 = (236, 168), (226, 186), (202, 188), (194, 206)
        bx = (1 - s) ** 3 * p0[0] + 3 * (1 - s) ** 2 * s * p1[0] + 3 * (1 - s) * s * s * p2[0] + s ** 3 * p3[0]
        by = (1 - s) ** 3 * p0[1] + 3 * (1 - s) ** 2 * s * p1[1] + 3 * (1 - s) * s * s * p2[1] + s ** 3 * p3[1]
        ic.path(circle(bx, by, 2.2), fill="#d8c8a8")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 206, 112, 9, 0.55)
    # the shell: black plastic, a ribbed top lip, the front lid line
    ic.solid(rrect(14, 54, 228, 146, 6), ic.lin([(0, "#4a4d52"), (0.15, "#2a2c30"), (1, "#121315")], 0, 54, 0, 200), "#000", 1.3)
    ic.path("M20 58H236", stroke="#6a6e74", sw=1.6, op=0.7)
    for k in range(20):
        ic.path(rrect(24 + k * 10.6, 62, 5, 10, 1.5), fill="#1a1b1e")
    ic.path("M14 176H242", stroke="#000", sw=1.6, op=0.7)
    ic.path("M16 178H240", stroke="#5a5e64", sw=1.2, op=0.5)
    # the window with the two spools of tape
    ic.path(rrect(64, 120, 128, 46, 6), fill="#0c0d0f")
    ic.path(rrect(67, 123, 122, 40, 4), fill=ic.lin([(0, "#3a3430"), (1, "#1a1614")], 0, 123, 0, 163))
    for sx, r in ((100, 19), (158, 14)):            # tape wound on each spool, inside the window
        ic.path(circle(sx, 143, r), fill=ic.rad([(0, "#5a4a3e"), (0.7, "#3a2e26"), (1, "#2a201a")], sx, 143, r))
        ic.path(circle(sx, 143, 9), fill="#e8e6e0")
        for k in range(6):
            a = math.radians(k * 60)
            ic.path(poly([(sx + 4 * math.cos(a - 0.3), 143 + 4 * math.sin(a - 0.3)), (sx + 8.4 * math.cos(a - 0.18), 143 + 8.4 * math.sin(a - 0.18)),
                          (sx + 8.4 * math.cos(a + 0.18), 143 + 8.4 * math.sin(a + 0.18)), (sx + 4 * math.cos(a + 0.3), 143 + 4 * math.sin(a + 0.3))]),
                    fill="#2a2a2e")
        ic.path(circle(sx, 143, 3), fill="#8a8a90")
    ic.path("M70 126H186", stroke="#ffffff", sw=2.4, op=0.12)
    # the label with the type
    ic.solid(rrect(40, 80, 176, 34, 2), ic.lin([(0, "#ffffff"), (1, "#e8e6e0")], 0, 80, 0, 114), "#5a5a5e", 1.0)
    ic.path("M41 86H215", stroke=VIOLET, sw=3)
    ic.add(L.label(LABEL, 100, 100, 18, "#22222a", 80))
    ic.path(rrect(146, 96, 58, 3, 1.5), fill="#8a8a94")
    ic.path(rrect(146, 103, 40, 3, 1.5), fill="#b0b0b8")
    # screws at the corners of the front
    for x, y in ((28, 188), (228, 188)):
        ic.path(circle(x, y, 3.4), fill="#3a3c40")
        ic.path(f"M{x - 2} {y}H{x + 2}", stroke="#0a0a0c", sw=1.2)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
