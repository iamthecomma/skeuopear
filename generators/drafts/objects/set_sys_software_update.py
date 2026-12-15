"""Settings › Software Update (preferences-system-software-update): three different objects.
   (round 2, SKEUOPEAR SR4, 2026-12-01, the user: "Redo all three" — the two-arrows-round-a-circle tile, the monarch
   butterfly on its chrysalis and the red pump oil can are rejected and kept in history; never reuse them.)
a  Tile — the cloisonné enamel tile (setkit.py) with a flight of three stairs and an arrow climbing them.
b  Puncture repair kit — a red tin with its lid up, a tube of rubber glue and round and oval patches lying in front:
   patches, fixes.
c  Hermit crab — a red hermit crab climbing into a bigger, newer spiral shell, its old small shell left empty beside it.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T
from . import letters as L
from . import kit2

TITLES = {"a": "Tile", "b": "Puncture repair kit", "c": "Hermit crab"}
RIM = "#1a0e08"


def a() -> str:
    return T.tile(Icon(), T.steps_up)


def _patch(ic, cx, cy, rx, ry):
    """A rubber repair patch: orange feathered edge, black centre, a foil backing cut across it."""
    ic.solid(ellipse(cx, cy, rx, ry), ic.rad([(0, "#ffb070"), (1, "#d8641a")], cx - rx * 0.3, cy - ry * 0.4, rx), RIM, 1.1)
    ic.path(ellipse(cx, cy, rx * 0.66, ry * 0.66), fill=ic.rad([(0, "#4a4c52"), (1, "#121316")], cx - 3, cy - 3, rx * 0.7))
    ic.path(f"M{f(cx - rx * 0.4)} {f(cy - ry * 0.2)}A{f(rx * 0.5)} {f(ry * 0.5)} 0 0 1 {f(cx + rx * 0.2)} {f(cy - ry * 0.46)}",
            stroke="#8a8e96", sw=2.4, extra=' stroke-linecap="round"')


def b() -> str:
    ic = Icon()
    ic.contact(128, 226, 96, 9, 0.55)
    red = lambda y0, y1: ic.lin([(0, "#ff7a6a"), (0.35, "#d82a22"), (1, "#7a0e0a")], 0, y0, 0, y1)
    # the lid, hinged up at the back, its printed label
    ic.solid(rrect(44, 34, 168, 92, 8), red(34, 126), RIM, 1.4)
    ic.path(rrect(50, 40, 156, 80, 5), stroke="#ffb0a0", sw=1.4, op=0.7)
    ic.solid(rrect(58, 60, 140, 40, 4), ic.lin([(0, "#fff8e0"), (1, "#e8dcb8")], 0, 60, 0, 100), "#5a4a28", 1)
    ic.add(L.paths("PATCH KIT", 128, 80, 18, "#b81e18", maxw=124))
    # the open tin: inside, then front
    ic.solid(rrect(44, 122, 168, 34, 6), ic.lin([(0, "#6a0c08"), (1, "#3a0604")], 0, 122, 0, 156), RIM, 1.3)
    ic.path(rrect(52, 128, 152, 22, 4), fill=ic.lin([(0, "#9aa0a8"), (1, "#5a5e66")], 0, 128, 0, 150))
    ic.solid(rrect(60, 126, 38, 18, 3), "#f4f0e4", "#6a6458", 0.9)
    for k in range(4):
        ic.path(f"M{64 + k * 9} 130V140", stroke="#c8c0ac", sw=2.4)
    ic.solid(rrect(40, 150, 176, 48, 7), red(150, 198), RIM, 1.4)
    ic.path("M46 153H210", stroke="#ffb0a0", sw=1.6)
    # in front: a glue tube lying on a slant, two patches
    with ic.group(transform="rotate(-24 150 196)"):
        ic.solid("M96 186H176L184 190V202L176 206H96Z", ic.lin([(0, "#f4f6fa"), (0.4, "#c8ccd4"), (1, "#5a5e66")], 0, 186, 0, 206), RIM, 1.2)
        ic.solid(rrect(84, 184, 14, 24, 2), ic.lin([(0, "#e8eaf0"), (1, "#6a6e76")], 0, 184, 0, 208), RIM, 1.1)
        for k in range(4):
            ic.path(f"M{86 + k * 3} 186V206", stroke="#4a4e56", sw=1.2)
        ic.solid(rrect(184, 190, 18, 12, 3), "#1a1c20", RIM, 1)
        ic.path(rrect(114, 190, 42, 12, 2), fill="#2a5ab8")
    _patch(ic, 66, 214, 26, 13)
    _patch(ic, 206, 216, 20, 11)
    return ic.svg()


def _shell(ic, cx, cy, r, base, deep, light):
    """A spiral shell seen from the side: whorls winding to a point at the upper right, its mouth at the lower left."""
    ic.solid(f"M{f(cx - r)} {f(cy + r * 0.3)}C{f(cx - r)} {f(cy - r * 0.7)} {f(cx + r * 0.1)} {f(cy - r * 1.05)} {f(cx + r * 0.9)} {f(cy - r * 0.95)}"
             f"C{f(cx + r * 1.15)} {f(cy - r * 0.6)} {f(cx + r * 1.05)} {f(cy + r * 0.5)} {f(cx + r * 0.3)} {f(cy + r * 0.82)}"
             f"C{f(cx - r * 0.3)} {f(cy + r * 1.0)} {f(cx - r * 0.9)} {f(cy + r * 0.8)} {f(cx - r)} {f(cy + r * 0.3)}Z",
             ic.rad([(0, light), (0.55, base), (1, deep)], cx - r * 0.2, cy - r * 0.4, r * 1.6), RIM, 1.4)
    for k, (rx, ry, op) in enumerate(((0.62, 0.5, 0.55), (0.38, 0.3, 0.5), (0.18, 0.15, 0.45))):
        ox, oy = cx + r * (0.3 + 0.22 * k), cy - r * (0.2 + 0.18 * k)
        ic.path(f"M{f(ox - rx * r)} {f(oy)}A{f(rx * r)} {f(ry * r)} 0 1 1 {f(ox + rx * r * 0.7)} {f(oy + ry * r * 0.7)}",
                stroke=deep, sw=max(2.4, r * 0.06), op=op, extra=' stroke-linecap="round"')


def c() -> str:
    ic = Icon()
    ic.contact(140, 222, 100, 9, 0.5)
    lc = ' stroke-linecap="round" stroke-linejoin="round"'
    # the sand
    ic.path("M8 214C60 204 180 204 248 214V232H8Z", fill=ic.lin([(0, "#e8d0a0"), (1, "#a8885a")], 0, 206, 0, 232))
    # the old small shell, empty, lying on its side at the left
    _shell(ic, 52, 190, 26, "#a89a88", "#5a4e40", "#e8e0d0")
    ic.solid(ellipse(32, 198, 9, 7), "#2a1e14", RIM, 1)
    # the new big shell at the right
    _shell(ic, 160, 130, 68, "#f0b090", "#9a4a2a", "#fff0e0")
    # the crab coming out of the big shell's mouth at its lower left: legs, claws, eyes on stalks
    for (d, w) in (("M110 176L90 196L84 212", 7), ("M118 182L104 204L100 220", 7), ("M126 186L122 208L122 222", 6.4)):
        ic.path(d, stroke=RIM, sw=w + 3, extra=lc)
        ic.path(d, stroke="#d8402a", sw=w, extra=lc)
    ic.solid(ellipse(110, 160, 26, 20), ic.rad([(0, "#ff8a6a"), (0.6, "#d8402a"), (1, "#7a1208")], 102, 152, 28), RIM, 1.3)
    # big claw folded in front
    ic.solid("M86 148C70 146 60 158 64 172C68 184 84 186 92 176C98 168 96 152 86 148Z",
             ic.rad([(0, "#ff9a7a"), (0.6, "#e04a2e"), (1, "#8a1a0a")], 74, 156, 26), RIM, 1.3)
    ic.path("M64 166L80 164", stroke=RIM, sw=2.4, extra=lc)
    for (x0, y0, x1, y1) in ((104, 144, 96, 122), (114, 144, 120, 121)):
        ic.path(f"M{x0} {y0}L{x1} {y1}", stroke=RIM, sw=7.6, extra=lc)
        ic.path(f"M{x0} {y0}L{x1} {y1}", stroke="#d8402a", sw=4.4, extra=lc)
        ic.solid(circle(x1, y1, 5), ic.rad([(0, "#6a6e76"), (1, "#0a0a0c")], x1 - 1.5, y1 - 1.5, 5), RIM, 1)
        ic.path(circle(x1 - 1.6, y1 - 1.6, 1.4), fill="#fff")
    kit2.crescent(ic, 160, 130, 62, 7, 200, 270, "#ffffff", 0.5)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
