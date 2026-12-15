"""Settings › Font Management (preferences-desktop-font-installer): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a serif A and a green arrow down into it (install).
b  Letterpress — a small cast-iron tabletop platen press: round ink disc on top, the platen, the long side lever.
c  Composing stick — a steel composing stick holding a line of lead type, a few loose sorts lying beside it.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Letterpress", "c": "Composing stick"}


def a() -> str:
    return T.tile(Icon(), T.font_install)


def b() -> str:
    ic = Icon()
    ic.contact(120, 232, 108, 8, 0.6)
    iron = lambda x0, x1: ic.lin([(0, "#5a5e66"), (0.4, "#2a2c30"), (1, "#0a0b0c")], x0, 0, x1, 0)
    # base plate
    ic.solid(rrect(20, 206, 200, 22, 4), ic.lin([(0, "#3a3d42"), (1, "#0a0b0c")], 0, 206, 0, 228), "#000", 1.3)
    # frame: two cast arches with gold pinstripes
    ic.solid("M44 206C44 150 60 120 92 110H150C182 120 196 150 196 206H170C170 160 160 140 140 136H102C82 140 70 160 70 206Z", iron(44, 196), "#000", 1.4)
    ic.path("M54 200C56 156 70 130 96 120H146C172 130 184 156 186 200", stroke="#d8a838", sw=1.6, op=0.9)
    # bed (the type chase, upright) and platen
    ic.solid(rrect(92, 136, 56, 64, 3), ic.lin([(0, "#8a8e96"), (1, "#3a3d42")], 0, 136, 0, 200), "#000", 1.2)
    for k in range(5):
        ic.path(rrect(98, 144 + k * 10, 44 - (k % 2) * 12, 5, 1), fill="#c9ccd1")
    ic.solid(poly([(152, 140), (176, 130), (176, 200), (152, 200)]), iron(152, 176), "#000", 1.2)
    # ink disc on top with roller tracks
    ic.solid(ellipse(120, 70, 62, 20), ic.lin([(0, "#3a3d42"), (1, "#0a0b0c")], 0, 50, 0, 90), "#000", 1.3)
    ic.path(ellipse(120, 66, 58, 17), fill=ic.lin([(0, "#e86a5a"), (1, "#8a1a10")], 62, 0, 178, 0))
    ic.path(ellipse(120, 66, 38, 10), stroke="#ff9a88", sw=1.4, op=0.7)
    ic.solid(rrect(114, 84, 12, 28, 3), iron(114, 126), "#000", 1)
    # rollers resting on the disc
    for x in (88, 150):
        ic.solid(rrect(x - 14, 58, 28, 14, 7), ic.lin([(0, "#5a5e66"), (1, "#0a0b0c")], 0, 58, 0, 72), "#000", 1)
    # long lever on the right with a wooden handle
    ic.path("M180 160L240 70", stroke="#000", sw=9, extra=' stroke-linecap="round"')
    ic.path("M180 160L240 70", stroke="#5a5e66", sw=5.6, extra=' stroke-linecap="round"')
    ic.solid(rrect(232, 34, 18, 46, 8), ic.lin([(0, "#e0a868"), (1, "#6a3a18")], 232, 0, 250, 0), "#2a1606", 1.2)
    ic.solid(circle(180, 160, 9), ic.rad([(0, "#fff0b0"), (1, "#6a4a0a")], 177, 157, 10), "#3a2a04", 1)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 196, 118, 9, 0.6)
    steel = lambda y0, y1: ic.lin([(0, "#ffffff"), (0.4, "#b8bcc2"), (1, "#4a4d54")], 0, y0, 0, y1)
    # stick: an L-shaped steel tray with the adjustable knee at the right
    ic.solid(rrect(10, 160, 236, 18, 3), steel(160, 178), "#14161a", 1.3)
    ic.solid(rrect(10, 96, 236, 10, 2), steel(96, 106), "#14161a", 1.1)
    ic.solid(rrect(10, 96, 12, 82, 2), steel(96, 178), "#14161a", 1.2)
    ic.solid(rrect(200, 92, 18, 86, 3), ic.lin([(0, "#e8eaee"), (1, "#5a5f66")], 200, 0, 218, 0), "#14161a", 1.2)
    ic.solid(circle(209, 116, 7), ic.rad([(0, "#fff0b0"), (1, "#6a4a0a")], 207, 114, 8), "#3a2a04", 1)
    # a line of sorts (lead blocks) standing in it, faces up showing letter tops
    x = 24
    widths = (14, 18, 12, 16, 8, 18, 14, 12, 16, 8, 14, 18)
    for k, w in enumerate(widths):
        ic.solid(rrect(x, 108, w, 52, 1), ic.lin([(0, "#a8adb4"), (1, "#5a5f66")], x, 0, x + w, 0), "#14161a", 0.9)
        ic.path(f"M{x + 1} 148H{x + w - 1}", stroke="#3a3d42", sw=1.4)
        if w > 8:
            ic.path(rrect(x + 3, 111, w - 6, 8, 1.5), fill="#2a2c30")
        x += w + 1.2
    # loose sorts lying in front
    for (x, y, ang) in ((52, 202, -20), (98, 212, 12), (150, 204, 35)):
        with ic.group(transform=f"rotate({ang} {x} {y})"):
            ic.solid(rrect(x - 22, y - 7, 44, 14, 1.5), steel(y - 7, y + 7), "#14161a", 1)
            ic.path(f"M{x - 14} {y - 7}V{y + 7}", stroke="#3a3d42", sw=1.2)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
