"""Network server (network-server; round AC IC1, 2026-11-25): the user picked b "Graphite" — "Liked B, but needs improvement".
Only b is redrawn here (an improve round: `make objects pear network-server:b`); a and c stay the earlier drawings.
b  Graphite — the same graphite tower server, now built as an object: front, side and top faces, four hot-swap drive caddies
   with their own lamps and pull handles, a perforated intake grille, a lit power button and a key lock, ribbed side vents.
"""
from __future__ import annotations
import math

from .kit import Icon, circle, f, mix, poly, rrect, shade
from . import kit2

TITLES = {"b": "Graphite"}


def b() -> str:
    ic = Icon()
    x0, x1, yt, yb = 64, 168, 34, 222        # front face
    dx, dy = 30, -16                          # receding depth (side and top)
    ic.contact(128, 226, 84, 8, 0.6)
    rim = "#0b0c0e"
    # side and top faces, then the front
    ic.solid(poly([(x1, yt), (x1 + dx, yt + dy), (x1 + dx, yb + dy), (x1, yb)]),
             ic.lin([(0, "#4a4f56"), (1, "#1e2125")], x1, 0, x1 + dx, 0), rim, 1.2)
    ic.solid(poly([(x0, yt), (x1, yt), (x1 + dx, yt + dy), (x0 + dx, yt + dy)]),
             ic.lin([(0, "#9aa1a9"), (1, "#5d646c")], 0, yt + dy, 0, yt), rim, 1.2)
    ic.solid(rrect(x0, yt, x1 - x0, yb - yt, 3), ic.lin([(0, "#6a7078"), (0.5, "#3e434a"), (1, "#24272b")], x0, yt, x1, yb), rim, 1.3)
    kit2.level_line(ic, x0 + 4, yt + 2, x1 - 4, yt + 2, "#c4cad1", 1.0, op=0.8)
    # ribbed vents on the side (level slots following the receding face)
    for k in range(9):
        y = yt + 30 + k * 16
        ic.path(poly([(x1 + 7, y), (x1 + dx - 7, y + dy * (dx - 14) / dx * 0.95), (x1 + dx - 7, y + dy * 0.62 + 4),
                      (x1 + 7, y + 4)]), fill="#15171a")
    # four hot-swap caddies: tray, lamp, pull handle
    for k in range(4):
        y = yt + 12 + k * 22
        ic.solid(rrect(x0 + 10, y, x1 - x0 - 20, 18, 2), ic.lin([(0, "#8a9098"), (1, "#3e434a")], 0, y, 0, y + 18), rim, 0.9)
        ic.path(rrect(x0 + 16, y + 5, 46, 8, 2), fill=ic.lin([(0, "#1a1c1f"), (1, "#2e3238")], 0, y + 5, 0, y + 13))
        for j in range(6):
            ic.path(rrect(x0 + 19 + j * 7, y + 7.5, 3.6, 3, 1), fill="#4a5058")
        lamp = ("#4ade6a", "#4ade6a", "#f0b030", "#4ade6a")[k]
        ic.path(rrect(x1 - 34, y + 6, 6, 6, 1.5), fill=lamp)
        ic.path(rrect(x1 - 33, y + 6.8, 3, 1.6, 0.8), fill="#ffffff", op=0.7)
        ic.solid(rrect(x1 - 24, y + 4, 10, 10, 2), ic.lin([(0, "#c4cad1"), (1, "#5d646c")], 0, y + 4, 0, y + 14), rim, 0.7)
    # perforated intake grille
    gy0 = yt + 106
    ic.path(rrect(x0 + 10, gy0, x1 - x0 - 20, 66, 3), fill="#1c1f23")
    for r_ in range(7):
        for c_ in range(11):
            cx, cy = x0 + 18 + c_ * 7.6, gy0 + 7 + r_ * 8.6
            ic.path(circle(cx, cy, 2.3), fill="#5a6068" if (r_ + c_) % 2 else "#4a5058")
    # power button with its lit ring, key lock, badge plate
    py = yb - 22
    ic.solid(circle(x0 + 26, py, 9), ic.lin([(0, "#7a8088"), (1, "#24272b")], 0, py - 9, 0, py + 9), rim, 1)
    ic.path(circle(x0 + 26, py, 5.5), fill=ic.rad([(0, "#bff6ff"), (1, "#2a9ad8")], x0 + 24, py - 2, 7))
    ic.solid(circle(x0 + 46, py, 6), ic.lin([(0, "#fff0c2"), (1, "#8a5e16")], 0, py - 6, 0, py + 6), "#2a1a04", 0.8)
    ic.path(rrect(x0 + 45, py - 3.5, 2.2, 7, 1), fill="#2a1a04")
    ic.solid(rrect(x1 - 50, py - 6, 38, 12, 2), ic.lin([(0, "#e6eaee"), (1, "#8a929b")], 0, py - 6, 0, py + 6), rim, 0.7)
    for j in range(3):
        ic.path(rrect(x1 - 45 + j * 11, py - 1.5, 8, 3, 1.5), fill="#3e434a")
    return ic.svg()


DESIGNS = {"b": b}
