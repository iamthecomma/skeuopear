"""Flash card: three different objects.
a  SD card — a deep-blue card with its clipped corner and side notch, a white write-protect slider, a printed label.
b  CompactFlash — a thick black card seen a little from above: two rows of pin sockets along its top edge, a gold label.
c  Card reader — a small graphite reader with a card pushed into its top, a lamp and the USB plug at its foot.
"""
from __future__ import annotations
from .kit import Icon, rrect, inset, circle, poly, shade, f
from .devkit import label_lines, lamp, usb_plug

TITLES = {"a": "SD card", "b": "CompactFlash", "c": "Card reader"}
BLUE = "#2b62c4"


def sd_outline(X, Y, W, H, cut, r=5):
    """An SD card: rounded corners, the top-right corner clipped, a notch in the left side under the slider."""
    ny0, ny1 = Y + H * 0.42, Y + H * 0.5
    return (f"M{X + r} {Y}H{X + W - cut}L{X + W} {Y + cut}V{Y + H - r}A{r} {r} 0 0 1 {X + W - r} {Y + H}H{X + r}"
            f"A{r} {r} 0 0 1 {X} {Y + H - r}V{f(ny1)}H{X + 3}V{f(ny0)}H{X}V{Y + r}A{r} {r} 0 0 1 {X + r} {Y}Z")


def sd_card(ic: Icon, X, Y, W, H, color=BLUE):
    k = W / 150
    cut = 26 * k
    ic.solid(sd_outline(X, Y, W, H, cut, 5 * k), ic.lin([(0, shade(color, 0.25)), (0.6, color), (1, shade(color, -0.35))], X, Y, X + W, Y + H), "#0b1a33", 1.3)
    # write-protect slider in its groove along the left edge
    ic.path(rrect(X + 2, Y + H * 0.2, 8 * k, H * 0.2, 2 * k), fill="#0b1a33")
    ic.solid(rrect(X + 1, Y + H * 0.22, 9 * k, H * 0.09, 2 * k), ic.lin([(0, "#ffffff"), (1, "#c9ccd1")], 0, Y + H * 0.22, 0, Y + H * 0.31), "#3a3d42", 0.8)
    # the label: white band with printed lines, a colour field with stripes under it
    lx, ly, lw = X + 18 * k, Y + 20 * k, W - 34 * k
    ic.path(rrect(lx, ly, lw - 12 * k, 40 * k, 3 * k), fill="#fbfbf8")
    label_lines(ic, lx + 8 * k, ly + 10 * k, [lw * 0.55, lw * 0.35], 11 * k, 4.5 * k, "#2a2c30")
    fy = ly + 50 * k
    fh = Y + H - 16 * k - fy
    ic.path(rrect(lx, fy, lw, fh, 3 * k), fill=ic.lin([(0, "#f6c445"), (1, "#e2832a")], 0, fy, 0, fy + fh))
    for i in range(4):
        ic.path(rrect(lx, fy + fh * 0.16 + i * fh * 0.2, lw, fh * 0.07, 0), fill=shade("#e2832a", -0.15 - 0.08 * i))
    ic.path(rrect(lx + 10 * k, fy + 10 * k, 46 * k, 24 * k, 3 * k), fill="#fff")
    label_lines(ic, lx + 16 * k, fy + 16 * k, [34 * k, 22 * k], 7 * k, 3 * k, BLUE)
    # lit top edge
    ic.path(f"M{X + 6 * k} {Y + 1.6}H{X + W - cut - 2}", stroke=shade(color, 0.7), sw=1.2, extra=' stroke-linecap="round"')


def a() -> str:
    ic = Icon()
    ic.contact(128, 226, 78, 7, 0.55)
    sd_card(ic, 54, 18, 150, 200)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 220, 104, 8, 0.6)
    X, Y, W, H = 26, 50, 204, 164
    # the top edge seen from just above: a thick band with two rows of pin sockets
    edge = poly([(X + 8, Y - 26), (X + W - 8, Y - 26), (X + W, Y), (X, Y)])
    ic.solid(edge, ic.lin([(0, "#5a5f66"), (1, "#2a2d31")], 0, Y - 26, 0, Y), "#050506", 1.2)
    for row in range(2):
        yy = Y - 18 + row * 9
        for i in range(25):
            t = (i + 0.5) / 25
            x0 = X + 8 - 8 * (yy - (Y - 26)) / 26
            x1 = X + W - 8 + 8 * (yy - (Y - 26)) / 26
            ic.path(circle(x0 + 10 + (x1 - x0 - 20) * t, yy, 1.7), fill="#0b0c0d")
    # guide grooves cut into the two ends of the edge
    for gx in (X + 2, X + W - 14):
        ic.path(rrect(gx, Y - 12, 12, 10, 2), fill="#141517")
    # the face: matte black, label in gold with a printed band
    ic.solid(rrect(X, Y, W, H, 6), ic.lin([(0, "#3a3d42"), (0.2, "#1f2124"), (1, "#121315")], 0, Y, 0, Y + H), "#000", 1.3)
    ic.path(f"M{X + 4} {Y + 1.4}H{X + W - 4}", stroke="#7d828a", sw=1.2)
    lx, ly, lw, lh = X + 16, Y + 16, W - 32, H - 32
    ic.path(rrect(lx, ly, lw, lh, 4), fill=ic.lin([(0, "#fbe3a0"), (0.5, "#d9a43a"), (1, "#9a6a1a")], lx, ly, lx + lw, ly + lh))
    ic.path(rrect(lx, ly + 40, lw, 34, 0), fill="#b8332a")
    ic.path(rrect(lx, ly + 40, lw, 4, 0), fill="#e0574b")
    label_lines(ic, lx + 14, ly + 50, [lw * 0.6], 0, 6, "#fff")
    label_lines(ic, lx + 14, ly + 62, [lw * 0.35], 0, 3.4, "#f4c7c1")
    label_lines(ic, lx + 14, ly + 14, [lw * 0.4, lw * 0.25], 9, 4.4, "#4a3208")
    for i in range(6):                      # printed spec boxes along the bottom of the label
        ic.path(rrect(lx + 14 + i * 22, ly + lh - 30, 16, 16, 2), fill=shade("#9a6a1a", 0.2 if i % 2 else 0.05))
    ic.path(inset(lx, ly, lw, lh, 4, 0.8), stroke="#fff6d6", sw=1, op=0.8)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(120, 222, 92, 8, 0.6)
    # plug at the foot, the cable stub
    ic.solid(rrect(106, 188, 28, 14, 3), ic.lin([(0, "#3a3d42"), (1, "#16171a")], 0, 188, 0, 202), "#08090a", 1)
    usb_plug(ic, 109, 200, 22, 24)
    # the card, pushed in from the top (drawn first: the reader's slot lip covers its lower edge)
    sd_card(ic, 72, 18, 96, 128)
    # reader body: graphite, wider than the card, with an orange accent strip
    X, Y, W, H, R = 40, 110, 160, 84, 18
    ic.solid(rrect(X, Y, W, H, R), ic.lin([(0, "#5d6269"), (0.2, "#3a3e44"), (1, "#18191c")], 0, Y, 0, Y + H), "#050506", 1.4)
    ic.path(inset(X, Y, W, H, R, 1.2), stroke=ic.lin([(0, "#c3c8ce"), (1, "#2a2d31")], 0, Y, 0, Y + H), sw=1.2)
    # slot lip along the top
    ic.path(rrect(66, Y + 4, 108, 8, 3), fill="#08090a")
    ic.path("M68 121.6H172", stroke="#7d828a", sw=1)
    # orange band and the lamp
    ic.path(rrect(X + 12, Y + 46, W - 24, 10, 5), fill=ic.lin([(0, "#ffb15e"), (1, "#c45e10")], 0, Y + 46, 0, Y + 56))
    ic.path(f"M{X + 18} {Y + 47.6}H{X + W - 18}", stroke="#fff", sw=1, op=0.6, extra=' stroke-linecap="round"')
    lamp(ic, X + W - 26, Y + 30, 3.6, "#5fe07a")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
