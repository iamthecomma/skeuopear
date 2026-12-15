"""System Settings — round AC (IC3, 2026-11-25): first drawing of its own (the user: "You didn't generate anyone for this yet.
Improve and be creative"). Three objects, no gears (folder-smart b is brass gears) and no toolbox/multi-tool (used):
a  Fader strip — a brushed aluminium channel plate on a walnut-cheeked console: three faders in their slots set at
   different heights (red, amber, green caps), scale marks beside each, a little lit meter above.
b  Engine order telegraph — a ship's brass telegraph on its pedestal: round cream dial with coloured sectors behind a
   glass, the handle set to one of them.
c  Tool roll — a leather tool roll laid open: a screwdriver, a spanner, a pencil and a small adjustable wrench in their
   pockets, the rolled end and its tie on the right.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse, bolt
from . import kit2

TITLES = {"a": "Fader strip", "b": "Engine order telegraph", "c": "Tool roll"}
RIM = "#16181b"


def a() -> str:
    ic = Icon()
    ic.contact(128, 230, 104, 8, 0.5)
    # walnut cheeks either side of the plate (the console's ends), level/plumb
    for x in (22, 206):
        ic.solid(rrect(x, 30, 28, 196, 6), ic.lin([(0, "#8a5a32"), (0.4, "#b07a46"), (1, "#5a361a")], x, 0, x + 28, 0), RIM, 1.2)
        for gy in range(44, 216, 18):
            kit2.level_line(ic, x + 4, gy, x + 24, gy, "#6a4222", 1.0)
    # the aluminium plate
    X, Y, W, H = 46, 36, 164, 186
    ic.solid(rrect(X, Y, W, H, 4), ic.lin([(0, "#eef1f3"), (0.5, "#c4cad0"), (1, "#9aa1a8")], 0, Y, 0, Y + H), RIM, 1.2)
    for gy in range(Y + 4, Y + H - 2, 4):          # brushed grain: level, faint
        kit2.level_line(ic, X + 3, gy, X + W - 3, gy, mix("#ffffff", "#c4cad0", 0.35), 1.0)
    for bx, by in ((X + 9, Y + 9), (X + W - 9, Y + 9), (X + 9, Y + H - 9), (X + W - 9, Y + H - 9)):
        bolt(ic, bx, by, 3.2)
    # the meter: a black window with three level bars lit green/amber
    ic.solid(rrect(X + 30, Y + 16, W - 60, 22, 3), "#121416", RIM, 0.8)
    for i, (lvl, col) in enumerate(((0.75, "#3ad06a"), (0.5, "#3ad06a"), (0.92, "#f0a030"))):
        ic.path(rrect(X + 36, Y + 20 + i * 5.4, (W - 72) * lvl, 3.6, 1), fill=col)
    # three channels: slot, scale marks, cap
    caps = (("#e0483a", 0.25), ("#f0b030", 0.62), ("#3cae5a", 0.42))
    for i, (cap, pos) in enumerate(caps):
        cx = X + 38 + i * 44
        top, bot = Y + 52, Y + H - 22
        for k in range(9):                                     # scale marks on both sides
            yy = top + 6 + k * (bot - top - 12) / 8
            w = 9 if k % 4 == 0 else 5
            kit2.level_line(ic, cx - 9 - w, yy, cx - 9, yy, "#4a5056", 2.0)
            kit2.level_line(ic, cx + 9, yy, cx + 9 + w, yy, "#4a5056", 2.0)
        ic.path(rrect(cx - 4, top, 8, bot - top, 4), fill="#141618")
        ic.path(rrect(cx - 2, top + 3, 2, bot - top - 6, 1), fill="#3a3f44")
        cy = top + (bot - top) * pos
        ic.solid(rrect(cx - 14, cy - 11, 28, 22, 4), ic.lin([(0, "#3a3d41"), (0.5, "#1c1e21"), (1, "#0c0d0e")], 0, cy - 11, 0, cy + 11), RIM, 1.0)
        ic.path(rrect(cx - 12, cy - 9, 24, 6, 2), fill="#6a6e73")              # lit top face of the cap
        ic.path(rrect(cx - 12, cy - 1.5, 24, 4, 1.5), fill=cap)                 # coloured line across the cap
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 76, 8, 0.55)
    brass = lambda x0, x1: ic.lin([(0, "#7a5214"), (0.22, "#f6dc8a"), (0.45, "#d4a640"), (1, "#5e3e0c")], x0, 0, x1, 0)
    # pedestal: a column flaring into a round foot
    ic.solid("M108 150H148L152 196C160 204 176 208 182 222H74C80 208 96 204 104 196Z", brass(74, 182), RIM, 1.3)
    ic.path(ellipse(128, 222, 54, 6), fill=RIM)
    ic.path(ellipse(128, 221, 52, 5), fill=ic.lin([(0, "#e6c066"), (1, "#6e4a10")], 76, 0, 180, 0))
    for yy in (164, 178):                                         # turned rings on the column (level bands)
        ic.path(rrect(106, yy, 44, 5, 2), fill="#5e3e0c", op=0.5)
    # the dial head: brass drum, one rim, a lit band, the cream face
    cx, cy, r = 128, 96, 76
    face = kit2.round_rim(ic, cx, cy, r, band=12, lit="#fbe9ae", mid="#d4a640", shade_="#6e4a10", dark=RIM)
    ic.path(circle(cx, cy, face), fill=ic.rad([(0, "#fffaf0"), (1, "#e6dcc4")], cx - 12, cy - 14, face))
    # sectors on the upper half: full astern … stop … full ahead, as coloured bands of an annulus
    from .kit import ring_sector
    secs = [("#c8362c", 180, 205), ("#f6f2e6", 205, 230), ("#c8362c", 230, 255), ("#2b2d30", 255, 285),
            ("#2e8a4a", 285, 310), ("#f6f2e6", 310, 335), ("#2e8a4a", 335, 360)]
    for col, a0, a1 in secs:
        ic.path(ring_sector(cx, cy, face - 3, face * 0.48, a0, a1), fill=col)
    for a0 in range(180, 361, 25):                              # dividers: short radial filled wedges ≥ 2.4
        if a0 in (180, 360):
            continue
        x0, y0 = cx + (face - 3) * math.cos(math.radians(a0)), cy + (face - 3) * math.sin(math.radians(a0))
        x1, y1 = cx + face * 0.48 * math.cos(math.radians(a0)), cy + face * 0.48 * math.sin(math.radians(a0))
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#5e4a20", sw=2.4)
    # little level bars in each sector (the printed words, drawn as marks)
    for col, a0, a1 in secs:
        am = math.radians((a0 + a1) / 2)
        mx, my = cx + face * 0.74 * math.cos(am), cy + face * 0.74 * math.sin(am)
        if col != "#f6f2e6":                                    # marks only on the painted sectors (no "eyes")
            ic.path(rrect(mx - 5, my - 1.6, 10, 3.2, 1.2), fill=mix("#ffffff", col, 0.8))
    # lower half: the maker's plate (level band) and a centre boss
    # lower half: plain cream (marks or plates there read as a face)
    # the handle: a lever from the boss to the ahead sector, a knob at its end (rod, clearly diagonal)
    ang = math.radians(-58)
    hx, hy = cx + (face + 22) * math.cos(ang), cy + (face + 22) * math.sin(ang)
    kit2.rod(ic, f"M{cx} {cy}L{f(hx)} {f(hy)}", core=7, rim=1.6, body="#c8962e", light="#fbe7a6", dark=RIM)
    ic.path(circle(hx, hy, 11), fill=RIM)
    ic.path(circle(hx, hy, 9.6), fill=ic.rad([(0, "#ffffff"), (0.3, "#f0f0ea"), (1, "#8a8a80")], hx - 3, hy - 3, 13))
    ic.path(circle(cx, cy, 11), fill=RIM)
    ic.path(circle(cx, cy, 9.6), fill=ic.rad([(0, "#fbe9ae"), (1, "#6e4a10")], cx - 3, cy - 3, 12))
    # the glass over the dial: one soft reflection as a filled crescent
    kit2.crescent(ic, cx, cy, face - 2, 9, 190, 250, "#ffffff", 0.45)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 214, 112, 9, 0.5)
    leather = ic.lin([(0, "#a8683a"), (0.5, "#8a5028"), (1, "#5a3014")], 0, 100, 0, 210)
    # the open roll lying flat: a wide leather sheet (level edges), the rolled end at the right
    ic.solid(rrect(18, 110, 190, 98, 6), leather, RIM, 1.2)
    # the pocket band across the lower half, stitched (level/plumb), with dividers between pockets
    ic.solid(rrect(18, 150, 190, 58, 4), ic.lin([(0, "#b8784a"), (1, "#6a3a18")], 0, 150, 0, 208), RIM, 1.0)
    for x in range(26, 206, 6):
        ic.path(rrect(x, 154, 3, 2, 1), fill="#f0d8a8")
    pockets = (54, 92, 132, 170)
    for x in (36, 73, 112, 151, 189):
        for y in range(160, 204, 6):
            ic.path(rrect(x - 1, y, 2, 3, 1), fill="#f0d8a8")
    # tools standing in the pockets (plumb), their lower halves hidden by the pocket band
    # 1 screwdriver: red handle, steel shaft
    x = pockets[0]
    ic.solid(rrect(x - 3, 40, 6, 120, 2), ic.lin([(0, "#6a7077"), (0.4, "#f0f2f4"), (1, "#7a8087")], x - 3, 0, x + 3, 0), RIM, 1.0)
    ic.solid(poly([(x - 4, 40), (x + 4, 40), (x + 2, 30), (x - 2, 30)]), "#c9ced3", RIM, 1.0)
    ic.solid(rrect(x - 11, 118, 22, 44, 8), ic.lin([(0, "#8a1a14"), (0.3, "#f0584a"), (1, "#7a1410")], x - 11, 0, x + 11, 0), RIM, 1.1)
    for gx in (x - 5, x, x + 5):
        kit2.level_line(ic, gx, 124, gx, 150, "#6a0e0a", 1.0)
    # 2 spanner: steel, an open jaw at the top
    x = pockets[1]
    jaw = (f"M{x - 16} 34C{x - 16} 20 {x - 6} 14 {x} 14C{x + 6} 14 {x + 16} 20 {x + 16} 34C{x + 16} 44 {x + 10} 50 {x + 6} 54"
           f"V160H{x - 6}V54C{x - 10} 50 {x - 16} 44 {x - 16} 34Z")
    ic.solid(jaw, ic.lin([(0, "#6a7077"), (0.35, "#f4f6f8"), (0.6, "#b9c0c6"), (1, "#5a6067")], x - 16, 0, x + 16, 0), RIM, 1.2)
    ic.path(f"M{x - 6} 14H{x + 6}V34H{x - 6}Z", fill="#8a5028")          # the jaw's opening shows the leather behind
    ic.path(f"M{x - 6} 14H{x + 6}V34H{x - 6}Z", fill="none", stroke=RIM, sw=2.4)
    # 3 pencil: yellow hexagonal body (three facets), a sharpened tip
    x = pockets[2]
    ic.solid(poly([(x - 9, 60), (x + 9, 60), (x + 9, 160), (x - 9, 160)]), "#e8b020", RIM, 1.1)
    ic.path(poly([(x - 9, 60), (x - 3, 60), (x - 3, 160), (x - 9, 160)]), fill="#f8d060")
    ic.path(poly([(x + 3, 60), (x + 9, 60), (x + 9, 160), (x + 3, 160)]), fill="#b8820e")
    ic.solid(poly([(x - 9, 60), (x + 9, 60), (x, 36)]), "#f0d8b0", RIM, 1.1)
    ic.path(poly([(x - 3.4, 46), (x + 3.4, 46), (x, 36)]), fill="#2a2a2a")
    # 4 adjustable wrench: graphite, a round head with its worm screw
    x = pockets[3]
    ic.solid(rrect(x - 7, 70, 14, 92, 5), ic.lin([(0, "#3a3f45"), (0.35, "#9aa1a8"), (1, "#2a2e33")], x - 7, 0, x + 7, 0), RIM, 1.1)
    ic.solid(f"M{x - 18} 72C{x - 18} 52 {x - 8} 44 {x + 4} 44H{x + 14}V58H{x + 2}V64H{x + 16}V80C{x + 6} 86 {x - 18} 86 {x - 18} 72Z",
             ic.lin([(0, "#3a3f45"), (0.35, "#b9c0c6"), (1, "#2a2e33")], x - 18, 0, x + 16, 0), RIM, 1.2)
    for wy in range(66, 82, 4):
        kit2.level_line(ic, x - 12, wy, x - 2, wy, "#2a2e33", 2.0)
    # the rolled end: a leather cylinder on the right, its tie wrapping round it
    ic.solid(rrect(196, 102, 44, 114, 20), ic.lin([(0, "#5a3014"), (0.3, "#b8784a"), (0.6, "#8a5028"), (1, "#4a2610")], 196, 0, 240, 0), RIM, 1.3)
    ic.path(ellipse(218, 108, 18, 6), fill="#4a2610")
    ic.solid(rrect(194, 150, 48, 10, 2), ic.lin([(0, "#3a1c0a"), (1, "#6a3a18")], 0, 150, 0, 160), RIM, 0.9)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
