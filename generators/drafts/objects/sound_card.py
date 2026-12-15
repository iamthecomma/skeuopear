"""Sound card: three different objects.
a  Expansion card — a green circuit board with gold edge fingers, its steel bracket carrying three coloured jacks, a codec chip and capacitors.
b  Audio interface — an oxblood desktop box: two combo inputs with their three-pin centres, a big silver dial, green-to-red level lights.
c  Stereo amplifier — a champagne amp in walnut cheeks: two lit amber VU meters with needles, knobs and a power switch below.
"""
from __future__ import annotations
from .kit import Icon, rrect, inset, circle, ring, poly, shade, f
from .devkit import screw, lamp
from .shapes import ellipse

TITLES = {"a": "Expansion card", "b": "Audio interface", "c": "Stereo amplifier"}
PCB = "#2f7a3e"
OX = "#7a2430"
WALNUT = "#6e4126"


def jack(ic: Icon, cx, cy, r, colour):
    """A 3.5 mm jack seen head-on: coloured collar, black hole."""
    ic.path(circle(cx, cy, r + 1.2), fill="#1a1b1e")
    ic.path(circle(cx, cy, r), fill=ic.rad([(0, shade(colour, 0.5)), (0.7, colour), (1, shade(colour, -0.4))], cx - r * 0.3, cy - r * 0.4, r * 1.3))
    ic.path(circle(cx, cy, r * 0.46), fill="#08090a")
    ic.path(f"M{f(cx - r * 0.6)} {f(cy - r * 0.55)}A{f(r * 0.8)} {f(r * 0.8)} 0 0 1 {f(cx + r * 0.2)} {f(cy - r * 0.8)}", stroke="#fff", sw=1, op=0.7)


def a() -> str:
    ic = Icon()
    ic.contact(136, 222, 108, 7, 0.55)
    # board: green PCB, a notch in the edge connector, gold fingers below
    X, Y, W, H = 52, 46, 188, 140
    ic.solid(rrect(X, Y, W, H, 4), ic.lin([(0, shade(PCB, 0.15)), (1, shade(PCB, -0.25))], 0, Y, 0, Y + H), "#0d2411", 1.3)
    ic.path(f"M{X + 4} {Y + 1.4}H{X + W - 4}", stroke="#8fd29a", sw=1, op=0.8)
    for i in range(22):
        fx = X + 34 + i * 6.2
        if 124 < fx < 136:
            continue
        ic.solid(rrect(fx, Y + H - 2, 4.2, 16, 1), ic.lin([(0, "#ffe9a0"), (0.5, "#e0b44a"), (1, "#9c7420")], fx, 0, fx + 4.2, 0), "#5a4210", 0.6)
    # copper traces: thin runs from the fingers up to the chip (opaque, a shade lighter than the board)
    tr = shade(PCB, 0.28)
    for i in range(7):
        x0 = X + 40 + i * 12
        ic.path(f"M{x0} {Y + H - 4}V{Y + H - 24 - i * 2}L{x0 + 20} {Y + H - 44 - i * 2}H{X + 118}", stroke=tr, sw=1.3)
    # codec chip: black square package with pins on four sides
    CX, CY, S = X + 128, Y + 44, 46
    for k in range(8):
        o = 6 + k * 4.6
        for (px, py, w, h) in ((CX + o, CY - 4, 2.2, 5), (CX + o, CY + S - 1, 2.2, 5), (CX - 4, CY + o, 5, 2.2), (CX + S - 1, CY + o, 5, 2.2)):
            ic.path(rrect(px, py, w, h, 0.5), fill="#c9ccd1")
    ic.solid(rrect(CX, CY, S, S, 3), ic.lin([(0, "#3a3d42"), (1, "#121315")], CX, CY, CX + S, CY + S), "#000", 1)
    ic.path(circle(CX + 8, CY + 8, 2.6), fill="#2a2c30")
    ic.path(rrect(CX + 12, CY + 24, 22, 3, 1.5), fill="#6a6f76")
    ic.path(rrect(CX + 12, CY + 31, 14, 3, 1.5), fill="#6a6f76")
    # capacitors: little cans seen from above, a cross pressed in the top
    for cx, cy, r, col in ((X + 92, Y + 28, 11, "#3b5fb8"), (X + 116, Y + 28, 8, "#3b5fb8"), (X + 104, Y + 70, 9, "#232428")):
        ic.solid(circle(cx, cy, r), ic.rad([(0, shade(col, 0.5)), (1, shade(col, -0.3))], cx - r * 0.4, cy - r * 0.4, r * 1.4), "#0b0c0e", 1)
        ic.path(circle(cx, cy, r * 0.7), fill="#d9dce0")
        ic.path(f"M{f(cx - r * 0.5)} {f(cy)}H{f(cx + r * 0.5)}M{f(cx)} {f(cy - r * 0.5)}V{f(cy + r * 0.5)}", stroke="#7b8087", sw=1.2)
    for i in range(3):
        ic.solid(rrect(X + 150 + i * 10, Y + 104, 6, 14, 1), "#c9a046", "#3a2a08", 0.7)
    # bracket: a tall steel strip on the left with its foot and top tab
    BX = 26
    ic.solid(poly([(BX, 26), (BX + 30, 26), (BX + 30, 34), (BX + 26, 34), (BX + 26, 204), (BX + 14, 214), (BX + 4, 214), (BX + 4, 34), (BX, 34)]),
             ic.lin([(0, "#8f949b"), (0.35, "#eef0f2"), (0.7, "#c3c7cc"), (1, "#7b8087")], BX, 0, BX + 26, 0), "#25272b", 1.2)
    ic.path(f"M{BX + 7} 36V206", stroke="#fff", sw=1, op=0.6)
    screw(ic, BX + 17, 30, 3.2)
    for cy, col in ((84, "#8ad13a"), (122, "#f06a9a"), (160, "#4a9be8")):
        jack(ic, BX + 15, cy, 9, col)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 214, 114, 8, 0.6)
    X, Y, W, H = 16, 70, 224, 132
    # top face in perspective, then the oxblood front panel
    ic.solid(poly([(X + 14, Y - 30), (X + W - 14, Y - 30), (X + W, Y), (X, Y)]), ic.lin([(0, "#4a4d52"), (1, "#2a2c30")], 0, Y - 30, 0, Y), "#0b0c0e", 1.2)
    ic.path(f"M{X + 16} {Y - 28.6}H{X + W - 16}", stroke="#8a8f96", sw=1)
    for k in range(9):
        ic.path(rrect(X + 52 + k * 15, Y - 20, 8, 12, 2), fill="#1d1f22")
    ic.solid(rrect(X, Y, W, H, 8), ic.lin([(0, shade(OX, 0.25)), (0.5, OX), (1, shade(OX, -0.4))], 0, Y, 0, Y + H), "#200a0d", 1.4)
    ic.path(f"M{X + 8} {Y + 1.4}H{X + W - 8}", stroke=shade(OX, 0.6), sw=1.1)
    # rubber feet
    for fx in (X + 18, X + W - 42):
        ic.solid(rrect(fx, Y + H - 2, 24, 8, 3), "#1a1b1e", "#000", 0.8)
    # two combo inputs: a dark round socket with the three XLR pins and the slot of the jack in the middle
    for cx in (X + 40, X + 92):
        cy = Y + 50
        ic.path(circle(cx, cy, 22), fill="#120507")
        ic.path(circle(cx, cy, 20.6), fill=ic.lin([(0, "#d9dce0"), (1, "#7b8087")], 0, cy - 21, 0, cy + 21))
        ic.path(circle(cx, cy, 16.5), fill="#1a1b1e")
        ic.path(circle(cx, cy, 7), fill="#c9ccd1")
        ic.path(circle(cx, cy, 4), fill="#08090a")
        for dx, dy in ((-9.5, -6), (9.5, -6), (0, 11)):
            ic.path(circle(cx + dx, cy + dy, 2.2), fill="#08090a")
        # gain knob under each input
        ic.solid(circle(cx, Y + 104, 10), ic.rad([(0, "#5a5f66"), (1, "#121315")], cx - 4, Y + 100, 14), "#000", 1)
        ic.path(f"M{cx} {Y + 104}L{cx - 5} {Y + 96}", stroke="#f2f2ee", sw=1.8, extra=' stroke-linecap="round"')
    # level lights: two columns, green to amber to red
    for col in range(2):
        for k in range(8):
            cx, cy = X + 132 + col * 10, Y + 104 - k * 10
            c = "#5fe07a" if k < 5 else ("#f2c14a" if k < 7 else "#f2574a")
            lit = k < 6 - col
            ic.path(rrect(cx - 3.4, cy - 3.4, 6.8, 6.8, 1.4), fill="#120507")
            ic.path(rrect(cx - 2.4, cy - 2.4, 4.8, 4.8, 1), fill=c if lit else shade(c, -0.7))
    # the big output dial: knurled silver with a lit ring around it
    cx, cy = X + 188, Y + 62
    ic.path(circle(cx, cy, 36), fill="#120507")
    ic.path(ring(cx, cy, 34, 30), fill="#58c8f2", extra=' fill-rule="evenodd"')
    ic.solid(circle(cx, cy, 27), ic.lin([(0, "#f4f5f7"), (0.5, "#b3b8be"), (1, "#6a6f76")], cx - 27, cy - 27, cx + 27, cy + 27), "#1d1f22", 1.2)
    for k in range(36):
        x0, y0 = cx + 27 * __import__("math").cos(k * 0.1745), cy + 27 * __import__("math").sin(k * 0.1745)
        x1, y1 = cx + 24 * __import__("math").cos(k * 0.1745), cy + 24 * __import__("math").sin(k * 0.1745)
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#5a5f66", sw=1)
    ic.path(circle(cx, cy, 20), fill=ic.rad([(0, "#ffffff"), (0.6, "#d9dce0"), (1, "#9aa0a7")], cx - 8, cy - 8, 26))
    ic.path(circle(cx - 9, cy - 10, 3), fill="#3a3d42")
    lamp(ic, X + W - 16, Y + 14, 3, "#5fe07a")
    return ic.svg()


def c() -> str:
    import math
    ic = Icon()
    ic.contact(128, 212, 118, 8, 0.6)
    X, Y, W, H = 10, 64, 236, 136
    # walnut cheeks either side, champagne front between them
    for cx in (X, X + W - 18):
        ic.solid(rrect(cx, Y - 4, 18, H + 8, 4), ic.lin([(0, shade(WALNUT, 0.25)), (0.5, WALNUT), (1, shade(WALNUT, -0.35))], cx, 0, cx + 18, 0), "#2a1608", 1.3)
        for k in range(5):
            ic.path(f"M{cx + 4 + k * 2.6} {Y}C{cx + 6 + k * 2.6} {Y + 40} {cx + 2 + k * 2.6} {Y + 90} {cx + 5 + k * 2.6} {Y + H}", stroke=shade(WALNUT, -0.3 if k % 2 else 0.12), sw=0.8)
    FX, FW = X + 18, W - 36
    ic.solid(rrect(FX, Y, FW, H, 3), ic.lin([(0, "#f2e6c8"), (0.5, "#d8c69c"), (1, "#a9946a")], 0, Y, 0, Y + H), "#3a2e16", 1.3)
    ic.path(f"M{FX + 3} {Y + 1.4}H{FX + FW - 3}", stroke="#fff", sw=1.1, op=0.9)
    # two VU meters: dark bezel, warm lit dial, scale ticks, the red zone, a black needle
    for mx in (FX + 14, FX + FW / 2 + 4):
        mw, mh, my = FW / 2 - 18, 62, Y + 12
        ic.solid(rrect(mx, my, mw, mh, 4), "#1d1f22", "#000", 1.1)
        ic.path(rrect(mx + 4, my + 4, mw - 8, mh - 8, 2), fill=ic.rad([(0, "#fff2c2"), (0.7, "#f6c56a"), (1, "#c9822a")], mx + mw / 2, my + mh, mw * 0.75))
        pcx, pcy, R = mx + mw / 2, my + mh - 6, 40
        for k in range(11):
            a = math.radians(-145 + k * 11)
            x0, y0 = pcx + R * math.cos(a), pcy + R * math.sin(a)
            x1, y1 = pcx + (R - (6 if k % 2 == 0 else 3.5)) * math.cos(a), pcy + (R - (6 if k % 2 == 0 else 3.5)) * math.sin(a)
            ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#c8281e" if k >= 8 else "#2a1a08", sw=1.4)
        a0, a1 = math.radians(-145), math.radians(-35)
        ic.path(f"M{f(pcx + (R + 3) * math.cos(a0))} {f(pcy + (R + 3) * math.sin(a0))}A{R + 3} {R + 3} 0 0 1 {f(pcx + (R + 3) * math.cos(a1))} {f(pcy + (R + 3) * math.sin(a1))}", stroke="#2a1a08", sw=1)
        na = math.radians(-78 if mx < 128 else -66)
        ic.path(f"M{f(pcx)} {f(pcy)}L{f(pcx + (R + 2) * math.cos(na))} {f(pcy + (R + 2) * math.sin(na))}", stroke="#111", sw=1.6, extra=' stroke-linecap="round"')
        ic.path(ellipse(pcx, my + mh - 4, 9, 4), fill="#1d1f22")
        ic.path(rrect(mx + 5, my + 5, mw - 10, 10, 2), fill="#fff", op=0.25)
    # knobs: three on a dark strip, the power toggle and its lamp
    ic.path(rrect(FX + 8, Y + 86, FW - 16, 40, 4), fill="#2a2418")
    for i, kx in enumerate((FX + 36, FX + 84, FX + 132)):
        ky = Y + 106
        ic.solid(circle(kx, ky, 13), ic.lin([(0, "#f4f5f7"), (1, "#8f949b")], 0, ky - 13, 0, ky + 13), "#000", 1.1)
        ic.path(circle(kx, ky, 9.5), fill=ic.rad([(0, "#ffffff"), (1, "#b3b8be")], kx - 3, ky - 4, 12))
        ang = math.radians(-120 + i * 50)
        ic.path(f"M{f(kx)} {f(ky)}L{f(kx + 8 * math.cos(ang))} {f(ky + 8 * math.sin(ang))}", stroke="#2a2c30", sw=1.8, extra=' stroke-linecap="round"')
    ic.solid(rrect(FX + FW - 46, Y + 98, 12, 18, 2), ic.lin([(0, "#e3e6e9"), (1, "#7b8087")], 0, Y + 98, 0, Y + 116), "#000", 1)
    lamp(ic, FX + FW - 18, Y + 107, 3.4, "#f2574a")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
