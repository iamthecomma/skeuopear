"""Memory: three different objects.
a  Memory stick — a green module lying flat: a row of black chips, gold contacts with the key notch, the label sticker.
b  Heat-spreader module — a crimson finned memory module standing in its black slot, clips closed either side.
c  Core memory — a grid of tiny ferrite rings threaded on copper wires, held in a brass frame (how memory began).
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .devkit import label_lines

TITLES = {"a": "Memory stick", "b": "Heat-spreader module", "c": "Core memory"}
PCB = "#2f7a3e"
CRIMSON = "#b02a36"


def fingers(ic: Icon, x0, x1, y, h, notch):
    k, x = 0, x0
    while x < x1:
        if not (notch - 5 < x < notch + 3):
            ic.path(rrect(x, y, 3.2, h, 0.6), fill=ic.lin([(0, "#ffe9a0"), (0.5, "#e0b44a"), (1, "#9c7420")], x, 0, x + 3.2, 0))
        x += 5


def a() -> str:
    ic = Icon()
    ic.contact(128, 196, 118, 7, 0.55)
    with ic.group(transform="rotate(-10 128 128)"):
        X, Y, W, H = 8, 86, 240, 92
        d = f"M{X + 4} {Y}H{X + W - 4}Q{X + W} {Y} {X + W} {Y + 4}V{Y + H}H{X + 140}V{Y + H - 6}H{X + 132}V{Y + H}H{X}V{Y + 4}Q{X} {Y} {X + 4} {Y}Z"
        ic.solid(d, ic.lin([(0, shade(PCB, 0.2)), (1, shade(PCB, -0.3))], 0, Y, 0, Y + H), "#0d2411", 1.3)
        fingers(ic, X + 6, X + W - 6, Y + H - 14, 13, X + 136)
        for k in range(8):
            cx = X + 14 + k * 28
            ic.solid(rrect(cx, Y + 14, 22, 42, 2), ic.lin([(0, "#3a3d42"), (1, "#121315")], 0, Y + 14, 0, Y + 56), "#000", 1)
            ic.path(rrect(cx + 3, Y + 18, 10, 3, 1.5), fill="#5a5f66")
        ic.path(rrect(X + 60, Y + 60, 90, 14, 2), fill="#f2f2ee")
        label_lines(ic, X + 64, Y + 63, [50, 30], 5, 2.2, "#3a3d42")
        ic.path(f"M{X + 6} {Y + 1.4}H{X + W - 6}", stroke="#8fd29a", sw=1, op=0.8)
        for x in (X + 4, X + W - 4):
            ic.path(circle(x, Y + 60, 5), fill="#0d2411")
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 226, 116, 7, 0.6)
    # the slot: a long black socket in perspective, the clips at the ends
    ic.solid(poly([(12, 190), (244, 190), (238, 218), (18, 218)]), ic.lin([(0, "#3a3d42"), (1, "#0b0c0e")], 0, 190, 0, 218), "#000", 1.3)
    ic.path("M24 196H232", stroke="#050506", sw=4)
    # module: green board edge peeking out, crimson spreader with a finned top
    ic.path(rrect(22, 172, 212, 22, 2), fill=shade(PCB, -0.1))
    ic.solid("M22 64H70L80 52H176L186 64H234V182H22Z", ic.lin([(0, shade(CRIMSON, 0.3)), (0.5, CRIMSON), (1, shade(CRIMSON, -0.45))], 0, 52, 0, 182), "#2a0408", 1.4)
    for k in range(13):
        x = 30 + k * 16
        ic.solid(f"M{x} 64V36Q{x + 4} 30 {x + 8} 36V64Z", ic.lin([(0, shade(CRIMSON, 0.45)), (1, shade(CRIMSON, -0.3))], x, 0, x + 8, 0), "#2a0408", 1)
    ic.path("M24 66H232", stroke=shade(CRIMSON, 0.6), sw=1.2)
    # brushed band with a plate across the middle
    ic.path(rrect(40, 100, 176, 44, 4), fill=ic.lin([(0, "#2a2c30"), (1, "#121315")], 0, 100, 0, 144))
    for k in range(8):
        ic.path(f"M46 {106 + k * 4.6}H210", stroke="#3a3d42", sw=1)
    ic.path(rrect(52, 112, 70, 8, 4), fill="#f2f2ee")
    ic.path(rrect(52, 126, 44, 6, 3), fill="#9aa0a7")
    for x in (180, 194):
        ic.path(rrect(x, 112, 8, 20, 2), fill=shade(CRIMSON, 0.2))
    # clips at both ends, swung closed
    for x, s in ((12, 1), (244, -1)):
        ic.solid(poly([(x, 196), (x + s * 14, 196), (x + s * 14, 112), (x + s * 6, 104), (x, 112)]), "#f2f2ee", "#3a3d42", 1.1)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 236, 104, 6, 0.5)
    X, Y, W = 22, 22, 212
    BRASS = "#c8a050"
    ic.solid(rrect(X, Y, W, W, 6), ic.lin([(0, shade(BRASS, 0.4)), (0.5, BRASS), (1, shade(BRASS, -0.4))], X, Y, X + W, Y + W), "#3a2a08", 1.4)
    ic.path(rrect(X + 14, Y + 14, W - 28, W - 28, 2), fill="#1a1612")
    for (sx, sy) in ((X + 7, Y + 7), (X + W - 7, Y + 7), (X + 7, Y + W - 7), (X + W - 7, Y + W - 7)):
        ic.path(circle(sx, sy, 3.6), fill=shade(BRASS, -0.5))
        ic.path(circle(sx - 0.8, sy - 0.8, 2), fill=shade(BRASS, 0.5))
    n, step = 9, (W - 40) / 8
    o = X + 20
    # copper wires: rows and columns
    for i in range(n):
        p = o + i * step
        ic.path(f"M{X + 14} {f(p)}H{X + W - 14}", stroke="#8a4a1e", sw=1.6)
        ic.path(f"M{f(p)} {Y + 14}V{Y + W - 14}", stroke="#c87a3a", sw=1.6)
    # ferrite cores: little dark rings at each crossing, tilted alternately
    for i in range(n):
        for j in range(n):
            cx, cy = o + i * step, o + j * step
            tilt = 45 if (i + j) % 2 else -45
            with ic.group(transform=f"rotate({tilt} {f(cx)} {f(cy)})"):
                ic.path(f"M{f(cx - 7)} {f(cy)}A7 4 0 1 0 {f(cx + 7)} {f(cy)}A7 4 0 1 0 {f(cx - 7)} {f(cy)}ZM{f(cx - 3.6)} {f(cy)}A3.6 1.8 0 1 1 {f(cx + 3.6)} {f(cy)}A3.6 1.8 0 1 1 {f(cx - 3.6)} {f(cy)}Z",
                        fill=ic.lin([(0, "#b0a698"), (0.5, "#5a524a"), (1, "#2a2420")], 0, cy - 4, 0, cy + 4), extra=' fill-rule="evenodd"')
    ic.path(f"M{X + 4} {Y + 1.6}H{X + W - 4}", stroke="#fff2c8", sw=1.1)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
