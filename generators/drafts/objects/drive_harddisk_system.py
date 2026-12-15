"""System disk (the disk the computer starts from): three different objects, all with the system's green.
a  Boot drive — the bare 3.5" drive, its label printed in leaf green with a small painted pear: the theme's own disk.
b  M.2 stick — the thin board today's systems boot from: green circuit board, black memory chips, a controller, gold
   contact fingers with their key notch, and the half-moon screw notch at the far end.
c  2.5-inch SSD — a slim case with chamfered corners, its lid a green-and-white label with a printed stripe band and the
   connector at its side.
"""
from __future__ import annotations
from .kit import Icon, rrect, inset, circle, poly, shade, ring_sector, f
from .devkit import screw, label_lines, barcode, lamp
from .drive_harddisk import bare_drive

TITLES = {"a": "Boot drive", "b": "M.2 stick", "c": "2.5-inch SSD"}
GREEN = "#4fae3a"


def pear(ic: Icon, cx, cy, s):
    """A painted pear, s units tall, centred on (cx, cy): the body, its stem and a leaf."""
    k = s / 24
    top, bot = cy - 12 * k, cy + 12 * k
    body = (f"M{f(cx)} {f(top + 3 * k)}C{f(cx + 4 * k)} {f(top + 3 * k)} {f(cx + 4.5 * k)} {f(cy - 3 * k)} {f(cx + 6 * k)} {f(cy)}"
            f"C{f(cx + 9 * k)} {f(cy + 4 * k)} {f(cx + 9 * k)} {f(bot)} {f(cx)} {f(bot)}"
            f"C{f(cx - 9 * k)} {f(bot)} {f(cx - 9 * k)} {f(cy + 4 * k)} {f(cx - 6 * k)} {f(cy)}"
            f"C{f(cx - 4.5 * k)} {f(cy - 3 * k)} {f(cx - 4 * k)} {f(top + 3 * k)} {f(cx)} {f(top + 3 * k)}Z")
    ic.path(f"M{f(cx)} {f(top + 4 * k)}C{f(cx)} {f(top + 1 * k)} {f(cx + 1 * k)} {f(top)} {f(cx + 2 * k)} {f(top - 1 * k)}",
            stroke="#5a3a1a", sw=1.6 * k, extra=' stroke-linecap="round"')
    ic.solid(body, ic.rad([(0, "#d8f08a"), (0.6, "#8cc63f"), (1, "#4c8a22")], cx - 3 * k, cy + 1 * k, 12 * k), "#2c4a12", 0.5 * k)
    leaf = (f"M{f(cx + 1.5 * k)} {f(top + 1.5 * k)}C{f(cx + 4 * k)} {f(top - 2 * k)} {f(cx + 8 * k)} {f(top - 1 * k)} {f(cx + 9 * k)} {f(top + 1 * k)}"
            f"C{f(cx + 6 * k)} {f(top + 3.5 * k)} {f(cx + 3 * k)} {f(top + 3.5 * k)} {f(cx + 1.5 * k)} {f(top + 1.5 * k)}Z")
    ic.path(leaf, fill="#3f8a2a")
    ic.path(circle(cx - 3 * k, cy + 3 * k, 1.8 * k), fill="#fff", op=0.55)


def a() -> str:
    ic = Icon()
    ic.contact(128, 226, 82, 7, 0.55)
    bare_drive(ic, 58, 16, 140, 196, label=GREEN, art=lambda ic_, x, y: pear(ic_, x, y, 24))
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 214, 100, 9, 0.5)
    X, Y, W, H = 8, 94, 240, 68
    with ic.group(transform="rotate(-28 128 128)"):
        # board outline: gold-finger end at the left with its key notch, half-moon screw notch at the right end
        kx = X + 18
        board = (f"M{X + 2} {Y}H{X + W - 8}A4 4 0 0 1 {X + W - 4} {Y + 4}V{Y + H / 2 - 9}A9 9 0 0 0 {X + W - 4} {Y + H / 2 + 9}"
                 f"V{Y + H - 4}A4 4 0 0 1 {X + W - 8} {Y + H}H{X + 2}V{Y + H / 2 + 14}H{X + 8}V{Y + H / 2 + 8}H{X + 2}Z")
        ic.solid(board, ic.lin([(0, "#3f9a4a"), (0.5, "#1f7a34"), (1, "#145a24")], 0, Y, 0, Y + H), "#082a10", 1.3)
        ic.path(f"M{X + 4} {Y + 1.4}H{X + W - 10}", stroke="#8fd69a", sw=1.1, op=0.9)
        # gold fingers
        for i in range(10):
            fy = Y + 5 + i * 5.3 + (6 if i >= 6 else 0)
            if fy + 3 > Y + H - 3:
                break
            ic.path(rrect(X + 3, fy, 12, 3.2, 0.8), fill=ic.lin([(0, "#fff2b0"), (1, "#c8901e")], X + 3, 0, X + 15, 0))
        # traces: fine copper lines (repetition) from the fingers to the controller
        for i in range(6):
            ty = Y + 10 + i * 4.2
            ic.path(f"M{kx} {f(ty)}H{kx + 10}L{kx + 16} {f(Y + 16 + i * 3)}H{kx + 22}", stroke="#2fa048", sw=1.1)
        # controller: square chip with a nickel heat spreader
        cx0 = kx + 24
        ic.solid(rrect(cx0, Y + 12, 34, 34, 2.5), ic.lin([(0, "#eef0f2"), (0.5, "#bfc4ca"), (1, "#868c94")], cx0, Y + 12, cx0 + 34, Y + 46), "#15171a", 1)
        ic.path(circle(cx0 + 6, Y + 18, 1.6), fill="#5a5f66")
        # two memory chips: matte black with a printed dot and a fine sheen at the top
        for mx in (cx0 + 46, cx0 + 102):
            ic.solid(rrect(mx, Y + 8, 46, 46, 2.5), ic.lin([(0, "#3a3d42"), (1, "#141517")], 0, Y + 8, 0, Y + 54), "#050506", 1)
            ic.path(f"M{mx + 3} {Y + 10}H{mx + 43}", stroke="#8a8f96", sw=1, op=0.8)
            ic.path(circle(mx + 6, Y + 14, 2), fill="#55595f")
            label_lines(ic, mx + 10, Y + 26, [26, 18], 6, 2, "#5f646b")
        # small parts along the bottom edge: tiny capacitors in a row
        for i in range(14):
            ic.path(rrect(cx0 + 46 + i * 7.6, Y + H - 6, 4.2, 3, 0.6), fill="#c9a26a" if i % 3 else "#d9dcdf")
        ic.path(ring_sector(X + W - 4, Y + H / 2, 14, 9.4, 90, 270), fill=ic.lin([(0, "#fff2b0"), (1, "#c8901e")], 0, Y + 18, 0, Y + 50))
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 204, 104, 9, 0.55)
    X, Y, W, H, ch = 28, 58, 190, 140, 12
    case = poly([(X + ch, Y), (X + W - ch, Y), (X + W, Y + ch), (X + W, Y + H - ch), (X + W - ch, Y + H), (X + ch, Y + H), (X, Y + H - ch), (X, Y + ch)])
    # connector at the right side, sticking out
    ic.solid(rrect(X + W - 4, Y + 24, 16, 92, 2), ic.lin([(0, "#3a3d42"), (1, "#111214")], X + W, 0, X + W + 12, 0), "#060607", 1.1)
    for i in range(12):
        ic.path(rrect(X + W + 5, Y + 30 + i * 7, 5, 3.4, 0.6), fill="#d9a53a")
    # case: graphite aluminium shell
    ic.solid(case, ic.lin([(0, "#7d838b"), (0.5, "#4f545b"), (1, "#2c2f33")], 0, Y, 0, Y + H), "#0d0e10", 1.4)
    ic.path(f"M{X + ch + 2} {Y + 1.6}H{X + W - ch - 2}", stroke="#c3c8ce", sw=1.3, extra=' stroke-linecap="round"')
    for sy in (Y + 30, Y + H - 30):
        for sx in (X + 5, X + W - 5):
            ic.path(circle(sx, sy, 2.2), fill="#16181a")
    # the label: white with a green field and a band of diagonal stripes
    lx, ly, lw, lh = X + 14, Y + 12, W - 28, H - 24
    ic.solid(rrect(lx, ly, lw, lh, 4), ic.lin([(0, "#ffffff"), (1, "#e6e8e2")], 0, ly, 0, ly + lh), "#2a2c2f", 0.8)
    ic.path(f"M{lx} {ly + 4}A4 4 0 0 1 {lx + 4} {ly}H{lx + lw - 4}A4 4 0 0 1 {lx + lw} {ly + 4}V{ly + 58}H{lx}Z",
            fill=ic.lin([(0, shade(GREEN, 0.2)), (1, shade(GREEN, -0.25))], 0, ly, 0, ly + 58))
    # stripe band at the foot of the green field
    for i in range(16):
        sx = lx + 4 + i * 10
        if sx + 10 > lx + lw - 2:
            break
        ic.path(poly([(sx, ly + 58), (sx + 5, ly + 58), (sx + 10, ly + 50), (sx + 5, ly + 50)]), fill=shade(GREEN, -0.4))
    pear(ic, lx + 28, ly + 26, 34)
    label_lines(ic, lx + 52, ly + 14, [70, 52], 9, 4, "#fff")
    label_lines(ic, lx + 52, ly + 34, [40], 0, 2.6, shade(GREEN, 0.6))
    label_lines(ic, lx + 10, ly + 68, [lw - 70, lw - 90], 7, 2.6, "#4a4c52")
    barcode(ic, lx + 10, ly + lh - 20, lw * 0.45, 12)
    lamp(ic, lx + lw - 16, ly + lh - 14, 4, "#5fe07a")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
