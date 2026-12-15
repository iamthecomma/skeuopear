"""Network card / wired network: three different objects.
a  Network cable — a coil of blue patch cable ending in a clear plug: gold contacts, the latch, the strain-relief boot.
b  Network card — a blue circuit board with one big port on its bracket, green and amber lamps lit, a controller chip.
   (round 2, SKEUOPEAR SR2, 2026-12-01: big steel jack box through the bracket, QFP chip with pins, magnetics, crystal, caps, EEPROM, filled traces, key notch, vent slots)
c  Network switch — a graphite box with a row of eight ports, a cable plugged into two of them, lamps blinking above each.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, shade, f
from .shapes import ellipse
from .devkit import screw, lamp
from .kit2 import level_line

TITLES = {"a": "Network cable", "b": "Network card", "c": "Network switch"}
BLUE = "#2a6ad0"
PCB = "#1e4a8a"


def port(ic: Icon, x, y, w=30, h=26, shell="#c9ccd1"):
    """An RJ45 socket seen head-on: steel shield, black opening with its key slot and gold pins."""
    ic.solid(rrect(x, y, w, h, 2), ic.lin([(0, "#f4f5f7"), (1, "#8f949b")], 0, y, 0, y + h), "#1d1f22", 1)
    ic.path(f"M{f(x + 4)} {f(y + 4)}H{f(x + w - 4)}V{f(y + h - 8)}H{f(x + w / 2 + 5)}V{f(y + h - 4)}H{f(x + w / 2 - 5)}V{f(y + h - 8)}H{f(x + 4)}Z", fill="#0b0c0e")
    for k in range(8):
        ic.path(rrect(x + 6 + k * (w - 12) / 8, y + 5, (w - 12) / 8 - 1, 4, 0.5), fill="#e0b44a")


def plug(ic: Icon, cx, y, w, cable=BLUE):
    """An RJ45 plug pointing up: clear shell with gold contacts, the latch on its back, a boot in the cable's colour."""
    ic.solid(rrect(cx - w / 2, y, w, w * 1.05, 3), ic.lin([(0, "#e8f0f6"), (0.5, "#c8d8e4"), (1, "#9ab0c0")], cx - w / 2, 0, cx + w / 2, 0), "#3a4a58", 1.1)
    for k in range(8):
        ic.path(rrect(cx - w / 2 + 3 + k * (w - 6) / 8, y + 2, (w - 6) / 8 - 1.2, w * 0.3, 0.6), fill="#e0b44a")
    for k, c in enumerate(("#f2a83a", "#3fbf5a", "#3b8ed8", "#8a5a34")):
        ic.path(rrect(cx - w / 2 + 4 + k * (w - 8) / 4, y + w * 0.45, (w - 8) / 4 - 1.4, w * 0.5, 1), fill=c)
    ic.solid(rrect(cx - w / 2 - 2, y + w * 1.0, w + 4, w * 0.8, 6), ic.lin([(0, shade(cable, 0.35)), (1, shade(cable, -0.35))], cx - w / 2, 0, cx + w / 2, 0), "#06183a", 1.1)


def a() -> str:
    ic = Icon()
    ic.contact(128, 226, 104, 8, 0.55)
    # coil of cable: loops drawn back to front
    for k in range(4):
        rx, ry = 82 - k * 3, 40 - k * 2
        cy = 168 - k * 8
        ic.path(ellipse(116, cy, rx, ry), stroke="#06183a", sw=11)
        ic.path(ellipse(116, cy, rx, ry), stroke=ic.lin([(0, shade(BLUE, 0.4)), (1, shade(BLUE, -0.3))], 0, cy - ry, 0, cy + ry), sw=8)
        ic.path(f"M{116 - rx * 0.7} {cy - ry * 0.7}A{rx} {ry} 0 0 1 {116 + rx * 0.2} {cy - ry}", stroke="#fff", sw=1.6, op=0.45)
    # the free end rising to a plug
    ic.path("M196 160C214 120 196 90 196 70", stroke="#06183a", sw=11)
    ic.path("M196 160C214 120 196 90 196 70", stroke=BLUE, sw=8)
    plug(ic, 196, 18, 40)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(136, 226, 108, 7, 0.55)
    X, Y, W, H = 52, 50, 190, 142
    # the board: blue solder mask, one rim, a lit top edge; gold fingers with the key notch
    for i in range(22):
        if i == 7:
            continue
        fx = X + 34 + i * 6.6
        ic.solid(rrect(fx, Y + H - 2, 4.6, 16, 1), ic.lin([(0, "#ffe9a0"), (0.5, "#e0b44a"), (1, "#9c7420")], fx, 0, fx + 4.6, 0), "#5a4210", 0.6)
    ic.solid(rrect(X, Y, W, H, 4), ic.lin([(0, shade(PCB, 0.25)), (1, shade(PCB, -0.3))], 0, Y, 0, Y + H), "#06142a", 1.2)
    level_line(ic, X + 4, Y + 2, X + W - 4, Y + 2, "#8ab0e8", 1.0)
    # traces: level/plumb filled runs, opaque, from the fingers up to the chip
    tr = shade(PCB, 0.22)
    for i in range(7):
        x = X + 92 + i * 9
        ic.path(rrect(x, Y + 108, 2.4, H - 110, 1.2), fill=tr)
    for i in range(4):
        ic.path(rrect(X + 60, Y + 32 + i * 9, 34, 2.4, 1.2), fill=tr)
    # mounting hole: tinned ring, a hole
    ic.path(circle(X + W - 14, Y + 16, 7), fill="#c9ccd1")
    ic.path(circle(X + W - 14, Y + 16, 3.6), fill="#0b0c0e")
    # the controller chip: black QFP, pins on all sides, pin-1 dot, printed lines
    CX, CY, CS = X + 108, Y + 30, 58
    for k in range(9):
        o = 8 + k * 5.4
        for (px, py, pw, ph) in ((CX + o, CY - 5, 2.4, 6), (CX + o, CY + CS - 1, 2.4, 6), (CX - 5, CY + o, 6, 2.4), (CX + CS - 1, CY + o, 6, 2.4)):
            ic.path(rrect(px, py, pw, ph, 0.6), fill="#d9dce0")
    ic.solid(rrect(CX, CY, CS, CS, 3), ic.lin([(0, "#3a3d42"), (1, "#121315")], CX, CY, CX + CS, CY + CS), "#000000", 1)
    ic.path(circle(CX + 9, CY + 9, 3.2), fill="#2a2c30")
    for k, w_ in enumerate((34, 26, 30)):
        ic.path(rrect(CX + 12, CY + 22 + k * 7, w_, 2.6, 1.3), fill="#8a8f96")
    # magnetics module, crystal, two electrolytic caps, a row of SMD caps, the EEPROM
    ic.solid(rrect(X + 56, Y + 74, 40, 26, 2), ic.lin([(0, "#3a3d42"), (1, "#121315")], 0, Y + 74, 0, Y + 100), "#000000", 0.9)
    for k in range(6):
        ic.path(rrect(X + 59 + k * 6, Y + 100, 2.4, 4, 0.6), fill="#d9dce0")
    ic.path(rrect(X + 62, Y + 84, 26, 2.6, 1.3), fill="#8a8f96")
    ic.solid(rrect(X + 176, Y + 46, 10, 24, 5), ic.lin([(0, "#f4f5f7"), (0.4, "#c9ccd1"), (1, "#7b8087")], X + 176, 0, X + 186, 0), "#1d1f22", 0.8)
    for (ex, ey) in ((X + 160, Y + 104), (X + 180, Y + 104)):
        ic.path(circle(ex, ey, 8.6), fill="#1d1f22")
        ic.path(circle(ex, ey, 7.4), fill=ic.lin([(0, "#f4f5f7"), (1, "#8f949b")], ex - 6, ey - 6, ex + 6, ey + 6))
        ic.path(rrect(ex - 5, ey - 1, 10, 2, 1), fill="#7b8087")
        ic.path(rrect(ex - 1, ey - 5, 2, 10, 1), fill="#7b8087")
    for k in range(5):
        ic.solid(rrect(X + 62 + k * 9, Y + 116, 6, 10, 1), ic.lin([(0, "#d9b48a"), (1, "#8a6440")], 0, 0, 1, 0), "#3a2410", 0.5)
    ic.solid(rrect(X + 120, Y + 98, 22, 14, 1.5), "#16171a", "#000000", 0.8)
    for k in range(4):
        ic.path(rrect(X + 122 + k * 5, Y + 112, 2.4, 3.6, 0.6), fill="#d9dce0")
    # the jack: a big steel box on the board's edge, pushed through the bracket, its two lamps lit
    ic.solid(rrect(X - 4, Y + 18, 46, 50, 3), ic.lin([(0, "#f4f5f7"), (0.5, "#c9ccd1"), (1, "#8f949b")], 0, Y + 18, 0, Y + 68), "#1d1f22", 1.1)
    for k in range(3):
        ic.path(rrect(X + 8 + k * 9, Y + 26, 4, 34, 2), fill="#aeb4bb")
    lamp(ic, X + 34, Y + 26, 3.2, "#5fe07a")
    lamp(ic, X + 34, Y + 58, 3.2, "#f2c14a")
    # bracket (edge-on), its screw tab
    BX = 26
    ic.solid(poly([(BX, 30), (BX + 30, 30), (BX + 30, 38), (BX + 26, 38), (BX + 26, 208), (BX + 14, 218), (BX + 4, 218), (BX + 4, 38), (BX, 38)]),
             ic.lin([(0, "#8f949b"), (0.35, "#eef0f2"), (0.7, "#c3c7cc"), (1, "#7b8087")], BX, 0, BX + 26, 0), "#25272b", 1.2)
    screw(ic, BX + 17, 34, 3.2)
    for k in range(4):
        ic.path(rrect(BX + 9, 130 + k * 14, 12, 6, 3), fill="#3a3d42")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 200, 122, 7, 0.55)
    X, Y, W, H = 6, 88, 244, 100
    ic.solid(poly([(X + 12, Y - 24), (X + W - 12, Y - 24), (X + W, Y), (X, Y)]), ic.lin([(0, "#4a4d52"), (1, "#2a2c30")], 0, Y - 24, 0, Y), "#000", 1.2)
    ic.solid(rrect(X, Y, W, H, 6), ic.lin([(0, "#4a4d52"), (0.5, "#2a2c30"), (1, "#121315")], 0, Y, 0, Y + H), "#000", 1.4)
    ic.path(f"M{X + 6} {Y + 1.4}H{X + W - 6}", stroke="#8a8f96", sw=1.1)
    for k in range(8):
        x = X + 16 + k * 28
        port(ic, x, Y + 46, 24, 22)
        lamp(ic, x + 6, Y + 32, 2.4, "#5fe07a" if k in (1, 2, 5) else "#2a3a2a")
        lamp(ic, x + 18, Y + 32, 2.4, "#f2c14a" if k in (2,) else "#3a3220")
    # two cables plugged in, leaving downward
    for x, col in ((X + 44, BLUE), (X + 72, "#e2a22a")):
        ic.path(f"M{x + 12} {Y + 80}C{x + 12} {Y + 110} {x + 30} 236 {x + 40} 250", stroke="#000", sw=10)
        ic.path(f"M{x + 12} {Y + 80}C{x + 12} {Y + 110} {x + 30} 236 {x + 40} 250", stroke=col, sw=7)
        ic.solid(rrect(x + 2, Y + 50, 20, 32, 3), ic.lin([(0, shade(col, 0.4)), (1, shade(col, -0.3))], x, 0, x + 22, 0), "#000", 1)
    ic.path(rrect(X + W - 50, Y + 12, 34, 8, 4), fill="#16171a")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
