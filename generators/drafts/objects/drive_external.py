"""External disk: three different objects, all with an orange accent.
a  Rugged drive — a silver aluminium slab standing in a thick orange rubber bumper with raised corner pads, a lamp and its
   port at the foot.
b  Finned block — a slab of orange-anodised aluminium machined into a row of cooling fins along its top, a slot vent and a lamp.
c  Two-bay box — a graphite enclosure with two drive trays, each with an orange pull handle and its own lamp, on rubber feet.
"""
from __future__ import annotations
from .kit import Icon, rrect, inset, circle, poly, shade, f
from .devkit import screw, label_lines, lamp

TITLES = {"a": "Rugged drive", "b": "Finned block", "c": "Two-bay box"}
ORANGE = "#f08a24"


def a() -> str:
    ic = Icon()
    ic.contact(128, 224, 84, 8, 0.6)
    X, Y, W, H, R = 52, 18, 152, 200, 26
    # bumper: thick orange rubber all round
    ic.solid(rrect(X, Y, W, H, R), ic.lin([(0, shade(ORANGE, 0.3)), (0.5, ORANGE), (1, shade(ORANGE, -0.35))], X, Y, X + W, Y + H), "#4a2205", 1.4)
    ic.path(inset(X, Y, W, H, R, 1.2), stroke=shade(ORANGE, 0.6), sw=1.3)
    # raised corner pads: each a rounded square with its own light and dark edge
    for cx, cy in ((X + 20, Y + 20), (X + W - 20, Y + 20), (X + 20, Y + H - 20), (X + W - 20, Y + H - 20)):
        ic.path(rrect(cx - 13, cy - 13, 26, 26, 9), fill=shade(ORANGE, -0.45))
        ic.path(rrect(cx - 13, cy - 14.5, 26, 26, 9), fill=ic.lin([(0, shade(ORANGE, 0.45)), (1, shade(ORANGE, -0.1))], 0, cy - 14, 0, cy + 12))
    # the aluminium slab set into the bumper (recessed: dark lip on top)
    SX, SY, SW, SH, SR = X + 18, Y + 32, W - 36, H - 64, 10
    ic.path(rrect(SX - 2, SY - 2, SW + 4, SH + 4, SR + 2), fill=ic.lin([(0, "#3a1a04"), (1, shade(ORANGE, 0.5))], 0, SY - 2, 0, SY + SH + 2))
    ic.path(rrect(SX, SY, SW, SH, SR), fill=ic.lin([(0, "#f6f7f9"), (0.45, "#d6d9dd"), (0.55, "#c4c8cd"), (1, "#e3e5e8")], SX, SY, SX + SW, SY + SH))
    # fine brushed grain: a few long hairlines (opaque, a little lighter and darker than the metal)
    for k in range(9):
        y = SY + 10 + k * (SH - 20) / 8
        ic.path(f"M{SX + 8} {f(y)}H{SX + SW - 8}", stroke="#b6bbc1" if k % 2 else "#eef0f2", sw=0.8)
    ic.path(inset(SX, SY, SW, SH, SR, 1), stroke="#fff", sw=1.1)
    lamp(ic, SX + SW / 2, SY + SH - 18, 4.2, "#ffb347")
    # port at the foot, cut into the bumper
    ic.path(rrect(X + W / 2 - 14, Y + H - 9, 28, 7, 2), fill="#1a0c02")
    ic.path(rrect(X + W / 2 - 10, Y + H - 7, 20, 3, 1), fill="#9aa0a7")
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 214, 108, 9, 0.6)
    X, Y, W, H = 24, 98, 208, 104
    # fins machined out of the top of the block: a row of identical square-edged plates
    n, fw, gap, fh = 16, 7.6, 4.4, 40
    x0 = X + (W - (n * fw + (n - 1) * gap)) / 2
    for i in range(n):
        fx = x0 + i * (fw + gap)
        ic.solid(rrect(fx, Y - fh, fw, fh + 8, 1.4), ic.lin([(0, shade(ORANGE, 0.5)), (0.35, ORANGE), (1, shade(ORANGE, -0.55))], fx, 0, fx + fw, 0), "#4a2205", 0.9)
        ic.path(f"M{f(fx + 1.6)} {Y - fh + 1.5}V{Y - 2}", stroke=shade(ORANGE, 0.8), sw=0.9)
    # the block
    ic.solid(rrect(X, Y, W, H, 10), ic.lin([(0, shade(ORANGE, 0.35)), (0.5, ORANGE), (1, shade(ORANGE, -0.4))], 0, Y, 0, Y + H), "#4a2205", 1.4)
    ic.path(inset(X, Y, W, H, 10, 1.2), stroke=shade(ORANGE, 0.65), sw=1.3)
    ic.path(f"M{X + 8} {Y + 3}H{X + W - 8}", stroke=shade(ORANGE, -0.45), sw=2.4, extra=' stroke-linecap="round"')
    # front: a machined chamfer line, a small engraved plate with two printed lines, the lamp in a polished bezel
    ic.path(f"M{X + 10} {Y + 62}H{X + W - 10}", stroke=shade(ORANGE, -0.5), sw=1.6)
    ic.path(f"M{X + 10} {Y + 64}H{X + W - 10}", stroke=shade(ORANGE, 0.6), sw=1.2)
    ic.path(rrect(X + 22, Y + 74, 74, 18, 3), fill=shade(ORANGE, -0.3))
    ic.path(rrect(X + 22, Y + 75.5, 74, 18, 3), fill=shade(ORANGE, 0.15))
    label_lines(ic, X + 30, Y + 80, [52, 36], 5.5, 2.2, shade(ORANGE, -0.55))
    ic.path(circle(X + W - 30, Y + 82, 10), fill=ic.lin([(0, "#fdfdfe"), (1, "#7d828a")], 0, Y + 72, 0, Y + 92), stroke="#3a1a04", sw=1)
    lamp(ic, X + W - 30, Y + 82, 5.4, "#fff2c0")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 222, 100, 8, 0.6)
    X, Y, W, H, R = 34, 40, 188, 168, 14
    # rubber feet
    for fx in (X + 18, X + W - 42):
        ic.solid(rrect(fx, Y + H - 6, 24, 14, 4), "#141518", "#050506", 1)
    # graphite case
    ic.solid(rrect(X, Y, W, H, R), ic.lin([(0, "#5d6269"), (0.12, "#3e4248"), (1, "#1a1c1f")], 0, Y, 0, Y + H), "#050506", 1.4)
    ic.path(inset(X, Y, W, H, R, 1.2), stroke=ic.lin([(0, "#c3c8ce"), (1, "#3b3f45")], 0, Y, 0, Y + H), sw=1.2)
    # vent grille along the top edge
    for k in range(16):
        ic.path(rrect(X + 22 + k * 9.2, Y + 12, 4, 12, 2), fill="#0d0e10")
    # two trays: each a recessed bay with a tray face, an orange pull handle and a lamp
    for i, ty in enumerate((Y + 38, Y + 98)):
        bx, bw, bh = X + 14, W - 28, 52
        ic.path(rrect(bx - 2, ty - 2, bw + 4, bh + 4, 7), fill=ic.lin([(0, "#050506"), (1, "#6a6f76")], 0, ty - 2, 0, ty + bh + 2))
        ic.path(rrect(bx, ty, bw, bh, 6), fill=ic.lin([(0, "#4a4e54"), (1, "#25282c")], 0, ty, 0, ty + bh))
        ic.path(f"M{bx + 5} {ty + 1.6}H{bx + bw - 5}", stroke="#9aa0a7", sw=1.1, extra=' stroke-linecap="round"')
        # honeycomb of round holes on the tray face (left part)
        for row in range(3):
            for col in range(8):
                hx, hy = bx + 14 + col * 8 + (4 if row % 2 else 0), ty + 15 + row * 11
                ic.path(circle(hx, hy, 2.6), fill="#0b0c0d")
        # the handle: an orange bar on two posts, standing off the tray face
        hx0, hy0 = bx + 92, ty + 16
        ic.path(rrect(hx0 + 2, hy0 + 22, 46, 4, 2), fill="#0b0c0d")
        ic.solid(rrect(hx0, hy0, 50, 20, 7), ic.lin([(0, shade(ORANGE, 0.45)), (1, shade(ORANGE, -0.3))], 0, hy0, 0, hy0 + 20), "#4a2205", 1.1)
        ic.path(rrect(hx0 + 10, hy0 + 6, 30, 8, 4), fill=shade(ORANGE, -0.45))
        ic.path(f"M{hx0 + 7} {hy0 + 2.5}H{hx0 + 43}", stroke="#fff", sw=1.1, op=0.7, extra=' stroke-linecap="round"')
        lamp(ic, bx + bw - 12, ty + 26, 3.6, "#5fe07a" if i == 0 else "#ffb347")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
