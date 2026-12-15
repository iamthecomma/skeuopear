"""Hard disk: three different objects.
a  Bare drive — a 3.5" drive seen from above: cast-aluminium lid with the platter dome pressed into it, a printed label with
   a blue band and a barcode, and the black connector sticking out at the bottom.
b  Open drive — the lid taken off: a mirror platter on its spindle, the actuator arm reaching over it with its amber flex
   cable, the dark magnet block in the corner of the cast base.
c  Hot-swap caddy — the drive mounted in a tangerine-anodised server tray, with rails, a honeycomb front and a release lever.
"""
from __future__ import annotations
from .kit import Icon, rrect, inset, circle, ring, polar, poly, shade, f
from .devkit import screw, label_lines, barcode, lamp
from .kit2 import crescent

TITLES = {"a": "Bare drive", "b": "Open drive", "c": "Hot-swap caddy"}


def bare_drive(ic: Icon, X, Y, W, H, label="#3b6fd8", art=None, clean=False):
    """The drive of design a, also used by drive-harddisk-system (with its own label art).
    clean=True (SKEUOPEAR SR2, for new drawings only; approved ones keep the default): the platter's edge arcs are filled
    crescents instead of 1.6 strokes (Q2/Q4), the lid's inner white hairline is dropped (Q1)."""
    cx = X + W / 2
    # connector: black shell, gold pins, sticking out below the body
    ic.solid(rrect(cx - 46, Y + H - 6, 92, 16, 2), ic.lin([(0, "#3a3d42"), (1, "#121315")], 0, Y + H, 0, Y + H + 10), "#08090a", 1.2)
    for i in range(15):
        ic.path(rrect(cx - 40 + i * 5.4, Y + H + 2, 2.6, 6, 0.6), fill="#d9a53a")
    # cast base: darker metal with mounting holes along both sides
    ic.solid(rrect(X, Y, W, H, 9), ic.lin([(0, "#b9bec5"), (1, "#7d838b")], X, 0, X + W, 0), "#24272b", 1.4)
    for hy in (Y + 30, Y + H / 2, Y + H - 30):
        for hx in (X + 4.5, X + W - 4.5):
            ic.path(circle(hx, hy, 2.6), fill="#33373c")
    # lid
    LX, LY, LW, LH = X + 10, Y + 6, W - 20, H - 14
    ic.solid(rrect(LX, LY, LW, LH, 7), ic.lin([(0, "#f5f6f8"), (0.5, "#dde0e4"), (1, "#bfc4ca")], 0, LY, 0, LY + LH), "#5d6269", 0.9)
    if not clean:
        ic.path(inset(LX, LY, LW, LH, 7, 1.1), stroke="#fff", sw=1.2, op=0.8)
    # the platter dome pressed into the lid: shadow arc on the upper left, light on the lower right
    pcx, pcy, pr = cx - 4, LY + 64, 54
    ic.path(circle(pcx, pcy, pr), fill=ic.lin([(0, "#cfd3d8"), (1, "#eef0f2")], 0, pcy - pr, 0, pcy + pr))
    if clean:
        crescent(ic, pcx, pcy, pr, 3.4, 150, 300, "#7d838b", 0.9)
        crescent(ic, pcx, pcy, pr, 3.4, 330, 480, "#ffffff", 0.95)
    else:
        a0, a1 = polar(pcx, pcy, pr, 160), polar(pcx, pcy, pr, 290)
        ic.path(f"M{f(a0[0])} {f(a0[1])}A{pr} {pr} 0 0 1 {f(a1[0])} {f(a1[1])}", stroke="#8c9198", sw=1.6, extra=' stroke-linecap="round"')
        b0, b1 = polar(pcx, pcy, pr, 340), polar(pcx, pcy, pr, 110)
        ic.path(f"M{f(b0[0])} {f(b0[1])}A{pr} {pr} 0 0 1 {f(b1[0])} {f(b1[1])}", stroke="#fff", sw=1.6, extra=' stroke-linecap="round"')
    # spindle: a raised cap held by six screws
    ic.path(circle(pcx, pcy, 15), fill="#3a3d42")
    ic.path(circle(pcx, pcy, 14), fill=ic.rad([(0, "#fdfdfe"), (0.7, "#c7cbd0"), (1, "#8d939a")], pcx - 5, pcy - 5, 18))
    for k in range(6):
        sx, sy = polar(pcx, pcy, 9, k * 60 - 90)
        ic.path(circle(sx, sy, 1.9), fill="#4a4e54")
    # lid screws in the corners
    for sx, sy in ((LX + 8, LY + 8), (LX + LW - 8, LY + 8), (LX + 8, LY + LH - 8), (LX + LW - 8, LY + LH - 8), (LX + LW - 10, pcy)):
        screw(ic, sx, sy, 3.4)
    # the label: white paper, a coloured band, printed lines and a barcode
    lx, ly, lw, lh = LX + 12, LY + 126, LW - 24, LH - 142
    ic.solid(rrect(lx, ly, lw, lh, 3), ic.lin([(0, "#ffffff"), (1, "#e8e6df")], 0, ly, 0, ly + lh), "#7a7c80", 0.7)
    ic.path(f"M{f(lx + 3)} {f(ly)}H{f(lx + lw - 3)}A3 3 0 0 1 {f(lx + lw)} {f(ly + 3)}V{f(ly + 14)}H{f(lx)}V{f(ly + 3)}A3 3 0 0 1 {f(lx + 3)} {f(ly)}Z",
            fill=ic.lin([(0, shade(label, 0.15)), (1, shade(label, -0.15))], 0, ly, 0, ly + 14))
    label_lines(ic, lx + 6, ly + 5, [34], 0, 3.4, "#fff")
    label_lines(ic, lx + 8, ly + 22, [lw - 40, lw - 56, lw - 48], 7, 2.6, "#4a4c52")
    barcode(ic, lx + 8, ly + lh - 18, lw * 0.55, 11)
    if art:                      # the label's own picture, right of the text (about 24 units tall)
        art(ic, lx + lw - 17, ly + 14 + (lh - 14) / 2)
    else:
        ic.path(rrect(lx + lw - 28, ly + lh - 19, 20, 12, 1.5), fill=shade(label, 0.55))


def a() -> str:
    ic = Icon()
    ic.contact(128, 226, 82, 7, 0.55)
    bare_drive(ic, 58, 16, 140, 196)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 214, 108, 8, 0.55)
    X, Y, W, H = 22, 52, 212, 154
    # cast base: graphite aluminium, a raised wall all round and screw holes for the lid
    ic.solid(rrect(X, Y, W, H, 10), ic.lin([(0, "#9aa0a7"), (1, "#5c6168")], 0, Y, 0, Y + H), "#1d1f22", 1.4)
    ic.path(inset(X, Y, W, H, 10, 1.1), stroke="#d9dce0", sw=1.2)
    for k in range(8):
        hx = X + 18 + k * (W - 36) / 7
        for hy in (Y + 4.5, Y + H - 4.5):
            ic.path(circle(hx, hy, 1.8), fill="#2e3135")
    # the cavity: darker, shaded from the wall at the top
    CX, CY, CW, CH = X + 9, Y + 9, W - 18, H - 18
    ic.path(rrect(CX, CY, CW, CH, 6), fill=ic.lin([(0, "#3c4046"), (0.2, "#5b6067"), (1, "#6d7279")], 0, CY, 0, CY + CH))
    ic.path(rrect(CX, CY, CW, CH, 6), stroke="#24272b", sw=1.2)
    # magnet block in the lower right corner (under the arm's pivot)
    ic.solid("M168 150C168 140 176 134 186 134H214C219 134 222 137 222 142V182C222 187 219 190 214 190H180C173 190 168 185 168 178Z",
             ic.lin([(0, "#4a4d52"), (1, "#1f2124")], 0, 134, 0, 190), "#0e0f11", 1)
    ic.path("M174 140C178 137 182 136 188 136H212", stroke="#9aa0a7", sw=1.2, op=0.9, extra=' stroke-linecap="round"')
    screw(ic, 214, 182, 3.2)
    # platter: mirror, with the arm's reflection band and a bright crescent
    pcx, pcy, pr = 96, 129, 64
    ic.path(circle(pcx, pcy, pr + 1.4), fill="#1f2125")
    ic.path(circle(pcx, pcy, pr), fill=ic.rad([(0, "#f8f9fb"), (0.35, "#c6ccd3"), (0.7, "#8e959e"), (0.92, "#d9dde2"), (1, "#a2a8b0")], pcx, pcy, pr))
    ic.path(f"M{pcx - pr + 10} {pcy - 22}A{pr - 6} {pr - 6} 0 0 1 {pcx - 18} {pcy - pr + 8}", stroke="#fff", sw=6, op=0.55, extra=' stroke-linecap="round"')
    ic.path(f"M{pcx + 30} {pcy + pr - 14}A{pr - 6} {pr - 6} 0 0 0 {pcx + pr - 12} {pcy + 28}", stroke="#fff", sw=3, op=0.4, extra=' stroke-linecap="round"')
    for rr in (pr - 4, pr - 20, pr - 34):
        ic.path(circle(pcx, pcy, rr), stroke="#7b828b", sw=0.6, op=0.35)
    # spindle clamp with six screws
    ic.path(circle(pcx, pcy, 17), fill="#2a2c30")
    ic.path(circle(pcx, pcy, 16), fill=ic.rad([(0, "#fbfbfc"), (0.7, "#bfc4ca"), (1, "#80868e")], pcx - 5, pcy - 5, 20))
    for k in range(6):
        sx, sy = polar(pcx, pcy, 10, k * 60 - 90)
        ic.path(circle(sx, sy, 2), fill="#43474d")
    ic.path(circle(pcx, pcy, 3.6), fill="#5a5f66")
    # amber flex cable from the arm to the board connector at the right wall
    ic.path("M196 154C204 140 206 120 212 104", stroke="#5a3307", sw=7.4, extra=' stroke-linecap="round"')
    ic.path("M196 154C204 140 206 120 212 104", stroke="#e09a2a", sw=5, extra=' stroke-linecap="round"')
    ic.path(rrect(206, 92, 14, 14, 2), fill="#26282c")
    # actuator arm: tapers from the pivot to the head resting over the platter
    px, py = 194, 160
    arm = poly([(px - 6, py - 12), (128, 88), (122, 82), (116, 88), (px - 14, py + 4)])
    ic.solid(arm, ic.lin([(0, "#f2f3f5"), (0.5, "#bcc1c7"), (1, "#7c828a")], 120, 80, 196, 160), "#25282c", 1.1)
    ic.path("M187 147L123 84", stroke="#fff", sw=1.1, op=0.8, extra=' stroke-linecap="round"')
    ic.solid(rrect(113, 78, 12, 9, 1.5), "#3b3e44", "#111214", 0.9)
    ic.path(circle(px, py, 15), fill="#1c1e21")
    ic.path(circle(px, py, 13.6), fill=ic.rad([(0, "#f0f1f3"), (0.7, "#a3a9b0"), (1, "#5f646b")], px - 4, py - 4, 17))
    ic.path(circle(px, py, 4.5), fill="#33363b")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 224, 96, 8, 0.55)
    orange = "#ec7a1c"
    TX, TY, TW, TH = 52, 18, 152, 172
    # tray: anodised orange, rails along both sides with notches
    ic.solid(rrect(TX, TY, TW, TH, 6), ic.lin([(0, shade(orange, 0.25)), (0.5, orange), (1, shade(orange, -0.3))], TX, 0, TX + TW, 0), "#4a2205", 1.3)
    ic.path(inset(TX, TY, TW, TH, 6, 1.1), stroke=shade(orange, 0.55), sw=1.1)
    for rx in (TX + 3, TX + TW - 9):
        ic.path(rrect(rx, TY + 8, 6, TH - 16, 2), fill=shade(orange, -0.35))
        for k in range(6):
            ic.path(rrect(rx + 1.4, TY + 16 + k * 24, 3.2, 10, 1.2), fill="#3a1a04")
    # the drive in the tray: black lid, screws, a small label
    DX, DY, DW, DH = TX + 16, TY + 8, TW - 32, TH - 16
    ic.solid(rrect(DX, DY, DW, DH, 5), ic.lin([(0, "#4c5057"), (0.5, "#2d3035"), (1, "#1a1c1f")], 0, DY, 0, DY + DH), "#0b0c0d", 1.1)
    ic.path(inset(DX, DY, DW, DH, 5, 1.1), stroke="#7b8088", sw=1)
    pcx, pcy = DX + DW / 2, DY + 52
    ic.path(circle(pcx, pcy, 40), stroke="#5c6168", sw=1.4)
    ic.path(circle(pcx, pcy, 40), stroke="#121315", sw=1, extra=' transform="translate(0.8 1)"')
    ic.path(circle(pcx, pcy, 10), fill=ic.rad([(0, "#9aa0a7"), (1, "#3a3d42")], pcx - 3, pcy - 3, 12))
    ic.path(rrect(DX + 14, DY + 104, DW - 28, 36, 2), fill="#ecebe6")
    ic.path(rrect(DX + 14, DY + 104, DW - 28, 8, 2), fill=orange)
    label_lines(ic, DX + 20, DY + 117, [DW - 50, DW - 64, DW - 58], 6, 2.4, "#55575c")
    for sx, sy in ((DX + 7, DY + 7), (DX + DW - 7, DY + 7)):
        screw(ic, sx, sy, 3)
    # front bezel: wider than the tray, graphite, honeycomb vents, the lever and a lamp
    BX, BY, BW, BH = 38, 182, 180, 34
    ic.solid(rrect(BX, BY, BW, BH, 6), ic.lin([(0, "#5a5f66"), (0.45, "#34373c"), (1, "#1c1e21")], 0, BY, 0, BY + BH), "#0a0b0c", 1.3)
    ic.path(f"M{BX + 6} {BY + 1.6}H{BX + BW - 6}", stroke="#a6abb2", sw=1.2, extra=' stroke-linecap="round"')
    hexes = ""
    for row in range(3):
        for col in range(7):
            hx, hy = BX + 14 + col * 8.4 + (4.2 if row % 2 else 0), BY + 9 + row * 7.6
            pts = [polar(hx, hy, 3.4, 30 + k * 60) for k in range(6)]
            hexes += poly(pts)
    ic.path(hexes, fill="#0d0e10")
    # lever: orange bar with a grip, latched across the right part of the bezel
    ic.solid(rrect(BX + 84, BY + 8, 80, 18, 6), ic.lin([(0, shade(orange, 0.4)), (1, shade(orange, -0.25))], 0, BY + 8, 0, BY + 26), "#4a2205", 1.1)
    for k in range(5):
        ic.path(rrect(BX + 132 + k * 5.6, BY + 12, 2.4, 10, 1.2), fill=shade(orange, -0.4))
    ic.path(f"M{BX + 90} {BY + 10.5}H{BX + 126}", stroke="#fff", sw=1.2, op=0.7, extra=' stroke-linecap="round"')
    lamp(ic, BX + 100, BY + 17, 3.2, "#5fe07a")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
