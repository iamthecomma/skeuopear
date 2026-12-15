"""Optical disc: three different objects.
a  Jewel case — a closed clear case with its hinge knuckles at the left, holding a violet printed booklet.
b  Bare disc — the recorded side of a disc catching the light: silver, iridescent bands, the clear hub.
c  Paper sleeve — a white paper sleeve with a round window, the disc (its violet printed side up) sliding out of the top.
"""
from __future__ import annotations
from .kit import Icon, rrect, inset, circle, ring, poly, shade, f
from .devkit import disc_surface, disc_label, label_lines

TITLES = {"a": "Jewel case", "b": "Bare disc", "c": "Paper sleeve"}
VIOLET = "#8a5ad8"


def a() -> str:
    ic = Icon()
    ic.contact(128, 222, 100, 8, 0.55)
    X, Y, W, H = 26, 22, 204, 192
    # hinge knuckles sticking out at the left: clear plastic cylinders
    for k in range(5):
        ky = Y + 14 + k * 36
        ic.solid(rrect(X - 8, ky, 16, 22, 5), ic.lin([(0, "#f4f7fa"), (0.5, "#bcc6cf"), (1, "#8693a0")], X - 8, 0, X + 8, 0), "#3a4450", 1)
    # case: a clear plastic frame (pale, cool) around the booklet
    ic.solid(rrect(X, Y, W, H, 5), ic.lin([(0, "#eef2f6"), (1, "#b8c2cc")], X, Y, X + W, Y + H), "#2e3740", 1.4)
    # booklet artwork: a violet night sky with a big rising disc shape and a row of stars
    bx, by, bw, bh = X + 18, Y + 10, W - 28, H - 20
    ic.path(rrect(bx, by, bw, bh, 2), fill=ic.lin([(0, "#2a1450"), (0.55, VIOLET), (1, "#e7a7d8")], 0, by, 0, by + bh))
    for k in range(4):                    # concentric arcs of a stylised sunrise, bottom centre
        r = 92 - k * 18
        ic.path(f"M{f(bx + bw / 2 - r)} {by + bh}A{r} {r} 0 0 1 {f(bx + bw / 2 + r)} {by + bh}Z", fill=shade("#ffd28a", -0.05 * k) if k % 2 else shade(VIOLET, 0.25 + 0.12 * k))
    for i, (sx, sy, sr) in enumerate(((bx + 30, by + 26, 2.4), (bx + 70, by + 18, 1.6), (bx + 112, by + 34, 2), (bx + 150, by + 20, 2.6),
                                      (bx + 48, by + 54, 1.4), (bx + 132, by + 60, 1.6), (bx + 92, by + 46, 1.2))):
        ic.path(circle(sx, sy, sr), fill="#fff")
    label_lines(ic, bx + 16, by + bh - 128, [86, 60], 10, 4.4, "#fff")
    # hinge edge: the clear spine with its moulded ribs
    ic.path(rrect(X + 2, Y + 2, 14, H - 4, 3), fill=ic.lin([(0, "#ffffff"), (1, "#a7b2bd")], X + 2, 0, X + 16, 0))
    for k in range(18):
        ic.path(f"M{X + 4} {Y + 8 + k * 10.4}H{X + 14}", stroke="#8a96a2", sw=1)
    # the clear front: one diagonal reflection and a crisp lit edge
    ic.path(poly([(X + 20, Y + 8), (X + 120, Y + 8), (X + 20, Y + 108)]), fill=ic.lin([(0, "#fff", 0.38), (1, "#fff", 0.04)], X + 20, Y + 8, X + 80, Y + 68))
    ic.path(inset(X, Y, W, H, 5, 1.2), stroke="#fff", sw=1.2, op=0.9)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 222, 92, 8, 0.5)
    disc_surface(ic, 128, 118, 100, hole=12)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 224, 96, 8, 0.55)
    # the disc behind the sleeve, half way out
    disc_label(ic, 128, 112, 84, VIOLET, hole=10)
    # sleeve: white paper with a round window (even-odd hole) and a glued fold along its edges
    X, Y, W, H = 26, 104, 204, 112
    wcx, wcy, wr = 128, 112, 42
    sleeve = rrect(X, Y, W, H, 3) + " " + f"M{wcx - wr} {wcy}A{wr} {wr} 0 0 0 {wcx + wr} {wcy}H{wcx - wr}Z"
    # window is only the lower half circle cut into the sleeve's top edge, so the disc's hub shows through
    sleeve = (f"M{X + 3} {Y}H{wcx - wr}A{wr} {wr} 0 0 0 {wcx + wr} {Y}H{X + W - 3}A3 3 0 0 1 {X + W} {Y + 3}V{Y + H - 3}"
              f"A3 3 0 0 1 {X + W - 3} {Y + H}H{X + 3}A3 3 0 0 1 {X} {Y + H - 3}V{Y + 3}A3 3 0 0 1 {X + 3} {Y}Z")
    ic.solid(sleeve, ic.lin([(0, "#fbfaf6"), (1, "#e2dfd6")], 0, Y, 0, Y + H), "#6d6a62", 1.1)
    # shadow the disc's edge casts down into the sleeve mouth, and the paper's lit top lip
    ic.path(f"M{X + 4} {Y + 3}H{wcx - wr - 2}M{wcx + wr + 2} {Y + 3}H{X + W - 4}", stroke="#b9b5aa", sw=2.4)
    ic.path(f"M{wcx - wr} {Y + 1}A{wr} {wr} 0 0 0 {wcx + wr} {Y + 1}", stroke="#8f8a7d", sw=1.6, op=0.7)
    # side flaps glued on: a fold line near each side and along the bottom
    ic.path(f"M{X + 10} {Y + 8}V{Y + H - 10}H{X + W - 10}V{Y + 8}", stroke="#cfcbc0", sw=1.4)
    ic.path(f"M{X + 11.5} {Y + 8}V{Y + H - 11.5}H{X + W - 11.5}V{Y + 8}", stroke="#fff", sw=1)
    # printed track list on the sleeve
    label_lines(ic, X + 26, Y + 62, [70, 54, 62, 46], 9, 3, "#8d8a83")
    ic.path(rrect(X + W - 62, Y + 62, 36, 30, 2), fill=VIOLET)
    ic.path(rrect(X + W - 62, Y + 62, 36, 8, 2), fill=shade(VIOLET, 0.35))
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
