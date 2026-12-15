"""Desktop & Screen Saver (preferences-desktop-wallpaper) — redone in round AC (IC3, 2026-11-25): the user said "Improve
and be creative, all three look the same". No sample book, frame or easel (used elsewhere):
a  Wallpaper roll — a roll of patterned wallpaper half unrolled, its floral repeat on the hanging length.
b  Aquarium — a little glass fish tank, the old screen saver: two fish, weed, bubbles, a lid with a lamp.
c  Folding screen — a four-panel lacquered screen standing in a zig-zag, a mountain landscape painted across it.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse, bolt
from . import kit2

TITLES = {"a": "Wallpaper roll", "b": "Aquarium", "c": "Folding screen"}
RIM = "#15181b"


def _flower(ic, x, y, r, petal, centre):
    for k in range(5):
        a0 = math.radians(k * 72 - 90)
        ic.path(circle(x + r * math.cos(a0), y + r * math.sin(a0), r * 0.62), fill=petal)
    ic.path(circle(x, y, r * 0.5), fill=centre)


def a() -> str:
    ic = Icon()
    ic.contact(128, 232, 100, 7, 0.5)
    # the hanging length: from under the roll down to the floor, sage green with a flower repeat (level rows)
    X, W, top, bot = 44, 140, 72, 226
    ic.solid(rrect(X, top, W, bot - top, 2), ic.lin([(0, "#a8c0a0"), (0.5, "#c4d8bc"), (1, "#90a888")], X, 0, X + W, 0), RIM, 1.2)
    for j, y in enumerate(range(top + 22, bot - 10, 34)):
        for i in range(4):
            x = X + 20 + i * 34 + (17 if j % 2 else 0)
            if x > X + W - 14:
                continue
            _flower(ic, x, y, 6, "#f0e8d8", "#e0a040")
    for x in range(X + 8, X + W, 34):                              # a fine stripe between flower columns (plumb)
        kit2.level_line(ic, x, top + 2, x, bot - 2, "#98b090", 2.0)
    # the roll: a cylinder lying across the top, its spiral end showing on the right
    ic.solid(rrect(30, 34, 182, 46, 22), ic.lin([(0, "#7a9670"), (0.3, "#d8e8d0"), (0.6, "#a8c0a0"), (1, "#5a7050")], 0, 34, 0, 80), RIM, 1.3)
    ic.path(ellipse(210, 57, 14, 23), fill=RIM)
    ic.path(ellipse(210, 57, 12.6, 21.6), fill="#f2ecdc")
    for r in (16, 10, 4):
        ic.path(ellipse(210, 57, r * 0.55, r) + " " + ellipse(210, 57, r * 0.55 - 1.4, r - 2.4), fill="#b8b0a0", extra=' fill-rule="evenodd"')
    # the back of the paper curling where it leaves the roll (level band)
    ic.path(rrect(X, 76, W, 8, 0), fill="#f2ecdc")
    return ic.svg()


def _fish(ic, x, y, s, col, flip=1):
    body = (f"M{f(x - 20 * s * flip)} {f(y)}C{f(x - 10 * s * flip)} {f(y - 13 * s)} {f(x + 12 * s * flip)} {f(y - 13 * s)} {f(x + 20 * s * flip)} {f(y)}"
            f"C{f(x + 12 * s * flip)} {f(y + 13 * s)} {f(x - 10 * s * flip)} {f(y + 13 * s)} {f(x - 20 * s * flip)} {f(y)}Z")
    tail = poly([(x + 18 * s * flip, y), (x + 32 * s * flip, y - 11 * s), (x + 32 * s * flip, y + 11 * s)])
    ic.solid(tail, shade(col, -0.15), RIM, 0.9)
    ic.solid(body, ic.lin([(0, shade(col, 0.4)), (1, shade(col, -0.25))], 0, y - 13 * s, 0, y + 13 * s), RIM, 0.9)
    ic.path(rrect(x - 2 * s * flip - 2, y - 10 * s, 4, 20 * s, 2), fill="#ffffff", op=0.8)
    ic.path(circle(x - 12 * s * flip, y - 3 * s, 2.6 * s), fill="#111")


def b() -> str:
    ic = Icon()
    ic.contact(128, 230, 110, 8, 0.5)
    X, Y, W, H = 22, 50, 212, 168
    # the lid with its lamp, the base
    ic.solid(rrect(X - 4, Y - 18, W + 8, 22, 5), ic.lin([(0, "#3a3d41"), (1, "#141517")], 0, Y - 18, 0, Y + 4), RIM, 1.2)
    ic.path(rrect(X + 2, Y - 14, W - 4, 5, 2.5), fill="#5a5e63")
    ic.solid(rrect(X - 4, Y + H - 4, W + 8, 18, 4), ic.lin([(0, "#3a3d41"), (1, "#141517")], 0, Y + H - 4, 0, Y + H + 14), RIM, 1.2)
    # the water, lit from the lamp above
    ic.path(rrect(X, Y + 4, W, H - 8, 2), fill=ic.lin([(0, "#6ad0f0"), (0.6, "#2a8ac0"), (1, "#145a8a")], 0, Y, 0, Y + H))
    ic.path(rrect(X, Y + 4, W, 8, 0), fill="#bfeeff", op=0.8)
    # gravel along the bottom (repetition: small opaque pebbles)
    for i in range(26):
        x = X + 6 + i * 8
        ic.path(ellipse(x, Y + H - 12 + (i % 3) * 1.2, 5, 3.4), fill=("#d8c49a", "#b8a070", "#e8d8b0")[i % 3])
    # weed: filled fronds swaying (each a tapered leaf, clearly curved)
    for bx, h, col in ((50, 92, "#3a9a4a"), (64, 70, "#2a8040"), (196, 100, "#3a9a4a"), (182, 64, "#4ab05a")):
        ic.solid(f"M{bx - 5} {Y + H - 10}C{bx - 14} {Y + H - 40} {bx + 12} {Y + H - h * 0.6} {bx + 2} {Y + H - h}"
                 f"C{bx + 10} {Y + H - h * 0.6} {bx - 4} {Y + H - 40} {bx + 5} {Y + H - 10}Z", col, shade(col, -0.5), 0.8)
    _fish(ic, 108, 104, 1.3, "#f08a2a", 1)
    _fish(ic, 156, 160, 1.0, "#e0d040", -1)
    for bx, by, r in ((86, 84, 3.6), (82, 70, 2.8), (88, 60, 2.2)):
        ic.path(circle(bx, by, r) + " " + circle(bx, by, r - 1.2), fill="#e8f8ff", extra=' fill-rule="evenodd"')
    # the glass: the side edges of the tank (plumb), one broad reflection
    ic.path(rrect(X, Y + 4, 6, H - 8, 0), fill="#d8f4ff", op=0.55)
    ic.path(f"M{X + 14} {Y + 12}H{X + 54}L{X + 24} {Y + H - 12}H{X + 14}Z", fill=ic.lin([(0, "#ffffff", 0.35), (1, "#ffffff", 0)], X, 0, X + 54, 0))
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 228, 116, 9, 0.5)
    # four panels in a zig-zag: alternate panels face the light (lighter) or turn away (darker); the top and bottom of
    # each panel are level (seen straight on), the zig-zag shows in the panels' widths
    xs = (14, 72, 122, 186, 242)
    top, bot = 26, 214
    for i in range(4):
        x0, x1 = xs[i], xs[i + 1]
        lit = i % 2 == 0
        ic.solid(rrect(x0, top, x1 - x0, bot - top, 3), "#2a0e0a", RIM, 1.2)
        ic.path(rrect(x0 + 5, top + 5, x1 - x0 - 10, bot - top - 10, 2),
                fill=ic.lin([(0, "#f6ead0" if lit else "#d8c8a8"), (1, "#e8d4b0" if lit else "#bca888")], 0, top, 0, bot))
    # the painting across all panels: mountains, a sun, a river (drawn inside each panel's paper by geometry)
    def mountain_y(x):
        return 150 - 60 * math.exp(-((x - 90) / 34) ** 2) - 44 * math.exp(-((x - 180) / 30) ** 2)
    for i in range(4):
        x0, x1 = xs[i] + 5, xs[i + 1] - 5
        dark = i % 2 == 1
        pts = [(x0 + (x1 - x0) * k / 16, mountain_y(x0 + (x1 - x0) * k / 16)) for k in range(17)]
        ic.path(poly(pts + [(x1, bot - 5), (x0, bot - 5)]), fill="#4a6a5a" if not dark else "#3a5648")
        snow = [(x, y) for x, y in pts]
        ic.path(poly([(x, y) for x, y in snow] + [(x, min(y + 10, 150)) for x, y in reversed(snow)]), fill="#ffffff" if not dark else "#e0e4e0")
        ic.path(rrect(x0, 178, x1 - x0, 10, 0), fill="#6aa0c8" if not dark else "#5a88a8")
    ic.path(circle(160, 64, 14), fill="#d8402a")
    # brass hinges between the panels (level/plumb)
    for x in xs[1:4]:
        for y in (54, 186):
            ic.solid(rrect(x - 4, y, 8, 14, 2), "#d4a640", RIM, 0.8)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
