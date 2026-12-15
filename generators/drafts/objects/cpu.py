"""Processor: three different objects (System Info already has the ceramic processor package).
a  Tower cooler — a stack of aluminium fins pierced by copper heat pipes, a black fan with curved blades clamped to its face.
b  Silicon wafer — a mirror wafer covered in a grid of dies, catching a rainbow sheen, held at its edge by steel tweezers.
c  Bare die — the silicon die seen close up on its green substrate: coloured circuit blocks, gold bond wires fanning out to pads.
   (round 2, SKEUOPEAR SR2, 2026-12-01: wires as filled strips, gold fingers, seal ring + die pads, pin-1 mark, SMD capacitors)
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse, clip_poly
from .kit2 import level_line

TITLES = {"a": "Tower cooler", "b": "Silicon wafer", "c": "Bare die"}
COPPER = "#c8743a"


def a() -> str:
    ic = Icon()
    ic.contact(128, 232, 96, 7, 0.6)
    X, Y, W, H = 44, 22, 168, 196
    # heat pipes rising out of the top
    for k, px in enumerate((76, 104, 152, 180)):
        ic.solid(rrect(px - 6, 10, 12, 40, 6), ic.lin([(0, shade(COPPER, -0.3)), (0.35, shade(COPPER, 0.5)), (1, shade(COPPER, -0.45))], px - 6, 0, px + 6, 0), "#3a1a06", 1)
    # the fin stack: many thin plates seen edge-on
    ic.solid(rrect(X, Y + 20, W, H - 26, 3), "#5a5f66", "#1d1f22", 1.3)
    for k in range(28):
        y = Y + 22 + k * 6.2
        ic.path(rrect(X + 1, y, W - 2, 3.6, 1), fill=ic.lin([(0, "#8f949b"), (0.3, "#f4f5f7"), (1, "#9aa0a7")], X, 0, X + W, 0))
    # fan clamped on: square black frame, round opening, seven curved blades, a hub with a sticker
    FX, FY, FS = 56, 48, 144
    cx, cy = FX + FS / 2, FY + FS / 2
    ic.solid(rrect(FX, FY, FS, FS, 14), ic.lin([(0, "#3a3d42"), (1, "#0d0e10")], 0, FY, 0, FY + FS), "#000", 1.4)
    ic.path(circle(cx, cy, 64), fill="#050506")
    for k in range(7):
        a0 = k * 360 / 7
        p = []
        for t in range(9):
            r = 20 + t * 5.4
            a = math.radians(a0 + t * 4.2)
            p.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        for t in range(8, -1, -1):
            r = 20 + t * 5.4
            a = math.radians(a0 + 28 + t * 5.6)
            p.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        ic.solid(poly(p), ic.lin([(0, "#4a4d52"), (1, "#1d1f22")], cx - 60, cy - 60, cx + 60, cy + 60), "#000", 0.9)
    ic.solid(circle(cx, cy, 22), ic.lin([(0, "#2a2c30"), (1, "#0b0c0e")], 0, cy - 22, 0, cy + 22), "#000", 1)
    ic.path(circle(cx, cy, 15), fill=ic.lin([(0, "#58c8f2"), (1, "#2a7ab8")], 0, cy - 15, 0, cy + 15))
    ic.path(circle(cx, cy, 6), fill="#e8f6ff")
    for (sx, sy) in ((FX + 10, FY + 10), (FX + FS - 10, FY + 10), (FX + 10, FY + FS - 10), (FX + FS - 10, FY + FS - 10)):
        ic.path(circle(sx, sy, 4), fill="#5a5f66")
        ic.path(circle(sx, sy, 2), fill="#0b0c0e")
    # wire clips
    for y in (FY + 28, FY + FS - 28):
        ic.path(f"M{X - 2} {y}H{FX + 6}M{FX + FS - 6} {y}H{X + W + 2}", stroke="#c9ccd1", sw=2.4)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 92, 7, 0.5)
    cx, cy, R = 120, 120, 98
    # wafer: a mirror disc with a flat at the bottom
    flat = cy + R * 0.94
    half = math.sqrt(R * R - (flat - cy) ** 2)
    d = f"M{f(cx - half)} {f(flat)}A{R} {R} 0 1 1 {f(cx + half)} {f(flat)}Z"
    ic.solid(d, ic.lin([(0, "#e8ecf2"), (0.3, "#9aa6b8"), (0.5, "#d8c8f0"), (0.65, "#a8e0d8"), (0.8, "#f2e2b8"), (1, "#6a7486")], cx - R, cy - R, cx + R, cy + R), "#1d2128", 1.4)
    # dies: a grid of small squares, only where they sit inside the disc
    s, g = 15, 2
    for i in range(-7, 7):
        for j in range(-7, 7):
            x, y = cx + i * (s + g) + g / 2, cy + j * (s + g) + g / 2
            corners = [(x, y), (x + s, y), (x, y + s), (x + s, y + s)]
            if all((px - cx) ** 2 + (py - cy) ** 2 < (R - 6) ** 2 and py < flat - 4 for px, py in corners):
                t = ((i + j) % 5) / 5
                col = ("#7a86a0", "#9a8ab8", "#7aa8a8", "#a89a7a", "#8a96b0")[(i * 3 + j) % 5]
                ic.path(rrect(x, y, s, s, 1.2), fill=col)
                ic.path(rrect(x + 3, y + 3, s - 6, s - 6, 0.8), fill=shade(col, 0.25))
    ic.path(f"M{cx - 70} {cy - 46}A84 84 0 0 1 {cx - 20} {cy - 84}", stroke="#fff", sw=5, op=0.6, extra=' stroke-linecap="round"')
    # tweezers holding the right edge
    with ic.group(transform=f"rotate(-28 {cx + R} {cy})"):
        ic.solid(poly([(cx + R - 18, cy - 7), (cx + R + 110, cy - 14), (cx + R + 110, cy - 2), (cx + R - 18, cy - 1)]),
                 ic.lin([(0, "#f4f5f7"), (1, "#7b8087")], 0, cy - 14, 0, cy), "#1d1f22", 1.1)
        ic.solid(poly([(cx + R - 18, cy + 1), (cx + R + 110, cy + 2), (cx + R + 110, cy + 14), (cx + R - 18, cy + 7)]),
                 ic.lin([(0, "#c9ccd1"), (1, "#5a5f66")], 0, cy, 0, cy + 14), "#1d1f22", 1.1)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 234, 104, 6, 0.5)
    X, Y, W = 20, 20, 216
    D0, DS = 78, 100
    N = 9
    # green substrate: one rim, a lit bevel band along the top/left, a darker solder-mask field inside
    ic.solid(rrect(X, Y, W, W, 12), ic.lin([(0, "#3f9450"), (1, "#173f20")], X, Y, X + W, Y + W), "#08200c", 1.2)
    ic.path(rrect(X + 6, Y + 6, W - 12, W - 12, 8), fill=ic.lin([(0, "#2f7a3e"), (1, "#1d5229")], X, Y, X + W, Y + W))
    # the die (under the wires): mirror-grey silicon with a seal ring, its own bond pads, coloured circuit blocks
    ic.path(rrect(D0 + 3, D0 + 4, DS, DS, 2), fill="#0b1f0f", op=0.45)
    ic.solid(rrect(D0, D0, DS, DS, 2), ic.lin([(0, "#dfe2e6"), (0.5, "#a9aeb4"), (1, "#6f747b")], D0, D0, D0 + DS, D0 + DS), "#1d1f22", 1.2)
    ic.path(rrect(D0 + 4, D0 + 4, DS - 8, DS - 8, 1), fill=ic.lin([(0, "#9aa0a7"), (1, "#5d636a")], D0, D0, D0 + DS, D0 + DS))
    ic.path(rrect(D0 + 6, D0 + 6, DS - 12, DS - 12, 1), fill=ic.lin([(0, "#cfd3d8"), (1, "#8a9098")], D0, D0, D0 + DS, D0 + DS))
    # gold fingers on each edge (9 a side), then filled bond wires fanning in to the die's own pads
    for k in range(N):
        o = 60 + k * 17                              # finger centre along the edge
        d = D0 + 10 + k * (DS - 20) / (N - 1)        # die pad centre along the die edge
        for side in range(4):
            def P(u, v):                             # u along the edge, v inwards from the edge
                return [(u, Y + v), (X + W - v, u), (2 * 128 - u, Y + W - v), (X + v, 2 * 128 - u)][side]
            # finger: level/plumb rectangle with a darker foot
            fx, fy = P(o, 14)
            w_, h_ = (8, 12) if side in (0, 2) else (12, 8)
            ic.path(rrect(fx - w_ / 2 - 0.8, fy - h_ / 2 - 0.8, w_ + 1.6, h_ + 1.6, 2), fill="#6a4c12")
            ic.path(rrect(fx - w_ / 2, fy - h_ / 2, w_, h_, 1.5), fill=ic.lin([(0, "#fff0b0"), (0.5, "#e2b54a"), (1, "#a8801e")], fx - 4, fy - 6, fx + 4, fy + 6))
            # wire: a filled tapered strip from the finger's inner end to the die pad (≥ 2.4 wide, no thin rims)
            a0, a1 = P(o, 19), P(d, D0 - Y + 9)
            dx, dy = a1[0] - a0[0], a1[1] - a0[1]
            L = math.hypot(dx, dy)
            nx, ny = -dy / L, dx / L
            w0, w1 = 1.5, 1.25
            ic.path(poly([(a0[0] + nx * w0, a0[1] + ny * w0), (a1[0] + nx * w1, a1[1] + ny * w1),
                          (a1[0] - nx * w1, a1[1] - ny * w1), (a0[0] - nx * w0, a0[1] - ny * w0)]), fill="#e8c460")
    # corner parts: pin-1 triangle, three SMD capacitors (tan body, tinned ends)
    ic.solid(poly([(X + 12, Y + 12), (X + 30, Y + 12), (X + 12, Y + 30)]), ic.lin([(0, "#fff0b0"), (1, "#b8902a")], X + 12, Y + 12, X + 30, Y + 30), "#6a4c12", 0.6)
    for (cx_, cy_) in ((X + W - 21, Y + 21), (X + 21, Y + W - 21), (X + W - 21, Y + W - 21)):
        ic.solid(rrect(cx_ - 11, cy_ - 6, 22, 12, 2), ic.lin([(0, "#d9b48a"), (1, "#8a6440")], 0, cy_ - 6, 0, cy_ + 6), "#3a2410", 0.6)
        for ex in (cx_ - 11, cx_ + 5):
            ic.path(rrect(ex, cy_ - 6, 6, 12, 1.5), fill=ic.lin([(0, "#f4f6f8"), (1, "#8d949b")], 0, cy_ - 6, 0, cy_ + 6))
    for k in range(N):
        d = D0 + 10 + k * (DS - 20) / (N - 1)
        for (px, py) in ((d, D0 + 9), (d, D0 + DS - 9), (D0 + 9, d), (D0 + DS - 9, d)):
            ic.path(rrect(px - 2.6, py - 2.6, 5.2, 5.2, 0.8), fill="#e8c460")
    I0 = D0 + 16
    blocks = [(0, 0, 32, 26, "#5d73b0"), (36, 0, 32, 26, "#b0665d"), (0, 30, 22, 38, "#5da878"), (26, 30, 42, 18, "#c4a85a"),
              (26, 52, 20, 16, "#8a70b8"), (50, 52, 18, 16, "#5a9ec0")]
    for (bx, by, bw, bh, col) in blocks:
        x0, y0 = I0 + bx, I0 + by
        ic.path(rrect(x0, y0, bw, bh, 1), fill=ic.lin([(0, shade(col, 0.25)), (1, shade(col, -0.25))], x0, y0, x0 + bw, y0 + bh))
        for k in range(int((bw - 2) // 4)):
            level_line(ic, x0 + 3 + k * 4, y0 + 3, x0 + 3 + k * 4, y0 + bh - 3, shade(col, 0.45), 1.0)
    ic.path(poly([(D0 + 2, D0 + 2), (D0 + 58, D0 + 2), (D0 + 2, D0 + 50)]), fill="#fff", op=0.2)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
