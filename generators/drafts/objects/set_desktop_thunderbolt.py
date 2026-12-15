"""Settings › Thunderbolt (preferences-desktop-thunderbolt): three different objects.
   (round 2, SKEUOPEAR SR3, 2026-12-01, the user: "Redo all three" — the cable-end + bolt tile, the lightning rod and the
   porcelain insulator are rejected and kept in history; never reuse them.)
a  Tile — the cloisonné enamel tile (setkit.py) with two plugs meeting nose to nose and a spark leaping between them.
b  Braided cable — a fast cable in a black-and-orange braid coiled in loops on the desk, its plug end lying in front with
   a lightning mark on the housing.
c  Plasma globe — a glass globe on a black base, pink-violet lightning reaching from the glowing centre ball to the glass.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse, round_poly
from . import setkit as T
from . import kit2

TITLES = {"a": "Tile", "b": "Braided cable", "c": "Plasma globe"}
RIM = "#141518"


def a() -> str:
    return T.tile(Icon(), T.plugs_spark)


# ---------------------------------------------------------------------------------------------------------------- b
def _rod(ic, d, core, body, light, dark=RIM):
    """An opaque rod (kit2.rod's geometry with an opaque light stripe: eight loops would break the layer budget)."""
    lc = ' stroke-linecap="round" stroke-linejoin="round"'
    ic.path(d, stroke=dark, sw=core + 3.2, extra=lc)
    ic.path(d, stroke=body, sw=core, extra=lc)
    o = core * 0.22
    ic.path(d, stroke=light, sw=max(core * 0.38, 1.6), extra=lc + f' transform="translate({f(-o)} {f(-o)})"')


def _loop_pts(cx, cy, rx, ry, a0, a1, n=24):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def b() -> str:
    ic = Icon()
    ic.contact(128, 196, 112, 18, 0.5)
    loops = [(124, 150, 92, 40), (130, 140, 88, 38), (122, 130, 90, 40), (128, 120, 86, 37)]
    core = 11
    # back halves first (in shade), bottom loop to top loop
    for cx, cy, rx, ry in loops:
        pts = _loop_pts(cx, cy, rx, ry, 180, 360)
        _rod(ic, "M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts), core, "#141518", "#34373c")
    # front halves, lit, with the braid: small orange chevrons along each (opaque, repeated)
    for cx, cy, rx, ry in loops:
        pts = _loop_pts(cx, cy, rx, ry, 0, 180)
        _rod(ic, "M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts), core, "#2a2c30", "#7a7e86")
        for i in range(2, 23, 2):
            t = math.radians(180 * i / 24)
            x, y = cx + rx * math.cos(t), cy + ry * math.sin(t)
            tx, ty = -rx * math.sin(t), ry * math.cos(t)
            L = math.hypot(tx, ty)
            tx, ty = tx / L, ty / L
            nx, ny = -ty, tx
            w = 3.0
            ic.path(poly([(x + nx * 4 - tx * w, y + ny * 4 - ty * w), (x - tx * 0.4, y - ty * 0.4), (x - nx * 4 - tx * w, y - ny * 4 - ty * w),
                          (x - nx * 4, y - ny * 4), (x + tx * 2.6, y + ty * 2.6), (x + nx * 4, y + ny * 4)]), fill="#e8782a")
    # the free end coming off the top loop's front, round to the plug lying in front
    _rod(ic, "M214 120C232 150 220 196 190 206", core, "#2a2c30", "#7a7e86")
    # the plug: a graphite housing with a lightning mark, the oval metal tip
    with ic.group(transform="rotate(-24 168 210)"):
        ic.solid(rrect(118, 196, 62, 28, 9), ic.lin([(0, "#5a5e66"), (0.4, "#2a2c30"), (1, "#101214")], 0, 196, 0, 224), RIM, 1.2)
        ic.path(rrect(122, 199, 54, 5, 2.5), fill="#8a9098")
        ic.path(poly([(150, 202), (142, 211), (148, 211), (144, 219), (154, 209), (148, 209), (152, 202)]), fill="#f0c030")
        ic.solid(rrect(94, 202, 26, 16, 7), ic.lin([(0, "#f4f6f8"), (0.4, "#b8bec6"), (1, "#5a6068")], 0, 202, 0, 218), RIM, 1.1)
        ic.path(rrect(98, 206, 18, 8, 4), fill="#1a1c1f")
        ic.path(rrect(100, 208.6, 14, 2.8, 1.4), fill="#c8a040")
    return ic.svg()


# ---------------------------------------------------------------------------------------------------------------- c
def c() -> str:
    ic = Icon()
    ic.contact(128, 234, 74, 8, 0.6)
    cx, cy, R = 128, 104, 90
    # the base: a black truncated cone with a ribbed collar and a red switch
    ic.solid("M70 186H186L210 228H46Z", ic.lin([(0, "#16181b"), (0.3, "#4a4e56"), (0.6, "#202226"), (1, "#08090a")], 46, 0, 210, 0),
             RIM, 1.3)
    ic.solid(rrect(80, 178, 96, 14, 4), ic.lin([(0, "#3a3d42"), (1, "#101214")], 0, 178, 0, 192), RIM, 1.1)
    for k in range(9):
        ic.path(rrect(86 + k * 10, 181, 4, 8, 1), fill="#5a5e66")
    ic.path(rrect(118, 206, 20, 10, 3), fill="#4a0a08")
    ic.path(rrect(120, 207, 16, 6, 2.5), fill="#e03a2a")
    # the glass: one dark rim, dark violet gas, then the light
    ic.path(circle(cx, cy, R + 2.4), fill="#0a0612")
    ic.path(circle(cx, cy, R), fill=ic.rad([(0, "#5a2a8a"), (0.35, "#2a1248"), (0.8, "#140a26"), (1, "#24143a")], cx, cy, R))
    # filaments: branching paths from the centre to the glass; a soft glow under them (one group), the bright core over
    rays = []
    for k in range(7):
        a = math.radians(-160 + k * 50 + (k % 2) * 12)
        pts = [(cx, cy)]
        for i in range(1, 6):
            r = R * i / 5 * 0.97
            wob = (8 if i % 2 else -6) * (1 if k % 2 else -1) * (1 - i / 6)
            aa = a + math.radians(wob)
            pts.append((cx + r * math.cos(aa), cy + r * math.sin(aa)))
        rays.append(pts)
    ds = ["M" + " L".join(f"{f(x)} {f(y)}" for x, y in p) for p in rays]
    with ic.group(op=0.5):
        for d in ds:
            ic.path(d, stroke="#c84aff", sw=10, extra=' stroke-linecap="round" stroke-linejoin="round"')
    for p in rays:                                                       # each filament: a filled band tapering outwards
        left, right = [], []
        for i, (x, y) in enumerate(p):
            q = p[min(i + 1, len(p) - 1)] if i < len(p) - 1 else p[i]
            o = p[i - 1] if i else p[0]
            tx, ty = (q[0] - o[0]), (q[1] - o[1])
            L = math.hypot(tx, ty) or 1
            nx, ny = -ty / L, tx / L
            w = 3.2 - 1.6 * i / (len(p) - 1)
            left.append((x + nx * w, y + ny * w))
            right.append((x - nx * w, y - ny * w))
        ic.path(poly(left + right[::-1]), fill="#ffc0f4")
    for p in rays:                                                       # where each lands on the glass: a bright spot
        x, y = p[-1]
        ic.path(circle(x, y, 4.2), fill="#ffd8f8")
    # the centre ball
    ic.path(circle(cx, cy, 22), fill=ic.rad([(0, "#ffffff", 0.9), (0.5, "#ff9af0", 0.45), (1, "#ff9af0", 0)], cx, cy, 22))
    ic.path(circle(cx, cy, 11), fill=ic.rad([(0, "#ffffff"), (0.6, "#d8c8e8"), (1, "#7a6a8a")], cx - 3, cy - 3, 12))
    # the glass's sheen: two filled crescents
    kit2.crescent(ic, cx, cy, R - 3, 10, 195, 255, "#ffffff", 0.35)
    kit2.crescent(ic, cx, cy, R - 3, 5, 20, 60, "#ffffff", 0.18)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
