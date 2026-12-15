"""Settings › User Feedback (preferences-desktop-feedback): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a speech bubble.
b  Suggestion box — a green-painted wooden box with a brass slot and padlock hasp, a card halfway into the slot.
c  Postcard — a postcard written on the back: a stamp, a postmark, address lines and a short handwritten note.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Suggestion box", "c": "Postcard"}


def a() -> str:
    return T.tile(Icon(), T.bubble)


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 104, 8, 0.6)
    grn = lambda x0, x1: ic.lin([(0, "#6ab87a"), (0.4, "#2a7a3e"), (1, "#0e3a1a")], x0, 0, x1, 0)
    # lid (sloped top) and box
    ic.solid(poly([(30, 92), (128, 62), (226, 92), (226, 104), (30, 104)]), ic.lin([(0, "#8ad09a"), (1, "#2a6a38")], 0, 62, 0, 104), "#0a2a12", 1.4)
    ic.solid(rrect(30, 100, 196, 124, 4), grn(30, 226), "#0a2a12", 1.4)
    ic.path("M34 102H222", stroke="#b8f0c0", sw=1.4, op=0.7)
    for k in range(5):
        y = 120 + k * 22
        ic.path(f"M34 {y}H222", stroke="#0e3a1a", sw=1.2, op=0.5)
    # brass slot plate on the lid, card going in
    ic.solid(poly([(76, 80), (180, 80), (186, 94), (70, 94)]), ic.lin([(0, "#fff0b0"), (0.5, "#d8a838"), (1, "#6a4a0a")], 0, 80, 0, 94), "#3a2a04", 1.2)
    ic.path(poly([(86, 85), (170, 85), (172, 89), (84, 89)]), fill="#140c02")
    with ic.group(transform="rotate(-8 128 60)"):
        ic.solid(rrect(90, 20, 80, 68, 2), ic.lin([(0, "#ffffff"), (1, "#e4ddd0")], 0, 20, 0, 88), "#5a5048", 1.1)
        for k, w in enumerate((56, 44, 60, 30)):
            ic.path(f"M100 {34 + k * 12}" + "".join(f"Q{100 + j * 8 + 4} {30 + k * 12 if j % 2 else 37 + k * 12} {100 + (j + 1) * 8} {34 + k * 12}" for j in range(w // 8)),
                    stroke="#2a4ab8", sw=2.2, extra=' stroke-linecap="round"')
    # front: a brass label plate and a hasp with padlock
    ic.solid(rrect(76, 128, 104, 30, 3), ic.lin([(0, "#fff0b0"), (0.5, "#d8a838"), (1, "#6a4a0a")], 0, 128, 0, 158), "#3a2a04", 1.2)
    ic.path(rrect(84, 136, 88, 14, 2), fill="#f8f0da")
    for k, w in enumerate((30, 22, 26)):
        ic.path(rrect(90 + k * 28, 141, w - 6, 4, 2), fill="#4a4d54")
    ic.solid(rrect(118, 170, 20, 22, 3), ic.lin([(0, "#fff"), (1, "#5a5f66")], 118, 0, 138, 0), "#14161a", 1)
    ic.solid(rrect(112, 188, 32, 26, 5), ic.lin([(0, "#fff0b0"), (0.5, "#d8a838"), (1, "#6a4a0a")], 112, 0, 144, 0), "#3a2a04", 1.2)
    ic.path(circle(128, 200, 3), fill="#2a1a04")
    ic.path("M128 200V207", stroke="#2a1a04", sw=2)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 214, 116, 8, 0.55)
    with ic.group(transform="rotate(-8 128 128)"):
        ic.solid(rrect(12, 52, 232, 152, 4), ic.lin([(0, "#fbf6e8"), (1, "#e4d8bc")], 0, 52, 0, 204), "#5a5040", 1.3)
        ic.path("M132 66V190", stroke="#8a8070", sw=1.4)
        # note on the left
        for k, w in enumerate((96, 80, 100, 64, 88)):
            y = 84 + k * 22
            ic.path(f"M26 {y}" + "".join(f"Q{26 + j * 10 + 5} {y - 6 if j % 2 else y + 3} {26 + (j + 1) * 10} {y}" for j in range(w // 10)),
                    stroke="#2a4ab8", sw=2.6, extra=' stroke-linecap="round" stroke-linejoin="round"')
        # address lines on the right
        for k in range(4):
            ic.path(f"M144 {124 + k * 18}H230", stroke="#a89a80", sw=1.4)
        for k, w in enumerate((60, 74, 50)):
            ic.path(f"M148 {120 + k * 18}" + "".join(f"Q{148 + j * 10 + 5} {115 + k * 18 if j % 2 else 122 + k * 18} {148 + (j + 1) * 10} {120 + k * 18}" for j in range(w // 10)),
                    stroke="#2a2c34", sw=2.2, extra=' stroke-linecap="round"')
        # stamp with perforated edge and a little picture
        sx, sy, sw_, sh = 196, 62, 40, 48
        pts = []
        n = 6
        for side in range(4):
            for k in range(n * 2):
                t = k / (n * 2)
                bump = 2.4 if k % 2 else 0
                if side == 0: pts.append((sx + sw_ * t, sy + bump))
                elif side == 1: pts.append((sx + sw_ - bump, sy + sh * t))
                elif side == 2: pts.append((sx + sw_ * (1 - t), sy + sh - bump))
                else: pts.append((sx + bump, sy + sh * (1 - t)))
        ic.solid(poly(pts), "#ffffff", "#6a6258", 0.9)
        ic.path(rrect(sx + 6, sy + 6, sw_ - 12, sh - 12, 1), fill=ic.lin([(0, "#f8b048"), (1, "#c8382a")], 0, sy + 6, 0, sy + sh - 6))
        ic.path(f"M{sx + 6} {sy + 30}L{sx + 16} {sy + 22}L{sx + 24} {sy + 30}L{sx + 30} {sy + 26}L{sx + 34} {sy + 30}V{sy + sh - 6}H{sx + 6}Z", fill="#2a5a3a")
        ic.path(circle(sx + 26, sy + 16, 4), fill="#fff4c0")
        # postmark: two rings and wavy lines over the stamp's edge
        ic.path(ring(184, 92, 20, 17), fill="#3a3d42", op=0.7, extra=' fill-rule="evenodd"')
        for k in range(3):
            y = 86 + k * 6
            ic.path(f"M200 {y}q6 -4 12 0t12 0t12 0", stroke="#3a3d42", sw=1.6, op=0.7)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
