"""Debug settings (KDebugSettings: switch logging categories on and off): three different objects.
a  Breaker panel — a grey steel fuse box with its door swung open, two rows of breakers, one tripped.
b  Lab notebook — a spiral-bound graph-paper notebook with a checklist (ticked, open, crossed boxes) and a pencil.
c  Bug net — a cotton butterfly net on a wooden pole, a glowing firefly caught in the mesh.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, f, shade
from .shapes import ellipse

TITLES = {"a": "Breaker panel", "b": "Lab notebook", "c": "Bug net"}


def a() -> str:
    ic = Icon()
    ic.contact(140, 228, 104, 8, 0.6)
    steel = lambda x0, x1: ic.lin([(0, "#e6e9ec"), (0.5, "#b4bac1"), (1, "#6a7077")], x0, 0, x1, 0)
    # open door, swung to the left (seen edge-on in perspective)
    ic.solid(poly([(70, 22), (20, 38), (20, 206), (70, 222)]), ic.lin([(0, "#8a9098"), (1, "#c4cad0")], 20, 0, 70, 0), "#141517", 1.4)
    ic.path(poly([(62, 36), (28, 47), (28, 120), (62, 112)]), fill="#f6f4ea")            # wiring chart on the door
    for k in range(5):
        ic.path(f"M{34} {56 + k * 11 - k * 0.4}L{56} {50 + k * 11 - k * 0.4}", stroke="#8a8a7a", sw=1.1)
    # box
    ic.solid(rrect(70, 22, 168, 200, 5), steel(70, 238), "#141517", 1.5)
    ic.path("M76 24.2H232", stroke="#fff", sw=1.3, op=0.85)
    ic.path(rrect(82, 34, 144, 176, 3), fill=ic.lin([(0, "#3a3d42"), (1, "#1a1c1f")], 0, 34, 0, 210))
    # main switch at the top
    ic.solid(rrect(126, 42, 56, 30, 3), ic.lin([(0, "#5a5f66"), (1, "#1a1c1f")], 0, 42, 0, 72), "#000", 1.1)
    ic.solid(rrect(144, 46, 20, 14, 2), ic.lin([(0, "#ff8a7a"), (1, "#a81a0a")], 0, 46, 0, 60), "#3a0402", 1)
    # two rows of six breakers; the fourth in the first row tripped (handle down, red flag)
    for r, y in enumerate((86, 148)):
        ic.path(rrect(88, y - 4, 132, 54, 2), fill="#2a2d31")
        for k in range(6):
            x = 92 + k * 21.5
            ic.solid(rrect(x, y, 18, 46, 2), ic.lin([(0, "#f6f4ee"), (0.6, "#d8d4c8"), (1, "#9a968a")], x, 0, x + 18, 0), "#141517", 1)
            tripped = (r == 0 and k == 3)
            ty = y + (26 if tripped else 8)
            ic.solid(rrect(x + 4, ty, 10, 12, 1.5), ic.lin([(0, "#3a3d42"), (1, "#0e0f11")], 0, ty, 0, ty + 12), "#000", 0.8)
            ic.path(rrect(x + 5, y + (8 if tripped else 34), 8, 6, 1), fill="#e0382a" if tripped else "#2e9a48")
        # label strip
        ic.path(rrect(92, y + 50, 128, 6, 1), fill="#f6f0dc")
    # hinge knuckles on the left edge
    for y in (40, 196):
        ic.solid(rrect(66, y, 8, 14, 2), steel(66, 74), "#141517", 0.9)
    return ic.svg()


def tick(ic, x, y, s, col):
    """A designed check mark (filled outline, square cuts): a short arm and a long arm."""
    ic.path(f"M{f(x)} {f(y + s * 0.52)}L{f(x + s * 0.18)} {f(y + s * 0.34)}L{f(x + s * 0.4)} {f(y + s * 0.56)}L{f(x + s * 0.84)} {f(y)}"
            f"L{f(x + s)} {f(y + s * 0.16)}L{f(x + s * 0.4)} {f(y + s * 0.88)}Z", fill=col)


def cross(ic, x, y, s, col):
    t = s * 0.14
    ic.path(f"M{f(x)} {f(y + t)}L{f(x + t)} {f(y)}L{f(x + s / 2)} {f(y + s / 2 - t)}L{f(x + s - t)} {f(y)}L{f(x + s)} {f(y + t)}"
            f"L{f(x + s / 2 + t)} {f(y + s / 2)}L{f(x + s)} {f(y + s - t)}L{f(x + s - t)} {f(y + s)}L{f(x + s / 2)} {f(y + s / 2 + t)}"
            f"L{f(x + t)} {f(y + s)}L{f(x)} {f(y + s - t)}L{f(x + s / 2 - t)} {f(y + s / 2)}Z", fill=col)


def b() -> str:
    ic = Icon()
    ic.contact(128, 228, 104, 8, 0.6)
    # back cover, then the page
    ic.solid(rrect(40, 28, 186, 198, 6), ic.lin([(0, "#3a7a4a"), (1, "#1a4a2a")], 0, 28, 0, 226), "#0a1a0e", 1.4)
    ic.solid(rrect(34, 22, 184, 196, 3), ic.lin([(0, "#fbfdf8"), (1, "#e6ecdc")], 0, 22, 0, 218), "#5a6a52", 1.2)
    # graph-paper grid (opaque light green lines)
    for k in range(1, 23):
        x = 34 + k * 8
        if x < 218:
            ic.path(f"M{x} 23V217", stroke="#d4ead4" if k % 5 else "#b4dab8", sw=0.8)
    for k in range(1, 24):
        y = 22 + k * 8
        if y < 218:
            ic.path(f"M35 {y}H217", stroke="#d4ead4" if k % 5 else "#b4dab8", sw=0.8)
    # title line in ink
    ic.path("M66 44C80 40 92 48 106 43S128 46 140 42", stroke="#1a2a5a", sw=2.6, extra=' stroke-linecap="round"')
    # checklist rows: box + written line; ticked, ticked, open, crossed, ticked
    marks = ("tick", "tick", None, "cross", "tick")
    for k, m in enumerate(marks):
        y = 66 + k * 28
        ic.path(rrect(60, y, 18, 18, 2), fill="#ffffff", stroke="#1a2a5a", sw=2)
        w = (90, 72, 96, 60, 84)[k]
        ic.path(f"M90 {y + 11}C{100} {y + 7} {110} {y + 13} {120} {y + 9}S{90 + w - 10} {y + 12} {90 + w} {y + 9}", stroke="#1a2a5a", sw=2,
                extra=' stroke-linecap="round"')
        if m == "tick":
            tick(ic, 61, y - 6, 22, "#2e8a3a")
        elif m == "cross":
            cross(ic, 63, y + 3, 12, "#c8282a")
    # spiral binding along the left edge
    for k in range(12):
        y = 32 + k * 15.5
        ic.path(circle(42, y + 4, 2.6), fill="#3a3d42")
        ic.path(f"M42 {y + 4}C30 {y + 4} 28 {y - 4} 36 {y - 6}", stroke="#2a2d31", sw=3.4, extra=' stroke-linecap="round"')
        ic.path(f"M42 {y + 4}C30 {y + 4} 28 {y - 4} 36 {y - 6}", stroke="#d4d8dc", sw=1.8, extra=' stroke-linecap="round"')
    # pencil across the lower right
    with ic.group(transform="translate(118 214) rotate(-38)"):
        ic.solid("M0 0L18 -7V7Z", ic.lin([(0, "#f6dcae"), (1, "#c8945a")], 0, -7, 0, 7), "#3a2008", 1)
        ic.path("M0 0L6 -2.3V2.3Z", fill="#2a2a2a")
        ic.solid(rrect(18, -7, 104, 14, 1), ic.lin([(0, "#ffe06a"), (0.5, "#f2b81a"), (1, "#9a6a0a")], 0, -7, 0, 7), "#3a2a02", 1.1)
        ic.solid(rrect(122, -7.5, 12, 15, 1), ic.lin([(0, "#e6e9ec"), (1, "#6a7077")], 0, -7.5, 0, 7.5), "#141517", 1)
        ic.solid(rrect(133, -7, 14, 14, 4), ic.lin([(0, "#ffb0b8"), (1, "#c8586a")], 0, -7, 0, 7), "#4a0a14", 1)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(150, 232, 90, 6, 0.5)
    hx, hy, rx, ry = 100, 62, 70, 22
    # pole (behind the bag on the right), with a brass ferrule at the hoop
    ic.solid("M166 66L246 230L236 236L156 72Z", ic.lin([(0, "#e8b47a"), (0.5, "#a86a32"), (1, "#5e3412")], 156, 0, 246, 0), "#1f0e04", 1.3)
    ic.solid("M162 58L182 96L172 102L152 64Z", ic.lin([(0, "#fff0a8"), (0.5, "#d8b040"), (1, "#6a4a0a")], 152, 0, 182, 0), "#2a1c02", 1.1)
    # back half of the hoop
    ic.path(f"M{hx - rx} {hy}A{rx} {ry} 0 0 1 {hx + rx} {hy}", stroke="#1d1f22", sw=6.4)
    ic.path(f"M{hx - rx} {hy}A{rx} {ry} 0 0 1 {hx + rx} {hy}", stroke="#9aa0a8", sw=3.6)
    # the bag: translucent cotton, then the mesh as opaque threads that follow its shape
    tip = (118, 214)
    bag = (f"M{hx - rx} {hy}C{hx - rx + 4} {hy + 90} {tip[0] - 40} {tip[1] - 8} {tip[0]} {tip[1]}"
           f"C{tip[0] + 36} {tip[1] - 10} {hx + rx + 2} {hy + 80} {hx + rx} {hy}A{rx} {ry} 0 0 1 {hx - rx} {hy}Z")
    ic.path(bag, fill=ic.lin([(0, "#ffffff", 0.32), (1, "#dfe8ee", 0.18)], 0, hy, 0, tip[1]))
    # firefly inside, glowing through the mesh
    ic.path(circle(112, 150, 26), fill=ic.rad([(0, "#fff6a0", 0.8), (0.4, "#f8e040", 0.35), (1, "#f8e040", 0)], 112, 150, 26))
    ic.solid(ellipse(112, 150, 7, 5), ic.rad([(0, "#ffffe0"), (0.5, "#f8e040"), (1, "#a8900a")], 111, 149, 8), "#3a3002", 0.8)
    ic.solid(ellipse(103, 146, 6, 4), "#2a2418", "#0a0806", 0.6)
    ic.path("M100 142L92 136M104 142L100 134", stroke="#2a2418", sw=1.2, extra=' stroke-linecap="round"')
    import math
    for k in range(11):
        th = math.radians(8 + k * 16.4)
        x0, y0 = hx + rx * math.cos(th), hy + ry * math.sin(th)
        ic.path(f"M{f(x0)} {f(y0)}Q{f(tip[0] + (x0 - tip[0]) * 0.75)} {f(tip[1] - 46)} {tip[0]} {tip[1]}", stroke="#e8eef2", sw=1, op=0.9)
    for k, t in enumerate((0.3, 0.52, 0.72, 0.88)):
        y = hy + ry * 0.6 + (tip[1] - hy - ry) * t
        half = (rx + 2) * (1 - t ** 1.6) * 0.98
        ic.path(f"M{f(tip[0] - half - (1 - t) * 18)} {f(y - 8)}Q{tip[0]} {f(y + 10)} {f(tip[0] + half - (1 - t) * 18 + 16 * (1 - t))} {f(y - 8)}",
                stroke="#e8eef2", sw=1, op=0.9)
    ic.path(bag, fill="none", stroke="#8a969e", sw=1.2)
    # front half of the hoop (over the bag)
    ic.path(f"M{hx + rx} {hy}A{rx} {ry} 0 0 1 {hx - rx} {hy}", stroke="#1d1f22", sw=6.4)
    ic.path(f"M{hx + rx} {hy}A{rx} {ry} 0 0 1 {hx - rx} {hy}", stroke="#c4cad0", sw=3.6)
    ic.path(f"M{hx + rx - 20} {hy + ry - 4}A{rx} {ry} 0 0 1 {hx - rx + 18} {hy + 12}", stroke="#fff", sw=1.2, op=0.8)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
