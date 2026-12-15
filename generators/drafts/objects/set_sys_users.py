"""Settings › Users (preferences-system-users): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with two people, one in front of the other.
b  Nesting dolls — three painted wooden nesting dolls of falling size standing in a row, each with her own colours.
c  Lockers — a row of three steel lockers, each with its own coloured door, a name card slot and vents; one door ajar.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Nesting dolls", "c": "Lockers"}


def a() -> str:
    return T.tile(Icon(), T.people2)


def doll(ic, x, base, h, col, apron):
    w = h * 0.42
    top = base - h
    body = (f"M{f(x - w * 0.62)} {f(base)}C{f(x - w * 1.05)} {f(base - h * 0.32)} {f(x - w * 0.8)} {f(base - h * 0.6)} {f(x - w * 0.5)} {f(base - h * 0.64)}"
            f"C{f(x - w * 0.72)} {f(top + h * 0.12)} {f(x - w * 0.3)} {f(top)} {f(x)} {f(top)}C{f(x + w * 0.3)} {f(top)} {f(x + w * 0.72)} {f(top + h * 0.12)} {f(x + w * 0.5)} {f(base - h * 0.64)}"
            f"C{f(x + w * 0.8)} {f(base - h * 0.6)} {f(x + w * 1.05)} {f(base - h * 0.32)} {f(x + w * 0.62)} {f(base)}Z")
    ic.solid(body, ic.lin([(0, shade(col, 0.35)), (0.45, col), (1, shade(col, -0.45))], x - w, 0, x + w, 0), "#1a0604", 1.4)
    # face: round cream oval, rosy cheeks, eyes, mouth; hair fringe
    fy = top + h * 0.2
    fr = w * 0.34
    ic.solid(ellipse(x, fy, fr, fr * 1.1), ic.rad([(0, "#fff4e4"), (1, "#f0d0b0")], x - 2, fy - 2, fr * 1.2), "#3a1a0a", 1)
    ic.path(f"M{f(x - fr)} {f(fy - fr * 0.3)}Q{f(x)} {f(fy - fr * 1.3)} {f(x + fr)} {f(fy - fr * 0.3)}Q{f(x)} {f(fy - fr * 0.6)} {f(x - fr)} {f(fy - fr * 0.3)}Z", fill="#5a2a10")
    for dx in (-0.4, 0.4):
        ic.path(circle(x + dx * fr, fy + 0.05 * fr, fr * 0.1), fill="#1a0a04")
        ic.path(circle(x + dx * fr * 1.3, fy + 0.4 * fr, fr * 0.18), fill="#e86a6a", op=0.8)
    ic.path(ellipse(x, fy + 0.55 * fr, fr * 0.16, fr * 0.09), fill="#c82a2a")
    # apron with a flower
    ay = base - h * 0.34
    ic.solid(ellipse(x, ay, w * 0.5, h * 0.26), apron, "#1a0604", 1)
    for k in range(5):
        import math
        a = k * 1.256
        ic.path(circle(x + w * 0.16 * math.cos(a), ay + w * 0.16 * math.sin(a), w * 0.1), fill="#e8302a")
    ic.path(circle(x, ay, w * 0.08), fill="#f0c030")
    ic.path(f"M{f(x - w * 0.36)} {f(ay + h * 0.12)}Q{f(x)} {f(ay + h * 0.2)} {f(x + w * 0.36)} {f(ay + h * 0.12)}", stroke="#2a7a3a", sw=2.4)
    ic.path(f"M{f(x - w * 0.3)} {f(top + h * 0.08)}Q{f(x - w * 0.5)} {f(top + h * 0.3)} {f(x - w * 0.6)} {f(base - h * 0.5)}", stroke="#fff", sw=3, op=0.4, extra=' stroke-linecap="round"')


def b() -> str:
    ic = Icon()
    ic.contact(128, 224, 120, 9, 0.5)
    doll(ic, 206, 222, 92, "#2a6ab8", "#f8f0d8")
    doll(ic, 64, 222, 140, "#c8201a", "#f8f0d8")
    doll(ic, 148, 222, 116, "#e8a020", "#f8f0d8")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 116, 6, 0.45)
    cols = ("#3a7ad8", "#e85a3a", "#3aa86a")
    for k, col in enumerate(cols):
        x = 22 + k * 72
        ic.solid(rrect(x, 18, 70, 212, 3), "#3a3e44", "#0a0b0c", 1.3)
        if k == 2:
            # door ajar: the inside shows a hook and a shelf; the door swung out toward us (narrower, darker)
            ic.path(rrect(x + 4, 22, 62, 204, 2), fill="#1a1c20")
            ic.solid(rrect(x + 6, 60, 58, 6, 1), "#8a9098", "#000", 0.8)
            ic.path(f"M{x + 34} 80v10q0 6 6 6", stroke="#c8ccd2", sw=2.4)
            ic.path(f"M{x + 14} 120h14v40h-14z", fill="#c8a040")
            ic.solid(poly([(x + 66, 22), (x + 84, 14), (x + 84, 236), (x + 66, 226)]), ic.lin([(0, shade(col, -0.2)), (1, shade(col, -0.5))], x + 66, 0, x + 84, 0), "#0a0b0c", 1.2)
            continue
        ic.solid(rrect(x + 4, 22, 62, 204, 2), ic.lin([(0, shade(col, 0.3)), (0.5, col), (1, shade(col, -0.3))], x + 4, 0, x + 66, 0), "#0a0b0c", 1)
        for j in range(5):
            ic.path(rrect(x + 16, 34 + j * 8, 38, 4, 2), fill="#0a0b0c", op=0.7)
        for j in range(5):
            ic.path(rrect(x + 16, 186 + j * 7, 38, 3.6, 1.8), fill="#0a0b0c", op=0.7)
        ic.solid(rrect(x + 18, 84, 34, 18, 2), "#f4f0e8", "#2a2c30", 1)
        ic.path(f"M{x + 22} 93h{20 - k * 4}", stroke="#5a5e66", sw=2)
        ic.solid(rrect(x + 50, 120, 8, 26, 3), ic.lin([(0, "#ffffff"), (1, "#5a5e66")], x + 50, 0, x + 58, 0), "#14161a", 1)
        ic.path(f"M{x + 6} 24H{x + 64}", stroke="#fff", sw=1.2, op=0.6)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
