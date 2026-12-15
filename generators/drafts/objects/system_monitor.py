"""System monitor: three different objects.
a  Pressure gauge — a brass gauge on its pipe fitting: white dial, green/amber/red zones, the needle working in the green.
b  Barograph — a drum recorder on a mahogany base: brass aneroid cells drive a pen that inks the trace round the chart.
c  Stethoscope — burgundy tubing, chrome chest piece and ear tips: listening to how the machine is doing.
Round AC IC3 (2026-11-25): a refined (one rim + lit band, 21 thicker ticks, filled highlight) and b redrawn cleanly —
the user "loved B's idea, but execution wasn't great; A promising, execution not so much". c (the pick) untouched.
Round Answers XI1 (2026-11-25): c cleaned to the quality gate (user: "ok"), same drawing: ear tubes and spring bar as
kit2.rod, the chest piece's thin rings and arc highlights → round_rim + one filled crescent.
"""
from __future__ import annotations
from .kit import Icon, rrect, rrect_top, inset, circle, ring, ring_sector, polar, poly, f, shade, mix
from . import kit2

TITLES = {"a": "Pressure gauge", "b": "Barograph", "c": "Stethoscope"}


def a() -> str:
    ic = Icon()
    ic.contact(128, 226, 70, 7, 0.55)
    cx, cy, R = 128, 110, 92
    brass = ic.lin([(0, "#fff3c4"), (0.45, "#d6a54a"), (1, "#6e4a10")], 0, 0, 0, 1)
    # the pipe fitting below: a stem and a hex nut
    ic.solid(rrect(116, 190, 24, 28, 2), ic.lin([(0, "#7a5313"), (0.35, "#f3d58a"), (1, "#5e400c")], 116, 0, 140, 0), "#3b2606", 1.1)
    ic.solid(poly([(106, 196), (150, 196), (156, 206), (150, 216), (106, 216), (100, 206)]),
             ic.lin([(0, "#fff0bd"), (0.5, "#cf9c41"), (1, "#5e400c")], 0, 196, 0, 216), "#3b2606", 1.1)
    ic.path(rrect(117, 198, 3, 16, 1.5), fill="#8a6418")
    ic.path(rrect(136, 198, 3, 16, 1.5), fill="#8a6418")
    # bezel: one dark rim, one brass band lit from the top left (round_rim), then the face (no stacked rings, Q2)
    r = kit2.round_rim(ic, cx, cy, R, band=13, dark="#2a1a04", lit="#fff3c4", mid="#d6a54a", shade_="#6e4a10")
    ic.path(circle(cx, cy, r), fill=ic.rad([(0, "#ffffff"), (0.8, "#f6f3ea"), (1, "#d6d0c0")], cx - 20, cy - 26, r * 1.2))
    a0, a1 = 135, 405                       # the scale runs 270 degrees, from lower left round to lower right
    for z0, z1, col in ((0.0, 0.6, "#3fae5a"), (0.6, 0.8, "#f0b43a"), (0.8, 1.0, "#d8382a")):
        ic.path(ring_sector(cx, cy, r - 6, r - 16, a0 + (a1 - a0) * z0, a0 + (a1 - a0) * z1), fill=col)
    for k in range(21):
        t = k / 20
        a = a0 + (a1 - a0) * t
        long_ = k % 5 == 0
        x0, y0 = polar(cx, cy, r - 5, a); x1, y1 = polar(cx, cy, r - (26 if long_ else 19), a)
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#25282c", sw=3.4 if long_ else 2.2, extra=' data-qa="rod"')
    # needle: tapered, red, counterweighted, with a brass cap
    na = a0 + (a1 - a0) * 0.42
    tip = polar(cx, cy, r - 12, na); tail = polar(cx, cy, 20, na + 180)
    l1, l2 = polar(cx, cy, 4.2, na + 90), polar(cx, cy, 4.2, na - 90)
    ic.path(poly([(tip[0] + 2, tip[1] + 3), (l1[0] + 2, l1[1] + 3), (tail[0] + 2, tail[1] + 3), (l2[0] + 2, l2[1] + 3)]), fill="#000", op=0.18)
    ic.solid(poly([tip, l1, tail, l2]), ic.lin([(0, "#ff6a55"), (1, "#a8180c")], l1[0], l1[1], l2[0], l2[1]), "#5a0b05", 0.6)
    ic.solid(circle(cx, cy, 9), ic.rad([(0, "#fff6d0"), (0.6, "#d6a54a"), (1, "#6e4a10")], cx - 2.6, cy - 3, 10), "#2a1a04", 1)
    # the glass: one curved reflection along the top left
    ic.path(f"M{f(polar(cx, cy, r - 4, 200)[0])} {f(polar(cx, cy, r - 4, 200)[1])}A{r - 4} {r - 4} 0 0 1 {f(polar(cx, cy, r - 4, 290)[0])} {f(polar(cx, cy, r - 4, 290)[1])}"
            f"A{r * 1.6} {r * 1.6} 0 0 0 {f(polar(cx, cy, r - 4, 200)[0])} {f(polar(cx, cy, r - 4, 200)[1])}Z",
            fill=ic.lin([(0, "#fff", 0.55), (1, "#fff", 0.05)], cx - r, cy - r, cx, cy))
    kit2.crescent(ic, cx, cy, R - 2, 5, 185, 265, "#fffbe8", 0.7)
    del brass
    return ic.svg()


def b() -> str:
    """Redrawn in round AC (IC3): "loved B's idea, but execution wasn't great". Same barograph, cleaner: the pen arm is
    level, the chart grid level/plumb (straight on a cylinder seen square-on), four big capsules, rods for the linkage."""
    ic = Icon()
    ic.contact(128, 226, 116, 8, 0.55)
    # mahogany case: plinth, a lighter moulded top, the chart drawer with its brass pull
    ic.solid(rrect(10, 182, 236, 38, 6), ic.lin([(0, "#9a4228"), (0.45, "#6e2a18"), (1, "#36120a")], 0, 182, 0, 220), "#1e0803", 1.3)
    ic.solid(rrect(18, 170, 220, 16, 4), ic.lin([(0, "#c8603a"), (1, "#7a2f1e")], 0, 170, 0, 186), "#1e0803", 1.1)
    ic.path(rrect(24, 172, 208, 4, 2), fill="#e8906a", op=0.7)
    ic.solid(rrect(52, 192, 152, 20, 3), ic.lin([(0, "#5a2010"), (1, "#8a3a22")], 0, 192, 0, 212), "#1e0803", 0.9)
    ic.solid(rrect(114, 198, 28, 8, 4), ic.lin([(0, "#fff0bd"), (1, "#7a5313")], 0, 198, 0, 206), "#3b2606", 0.8)
    # the drum: an upright cylinder wrapped in the chart
    dx0, dx1, dt, db = 24, 126, 56, 166
    ic.solid(rrect(dx0, dt, dx1 - dx0, db - dt, 2), ic.lin([(0, "#fbfaf4"), (1, "#ece6d2")], 0, dt, 0, db), "#2a2d31", 1.2)
    for i in range(1, 9):
        kit2.level_line(ic, dx0 + 2, dt + i * 12, dx1 - 2, dt + i * 12, "#a8c4e4" if i % 3 else "#7aa4d4", 1)
    for i in range(1, 8):
        kit2.level_line(ic, dx0 + i * 13, dt + 4, dx0 + i * 13, db - 4, "#a8c4e4", 1)
    trace = f"M{dx0 + 2} 132C38 124 44 136 56 126C68 116 70 104 82 110C92 115 96 96 106 100C112 102 116 94 {dx1 - 2} 96"
    ic.path(trace, stroke="#5a2290", sw=3.2, extra=' stroke-linecap="round" stroke-linejoin="round"')
    ic.path(rrect(dx0, dt, dx1 - dx0, db - dt, 2), fill=ic.lin([(0, "#000", 0.28), (0.22, "#fff", 0.25), (0.45, "#fff", 0),
                                                              (1, "#000", 0.32)], dx0, 0, dx1, 0))
    for y in (dt, db):
        ic.solid(f"M{dx0 - 4} {y}A{(dx1 - dx0) / 2 + 4} 8 0 1 0 {dx1 + 4} {y}A{(dx1 - dx0) / 2 + 4} 8 0 1 0 {dx0 - 4} {y}Z",
                 ic.lin([(0, "#7a5313"), (0.3, "#fff0bd"), (0.6, "#d6a54a"), (1, "#6e4a10")], dx0, 0, dx1, 0), "#3b2606", 1.1)
    ic.solid(circle((dx0 + dx1) / 2, dt - 8, 7), ic.rad([(0, "#fff6d0"), (1, "#6e4a10")], 72, dt - 11, 8), "#3b2606", 1.0)
    # aneroid stack on the right: four big capsules on a pillar
    sx = 190
    ic.solid(rrect(sx - 6, 92, 12, 82, 3), ic.lin([(0, "#7a5313"), (0.35, "#fff0bd"), (1, "#5e400c")], sx - 6, 0, sx + 6, 0), "#3b2606", 1.0)
    for k in range(4):
        y = 158 - k * 16
        ic.solid(f"M{sx - 38} {y}C{sx - 38} {y - 10} {sx + 38} {y - 10} {sx + 38} {y}C{sx + 38} {y + 9} {sx - 38} {y + 9} {sx - 38} {y}Z",
                 ic.lin([(0, "#fff3c4"), (0.4, "#dcae52"), (1, "#6e4a10")], 0, y - 8, 0, y + 7), "#3b2606", 1.1)
        ic.path(rrect(sx - 26, y - 6, 40, 3.4, 1.7), fill="#fff8dc", op=0.75)
    # the linkage: a lever up from the stack to the pivot, the level pen arm across to the drum, the nib on the trace
    kit2.rod(ic, f"M{sx} 104V82", core=5, rim=1.6, dark="#3b2606", body="#d6a54a", light="#fff0bd")
    kit2.rod(ic, f"M{sx} 82H134", core=4, rim=1.5, body="#c3c8ce", light="#ffffff")
    ic.solid(poly([(134, 76), (148, 78), (148, 86), (134, 88), (126, 96)]), ic.lin([(0, "#9a5ad0"), (1, "#4a1a70")], 126, 76, 148, 96),
             "#2a0a40", 1.0)
    ic.solid(circle(sx, 82, 7), ic.rad([(0, "#fff6d0"), (1, "#6e4a10")], sx - 2, 80, 8), "#3b2606", 1.0)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(150, 222, 78, 8, 0.5)
    # binaural: two metal tubes from the ear tips curving down to a yoke
    tube_c = "#7a1a2a"
    for side in (-1, 1):
        ex = 92 + side * 40
        d = f"M{ex} 34C{ex - side * 6} 60 {92 + side * 30} 92 {92 + side * 6} 116"
        kit2.rod(ic, d, core=4.4, rim=1.5, dark="#1d1f22", body="#b4bbc3", light="#fbfcfd")
        # ear tips, black rubber, angled forward
        ic.solid(f"M{ex - 9} 30C{ex - 9} 20 {ex + 9} 20 {ex + 9} 30C{ex + 9} 38 {ex - 9} 38 {ex - 9} 30Z",
                 ic.rad([(0, "#6a6d73"), (0.5, "#2a2c30"), (1, "#0a0a0b")], ex - 3, 25, 12), "#000", 1)
        ic.path(f"M{ex - 6} 26.4C{ex - 4} 22.6 {ex + 2} 22.2 {ex + 4} 24C{ex + 1} 23.8 {ex - 3} 24.6 {ex - 6} 26.4Z", fill="#fff", op=0.5)
    # the spring bar across, and the yoke where the tubes join the rubber tubing
    kit2.rod(ic, "M60 66C80 74 104 74 124 66", core=4, rim=1.5, dark="#1d1f22", body="#c3c8ce", light="#fbfcfd")
    # rubber tubing: from the yoke down and round in a loop to the chest piece
    tube = "M92 118C92 150 72 168 70 186C68 206 96 214 120 204C150 192 150 160 172 150C188 142 196 150 196 158"
    ic.path(tube, stroke="#2a0509", sw=12.4, extra=' stroke-linecap="round" stroke-linejoin="round"')
    ic.path(tube, stroke=tube_c, sw=10, extra=' stroke-linecap="round" stroke-linejoin="round"')
    ic.path(tube, stroke="#e06a7e", sw=3, op=0.5, extra=' stroke-linecap="round" transform="translate(-2 -2.6)"')
    ic.solid(rrect(84, 108, 16, 16, 4), ic.lin([(0, "#fbfcfd"), (1, "#6c737b")], 84, 0, 100, 0), "#1d1f22", 1)
    # chest piece: a chrome bell with a stem, the diaphragm facing us
    cx, cy, r = 196, 186, 30
    ic.solid(rrect(190, 148, 12, 16, 3), ic.lin([(0, "#fbfcfd"), (1, "#6c737b")], 190, 0, 202, 0), "#1d1f22", 1)
    ic.path(circle(cx + 2, cy + 4, r), fill="#000", op=0.3)
    # chrome bell: one dark rim, one lit band (kit2.round_rim), the diaphragm, one filled highlight (guide Q2)
    face = kit2.round_rim(ic, cx, cy, r, band=8, lit="#ffffff", mid="#c9ced3", shade_="#6f767e")
    ic.path(circle(cx, cy, face), fill=ic.rad([(0, "#5d6168"), (0.75, "#2a2c30"), (1, "#121315")], cx - 6, cy - 8, face))
    ic.path(circle(cx, cy, face - 9), fill=ic.rad([(0, "#62666d"), (1, "#33363b")], cx - 5, cy - 6, face - 9))
    kit2.crescent(ic, cx, cy, face - 2, 3.5, 190, 260, "#ffffff", 0.45)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
