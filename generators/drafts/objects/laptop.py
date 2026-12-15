"""Laptop: three different objects.
a  Open laptop — an aluminium notebook opened towards you: a landscape on the screen, black keys in perspective, a trackpad.
b  Field laptop — a closed rugged notebook: ribbed charcoal lid, yellow rubber corner guards, a latch and a carry handle.
c  Canvas sleeve — a closed silver notebook sliding out of a stitched khaki canvas sleeve with a woven label.
"""
from __future__ import annotations
from .kit import Icon, rrect, inset, circle, poly, shade, f
from .devkit import screen_picture, label_lines, lamp

TITLES = {"a": "Open laptop", "b": "Field laptop", "c": "Canvas sleeve"}
YELLOW = "#f2b52a"
KHAKI = "#b59a62"


def a() -> str:
    ic = Icon()
    ic.contact(128, 218, 116, 8, 0.6)
    # lid: aluminium back edge, black glass bezel, the picture
    LX, LY, LW, LH = 42, 26, 172, 122
    ic.solid(rrect(LX, LY, LW, LH, 8), ic.lin([(0, "#dfe2e6"), (1, "#9aa0a7")], 0, LY, 0, LY + LH), "#1d1f22", 1.3)
    ic.path(rrect(LX + 3, LY + 3, LW - 6, LH - 4, 6), fill="#0b0c0e")
    screen_picture(ic, LX + 11, LY + 11, LW - 22, LH - 22, 2, "day")
    # base in perspective
    base = poly([(LX, 148), (LX + LW, 148), (240, 206), (16, 206)])
    ic.solid(base, ic.lin([(0, "#c9cdd2"), (0.4, "#eef0f2"), (1, "#d3d6da")], 0, 148, 0, 206), "#1d1f22", 1.3)
    # hinge shadow along the lid's foot
    ic.path(poly([(LX + 2, 148), (LX + LW - 2, 148), (LX + LW, 152), (LX, 152)]), fill="#5a5f66")
    # keyboard: rows of black keys, wider towards the front
    rows, top, bot = 4, 156, 186
    for r in range(rows):
        t0, t1 = r / rows, (r + 1) / rows
        y0, y1 = top + (bot - top) * t0 + 0.8, top + (bot - top) * t1 - 1
        tm = (t0 + t1) / 2
        xl = 56 - (56 - 40) * (tm * (bot - top) + (top - 148)) / 58
        xr = 256 - xl
        n = 13
        kw = (xr - xl) / n
        k = 0
        while k < n:
            span = 6 if (r == 3 and k == 3) else 1
            x0 = xl + k * kw + 0.8
            ic.path(rrect(x0, y0, kw * span - 1.6, y1 - y0, 1.4), fill=ic.lin([(0, "#3a3d42"), (1, "#141517")], 0, y0, 0, y1))
            k += span
    # trackpad and the front lip
    ic.path(poly([(104, 190), (152, 190), (154, 202), (102, 202)]), fill=ic.lin([(0, "#b9bec5"), (1, "#e3e6e9")], 0, 190, 0, 202))
    ic.path(poly([(104, 190), (152, 190), (154, 202), (102, 202)]), stroke="#8d939a", sw=0.8)
    ic.solid(poly([(16, 206), (240, 206), (236, 212), (20, 212)]), ic.lin([(0, "#a9aeb5"), (1, "#6a6f76")], 0, 206, 0, 212), "#1d1f22", 1)
    ic.path(f"M{LX + 6} {LY + 1.5}H{LX + LW - 6}", stroke="#fff", sw=1.1, extra=' stroke-linecap="round"')
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 226, 108, 7, 0.6)
    X, Y, W, H = 22, 26, 212, 160
    # carry handle on the front edge: black rubber grip on two mounts, sticking out below
    for hx in (86, 170):
        ic.solid(rrect(hx - 10, Y + H + 8, 20, 16, 3), ic.lin([(0, "#5a5f66"), (1, "#1f2124")], 0, Y + H + 8, 0, Y + H + 24), "#050506", 1)
    ic.solid(rrect(72, Y + H + 16, 112, 14, 7), ic.lin([(0, "#3a3d42"), (1, "#0d0e10")], 0, Y + H + 16, 0, Y + H + 30), "#000", 1.2)
    for k in range(10):
        ic.path(rrect(88 + k * 8, Y + H + 19, 3, 8, 1.5), fill="#050506")
    # lid: charcoal composite with raised ribs
    ic.solid(rrect(X, Y, W, H, 14), ic.lin([(0, "#5a6058"), (0.5, "#3c413b"), (1, "#24271f")], 0, Y, 0, Y + H), "#050505", 1.4)
    ic.path(inset(X, Y, W, H, 14, 1.2), stroke="#8a9086", sw=1.2)
    for k in range(7):
        ry = Y + 36 + k * 13
        ic.path(rrect(X + 46, ry, W - 92, 6, 3), fill="#1a1c17")
        ic.path(rrect(X + 46, ry - 1.4, W - 92, 6, 3), fill=ic.lin([(0, "#6a7066"), (1, "#3c413b")], 0, ry - 1.4, 0, ry + 4.6))
    # yellow rubber corner guards
    for cx, cy, sx, sy in ((X, Y, 1, 1), (X + W, Y, -1, 1), (X, Y + H, 1, -1), (X + W, Y + H, -1, -1)):
        d = (f"M{cx} {cy + sy * 40}V{cy + sy * 14}A14 14 0 0 {1 if sx * sy > 0 else 0} {cx + sx * 14} {cy}H{cx + sx * 40}"
             f"V{cy + sy * 12}H{cx + sx * 20}A8 8 0 0 {0 if sx * sy > 0 else 1} {cx + sx * 12} {cy + sy * 20}V{cy + sy * 40}Z")
        ic.solid(d, ic.lin([(0, shade(YELLOW, 0.4)), (1, shade(YELLOW, -0.3))], 0, Y, 0, Y + H), "#4a3205", 1.2)
    # the front edge: lid and base halves seen edge-on under the lid, the seam between them, the latch across it
    ic.solid(rrect(X + 30, Y + H - 4, W - 60, 22, 4), ic.lin([(0, "#3c413b"), (0.5, "#24271f"), (1, "#111310")], 0, Y + H - 4, 0, Y + H + 18), "#000", 1.2)
    ic.path(f"M{X + 32} {Y + H + 7}H{X + W - 32}", stroke="#050505", sw=1.6)
    ic.path(f"M{X + 32} {Y + H + 8.6}H{X + W - 32}", stroke="#6a7066", sw=0.9)
    ic.solid(rrect(112, Y + H, 32, 14, 3), ic.lin([(0, "#e3e6e9"), (1, "#7b8087")], 0, Y + H, 0, Y + H + 14), "#1d1f22", 1)
    lamp(ic, X + W - 54, Y + 20, 3, "#5fe07a")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 222, 100, 8, 0.6)
    # the laptop, closed, sliding up out of the sleeve: silver lid, its dark hinge edge at the top
    LX, LY, LW, LH = 44, 22, 168, 150
    ic.solid(rrect(LX, LY, LW, LH, 10), ic.lin([(0, "#f4f5f7"), (0.5, "#d6d9dd"), (1, "#b3b8be")], LX, LY, LX + LW, LY + LH), "#2a2d31", 1.3)
    ic.path(rrect(LX + 2, LY + 2, LW - 4, 8, 4), fill=ic.lin([(0, "#5a5f66"), (1, "#9aa0a7")], 0, LY + 2, 0, LY + 10))
    ic.path(inset(LX, LY, LW, LH, 10, 1.2), stroke="#fff", sw=1.1)
    ic.path(poly([(LX + 10, LY + 14), (LX + 96, LY + 14), (LX + 40, LY + 70), (LX + 10, LY + 70)]), fill=ic.lin([(0, "#fff", 0.55), (1, "#fff", 0)], 0, LY + 14, 0, LY + 70))
    # sleeve: khaki canvas with a soft top hem and stitching, a leather pull tab on the side
    SX, SY, SW, SH = 26, 98, 204, 118
    sleeve = f"M{SX} {SY + 6}C{SX} {SY + 2} {SX + 4} {SY} {SX + 10} {SY}H{SX + SW - 10}C{SX + SW - 4} {SY} {SX + SW} {SY + 2} {SX + SW} {SY + 6}V{SY + SH - 14}C{SX + SW} {SY + SH - 4} {SX + SW - 6} {SY + SH} {SX + SW - 16} {SY + SH}H{SX + 16}C{SX + 6} {SY + SH} {SX} {SY + SH - 4} {SX} {SY + SH - 14}Z"
    ic.path(rrect(LX, SY - 6, LW, 8, 3), fill="#000", op=0.3)
    ic.solid(sleeve, ic.lin([(0, shade(KHAKI, 0.2)), (0.5, KHAKI), (1, shade(KHAKI, -0.35))], 0, SY, 0, SY + SH), "#3a2e16", 1.3)
    # canvas weave: fine horizontal threads (opaque, a shade either side of the canvas)
    for k in range(12):
        yy = SY + 22 + k * 7.6
        ic.path(f"M{SX + 10} {f(yy)}H{SX + SW - 10}", stroke=shade(KHAKI, -0.12 if k % 2 else 0.1), sw=0.9)
    # top hem: a folded band and its stitching
    ic.path(rrect(SX + 1, SY + 1, SW - 2, 14, 6), fill=shade(KHAKI, 0.28))
    ic.path(f"M{SX + 6} {SY + 16}H{SX + SW - 6}", stroke=shade(KHAKI, -0.45), sw=1.4)
    ic.path(f"M{SX + 10} {SY + 20.5}H{SX + SW - 10}", stroke="#f4e8c8", sw=1.6, extra=' stroke-dasharray="5 3.5"')
    ic.path(f"M{SX + 10} {SY + SH - 10}H{SX + SW - 10}", stroke="#f4e8c8", sw=1.6, extra=' stroke-dasharray="5 3.5"')
    # a woven fabric label stitched on at the lower left
    ic.path(rrect(SX + 18, SY + SH - 42, 40, 20, 2), fill="#c8562a")
    ic.path(rrect(SX + 18, SY + SH - 42, 40, 20, 2), stroke="#7a2e12", sw=1)
    label_lines(ic, SX + 24, SY + SH - 37, [28, 18], 6, 2.2, "#f6dcc8")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
