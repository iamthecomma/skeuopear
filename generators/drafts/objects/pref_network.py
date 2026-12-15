"""Network (preferences-system-network) — redone in round AC (IC3, 2026-11-25): "improve and be creative, all three look
the same". Not a card, cable, socket, switch or server (devices / network parts); three other pictures of a network:
a  Wi-Fi router — a graphite home router seen from above-front: three hinged rubber antennas, vents on its top, a row of
   lit status lamps along the front.
b  Geoboard — a birch pegboard lying in front of us, coloured rubber bands stretched between its brass pegs: nodes and
   links.
c  Fibre-optic lamp — a chrome cone with a spray of glass fibres arching out of it, each tip glowing a different colour.
(Planned b was string art: its threads are hairlines on diagonals, Q4; rubber bands are thick enough to draw as rods.)
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse
from . import kit2

TITLES = {"a": "Wi-Fi router", "b": "Geoboard", "c": "Fibre-optic lamp"}
RIM = "#15181b"


def a() -> str:
    ic = Icon()
    ic.contact(128, 214, 112, 9, 0.55)
    # antennas behind the body: black rubber rods on hinge knuckles (left and right splayed > 15°, middle plumb)
    for x0, ang in ((58, -22), (128, 0), (198, 22)):
        a0 = math.radians(ang)
        x1, y1 = x0 + 104 * math.sin(a0), 118 - 104 * math.cos(a0)
        kit2.rod(ic, f"M{f(x0)} 118L{f(x1)} {f(y1)}", core=11, rim=1.6, dark=RIM, body="#2a2d31", light="#6a7178")
        ic.solid(rrect(x0 - 10, 108, 20, 18, 5), ic.lin([(0, "#5a6066"), (1, "#1e2124")], x0 - 10, 0, x0 + 10, 0), RIM, 1.0)
    # body: top face (seen from above) and the front face
    ic.solid(rrect(20, 120, 216, 88, 14), ic.lin([(0, "#3a3e43"), (1, "#141618")], 0, 120, 0, 208), RIM, 1.3)
    ic.path(rrect(26, 124, 204, 42, 10), fill=ic.lin([(0, "#5a6067"), (1, "#3a3e43")], 0, 124, 0, 166))
    for k in range(9):
        x = 58 + k * 17
        ic.path(rrect(x, 132, 8, 26, 4), fill="#1a1c1f")
        ic.path(rrect(x + 1.5, 133.5, 5, 23, 2.5), fill="#24272b")
    ic.path(rrect(20, 166, 216, 3, 1.5), fill="#6a7178", op=0.7)
    # status lamps along the front: power white, wifi blue, five port lamps green / amber
    cols = ("#ffffff", "#5ab0ff", "#5ab0ff", "#3ad06a", "#3ad06a", "#f0b030", "#3ad06a", "#3ad06a")
    for k, col in enumerate(cols):
        x = 50 + k * 22
        ic.path(circle(x, 186, 9), fill=ic.rad([(0, col, 0.45), (1, col, 0)], x, 186, 9))
        ic.path(rrect(x - 5, 183, 10, 6, 3), fill=RIM)
        ic.path(rrect(x - 4, 184, 8, 4, 2), fill=col)
    for x in (44, 200):
        ic.path(rrect(x, 206, 14, 6, 2), fill="#0e1012")
    return ic.svg()


def _board(u, v):
    """Perspective of the geoboard: u, v in 0..1 → canvas (far edge narrower and higher)."""
    y = 46 + v * 150 - v * (1 - v) * 18
    half = 74 + v * 36
    return 128 + (u - 0.5) * 2 * half, y


def b() -> str:
    ic = Icon()
    ic.contact(128, 226, 112, 8, 0.5)
    tl, tr, br, bl = _board(-0.05, -0.06), _board(1.05, -0.06), _board(1.05, 1.06), _board(-0.05, 1.06)
    # the board's front edge (thickness), then its face
    ic.solid(poly([bl, br, (br[0], br[1] + 16), (bl[0], bl[1] + 16)]),
             ic.lin([(0, "#b08048"), (1, "#6a4420")], 0, bl[1], 0, bl[1] + 16), RIM, 1.2)
    for k in range(1, 4):
        kit2.level_line(ic, bl[0] + 2, bl[1] + k * 4, br[0] - 2, bl[1] + k * 4, "#8a5a2c", 1.2)
    ic.solid(poly([tl, tr, br, bl]), ic.lin([(0, "#f0d8a8"), (0.6, "#e0c08a"), (1, "#c8a46c")], 0, tl[1], 0, bl[1]), RIM, 1.3)
    # pegs: a 5 × 5 grid, shadow, stem and lit cap
    pegs = {(i, j): _board(i / 4, j / 4) for i in range(5) for j in range(5)}
    for (i, j), (x, y) in pegs.items():
        s = 1.0 + 0.3 * j / 4
        ic.path(ellipse(x + 3, y + 2, 6.5 * s, 3.6 * s), fill="#a88452")
        ic.path(rrect(x - 4.4 * s, y - 11 * s, 8.8 * s, 11 * s, 2), fill=RIM)
        ic.path(rrect(x - 3.4 * s, y - 11 * s, 6.8 * s, 11 * s, 2),
                fill=ic.lin([(0, "#f8e8a0"), (0.5, "#d4a640"), (1, "#7a5410")], x - 3.4 * s, 0, x + 3.4 * s, 0))
        ic.path(ellipse(x, y - 11 * s, 5.6 * s, 3.4 * s), fill=RIM)
        ic.path(ellipse(x, y - 11 * s, 4.4 * s, 2.4 * s), fill="#fff4c8")
    # rubber bands: each a closed loop around its pegs, drawn as a rod
    bands = (((0, 0), (2, 1), (1, 3)), ((2, 1), (4, 0), (4, 2), (3, 4)), ((1, 3), (3, 4), (0, 4)))
    cols = (("#e0483a", "#ffb0a0"), ("#2a6ad8", "#a0c8ff"), ("#2a9a3a", "#a0f0a8"))
    for loop, (body, light) in zip(bands, cols):
        pts = [pegs[p] for p in loop]
        j0 = [(x, y - 8) for x, y in pts]
        d = "M" + " L".join(f"{f(x)} {f(y)}" for x, y in j0) + "Z"
        kit2.rod(ic, d, core=4.4, rim=1.5, dark=shade(body, -0.55), body=body, light=light)
    # caps over the bands where a band goes round a peg
    for p in {p for loop in bands for p in loop}:
        x, y = pegs[p]
        s = 1.0 + 0.3 * p[1] / 4
        ic.path(ellipse(x, y - 11 * s, 5.6 * s, 3.4 * s), fill=RIM)
        ic.path(ellipse(x, y - 11 * s, 4.4 * s, 2.4 * s), fill="#fff4c8")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 230, 70, 7, 0.55)
    # fibres: rods arching out of the cone's mouth, glowing tips
    tips = ((-1.0, 0.30), (-0.78, 0.62), (-0.5, 0.86), (-0.2, 0.98), (0.12, 1.0), (0.42, 0.9), (0.7, 0.68), (0.94, 0.36))
    cols = ("#ff5a8a", "#ffb040", "#f8f060", "#6af07a", "#5ad8ff", "#6a8aff", "#c070ff", "#ff6ad0")
    ox, oy = 128, 150
    ends = []
    for (u, h), col in zip(tips, cols):
        ex, ey = ox + u * 96, oy - 30 - h * 108
        cx, cy = ox + u * 30, oy - 40 - h * 120
        kit2.rod(ic, f"M{f(ox + u * 8)} {f(oy)}Q{f(cx)} {f(cy)} {f(ex)} {f(ey)}", core=4, rim=1.5, dark="#1a2030",
                 body=mix(col, "#2a3448", 0.35), light=mix(col, "#ffffff", 0.5), cap="butt")
        ends.append((ex, ey, col))
    for ex, ey, col in ends:
        ic.path(circle(ex, ey, 14), fill=ic.rad([(0, col, 0.7), (0.5, col, 0.25), (1, col, 0)], ex, ey, 14))
        ic.path(circle(ex, ey, 4.2), fill=ic.rad([(0, "#ffffff"), (1, col)], ex - 1, ey - 1, 5))
    # the cone: polished chrome, a black collar where the fibres leave it
    ic.solid("M98 150H158L178 222H78Z", ic.lin([(0, "#4a5056"), (0.25, "#f4f6f8"), (0.45, "#a8aeb5"), (0.7, "#e0e4e8"),
                                                (1, "#3a3f44")], 78, 0, 178, 0), RIM, 1.3)
    ic.solid(ellipse(128, 150, 32, 8), ic.lin([(0, "#3a3f44"), (1, "#0e1012")], 0, 142, 0, 158), RIM, 1.1)
    ic.solid(rrect(74, 218, 108, 10, 4), ic.lin([(0, "#2a2d31"), (1, "#0e1012")], 0, 218, 0, 228), RIM, 1.0)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
