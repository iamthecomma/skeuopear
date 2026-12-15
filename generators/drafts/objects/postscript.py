"""PostScript and EPS — Mountain Lion file type, redrawn in round AC (IC2, 2026-11-25): three objects.
a  Printed page — a printer's proof: the artwork inside its trim box, crop marks at the corners, registration targets
   either side and a CMYK colour bar under it; the type on an orange band.
b  Offset plate — a blue-coated aluminium printing plate, its gripper edge bent back and punched, a halftone picture
   on it, the type printed in its margin.
c  Ink tin — an open tin of thick orange printing ink, a palette knife standing in it, the type on the tin's label.
d  Bézier page — the page planned first: one S-curve being edited, square anchors (the middle one selected) and level/plumb handles; the type on an orange band (XI2).
e  Ink brayer — the roller planned first: a rubber brayer on its steel frame rolling orange ink out on a slate slab, the type knocked out of the ink (XI2).
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse
from . import doc as D
from . import letters as L
from . import kit2

TITLES = {"a": "Printed page", "b": "Offset plate", "c": "Ink tin", "d": "Bézier page", "e": "Ink brayer"}
ORANGE = "#d0884a"
LABEL = "PS"


def target(ic: Icon, cx, cy, r=7, ink="#2a2a33"):
    """A registration target: one ring and a cross through it (no stacked rings)."""
    ic.path(circle(cx, cy, r) + " " + circle(cx, cy, r - 2.4), fill=ink, extra=' fill-rule="evenodd"')
    ic.path(rrect(cx - r - 4, cy - 1.2, 2 * r + 8, 2.4, 0), fill=ink)
    ic.path(rrect(cx - 1.2, cy - r - 4, 2.4, 2 * r + 8, 0), fill=ink)


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    x0, y0, x1, y1 = 70, 68, 186, 158
    ink = "#2a2a33"
    # the artwork: a tinted field, a sun disc and a dark triangle printed over it
    ic.path(rrect(x0, y0, x1 - x0, y1 - y0, 0), fill=mix(ORANGE, "#ffffff", 0.22))
    ic.path(circle(110, 112, 30), fill=ORANGE)
    ic.path(poly([(150, 80), (180, 152), (120, 152)]), fill="#2a3a6a")
    # crop marks just outside each corner (level and plumb, 2.4 wide)
    for cx, cy, sx, sy in ((x0, y0, -1, -1), (x1, y0, 1, -1), (x0, y1, -1, 1), (x1, y1, 1, 1)):
        ic.path(rrect(cx + (4 if sx > 0 else -14), cy - 1.2, 10, 2.4, 0), fill=ink)
        ic.path(rrect(cx - 1.2, cy + (4 if sy > 0 else -14), 2.4, 10, 0), fill=ink)
    target(ic, 58, 113)
    target(ic, 198, 113)
    # the colour bar: solid C M Y K, then their tints
    cols = ("#00a0e0", "#e0208a", "#f6d600", "#1a1a1a")
    for i in range(8):
        c = cols[i % 4] if i < 4 else mix(cols[i % 4], "#ffffff", 0.45)
        ic.path(rrect(60 + i * 17, 170, 15, 14, 0), fill=c)
    D.foot_label(ic, LABEL, ORANGE, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 226, 104, 7, 0.5)
    coat = ic.lin([(0, "#9cc8dc"), (0.5, "#6aa0bc"), (1, "#3e7494")], 30, 40, 226, 218)
    # the gripper edge bent back (a foreshortened strip), punched with register slots
    ic.solid("M34 40L42 26H214L222 40Z", ic.lin([(0, "#e8eef2"), (1, "#a8b4bc")], 0, 26, 0, 40), "#1c2a34", 1.2)
    for x in (70, 128, 186):
        ic.path(rrect(x - 10, 30, 20, 6, 3), fill="#1c2a34")
    ic.solid(rrect(30, 40, 196, 180, 2), coat, "#1c2a34", 1.2)
    ic.path("M32 42H224", stroke="#d8ecf4", sw=1.6, op=0.7)
    # the image area: a halftone picture (a lit sphere on a horizon), dots growing where it is dark
    ix0, iy0, iw, ih, step = 46, 56, 164, 118, 8          # 8 units = 4 px at 128: no moiré
    ic.path(rrect(ix0, iy0, iw, ih, 1), fill="#c8e2ee")
    dot = "#1e4a6a"
    for r in range(int(ih // step)):
        for c in range(int(iw // step)):
            x, y = ix0 + 4 + c * step, iy0 + 4 + r * step
            dx, dy = (x - 124) / 44, (y - 104) / 44
            if dx * dx + dy * dy < 1:                         # sphere: light from the top-left, deep shadow lower right
                tone = max(0.0, min(1.0, (dx + dy + 1.1) / 2.4))
                rad = 1.4 + 2.5 * tone
            elif y > 152:                                     # the ground under it: dark
                rad = 3.4
            else:                                             # sky: the finest dots
                rad = 1.4
            ic.path(circle(x, y, rad), fill=dot)
    # the margin: printed control strip and the type
    for i in range(6):
        ic.path(rrect(48 + i * 10, 186, 8, 8, 0), fill=mix(dot, "#9cc8dc", 1 - i * 0.16))
    ic.add(L.label(LABEL, 176, 196, 26, "#163a56", 60, under="#b8dcec"))
    return ic.svg()


def c() -> str:
    ic = Icon()
    cx, top, bot, rx, ry = 116, 108, 206, 84, 22
    ic.contact(cx, bot + 10, 96, 9, 0.55)
    steel = ic.lin([(0, "#5a6068"), (0.25, "#d8dde2"), (0.5, "#f4f6f8"), (0.8, "#9aa1a9"), (1, "#4a4f56")], cx - rx, 0, cx + rx, 0)
    ic.solid(f"M{cx - rx} {top}V{bot}A{rx} {ry} 0 0 0 {cx + rx} {bot}V{top}Z", steel, "#1d1f22", 1.2)
    # the paper label round the tin
    ic.path(f"M{cx - rx + 1.2} {top + 30}H{cx + rx - 1.2}V{bot - 4}A{rx} {ry} 0 0 1 {cx - rx + 1.2} {bot - 4}Z",
            fill=ic.lin([(0, "#d8d4c8"), (0.3, "#ffffff"), (0.6, "#f4f0e6"), (1, "#a8a498")], cx - rx, 0, cx + rx, 0))
    ic.path(f"M{cx - rx + 1.2} {top + 30}H{cx + rx - 1.2}V{top + 38}H{cx - rx + 1.2}Z", fill=ORANGE)
    ic.add(L.label(LABEL, cx, top + 66, 30, shade(ORANGE, -0.3), 120))
    # the rim (one band ≥ 8 lit by a gradient), then the ink
    ic.path(ellipse(cx, top, rx, ry), fill=ic.lin([(0, "#f4f6f8"), (0.5, "#a9b0b8"), (1, "#5a6068")], cx - rx, top - ry, cx + rx, top + ry),
            stroke="#1d1f22", sw=2.4)
    ic.path(ellipse(cx, top + 1, rx - 10, ry - 6), fill=ic.lin([(0, "#f0a860"), (0.5, ORANGE), (1, "#8a4a1a")], 0, top - ry, 0, top + ry))
    ic.path(ellipse(cx - 22, top - 4, 26, 5), fill="#ffd8a8", op=0.55)
    # the palette knife standing in the ink, leaning back to the right (clearly tilted)
    ex, ey = 142, 108                                         # where the blade enters the ink
    ux, uy = math.cos(math.radians(-58)), math.sin(math.radians(-58))
    px, py = -uy, ux
    L1, L2 = 58, 52
    bx, by = ex + ux * L1, ey + uy * L1
    blade = poly([(ex - px * 6, ey - py * 6), (bx - px * 8, by - py * 8), (bx + px * 8, by + py * 8), (ex + px * 6, ey + py * 6)])
    ic.solid(blade, ic.lin([(0, "#f4f6f8"), (0.5, "#b8bec6"), (1, "#6a7078")], ex - px * 8, ey - py * 8, ex + px * 8, ey + py * 8),
             "#1d1f22", 1.1)
    ic.path(poly([(ex - px * 6, ey - py * 6), (ex - px * 7 + ux * 22, ey - py * 7 + uy * 22), (ex + px * 5 + ux * 14, ey + py * 5 + uy * 14),
                  (ex + px * 6, ey + py * 6)]), fill=ORANGE)       # ink clinging to the blade
    ic.path(ellipse(ex, ey + 1, 12, 4), fill="#8a4a1a")               # the dimple round the blade
    kit2.rod(ic, f"M{f(bx)} {f(by)}L{f(bx + ux * 8)} {f(by + uy * 8)}", core=14, rim=1.5, cap="butt")
    hx, hy = bx + ux * 8, by + uy * 8
    kit2.rod(ic, f"M{f(hx)} {f(hy)}L{f(hx + ux * L2)} {f(hy + uy * L2)}", core=15, rim=1.6, dark="#2a1608", body="#a86a34",
             light="#e8b07a")
    return ic.svg()



def d() -> str:
    """Round Answers XI2 (pack IC2 c-swaps): the page planned first — one Bézier curve being edited. Every handle is level
    or plumb (the anchors sit where the curve runs level or plumb), so the fine handle lines stay crisp (guide Q4)."""
    ic = Icon()
    box = D.sheet(ic)
    ink, sel, grey = "#2a2a33", "#3b7be0", "#7a7a86"
    ic.path(rrect(58, 28, 70, 8, 2), fill=ink)
    # the curve: an S from bottom-left up to top-right, 4 units wide (a drawn line, not a hairline)
    P0, C1, C2, P1, C3, C4, P2 = (70, 172), (70, 112), (98, 126), (128, 126), (158, 126), (180, 138), (180, 78)
    ic.path(f"M{P0[0]} {P0[1]}C{C1[0]} {C1[1]} {C2[0]} {C2[1]} {P1[0]} {P1[1]}C{C3[0]} {C3[1]} {C4[0]} {C4[1]} {P2[0]} {P2[1]}",
            stroke=ORANGE, sw=5, extra=' stroke-linecap="round"')
    # handles: level / plumb lines to round knobs
    for a_, h in ((P0, C1), (P1, C2), (P1, C3), (P2, C4)):
        kit2.level_line(ic, a_[0], a_[1], h[0], h[1], grey, 1.6)
        ic.solid(circle(h[0], h[1], 4.5), "#ffffff", grey, 1.0)
    # anchors: square nodes, the middle one selected (filled)
    for (x, y), on in ((P0, False), (P1, True), (P2, False)):
        ic.solid(rrect(x - 5, y - 5, 10, 10, 1), sel if on else "#ffffff", sel if on else ink, 1.0)
    D.lines(ic, 58, 186, 140, 2, step=8, ink="#9a9aa4", short=2)
    D.foot_label(ic, LABEL, ORANGE, box)
    return ic.svg()


def e() -> str:
    """Round Answers XI2 (pack IC2 c-swaps): the ink brayer planned first, seen from the side (its classic outline: a round
    roller, a fork, a handle raised at 45°)."""
    ic = Icon()
    ic.contact(128, 230, 110, 7, 0.5)
    # the inking slab: a slate-grey stone lying flat, the orange ink rolled out on it (the type knocked out of the ink)
    ic.solid(rrect(20, 176, 216, 50, 5), ic.lin([(0, "#8a929c"), (1, "#4a5058")], 0, 176, 0, 226), "#1e2226", 1.2)
    kit2.level_line(ic, 24, 178, 232, 178, "#c8d0d8", 1.4, op=0.8)
    ic.path(rrect(34, 184, 188, 34, 3), fill=ic.lin([(0, shade(ORANGE, 0.25)), (0.5, ORANGE), (1, shade(ORANGE, -0.25))], 0, 184, 0, 218))
    for y in (190, 202, 212):                                   # the roller's streaks: level, soft
        kit2.level_line(ic, 38, y, 218, y, mix("#ffffff", ORANGE, 0.35), 1.2)
    ic.add(L.label(LABEL, 168, 201, 24, mix("#ffffff", ORANGE, 0.85), 70))
    # the roller resting on the ink, seen end-on: black rubber face, the orange ink on its rolling edge (one rim, one
    # lit band ≥ 8: kit2.round_rim), a lit crescent top-left
    cx, cy, r = 86, 138, 42
    ic.contact(cx + 4, 183, 46, 4, 0.45)
    face = kit2.round_rim(ic, cx, cy, r, band=9, dark="#2a1404", lit=shade(ORANGE, 0.35), mid=ORANGE, shade_=shade(ORANGE, -0.5))
    ic.path(circle(cx, cy, face), fill=ic.lin([(0, "#5a5e66"), (0.45, "#2a2c32"), (1, "#121316")], cx - face, cy - face, cx + face, cy + face))
    kit2.crescent(ic, cx, cy, face - 2, 6, 195, 262, "#ffffff", 0.3)
    # the steel fork from the axle up to the ferrule, then the beech handle raised at 45° (kept inside the canvas)
    fx, fy = 140, 84
    kit2.rod(ic, f"M{cx} {cy}L{fx} {fy}", core=8, rim=1.6, dark="#1d1f22", body="#a9b0b8", light="#f4f6f8")
    ic.solid(circle(cx, cy, 12), ic.lin([(0, "#f4f6f8"), (1, "#6a7078")], cx - 12, cy - 12, cx + 12, cy + 12), "#1d1f22", 1.0)
    ic.path(circle(cx, cy, 4), fill="#3a3e44")
    with ic.group(transform=f"rotate(-45 {fx} {fy})"):
        ic.solid(rrect(fx - 6, fy - 16, 28, 32, 3), ic.lin([(0, "#fff0b0"), (0.4, "#d8a838"), (1, "#7a5208")], 0, fy - 16, 0, fy + 16), "#3a2402", 1.0)
        for x in (fx + 3, fx + 12):                     # grooves turn with the handle: filled bands, not hairlines (Q4)
            ic.path(rrect(x - 1.3, fy - 15, 2.6, 30, 1.3), fill=mix("#6a4404", "#d8a838", 0.7))
        ic.solid(rrect(fx + 20, fy - 18, 72, 36, 17), ic.lin([(0, "#f2d0a0"), (0.4, "#d8a468"), (1, "#8a5a2a")], 0, fy - 18, 0, fy + 18), "#3a2208", 1.2)
        ic.path(rrect(fx + 30, fy - 12, 54, 8, 4), fill="#fff4dc", op=0.35)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c, "d": d, "e": e}
