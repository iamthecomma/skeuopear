"""Settings › Autostart (preferences-system-run): three different objects.
   (round 2, SKEUOPEAR SR4, 2026-12-01, the user: "Redo all three" — the play-in-a-ring tile, the athletics starting
   blocks and the wind-up tin car are rejected and kept in history; never reuse them.)
a  Tile — the cloisonné enamel tile (setkit.py) with the sun coming up behind two green hills, rays fanning out.
b  Twin-bell alarm clock — a red clock on two splayed feet, chrome bells on top and the hammer between them, ringing.
c  Coffee maker on a timer — a black drip machine whose green display reads 6:30, the carafe full and steaming on its
   hot plate: it started by itself.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T
from . import letters as L
from . import kit2

TITLES = {"a": "Tile", "b": "Twin-bell alarm clock", "c": "Coffee maker on a timer"}
RIM = "#16100c"
CHROME = [(0, "#5a5e66"), (0.3, "#f4f6fa"), (0.55, "#a8acb4"), (0.8, "#e8eaf0"), (1, "#4a4e56")]


def a() -> str:
    return T.tile(Icon(), T.sunrise)


def _bell(ic, cx, cy, ang):
    """A chrome bell dome turned by ang degrees, its mouth facing the clock."""
    with ic.group(transform=f"rotate({ang} {cx} {cy})"):
        ic.solid(f"M{cx - 30} {cy + 10}C{cx - 30} {cy - 20} {cx - 16} {cy - 30} {cx} {cy - 30}"
                 f"C{cx + 16} {cy - 30} {cx + 30} {cy - 20} {cx + 30} {cy + 10}Z",
                 ic.lin(CHROME, cx - 30, 0, cx + 30, 0), RIM, 1.3)
        ic.solid(ellipse(cx, cy + 10, 30, 6), ic.lin([(0, "#3a3e46"), (1, "#c8ccd4")], 0, cy + 4, 0, cy + 16), RIM, 1)
        ic.solid(circle(cx, cy - 32, 5), ic.rad([(0, "#fff"), (1, "#6a6e76")], cx - 1, cy - 34, 6), RIM, 1)


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 80, 8, 0.55)
    cx, cy, r = 128, 140, 70
    lc = ' stroke-linecap="round" stroke-linejoin="round"'
    # feet, splayed
    for sx in (-1, 1):
        ic.path(f"M{cx + sx * 40} {cy + 52}L{cx + sx * 62} {cy + 88}", stroke=RIM, sw=12, extra=lc)
        ic.path(f"M{cx + sx * 40} {cy + 52}L{cx + sx * 62} {cy + 88}", stroke="#b8bcc4", sw=8.6, extra=lc)
    # bells and the hammer between them
    _bell(ic, cx - 50, cy - 70, -34)
    _bell(ic, cx + 50, cy - 70, 34)
    ic.path(f"M{cx} {cy - 66}V{cy - 92}", stroke=RIM, sw=7, extra=lc)
    ic.path(f"M{cx} {cy - 66}V{cy - 92}", stroke="#c8ccd4", sw=4, extra=lc)
    ic.solid(rrect(cx - 13, cy - 102, 26, 12, 5), ic.lin(CHROME, cx - 13, 0, cx + 13, 0), RIM, 1.1)
    # ringing: two filled arcs off each bell
    for sx in (-1, 1):
        for k, (rr, op) in enumerate(((44, 0.85), (58, 0.55))):
            a0 = 180 + 20 if sx < 0 else -50
            kit2.crescent(ic, cx + sx * 50, cy - 70, rr, 5, a0 if sx > 0 else 200, (a0 + 46) if sx > 0 else 246, "#ffd060", op)
    # the red case with a chrome bezel
    ic.solid(circle(cx, cy, r), ic.rad([(0, "#ff6a5a"), (0.55, "#c81e1a"), (1, "#5a0806")], cx - 24, cy - 30, r * 1.2), RIM, 1.5)
    ic.solid(circle(cx, cy, r - 9), ic.lin(CHROME, cx - r, cy - r, cx + r, cy + r), RIM, 1)
    ic.solid(circle(cx, cy, r - 15), ic.rad([(0, "#fffdf6"), (0.8, "#f4ecdc"), (1, "#c8bca4")], cx - 10, cy - 14, r), "#6a6050", 1)
    for k in range(12):
        a = math.radians(k * 30 - 90)
        big = k % 3 == 0
        w, l = (5, 11) if big else (3, 7)
        x, y = cx + 44 * math.cos(a), cy + 44 * math.sin(a)
        with ic.group(transform=f"rotate({k * 30} {f(x)} {f(y)})"):
            ic.path(rrect(x - w / 2, y - l / 2, w, l, 1), fill="#2a2420")
    # hands: hour ~10, minute ~2, the red alarm hand at 6:30
    ic.path(f"M{cx} {cy}L{cx - 26} {cy - 15}", stroke="#1a1410", sw=6, extra=lc)
    ic.path(f"M{cx} {cy}L{cx + 30} {cy - 34}", stroke="#1a1410", sw=4, extra=lc)
    ic.path(f"M{cx} {cy}L{cx - 14} {cy + 38}", stroke="#d81e1a", sw=2.6, extra=lc)
    ic.solid(circle(cx, cy, 5), ic.rad([(0, "#fff"), (1, "#6a6e76")], cx - 1, cy - 1, 5), RIM, 1)
    kit2.crescent(ic, cx, cy, r - 16, 8, 200, 290, "#ffffff", 0.55)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 228, 92, 8, 0.55)
    lc = ' stroke-linecap="round" stroke-linejoin="round"'
    body = ic.lin([(0, "#3a3c42"), (0.3, "#24262a"), (1, "#0e0f12")], 0, 40, 0, 230)
    # base and hot plate
    ic.solid(rrect(38, 200, 182, 26, 8), ic.lin([(0, "#3a3c42"), (1, "#121316")], 0, 200, 0, 226), RIM, 1.4)
    ic.path("M44 203H214", stroke="#6a6e76", sw=1.6)
    # the column on the right with the timer display and buttons
    ic.solid(rrect(158, 44, 62, 172, 10), ic.lin([(0, "#16171a"), (0.3, "#4a4c52"), (0.6, "#2a2c30"), (1, "#0e0f12")], 158, 0, 220, 0), RIM, 1.4)
    ic.solid(rrect(166, 112, 46, 26, 4), "#0a1a10", RIM, 1)
    ic.path(rrect(168, 114, 42, 22, 3), fill=ic.lin([(0, "#2a6a3a"), (1, "#0e3a1a")], 0, 114, 0, 136))
    ic.add(L.paths("6:30", 189, 125, 13, "#9aff9a", maxw=36))
    for (y, col) in ((156, "#d83a2a"), (176, "#5a5e66")):
        ic.solid(circle(189, y, 6), ic.rad([(0, shade(col, 0.5)), (1, shade(col, -0.3))], 187, y - 2, 7), RIM, 1)
    ic.path(circle(189, 156, 2.4), fill="#ffd0c0")
    # the head: brew basket over the carafe
    ic.solid(rrect(38, 44, 182, 52, 14), body, RIM, 1.4)
    ic.path("M50 48H208", stroke="#7a7e86", sw=1.8)
    ic.solid(rrect(62, 96, 84, 12, 3), ic.lin([(0, "#2a2c30"), (1, "#0e0f12")], 0, 96, 0, 108), RIM, 1.1)
    # the carafe: glass, coffee, black lid and handle
    glass = "M74 112H134L138 124C152 140 154 172 146 192Q140 200 128 200H80Q68 200 62 192C54 172 56 140 70 124Z"
    ic.path("M60 136C44 136 42 176 60 180", stroke=RIM, sw=11, extra=lc)
    ic.path("M60 136C44 136 42 176 60 180", stroke="#2a2c30", sw=7, extra=lc)
    ic.path(glass, fill="#c8dce8", op=0.3, stroke=RIM, sw=2.4)
    ic.path("M60 150C58 166 60 182 64 190Q68 198 80 198H128Q140 198 144 190C150 176 150 162 148 150Z",
            fill=ic.lin([(0, "#7a3a14"), (0.15, "#4a1e08"), (1, "#1a0802")], 0, 150, 0, 198))
    ic.path(ellipse(104, 150, 44, 3.4), fill="#a85a24")
    ic.solid(rrect(70, 108, 68, 16, 5), ic.lin([(0, "#3a3c42"), (1, "#0e0f12")], 0, 108, 0, 124), RIM, 1.2)
    ic.path("M66 132C62 150 62 172 68 188", stroke="#fff", sw=4, op=0.55, extra=lc)
    # steam curling from the lid, a drop falling from the basket
    for (d, op) in (("M88 104C80 92 94 84 86 70", 0.45), ("M116 104C124 94 110 86 118 74", 0.35)):
        ic.path(d, stroke="#e8ecf0", sw=4, op=op, extra=lc)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
