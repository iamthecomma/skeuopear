"""Menu category Office: three different objects.
a  Patch — the embroidered merit-badge patch (catkit.py) with a paperclip stitched on.
b  Stapler — a classic enamelled desk stapler, glossy oxblood top over a chrome magazine, on a black rubber-footed base.
c  Card file — a rotary card file: a fan of cream index cards with coloured tabs on a chrome drum, black knob and stand.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, poly, shade, f
from .shapes import ellipse
from . import catkit as K

TITLES = {"a": "Patch", "b": "Stapler", "c": "Card file"}


def a() -> str:
    return K.patch(Icon(), "#5a7a9a", "#d8b060", K.paperclip)


def b() -> str:
    ic = Icon()
    ic.contact(128, 196, 118, 9, 0.6)
    chrome = lambda y0, y1: ic.lin([(0, "#ffffff"), (0.35, "#c9ccd1"), (0.6, "#6a6f76"), (1, "#c8ccd2")], 0, y0, 0, y1)
    # base: black, long, rounded nose with the anvil plate
    ic.solid("M20 180C14 180 12 174 14 168L22 156H226C236 156 242 162 242 170C242 178 236 184 226 184H26Z",
             ic.lin([(0, "#4a4d54"), (0.4, "#26282c"), (1, "#0a0b0c")], 0, 156, 0, 184), "#000", 1.4)
    ic.path("M24 158H224", stroke="#7a7e86", sw=1.2, op=0.8)
    ic.solid(rrect(22, 156, 40, 8, 2), chrome(156, 164), "#1e2024", 0.9)
    for x in (34, 216):
        ic.solid(rrect(x - 10, 182, 20, 7, 2), "#1a1b1d", "#000", 0.8)
    # hinge block at the back
    ic.solid(rrect(196, 116, 36, 42, 6), chrome(116, 158), "#1e2024", 1.2)
    ic.solid(circle(214, 128, 6), ic.rad([(0, "#fff"), (1, "#5a5f66")], 212, 126, 8), "#1e2024", 1)
    # magazine (chrome channel) under the top
    ic.solid("M28 142L36 132H210V150H34C30 150 28 146 28 142Z", chrome(132, 150), "#1e2024", 1.2)
    # the enamelled top: thick, rounded front that dips, rising slightly toward the hinge
    top = ("M22 128C18 128 16 122 18 116C22 104 30 96 46 94L200 86C222 86 236 96 236 112C236 124 228 130 216 130"
           "L40 136C30 136 24 134 22 128Z")
    ic.solid(top, ic.lin([(0, "#e86a5a"), (0.25, "#b8281e"), (0.75, "#6a0e08"), (1, "#3a0604")], 0, 86, 0, 136), "#1e0302", 1.5)
    ic.path("M30 106C36 100 42 98 50 97L198 90C214 90 224 96 228 104", stroke="#ffd0c8", sw=2.2, op=0.75, extra=' stroke-linecap="round"')
    ic.path("M60 100L190 94L188 100L62 106Z", fill="#fff", op=0.18)
    # chrome nose cap and the little logo plate
    ic.solid("M18 116C22 104 30 96 46 94L48 132L40 136C30 136 24 134 22 128C18 128 16 122 18 116Z", chrome(94, 136), "#1e2024", 1.1)
    ic.solid(rrect(110, 108, 46, 12, 3), chrome(108, 120), "#3a0604", 0.9)
    for k in range(4):
        ic.path(f"M{118 + k * 9} 111V117", stroke="#5a5f66", sw=1.6)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 222, 108, 9, 0.6)
    cx, cy, R, r0, w = 120, 156, 96, 14, 72
    ct, st = math.cos(math.radians(28)), math.sin(math.radians(28))

    def P(X, Y, Z):  # the axle turned 28 degrees toward us, seen a little from above
        x = X * ct + Z * st
        z = -X * st + Z * ct
        return cx + x, cy - Y + 0.28 * z

    def quad(pts):
        return poly([P(*q) for q in pts])
    # stand: base, legs up to the axle ends
    ic.solid(rrect(26, 198, 200, 20, 7), ic.lin([(0, "#3a3d42"), (1, "#0e0f11")], 0, 198, 0, 218), "#000", 1.3)
    ic.path("M32 200H220", stroke="#7a7e86", sw=1.2, op=0.8)
    for X in (-(w + 10), w + 10):
        x, y = P(X, 0, 0)
        ic.solid(poly([(x - 5, y), (x + 5, y), (x + 9, 204), (x - 9, 204)]),
                 ic.lin([(0, "#ffffff"), (0.4, "#b8bcc2"), (1, "#5a5f66")], x - 9, 0, x + 9, 0), "#1e2024", 1.2)
    # drum: a chrome cylinder along the axle
    x0, y0 = P(-w - 4, 0, 0); x1, y1 = P(w + 4, 0, 0)
    ic.solid(poly([(x0, y0 - 13), (x1, y1 - 13), (x1, y1 + 13), (x0, y0 + 13)]),
             ic.lin([(0, "#ffffff"), (0.35, "#c9ccd1"), (0.7, "#5a5f66"), (1, "#2a2c30")], 0, y0 - 13, 0, y0 + 13), "#1e2024", 1.1)
    # cards: a fan over the top half of the drum, back ones (leaning away) first
    tabs = ("#d8352a", "#2f7ad8", "#f2c14a", "#3fbf5a")
    angs = [150 - k * 8 for k in range(15)]
    for k, deg in enumerate(angs):
        a = math.radians(deg)
        cs, sn = math.cos(a), math.sin(a)
        pts = [(-w, r0 * sn, r0 * cs), (-w, R * sn, R * cs), (w, R * sn, R * cs), (w, r0 * sn, r0 * cs)]
        face = 0.6 + 0.4 * cs   # cards leaning toward us show their lit face
        ic.solid(quad(pts), shade("#f8f0da", -0.34 * (1 - face)), "#5a4a30", 0.9)
        tx = -w + 10 + (k % 4) * 34
        ic.solid(quad([(tx, R * sn, R * cs), (tx, (R + 8) * sn, (R + 8) * cs), (tx + 20, (R + 8) * sn, (R + 8) * cs), (tx + 20, R * sn, R * cs)]),
                 tabs[k % 4], shade(tabs[k % 4], -0.6), 0.8)
    # writing on the front card
    a = math.radians(angs[-1]); cs, sn = math.cos(a), math.sin(a)
    def on_card(X, r):
        return P(X, r * sn, r * cs)
    for j, r in enumerate((R - 14, R - 30, R - 44, R - 58)):
        (ax, ay), (bx, by) = on_card(-w + 8, r), on_card(w - 8, r)
        ic.path(f"M{f(ax)} {f(ay)}L{f(bx)} {f(by)}", stroke="#d8352a" if j == 0 else "#8ab0d8", sw=1.3)
    for j, (r, ww) in enumerate(((R - 24, 70), (R - 38, 100), (R - 52, 50))):
        ic.path(quad([(-w + 12, r * sn, r * cs), (-w + 12, (r - 4) * sn, (r - 4) * cs), (-w + 12 + ww, (r - 4) * sn, (r - 4) * cs), (-w + 12 + ww, r * sn, r * cs)]), fill="#3a3d42")
    # axle ends + knob on the right
    for X in (-(w + 10), w + 10):
        x, y = P(X, 0, 0)
        ic.solid(ellipse(x, y, 7, 10), ic.rad([(0, "#fff"), (0.5, "#b8bcc2"), (1, "#4a4d54")], x - 2, y - 4, 12), "#1e2024", 1.2)
    x, y = P(w + 26, 0, 0)
    ic.solid(ellipse(x, y, 11, 15), ic.rad([(0, "#6a6e76"), (0.4, "#26282c"), (1, "#0a0b0c")], x - 4, y - 6, 16), "#000", 1.2)
    ic.path(f"M{f(x - 6)} {f(y - 9)}A8 10 0 0 1 {f(x + 2)} {f(y - 12)}", stroke="#fff", sw=2, op=0.5)
    return ic.svg()


def mix_card(k: float) -> str:
    """Card colour by how much it faces the light (k 0 = top, lit; 1 = underside)."""
    return shade("#f4ecd6", -0.38 * k) if k > 0 else "#fffdf4"


DESIGNS = {"a": a, "b": b, "c": c}
