"""Menu category System: three different objects (System Info already has the ceramic processor; devices have the cpu).
a  Patch — the embroidered merit-badge patch (catkit.py) with a monitor stitched on.
b  Mainframe — a cream-and-slate computer cabinet: two tape reels behind smoked glass over a panel of lit lamps and switches.
   (round 2, SKEUOPEAR SR2, 2026-12-01: reel flanges as filled rings + crescent (no thin ring strokes), tape threaded past rollers and a head, door pull)
c  Watch movement — an open gilt watch movement: gear train, ruby jewels, blued screws and the balance wheel with its hairspring.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from .kit2 import level_line, crescent
from . import catkit as K

TITLES = {"a": "Patch", "b": "Mainframe", "c": "Watch movement"}


def a() -> str:
    return K.patch(Icon(), "#3a3a3a", "#d8b060", K.monitor)


def b() -> str:
    ic = Icon()
    ic.contact(128, 238, 104, 8, 0.6)
    # cabinet
    ic.solid(rrect(30, 14, 196, 220, 6), ic.lin([(0, "#f4ecd8"), (0.5, "#e0d4b8"), (1, "#a8987a")], 30, 0, 226, 0), "#2a2416", 1.4)
    level_line(ic, 36, 16, 220, 16, "#fffaf0", 1.4)
    # smoked-glass tape window with two reels, the tape threaded down round two guide rollers past the head
    ic.solid(rrect(44, 26, 168, 92, 4), "#1a1e24", "#000", 1.2)
    ic.path("M112 104L101 98", stroke="#3a2410", sw=3)
    ic.path("M144 104L155 98", stroke="#3a2410", sw=3)
    ic.path("M112 109H144", stroke="#3a2410", sw=3)
    ic.solid(rrect(119, 100, 18, 14, 3), ic.lin([(0, "#f4f5f7"), (1, "#7b8087")], 0, 100, 0, 114), "#1d1f22", 0.9)
    ic.path(rrect(122, 104, 12, 3, 1.5), fill="#3a3d42")
    for rx_ in (112, 144):
        ic.path(circle(rx_, 104, 6.2), fill="#1d1f22")
        ic.path(circle(rx_, 104, 5), fill=ic.rad([(0, "#ffffff"), (0.6, "#b6bcc3"), (1, "#5d636a")], rx_ - 1.6, 102.4, 6))
    for cx in (88, 168):
        cy, R = 68, 34
        ic.path(circle(cx, cy, R + 1.2), fill="#0b0c0e")
        ic.path(circle(cx, cy, R) + circle(cx, cy, R - 3.2), fill=ic.lin([(0, "#f4f6f8"), (0.5, "#aab0b7"), (1, "#6a6f76")], cx - R, cy - R, cx + R, cy + R),
                extra=' fill-rule="evenodd"')
        ic.path(circle(cx, cy, R - 3.2), fill=ic.rad([(0, "#8a6238"), (0.75, "#5a3a1c"), (1, "#2a1a0a")], cx, cy, R))
        ic.path(circle(cx, cy, 27), fill="#2a1a0a")
        spokes = " ".join(circle(cx + 15 * math.cos(math.radians(k * 120 - 90)), cy + 15 * math.sin(math.radians(k * 120 - 90)), 8) for k in range(3))
        ic.path(circle(cx, cy, 25) + " " + spokes + " " + circle(cx, cy, 4), fill=ic.lin([(0, "#f4f6f8"), (1, "#7a7f86")], 0, cy - 25, 0, cy + 25), extra=' fill-rule="evenodd"')
        crescent(ic, cx, cy, R - 0.2, 3.2, 190, 260, "#ffffff", 0.7)
    ic.path("M48 30L120 30L60 112L48 112Z", fill="#fff", op=0.08)
    # the glass door's chrome pull on the right
    ic.solid(rrect(204, 52, 6, 40, 3), ic.lin([(0, "#f4f5f7"), (1, "#7b8087")], 204, 0, 210, 0), "#1d1f22", 0.8)
    # lamp panel (slate blue) with rows of lamps
    ic.solid(rrect(44, 128, 168, 56, 3), ic.lin([(0, "#3a5a7a"), (1, "#1e3046")], 0, 128, 0, 184), "#0a1420", 1.2)
    on_cols = ("#f8d860", "#f8d860", "#e8743a", "#f8d860")
    for row in range(4):
        for col in range(12):
            x, y = 54 + col * 13.4, 138 + row * 12
            lit = (col * 7 + row * 5 + col * row) % 3 != 0
            c = on_cols[(col + row) % 4]
            ic.path(circle(x, y, 3.6), fill="#0a1420")
            ic.path(circle(x, y, 2.8), fill=ic.rad([(0, "#fffbe8"), (0.45, c), (1, shade(c, -0.4))], x - 0.8, y - 0.8, 3.4) if lit else "#4a5462")
    # switch row on a cream sill
    ic.solid(rrect(44, 192, 168, 30, 3), ic.lin([(0, "#e8dcc0"), (1, "#b8a888")], 0, 192, 0, 222), "#2a2416", 1.1)
    for k in range(12):
        x = 54 + k * 13.4
        col = "#d8352a" if k in (0, 11) else ("#2f6ad8" if k % 3 == 0 else "#f4f4f2")
        up = k % 2 == 0
        ic.solid(rrect(x - 4, 198 if up else 206, 8, 12, 2), ic.lin([(0, shade(col, 0.3)), (1, shade(col, -0.35))], x - 4, 0, x + 4, 0), shade(col, -0.7), 0.8)
    return ic.svg()


def _wheel(ic, cx, cy, r, teeth, spokes=4):
    pts = []
    for k in range(teeth * 2):
        a = math.radians(k * 180 / teeth)
        rr = r if k % 2 == 0 else r - max(2.2, r * 0.08)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d = poly(pts)
    if spokes:
        d += " " + circle(cx, cy, r * 0.72)
        for k in range(spokes):
            a0 = math.radians(k * 360 / spokes + 14)
            a1 = math.radians((k + 1) * 360 / spokes - 14)
            ri = r * 0.24
            d += (f" M{f(cx + r * 0.68 * math.cos(a0))} {f(cy + r * 0.68 * math.sin(a0))}"
                  f"A{f(r * 0.68)} {f(r * 0.68)} 0 0 1 {f(cx + r * 0.68 * math.cos(a1))} {f(cy + r * 0.68 * math.sin(a1))}"
                  f"L{f(cx + ri * math.cos(a1))} {f(cy + ri * math.sin(a1))}A{f(ri)} {f(ri)} 0 0 0 {f(cx + ri * math.cos(a0))} {f(cy + ri * math.sin(a0))}Z")
    gold = ic.rad([(0, "#fff4c8"), (0.5, "#e8c060"), (1, "#a8781a")], cx - r * 0.4, cy - r * 0.4, r * 1.4)
    ic.path(d, fill="#4a3404", stroke="#4a3404", sw=2, extra=' fill-rule="evenodd" stroke-linejoin="round"')
    ic.path(d, fill=gold, extra=' fill-rule="evenodd"')
    ic.solid(circle(cx, cy, max(3, r * 0.12)), "#c8283a", "#4a0410", 0.8)
    ic.path(circle(cx - 1, cy - 1, max(1, r * 0.04)), fill="#ffd0d8")


def _screw(ic, x, y, r=6):
    ic.solid(circle(x, y, r), ic.rad([(0, "#a8c8ff"), (0.5, "#2a4ab8"), (1, "#0a1a5a")], x - 2, y - 2, r * 1.4), "#050a20", 1)
    ic.path(f"M{f(x - r * 0.8)} {f(y + r * 0.3)}L{f(x + r * 0.8)} {f(y - r * 0.3)}", stroke="#050a20", sw=1.6)


def c() -> str:
    ic = Icon()
    ic.contact(128, 238, 96, 7, 0.55)
    cx, cy, R = 128, 128, 112
    # case ring and the main plate (perlage = rings of small circles)
    ic.solid(circle(cx, cy, R), ic.lin([(0, "#f4f6f8"), (0.4, "#b8bec6"), (1, "#4a5058")], 0, cy - R, 0, cy + R), "#14161a", 1.5)
    ic.path(circle(cx, cy, R - 10), fill="#20242a")
    ic.path(circle(cx, cy, R - 12), fill=ic.rad([(0, "#f4e4b0"), (0.7, "#d8b868"), (1, "#a8843a")], cx - 30, cy - 40, R))
    for k in range(46):
        a, rr = k * 2.39996, (R - 18) * math.sqrt((k + 0.5) / 46)
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        ic.path(circle(x, y, 7), stroke="#b8944a", sw=1, op=0.5)
    # gear train
    _wheel(ic, 112, 90, 44, 40)
    _wheel(ic, 174, 128, 28, 26)
    _wheel(ic, 146, 180, 20, 18, spokes=0)
    # bridge across the gears (gilt, with bevelled edge), jewels and screws
    br = "M106 146C106 136 112 130 122 128L180 104C196 98 210 106 210 120C210 132 200 140 188 142L128 162C116 166 106 158 106 146Z"
    ic.solid(br, ic.lin([(0, "#fff2c0"), (0.4, "#e0bc5a"), (1, "#8a6418")], 0, 96, 0, 172), "#3a2804", 1.4)
    ic.path("M112 140C116 134 120 132 126 131L182 108C192 104 200 106 206 112", stroke="#fff8e0", sw=1.6, op=0.85)
    for (x, y) in ((136, 146), (168, 132)):
        ic.solid(circle(x, y, 7), ic.rad([(0, "#ffd0d8"), (0.4, "#d8283a"), (1, "#5a0410")], x - 2, y - 2, 8), "#3a0208", 1)
        ic.path(circle(x, y, 9), stroke="#f8e8b0", sw=1.4)
    for (x, y) in ((118, 148), (196, 124), (196, 186)):
        _screw(ic, x, y)
    # balance wheel at the bottom left with its hairspring and cock
    bx, by, br_ = 80, 172, 32
    ic.solid(ring(bx, by, br_, br_ - 5), ic.lin([(0, "#fff4c8"), (1, "#a8781a")], 0, by - br_, 0, by + br_), "#3a2804", 1.1, extra=' fill-rule="evenodd"')
    for k in range(3):
        a = math.radians(k * 120 + 30)
        ic.path(f"M{f(bx)} {f(by)}L{f(bx + (br_ - 4) * math.cos(a))} {f(by + (br_ - 4) * math.sin(a))}", stroke="#a8781a", sw=3)
    spiral = "M" + " L".join(f"{f(bx + (3 + t * 1.5) * math.cos(t))} {f(by + (3 + t * 1.5) * math.sin(t))}" for t in [i * 0.3 for i in range(48)])
    ic.path(spiral, stroke="#3a5ab8", sw=1.2)
    for k in range(10):
        a = math.radians(k * 36)
        ic.path(circle(bx + br_ * math.cos(a), by + br_ * math.sin(a), 2.2), fill="#e8c060", stroke="#3a2804", sw=0.8)
    ic.solid(circle(bx, by, 6), ic.rad([(0, "#ffd0d8"), (0.4, "#d8283a"), (1, "#5a0410")], bx - 2, by - 2, 7), "#3a0208", 1)
    # crown at 3 o'clock
    ic.solid(rrect(cx + R - 2, cy - 12, 14, 24, 3), ic.lin([(0, "#f4f6f8"), (0.5, "#a8aeb6"), (1, "#4a5058")], 0, cy - 12, 0, cy + 12), "#14161a", 1.1)
    for k in range(5):
        ic.path(f"M{cx + R} {cy - 9 + k * 4.5}H{cx + R + 10}", stroke="#4a5058", sw=1)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
