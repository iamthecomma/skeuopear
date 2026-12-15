"""Log viewer: the remaining design (the user deleted the others).
c  Scroll — a parchment roll on turned wooden rods, unrolled to show the entries, tied off with a red cord.
Designs a and b were deleted on the user's request (review pack IC0, 2026-11-25: "get rid of them").
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, inset, circle, polar, poly, f, shade, mix

TITLES = {"c": "Scroll"}


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 92, 8, 0.5)
    X0, X1, T, B = 50, 206, 46, 196
    # the open sheet between the rods
    sheet = f"M{X0} {T}H{X1}C{X1 - 4} {T + 50} {X1 + 4} {B - 50} {X1} {B}H{X0}C{X0 + 4} {B - 50} {X0 - 4} {T + 50} {X0} {T}Z"
    ic.solid(sheet, ic.lin([(0, "#f8ecc8"), (0.5, "#f1e0b2"), (1, "#dcc48c")], 0, T, 0, B), "#6b5530", 1.1)
    ic.path(sheet, fill=ic.lin([(0, "#8a6a30", 0.25), (0.15, "#8a6a30", 0), (0.85, "#8a6a30", 0), (1, "#8a6a30", 0.3)], X0, 0, X1, 0))
    # entries: an illuminated red initial block, then lines
    ic.solid(rrect(X0 + 16, T + 22, 22, 22, 2), ic.lin([(0, "#e0574b"), (1, "#8f1d1a")], 0, T + 22, 0, T + 44), "#4b0d0b", 0.8)
    ic.path(rrect(X0 + 21, T + 27, 12, 12, 1.5), stroke="#f4d58a", sw=1.4)
    for i in range(10):
        y = T + 26 + i * 12
        xa = X0 + 46 if i < 2 else X0 + 16
        L = (X1 - 16 - xa) * (0.62 if i in (4, 9) else 1)
        ic.path(rrect(xa, y, L, 3.4, 1.2), fill=mix("#4a3720", "#f1e0b2", 0.72))
    # the two rolls: paper wound round a wooden rod with turned knobs sticking out at the ends
    for y in (T, B):
        wood = ic.lin([(0, "#c58a52"), (0.4, "#8a5228"), (1, "#3d200c")], 0, y - 12, 0, y + 12)
        for kx in (X0 - 26, X1 + 10):
            ic.solid(rrect(kx, y - 5, 16, 10, 4), wood, "#1f1006", 1)
            ic.solid(circle(kx + (0 if kx < X0 else 16), y, 8), ic.rad([(0, "#e8b07a"), (0.6, "#9a5e2e"), (1, "#3d200c")], kx - 2 + (0 if kx < X0 else 16), y - 3, 10), "#1f1006", 1)
        ic.solid(rrect(X0 - 8, y - 13, X1 - X0 + 16, 26, 13), ic.lin([(0, "#fff6da"), (0.45, "#ecd9a6"), (1, "#a8874a")], 0, y - 13, 0, y + 13), "#6b5530", 1.2)
        ic.path(f"M{X0} {y - 8.6}H{X1}", stroke="#fff", sw=1.6, op=0.7, extra=' stroke-linecap="round"')
        for k in range(1, 4):
            ic.path(f"M{X0 - 8 + k * 3} {y - 11}V{y + 11}", stroke=mix("#a8874a", "#ecd9a6", 0.6), sw=0.7)
    # red cord tied round the bottom roll, tassel ends hanging
    cxr = 160
    ic.path(f"M{cxr} {B - 13}V{B + 13}", stroke="#5a0f0b", sw=5.4)
    ic.path(f"M{cxr} {B - 13}V{B + 13}", stroke="#d23c2a", sw=3.6)
    for dx, L in ((-6, 24), (5, 18)):
        d = f"M{cxr} {B + 10}C{cxr + dx} {B + 16} {cxr + dx * 1.6} {B + 20} {cxr + dx * 1.4} {B + L}"
        ic.path(d, stroke="#5a0f0b", sw=4, extra=' stroke-linecap="round"')
        ic.path(d, stroke="#d23c2a", sw=2.4, extra=' stroke-linecap="round"')
    ic.path(circle(cxr, B + 10, 4.6), fill=ic.rad([(0, "#ff8a76"), (1, "#7a120b")], cxr - 1.4, B + 8.6, 5.4), stroke="#3b0806", sw=0.8)
    return ic.svg()


DESIGNS = {"c": c}
