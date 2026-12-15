"""Settings › Icons (preferences-desktop-icons): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with four tiny pictures in a 2×2.
b  Stamp sheet — a perforated sheet of postage stamps, each a little picture, one torn off at the corner.
c  Sticker sheet — a glossy sheet of die-cut stickers (star, heart, cloud, lightning, smile), one peeling up.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Stamp sheet", "c": "Sticker sheet"}


def a() -> str:
    return T.tile(Icon(), T.icons4)


def _stamp_art(ic, x, y, w, h, k):
    bg = ("#7ab8f0", "#f8c060", "#8ad08a", "#e88a9a", "#b8a0e0", "#f0a060")[k % 6]
    ic.path(rrect(x, y, w, h, 1), fill=bg)
    if k % 3 == 0:
        ic.path(f"M{x} {y + h}L{x + w * 0.35} {y + h * 0.45}L{x + w * 0.6} {y + h * 0.75}L{x + w * 0.8} {y + h * 0.55}L{x + w} {y + h}Z", fill="#2a6a3a")
        ic.path(circle(x + w * 0.72, y + h * 0.28, w * 0.12), fill="#fff4c0")
    elif k % 3 == 1:
        ic.path(circle(x + w / 2, y + h * 0.48, w * 0.28), fill="#c8382a")
        ic.path(f"M{x + w / 2} {y + h * 0.2}V{y + h * 0.12}", stroke="#2a6a3a", sw=2)
    else:
        ic.path(poly([(x + w * 0.2, y + h * 0.8), (x + w * 0.5, y + h * 0.2), (x + w * 0.8, y + h * 0.8)]), fill="#2a4ab8")
        ic.path(f"M{x + w * 0.5} {y + h * 0.2}V{y + h * 0.85}", stroke="#fff", sw=1.4)
    ic.path(rrect(x + w * 0.1, y + h - 7, w * 0.3, 3, 1.5), fill="#fff", op=0.9)


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 108, 8, 0.5)
    with ic.group(transform="rotate(-6 128 128)"):
        x0, y0, cw, ch, cols, rows = 26, 34, 66, 64, 3, 3
        sheet = rrect(x0 - 8, y0 - 8, cols * cw + 16, rows * ch + 16, 2)
        ic.solid(sheet, ic.lin([(0, "#ffffff"), (1, "#e8e2d4")], 0, y0, 0, y0 + rows * ch), "#6a6258", 1.2)
        k = 0
        for r in range(rows):
            for c in range(cols):
                if (r, c) == (0, 2):
                    continue  # torn off
                x, y = x0 + c * cw, y0 + r * ch
                _stamp_art(ic, x + 6, y + 6, cw - 12, ch - 12, k)
                k += 1
        for c in range(1, cols):  # perforation rows (small holes)
            for j in range(rows * 8):
                ic.path(circle(x0 + c * cw, y0 + j * ch / 8 + 4, 1.8), fill="#c8c2b4")
        for r in range(1, rows):
            for j in range(cols * 8):
                ic.path(circle(x0 + j * cw / 8 + 4, y0 + r * ch, 1.8), fill="#c8c2b4")
        # the gap where one was torn off: show the dark ground through, ragged edge
        gx, gy = x0 + 2 * cw, y0 - 8
        ic.path(poly([(gx, gy)] + [(gx + (j % 2) * 3, gy + 8 + j * 8) for j in range(9)] + [(gx + cw + 8, gy + ch + 8), (gx + cw + 8, gy)]), fill="#232427")
    # the loose stamp, lying at an angle on top
    with ic.group(transform="rotate(14 200 70)"):
        sx, sy, w, h = 168, 30, 66, 70
        pts = []
        for side in range(4):
            for j in range(16):
                t = j / 16
                bump = 3 if j % 2 else 0
                pts.append([(sx + w * t, sy + bump), (sx + w - bump, sy + h * t), (sx + w * (1 - t), sy + h - bump), (sx + bump, sy + h * (1 - t))][side])
        ic.path(poly(pts), fill="#000", op=0.3, extra=' transform="translate(3 5)"')
        ic.solid(poly(pts), "#ffffff", "#6a6258", 1)
        _stamp_art(ic, sx + 8, sy + 8, w - 16, h - 16, 4)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 230, 104, 8, 0.5)
    # backing sheet: glossy white with a blue grid of release lines
    ic.solid(rrect(24, 22, 208, 204, 8), ic.lin([(0, "#ffffff"), (1, "#dde4ea")], 0, 22, 0, 226), "#4a5560", 1.3)
    for k in range(1, 6):
        ic.path(f"M28 {22 + k * 34}H228", stroke="#c8d8e8", sw=1)
    def sticker(d, col, x, y):
        ic.path(d, fill="#ffffff", stroke="#ffffff", sw=10, extra=' stroke-linejoin="round"')
        ic.path(d, fill="none", stroke="#9aa8b4", sw=11.2, op=0.35, extra=' stroke-linejoin="round"')
        ic.path(d, fill="#ffffff", stroke="#ffffff", sw=9, extra=' stroke-linejoin="round"')
        ic.solid(d, ic.lin([(0, shade(col, 0.35)), (1, shade(col, -0.25))], 0, y - 30, 0, y + 30), shade(col, -0.6), 1)
    # star
    st = T._star4(76, 76, 1)
    pts = [(76 + (30 if k % 2 == 0 else 13) * math.cos(math.radians(-90 + k * 36)), 76 + (30 if k % 2 == 0 else 13) * math.sin(math.radians(-90 + k * 36))) for k in range(10)]
    sticker(poly(pts), "#f2c14a", 76, 76)
    # heart
    hx, hy, r = 180, 74, 26
    sticker(f"M{hx} {hy + r}L{hx - r * 1.1} {hy - r * 0.1}A{r * 0.55} {r * 0.55} 0 0 1 {hx} {hy - r * 0.6}A{r * 0.55} {r * 0.55} 0 0 1 {hx + r * 1.1} {hy - r * 0.1}Z", "#e8384a", hx, hy)
    # cloud
    sticker(f"M48 172C36 172 34 154 48 152C46 138 66 132 74 144C80 132 102 134 102 150C114 150 116 170 102 172Z", "#7ab8f0", 76, 158)
    # lightning
    sticker(poly([(150, 128), (126, 166), (142, 166), (132, 200), (162, 154), (146, 154), (160, 128)]), "#f08a2a", 144, 164)
    # smile, peeling up at its lower right
    sx, sy, sr = 196, 174, 26
    ic.path(circle(sx - 2, sy + 2, sr + 4), fill="#c8d4de")
    sticker(circle(sx, sy, sr), "#f8d840", sx, sy)
    for dx in (-9, 9):
        ic.path(ellipse(sx + dx, sy - 6, 3, 5), fill="#3a2a04")
    ic.path(f"M{sx - 13} {sy + 6}Q{sx} {sy + 18} {sx + 13} {sy + 6}", stroke="#3a2a04", sw=3, extra=' stroke-linecap="round"')
    ic.solid(f"M{sx + 10} {sy + 24}C{sx + 20} {sy + 20} {sx + 26} {sy + 12} {sx + 26} {sy + 4}C{sx + 34} {sy + 16} {sx + 30} {sy + 30} {sx + 10} {sy + 24}Z",
             ic.lin([(0, "#ffffff"), (1, "#c8ccd2")], sx + 10, 0, sx + 34, 0), "#6a7480", 1)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
