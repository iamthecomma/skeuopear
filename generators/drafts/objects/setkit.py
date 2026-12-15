"""System Settings panes, design a: one set of cloisonné enamel tiles (picking every a gives a matching settings set).
A rounded-square gilt tile with a raised rim; the field is ivory enamel, and the pane's object is laid in flat enamel
colours, each piece fenced by a gold wire (dark line outside, gold wire, colour, a soft polish from the top).
Different from the menu categories' stitched patches (round, felt, thread): square, hard, glossy, gold.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse

X0, Y0, S, RAD = 22, 20, 212, 46       # tile box
CX, CY = X0 + S / 2, Y0 + S / 2


def tile(ic: Icon, emblem, *args, field="#f4ecd8"):
    ic.contact(CX, Y0 + S + 2, S * 0.46, 8, 0.55)
    ic.path(rrect(X0, Y0 + 3, S, S, RAD), fill="#000", op=0.3)
    # gilt rim: dark edge, gold bevel, inner wire
    ic.path(rrect(X0, Y0, S, S, RAD), fill="#4a3404")
    ic.path(rrect(X0 + 1.4, Y0 + 1.4, S - 2.8, S - 2.8, RAD - 1.4),
            fill=ic.lin([(0, "#fff4c0"), (0.3, "#e8c060"), (0.7, "#b0801e"), (1, "#7a5408")], X0, Y0, X0 + S, Y0 + S))
    ic.path(rrect(X0 + 9, Y0 + 9, S - 18, S - 18, RAD - 9), fill="#5a3e06")
    ic.path(rrect(X0 + 10, Y0 + 10, S - 20, S - 20, RAD - 10),
            fill=ic.lin([(0, "#8a6010"), (1, "#f8e098")], X0, Y0, X0 + S, Y0 + S))
    # enamel field with a soft cloud in the glaze
    ic.path(rrect(X0 + 13, Y0 + 13, S - 26, S - 26, RAD - 13),
            fill=ic.rad([(0, shade(field, 0.5)), (0.6, field), (1, shade(field, -0.18))], CX - 40, CY - 50, S * 0.8))
    emblem(ic, CX, CY + 2, 68, *args)
    # polish: one soft sheet over the top third (shading only)
    ic.path(f"M{X0 + 13} {Y0 + 60}V{Y0 + 13 + RAD - 13}A{RAD - 13} {RAD - 13} 0 0 1 {X0 + RAD} {Y0 + 13}H{X0 + S - RAD}"
            f"A{RAD - 13} {RAD - 13} 0 0 1 {X0 + S - 13} {Y0 + RAD}V{Y0 + 44}C{X0 + 140} {Y0 + 62} {X0 + 70} {Y0 + 54} {X0 + 13} {Y0 + 60}Z",
            fill=ic.lin([(0, "#fff", 0.3), (1, "#fff", 0)], 0, Y0 + 13, 0, Y0 + 62))
    ic.path(f"M{X0 + RAD} {Y0 + 2.6}H{X0 + S - RAD}", stroke="#fffbe6", sw=1.4, op=0.9)
    return ic.svg()


def enamel(ic: Icon, d, col, rule="nonzero", wire=3.2):
    """One enamel piece fenced by gold wire."""
    r = f' fill-rule="{rule}"'
    ic.path(d, fill="#4a3404", stroke="#4a3404", sw=wire + 2.2, extra=f' stroke-linejoin="round"{r}')
    ic.path(d, fill=col, stroke="#e0b850", sw=wire, extra=f' stroke-linejoin="round"{r}')
    ic.path(d, fill=ic.lin([(0, "#fff", 0.3), (0.55, "#fff", 0), (1, "#000", 0.14)], 0, 50, 0, 200), extra=r)


def wire_line(ic: Icon, d, w=3.2):
    """A bare gold wire (open path) laid on the enamel."""
    ic.path(d, stroke="#4a3404", sw=w + 2.2, extra=' stroke-linecap="round" stroke-linejoin="round"')
    ic.path(d, stroke="#e8c060", sw=w, extra=' stroke-linecap="round" stroke-linejoin="round"')


# -- emblems (cx, cy, s = half size) ----------------------------------------------------------------------------------
RED, BLUE, YEL, GRN, ORA, PUR, TEAL, INK, WHITE = ("#c8382a", "#2a5ab8", "#f0c030", "#3a9a4a", "#e07a2a", "#7a4ab0",
                                                   "#2a9aa8", "#2a2c34", "#fbf8f0")


def grid3(ic, cx, cy, s):
    cols = (RED, ORA, YEL, GRN, TEAL, BLUE, PUR, "#d84a8a", INK)
    w = s * 0.5
    for k in range(9):
        x = cx - s * 0.84 + (k % 3) * s * 0.6
        y = cy - s * 0.84 + (k // 3) * s * 0.6
        enamel(ic, rrect(x, y, w, w, s * 0.1), cols[k])


def run_bolt(ic, cx, cy, s):
    """A lightning bolt that ends in an arrowhead: run."""
    d = poly([(cx + 0.2 * s, cy - 0.95 * s), (cx - 0.55 * s, cy + 0.1 * s), (cx - 0.05 * s, cy + 0.1 * s),
              (cx - 0.3 * s, cy + 0.95 * s), (cx + 0.6 * s, cy - 0.2 * s), (cx + 0.08 * s, cy - 0.2 * s)])
    enamel(ic, d, YEL)


def bulb(ic, cx, cy, s):
    glass = (f"M{f(cx - 0.3 * s)} {f(cy + 0.42 * s)}C{f(cx - 0.3 * s)} {f(cy + 0.1 * s)} {f(cx - 0.68 * s)} {f(cy - 0.05 * s)} {f(cx - 0.68 * s)} {f(cy - 0.42 * s)}"
             f"A{f(0.68 * s)} {f(0.68 * s)} 0 0 1 {f(cx + 0.68 * s)} {f(cy - 0.42 * s)}C{f(cx + 0.68 * s)} {f(cy - 0.05 * s)} {f(cx + 0.3 * s)} {f(cy + 0.1 * s)} {f(cx + 0.3 * s)} {f(cy + 0.42 * s)}Z")
    enamel(ic, glass, YEL)
    wire_line(ic, f"M{f(cx - 0.16 * s)} {f(cy + 0.4 * s)}V{f(cy - 0.1 * s)}L{f(cx - 0.05 * s)} {f(cy - 0.3 * s)}L{f(cx + 0.05 * s)} {f(cy - 0.1 * s)}L{f(cx + 0.16 * s)} {f(cy - 0.3 * s)}V{f(cy + 0.4 * s)}", 2.4)
    for k in range(3):
        enamel(ic, rrect(cx - 0.32 * s, cy + (0.46 + k * 0.17) * s, 0.64 * s, 0.13 * s, 0.06 * s), "#9aa0a8")
    enamel(ic, rrect(cx - 0.14 * s, cy + 0.98 * s, 0.28 * s, 0.1 * s, 0.05 * s), INK)


def magnifier(ic, cx, cy, s, lens=TEAL):
    hx, hy = cx + 0.28 * s, cy + 0.28 * s
    handle = poly([(hx - 0.05 * s, hy + 0.12 * s), (hx + 0.12 * s, hy - 0.05 * s), (cx + 0.92 * s, cy + 0.75 * s), (cx + 0.75 * s, cy + 0.92 * s)])
    enamel(ic, handle, INK)
    enamel(ic, ring(cx - 0.18 * s, cy - 0.18 * s, 0.66 * s, 0.5 * s), "#9aa0a8", "evenodd")
    enamel(ic, circle(cx - 0.18 * s, cy - 0.18 * s, 0.46 * s), lens)
    ic.path(f"M{f(cx - 0.48 * s)} {f(cy - 0.3 * s)}A{f(0.32 * s)} {f(0.32 * s)} 0 0 1 {f(cx - 0.28 * s)} {f(cy - 0.5 * s)}", stroke="#fff", sw=0.08 * s, op=0.8, extra=' stroke-linecap="round"')


def cards3(ic, cx, cy, s):
    for k, col in enumerate((BLUE, GRN, ORA)):
        dx, dy = (k - 1) * 0.28 * s, (1 - k) * 0.28 * s
        enamel(ic, rrect(cx - 0.5 * s + dx, cy - 0.38 * s + dy, 1.0 * s, 0.76 * s, 0.1 * s), col)
        wire_line(ic, f"M{f(cx - 0.38 * s + dx)} {f(cy - 0.22 * s + dy)}H{f(cx + 0.38 * s + dx)}", 2)


def bounce(ic, cx, cy, s):
    """A ball bouncing left to right: dotted arcs of its path, a paler earlier ball, the squash on the floor, the ball."""
    enamel(ic, rrect(cx - 0.95 * s, cy + 0.74 * s, 1.9 * s, 0.14 * s, 0.07 * s), "#9aa0a8")
    def arc(x0, y0, x1, y1, peak, n):
        for k in range(1, n):
            t = k / n
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t - peak * 4 * t * (1 - t)
            ic.path(circle(cx + x * s, cy + y * s, 0.045 * s), fill="#b8902a")
    arc(-0.78, -0.62, -0.3, 0.56, 0.1, 5)
    arc(-0.3, 0.56, 0.62, 0.0, 0.62, 7)
    enamel(ic, circle(cx - 0.78 * s, cy - 0.62 * s, 0.17 * s), "#f4c8bc")
    enamel(ic, ellipse(cx - 0.3 * s, cy + 0.6 * s, 0.24 * s, 0.12 * s), "#e88a78")
    enamel(ic, circle(cx + 0.62 * s, cy + 0.0 * s, 0.3 * s), RED)
    ic.path(circle(cx + 0.52 * s, cy - 0.1 * s, 0.08 * s), fill="#fff", op=0.8)


def page_lens(ic, cx, cy, s):
    """A page with lines, a small magnifier over its corner."""
    px, py = cx - 0.15 * s, cy
    enamel(ic, poly([(px - 0.6 * s, py - 0.85 * s), (px + 0.3 * s, py - 0.85 * s), (px + 0.6 * s, py - 0.55 * s), (px + 0.6 * s, py + 0.85 * s), (px - 0.6 * s, py + 0.85 * s)]), WHITE)
    for k in range(5):
        wire_line(ic, f"M{f(px - 0.4 * s)} {f(py - 0.45 * s + k * 0.26 * s)}H{f(px + (0.4 - (k % 2) * 0.2) * s)}", 2)
    magnifier(ic, cx + 0.5 * s, cy + 0.42 * s, 0.55 * s, lens=TEAL)


def rgb(ic, cx, cy, s):
    """A colour wheel: twelve enamel segments round a white hub."""
    from .kit import ring_sector
    cols = ("#d83a2a", "#e8682a", "#f0a030", "#f0d030", "#a8c83a", "#3aa84a", "#2aa89a", "#2a8ad0", "#2a5ad0", "#6a4ab8", "#a84ab0", "#d8488a")
    for k, col in enumerate(cols):
        enamel(ic, ring_sector(cx, cy, 0.9 * s, 0.3 * s, k * 30 - 105, k * 30 - 75), col, wire=2.6)
    enamel(ic, circle(cx, cy, 0.24 * s), WHITE)


def arrow_ptr(ic, cx, cy, s):
    """The classic pointer arrow, white enamel, with its tail."""
    x, y = cx - 0.42 * s, cy - 0.82 * s
    d = poly([(x, y), (x, y + 1.44 * s), (x + 0.36 * s, y + 1.12 * s), (x + 0.62 * s, y + 1.66 * s),
              (x + 0.86 * s, y + 1.54 * s), (x + 0.6 * s, y + 1.02 * s), (x + 1.04 * s, y + 1.02 * s)])
    enamel(ic, d, INK)


def check_ring(ic, cx, cy, s):
    """A check mark inside a ring, like an approval stamp."""
    enamel(ic, ring(cx, cy, 0.9 * s, 0.7 * s), GRN, "evenodd")
    d = poly([(cx - 0.5 * s, cy + 0.02 * s), (cx - 0.3 * s, cy - 0.18 * s), (cx - 0.1 * s, cy + 0.04 * s),
              (cx + 0.34 * s, cy - 0.44 * s), (cx + 0.54 * s, cy - 0.24 * s), (cx - 0.1 * s, cy + 0.44 * s)])
    enamel(ic, d, GRN)


def two_screens(ic, cx, cy, s):
    for k, (dx, w, col) in enumerate(((-0.48, 0.82, BLUE), (0.5, 0.72, TEAL))):
        x, h = cx + dx * s, (w * 0.66) * s
        enamel(ic, rrect(x - w * s / 2, cy - h / 2 - 0.12 * s, w * s, h, 0.06 * s), INK)
        enamel(ic, rrect(x - w * s / 2 + 0.08 * s, cy - h / 2 - 0.04 * s, w * s - 0.16 * s, h - 0.16 * s, 0.03 * s), col)
        enamel(ic, poly([(x - 0.08 * s, cy + h / 2 - 0.12 * s), (x + 0.08 * s, cy + h / 2 - 0.12 * s), (x + 0.16 * s, cy + h / 2 + 0.14 * s), (x - 0.16 * s, cy + h / 2 + 0.14 * s)]), "#9aa0a8")
    enamel(ic, rrect(cx - 0.9 * s, cy + 0.56 * s, 1.8 * s, 0.1 * s, 0.05 * s), "#9aa0a8")


def _star4(cx, cy, r, w=0.28):
    pts = []
    for k in range(8):
        a = math.radians(k * 45 - 90)
        rr = r if k % 2 == 0 else r * w
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return poly(pts)


def sparkles(ic, cx, cy, s):
    enamel(ic, _star4(cx - 0.22 * s, cy + 0.1 * s, 0.72 * s), YEL)
    enamel(ic, _star4(cx + 0.58 * s, cy - 0.52 * s, 0.36 * s), "#7ac8f0")
    enamel(ic, _star4(cx + 0.56 * s, cy + 0.6 * s, 0.26 * s), "#e88ac8")


def bubble(ic, cx, cy, s):
    d = (f"M{f(cx - 0.9 * s)} {f(cy - 0.32 * s)}C{f(cx - 0.9 * s)} {f(cy - 0.8 * s)} {f(cx - 0.5 * s)} {f(cy - 0.82 * s)} {f(cx)} {f(cy - 0.82 * s)}"
         f"C{f(cx + 0.5 * s)} {f(cy - 0.82 * s)} {f(cx + 0.9 * s)} {f(cy - 0.8 * s)} {f(cx + 0.9 * s)} {f(cy - 0.32 * s)}"
         f"C{f(cx + 0.9 * s)} {f(cy + 0.18 * s)} {f(cx + 0.5 * s)} {f(cy + 0.24 * s)} {f(cx - 0.1 * s)} {f(cy + 0.24 * s)}"
         f"L{f(cx - 0.52 * s)} {f(cy + 0.72 * s)}L{f(cx - 0.44 * s)} {f(cy + 0.2 * s)}C{f(cx - 0.78 * s)} {f(cy + 0.12 * s)} {f(cx - 0.9 * s)} {f(cy)} {f(cx - 0.9 * s)} {f(cy - 0.32 * s)}Z")
    enamel(ic, d, BLUE)
    for k in range(3):
        enamel(ic, circle(cx + (k - 1) * 0.34 * s, cy - 0.3 * s, 0.11 * s), WHITE, wire=2.2)


def page_link(ic, cx, cy, s):
    """A page and two chain links joining it to a small app square."""
    px = cx - 0.38 * s
    enamel(ic, poly([(px - 0.5 * s, cy - 0.85 * s), (px + 0.22 * s, cy - 0.85 * s), (px + 0.5 * s, cy - 0.57 * s), (px + 0.5 * s, cy + 0.5 * s), (px - 0.5 * s, cy + 0.5 * s)]), WHITE)
    for k in range(4):
        wire_line(ic, f"M{f(px - 0.32 * s)} {f(cy - 0.48 * s + k * 0.24 * s)}H{f(px + 0.3 * s)}", 2)
    enamel(ic, rrect(cx + 0.28 * s, cy + 0.1 * s, 0.66 * s, 0.66 * s, 0.14 * s), ORA)
    with ic.group(transform=f"rotate(-40 {f(cx + 0.08 * s)} {f(cy + 0.32 * s)})"):
        for dx in (-0.2, 0.2):
            enamel(ic, rrect(cx + 0.08 * s + dx * s - 0.24 * s, cy + 0.32 * s - 0.12 * s, 0.48 * s, 0.24 * s, 0.12 * s) + " " +
                   rrect(cx + 0.08 * s + dx * s - 0.15 * s, cy + 0.32 * s - 0.04 * s, 0.3 * s, 0.08 * s, 0.04 * s), "#9aa0a8", "evenodd", wire=2.4)


def serif_a(ic, cx, cy, s, col=INK):
    """A serif capital A: two stems (thin left, thick right), a crossbar, slab serifs at the feet."""
    top = cy - 0.86 * s
    base = cy + 0.72 * s
    d = poly([(cx - 0.1 * s, top), (cx + 0.12 * s, top), (cx + 0.62 * s, base), (cx + 0.8 * s, base), (cx + 0.8 * s, base + 0.12 * s),
              (cx + 0.14 * s, base + 0.12 * s), (cx + 0.14 * s, base), (cx + 0.3 * s, base), (cx + 0.18 * s, cy + 0.36 * s),
              (cx - 0.3 * s, cy + 0.36 * s), (cx - 0.42 * s, base), (cx - 0.26 * s, base), (cx - 0.26 * s, base + 0.12 * s),
              (cx - 0.8 * s, base + 0.12 * s), (cx - 0.8 * s, base), (cx - 0.62 * s, base), (cx - 0.04 * s, top + 0.14 * s)])
    hole = poly([(cx - 0.02 * s, cy - 0.42 * s), (cx + 0.14 * s, cy + 0.18 * s), (cx - 0.24 * s, cy + 0.18 * s)])
    enamel(ic, d + " " + hole, col, "evenodd")


def font_install(ic, cx, cy, s):
    """A serif A with a green down-arrow at its lower right (install)."""
    serif_a(ic, cx - 0.22 * s, cy - 0.05 * s, 0.78 * s)
    ax, ay = cx + 0.6 * s, cy + 0.2 * s
    enamel(ic, poly([(ax - 0.14 * s, ay - 0.6 * s), (ax + 0.14 * s, ay - 0.6 * s), (ax + 0.14 * s, ay + 0.1 * s), (ax + 0.34 * s, ay + 0.1 * s),
                     (ax, ay + 0.6 * s), (ax - 0.34 * s, ay + 0.1 * s), (ax - 0.14 * s, ay + 0.1 * s)]), GRN)


def gamepad(ic, cx, cy, s):
    d = (f"M{f(cx - 0.5 * s)} {f(cy - 0.42 * s)}H{f(cx + 0.5 * s)}C{f(cx + 0.86 * s)} {f(cy - 0.42 * s)} {f(cx + 0.98 * s)} {f(cy + 0.1 * s)} {f(cx + 0.92 * s)} {f(cy + 0.5 * s)}"
         f"C{f(cx + 0.86 * s)} {f(cy + 0.8 * s)} {f(cx + 0.6 * s)} {f(cy + 0.78 * s)} {f(cx + 0.42 * s)} {f(cy + 0.5 * s)}L{f(cx + 0.3 * s)} {f(cy + 0.3 * s)}H{f(cx - 0.3 * s)}"
         f"L{f(cx - 0.42 * s)} {f(cy + 0.5 * s)}C{f(cx - 0.6 * s)} {f(cy + 0.78 * s)} {f(cx - 0.86 * s)} {f(cy + 0.8 * s)} {f(cx - 0.92 * s)} {f(cy + 0.5 * s)}"
         f"C{f(cx - 0.98 * s)} {f(cy + 0.1 * s)} {f(cx - 0.86 * s)} {f(cy - 0.42 * s)} {f(cx - 0.5 * s)} {f(cy - 0.42 * s)}Z")
    enamel(ic, d, "#5a5e6a")
    px, py, w = cx - 0.48 * s, cy - 0.04 * s, 0.1 * s
    enamel(ic, poly([(px - w, py - 3 * w), (px + w, py - 3 * w), (px + w, py - w), (px + 3 * w, py - w), (px + 3 * w, py + w), (px + w, py + w),
                     (px + w, py + 3 * w), (px - w, py + 3 * w), (px - w, py + w), (px - 3 * w, py + w), (px - 3 * w, py - w), (px - w, py - w)]), INK, wire=2.4)
    for (dx, dy, col) in ((0.48, -0.2, RED), (0.66, -0.02, BLUE), (0.3, -0.02, YEL), (0.48, 0.16, GRN)):
        enamel(ic, circle(cx + dx * s, cy + dy * s, 0.1 * s), col, wire=2.2)


def icons4(ic, cx, cy, s):
    """Four tiny pictures in a 2×2: a sun over hills, a note, a heart, a house."""
    w = 0.78 * s
    for k, col in enumerate(("#7ab8f0", ORA, "#f4c8d8", GRN)):
        x = cx - 0.86 * s + (k % 2) * 0.94 * s
        y = cy - 0.86 * s + (k // 2) * 0.94 * s
        enamel(ic, rrect(x, y, w, w, 0.16 * s), col)
        mx, my = x + w / 2, y + w / 2
        if k == 0:
            enamel(ic, f"M{f(x + 0.06 * s)} {f(y + w - 0.08 * s)}L{f(mx - 0.1 * s)} {f(my)}L{f(mx + 0.06 * s)} {f(my + 0.14 * s)}L{f(mx + 0.2 * s)} {f(my - 0.04 * s)}L{f(x + w - 0.06 * s)} {f(y + w - 0.08 * s)}Z", "#3a8a4a", wire=2)
            enamel(ic, circle(mx + 0.16 * s, my - 0.18 * s, 0.09 * s), YEL, wire=2)
        elif k == 1:
            enamel(ic, circle(mx - 0.08 * s, my + 0.16 * s, 0.1 * s), WHITE, wire=2)
            enamel(ic, rrect(mx + 0.0 * s, my - 0.26 * s, 0.06 * s, 0.42 * s, 0.02 * s), WHITE, wire=2)
        elif k == 2:
            hx, hy, r = mx, my, 0.2 * s
            enamel(ic, f"M{f(hx)} {f(hy + r)}L{f(hx - r * 1.1)} {f(hy - r * 0.1)}A{f(r * 0.55)} {f(r * 0.55)} 0 0 1 {f(hx)} {f(hy - r * 0.6)}A{f(r * 0.55)} {f(r * 0.55)} 0 0 1 {f(hx + r * 1.1)} {f(hy - r * 0.1)}Z", RED, wire=2)
        else:
            enamel(ic, poly([(mx - 0.22 * s, my), (mx, my - 0.22 * s), (mx + 0.22 * s, my), (mx + 0.16 * s, my), (mx + 0.16 * s, my + 0.22 * s), (mx - 0.16 * s, my + 0.22 * s), (mx - 0.16 * s, my)]), WHITE, wire=2)


def keys_plus(ic, cx, cy, s):
    """Two keycaps, upper left and lower right, with a plus between them: a key combination."""
    for (dx, dy) in ((-0.5, -0.46), (0.5, 0.46)):
        x, y = cx + dx * s, cy + dy * s
        enamel(ic, rrect(x - 0.4 * s, y - 0.4 * s, 0.8 * s, 0.8 * s, 0.14 * s), "#8a909a")
        enamel(ic, rrect(x - 0.3 * s, y - 0.36 * s, 0.6 * s, 0.56 * s, 0.1 * s), WHITE)
    p, w = 0.24 * s, 0.08 * s
    x, y = cx + 0.5 * s, cy - 0.5 * s
    enamel(ic, poly([(x - w, y - p), (x + w, y - p), (x + w, y - w), (x + p, y - w), (x + p, y + w), (x + w, y + w), (x + w, y + p),
                     (x - w, y + p), (x - w, y + w), (x - p, y + w), (x - p, y - w), (x - w, y - w)]), ORA)


def note_film(ic, cx, cy, s):
    """A film frame (sprocket holes on both edges) behind, a beamed pair of eighth notes in front."""
    fx, fy = cx - 0.3 * s, cy - 0.2 * s
    enamel(ic, rrect(fx - 0.62 * s, fy - 0.72 * s, 1.24 * s, 1.24 * s, 0.08 * s), INK)
    enamel(ic, rrect(fx - 0.36 * s, fy - 0.5 * s, 0.72 * s, 0.8 * s, 0.04 * s), "#7ab8f0", wire=2.2)
    for k in range(4):
        for dx in (-0.5, 0.5):
            ic.path(rrect(fx + dx * s - 0.05 * s, fy - 0.6 * s + k * 0.28 * s, 0.1 * s, 0.14 * s, 0.02 * s), fill="#f4ecd8")
    nx, ny = cx + 0.12 * s, cy + 0.2 * s
    enamel(ic, poly([(nx + 0.12 * s, ny - 0.62 * s), (nx + 0.78 * s, ny - 0.82 * s), (nx + 0.78 * s, ny - 0.62 * s), (nx + 0.12 * s, ny - 0.42 * s)]), RED)
    for bx, top in ((0.12, -0.6), (0.78, -0.8)):
        enamel(ic, rrect(nx + bx * s - 0.08 * s, ny + top * s, 0.09 * s, (0.6 - top) * s, 0.03 * s), RED, wire=2.2)
    for bx, by in ((0.12, 0.6), (0.78, 0.4)):
        enamel(ic, ellipse(nx + bx * s - 0.2 * s, ny + by * s + 0.02 * s, 0.2 * s, 0.15 * s), RED)


def plug_socket(ic, cx, cy, s):
    """A two-pin plug about to meet its round socket."""
    sx, sy = cx + 0.42 * s, cy + 0.36 * s
    enamel(ic, circle(sx, sy, 0.5 * s), WHITE)
    for dx in (-0.17, 0.17):
        ic.path(circle(sx + dx * s, sy, 0.07 * s), fill=INK)
    px, py = cx - 0.36 * s, cy - 0.3 * s
    for dx in (-0.14, 0.14):
        enamel(ic, rrect(px + dx * s - 0.045 * s + 0.36 * s * 0.6, py + 0.3 * s, 0.09 * s, 0.3 * s, 0.03 * s), "#c8a040", wire=2)
    enamel(ic, rrect(px - 0.08 * s, py - 0.36 * s, 0.6 * s, 0.68 * s, 0.14 * s), INK)
    enamel(ic, f"M{f(px + 0.22 * s)} {f(py - 0.36 * s)}C{f(px + 0.22 * s)} {f(py - 0.7 * s)} {f(px - 0.3 * s)} {f(py - 0.5 * s)} {f(px - 0.62 * s)} {f(py - 0.62 * s)}"
                 f"L{f(px - 0.62 * s)} {f(py - 0.5 * s)}C{f(px - 0.3 * s)} {f(py - 0.36 * s)} {f(px + 0.1 * s)} {f(py - 0.56 * s)} {f(px + 0.1 * s)} {f(py - 0.36 * s)}Z", INK, wire=2.2)


def paint_roller(ic, cx, cy, s):
    """A paint roller leaving a wide stripe of fresh colour behind it."""
    enamel(ic, rrect(cx - 0.92 * s, cy - 0.2 * s, 1.84 * s, 0.34 * s, 0.06 * s), "#7ab8f0")
    enamel(ic, rrect(cx - 0.62 * s, cy - 0.86 * s, 1.24 * s, 0.46 * s, 0.2 * s), BLUE)
    wire_line(ic, f"M{f(cx + 0.62 * s)} {f(cy - 0.63 * s)}H{f(cx + 0.78 * s)}V{f(cy - 0.3 * s)}H{f(cx)}V{f(cy + 0.24 * s)}", 3)
    enamel(ic, rrect(cx - 0.12 * s, cy + 0.2 * s, 0.24 * s, 0.72 * s, 0.1 * s), RED)


def stylus_pad(ic, cx, cy, s):
    """A pad with a drawn wave on it and a pen touching the end of the line."""
    enamel(ic, rrect(cx - 0.9 * s, cy - 0.5 * s, 1.8 * s, 1.24 * s, 0.14 * s), INK)
    enamel(ic, rrect(cx - 0.72 * s, cy - 0.34 * s, 1.44 * s, 0.92 * s, 0.06 * s), "#5a6270", wire=2.2)
    wire_line(ic, f"M{f(cx - 0.56 * s)} {f(cy + 0.24 * s)}C{f(cx - 0.36 * s)} {f(cy - 0.3 * s)} {f(cx - 0.12 * s)} {f(cy + 0.5 * s)} {f(cx + 0.14 * s)} {f(cy)}", 3.4)
    pen = poly([(cx + 0.14 * s, cy), (cx + 0.2 * s, cy - 0.2 * s), (cx + 0.86 * s, cy - 0.86 * s), (cx + 0.96 * s, cy - 0.76 * s), (cx + 0.3 * s, cy - 0.1 * s)])
    enamel(ic, pen, WHITE)
    enamel(ic, poly([(cx + 0.72 * s, cy - 0.72 * s), (cx + 0.86 * s, cy - 0.86 * s), (cx + 0.96 * s, cy - 0.76 * s), (cx + 0.82 * s, cy - 0.62 * s)]), RED, wire=2)


def window_widgets(ic, cx, cy, s):
    """A small window holding a button, a check box and a slider."""
    enamel(ic, rrect(cx - 0.9 * s, cy - 0.78 * s, 1.8 * s, 1.56 * s, 0.12 * s), "#d8dce4")
    enamel(ic, rrect(cx - 0.9 * s, cy - 0.78 * s, 1.8 * s, 0.34 * s, 0.12 * s), "#9aa0a8", wire=2.4)
    for k, col in enumerate((RED, YEL, GRN)):
        ic.path(circle(cx - 0.7 * s + k * 0.2 * s, cy - 0.61 * s, 0.065 * s), fill=col)
    enamel(ic, rrect(cx - 0.66 * s, cy - 0.26 * s, 0.78 * s, 0.3 * s, 0.15 * s), BLUE, wire=2.4)
    enamel(ic, rrect(cx + 0.3 * s, cy - 0.27 * s, 0.32 * s, 0.32 * s, 0.06 * s), WHITE, wire=2.4)
    wire_line(ic, f"M{f(cx + 0.36 * s)} {f(cy - 0.12 * s)}L{f(cx + 0.44 * s)} {f(cy - 0.02 * s)}L{f(cx + 0.58 * s)} {f(cy - 0.22 * s)}", 2.2)
    enamel(ic, rrect(cx - 0.66 * s, cy + 0.33 * s, 1.32 * s, 0.1 * s, 0.05 * s), "#9aa0a8", wire=2)
    enamel(ic, circle(cx + 0.12 * s, cy + 0.38 * s, 0.14 * s), ORA, wire=2.2)


def sun_moon(ic, cx, cy, s):
    """A disc split down the middle: a day half with sun rays, a night half with a crescent and a star."""
    for k in range(8):
        a0 = math.radians(90 + k * 22.5 + 4)
        a1 = math.radians(90 + k * 22.5 + 11.25)
        a2 = math.radians(90 + k * 22.5 + 18.5)
        enamel(ic, poly([(cx + 0.72 * s * math.cos(a0), cy + 0.72 * s * math.sin(a0)), (cx + 0.98 * s * math.cos(a1), cy + 0.98 * s * math.sin(a1)),
                         (cx + 0.72 * s * math.cos(a2), cy + 0.72 * s * math.sin(a2))]), YEL, wire=2)
    r = 0.62 * s
    enamel(ic, f"M{f(cx)} {f(cy - r)}A{f(r)} {f(r)} 0 0 0 {f(cx)} {f(cy + r)}Z", YEL)
    enamel(ic, f"M{f(cx)} {f(cy - r)}A{f(r)} {f(r)} 0 0 1 {f(cx)} {f(cy + r)}Z", "#2a3a78")
    cr = 0.3 * s
    enamel(ic, f"M{f(cx + 0.3 * s)} {f(cy - cr)}A{f(cr)} {f(cr)} 0 1 0 {f(cx + 0.3 * s)} {f(cy + cr)}A{f(cr * 0.8)} {f(cr * 0.8)} 0 1 1 {f(cx + 0.3 * s)} {f(cy - cr)}Z", "#f4ecd8", wire=2.2)
    enamel(ic, _star4(cx + 0.42 * s, cy - 0.34 * s, 0.1 * s, 0.4), "#f4ecd8", wire=1.6)


def titlebar(ic, cx, cy, s):
    """A window seen as just its frame: a striped title bar with three lights, a thin border round an empty body."""
    enamel(ic, rrect(cx - 0.9 * s, cy - 0.74 * s, 1.8 * s, 1.5 * s, 0.14 * s) + " " + rrect(cx - 0.76 * s, cy - 0.3 * s, 1.52 * s, 0.92 * s, 0.04 * s),
           "#9aa0a8", "evenodd")
    enamel(ic, rrect(cx - 0.76 * s, cy - 0.3 * s, 1.52 * s, 0.92 * s, 0.04 * s), WHITE, wire=2.2)
    for k, col in enumerate((RED, YEL, GRN)):
        enamel(ic, circle(cx - 0.62 * s + k * 0.26 * s, cy - 0.52 * s, 0.1 * s), col, wire=2)
    for k in range(3):
        wire_line(ic, f"M{f(cx - 0.08 * s)} {f(cy - 0.6 * s + k * 0.08 * s)}H{f(cx + 0.74 * s)}", 1.6)


def bolt_plug(ic, cx, cy, s):
    """A cable's flat plug end, a lightning bolt over it."""
    enamel(ic, f"M{f(cx - 0.12 * s)} {f(cy + 0.98 * s)}V{f(cy + 0.66 * s)}H{f(cx + 0.12 * s)}V{f(cy + 0.98 * s)}Z", INK, wire=2.4)
    enamel(ic, rrect(cx - 0.32 * s, cy + 0.12 * s, 0.64 * s, 0.6 * s, 0.1 * s), INK)
    enamel(ic, rrect(cx - 0.24 * s, cy - 0.3 * s, 0.48 * s, 0.46 * s, 0.14 * s), "#9aa0a8")
    enamel(ic, rrect(cx - 0.14 * s, cy - 0.18 * s, 0.28 * s, 0.1 * s, 0.05 * s), INK, wire=1.6)
    d = poly([(cx + 0.36 * s, cy - 0.98 * s), (cx - 0.1 * s, cy - 0.42 * s), (cx + 0.2 * s, cy - 0.42 * s), (cx + 0.02 * s, cy - 0.02 * s),
              (cx + 0.6 * s, cy - 0.6 * s), (cx + 0.3 * s, cy - 0.6 * s), (cx + 0.56 * s, cy - 0.98 * s)])
    enamel(ic, d, YEL, wire=2.4)


def finger_tap(ic, cx, cy, s):
    """A pointing fingertip touching a spot, two rings spreading from the touch."""
    tx, ty = cx - 0.2 * s, cy - 0.36 * s
    for r, w in ((0.62, 0.5), (0.4, 0.3)):
        enamel(ic, ring(tx, ty, r * s, w * s), "#7ab8f0", "evenodd", wire=2.2)
    enamel(ic, circle(tx, ty, 0.14 * s), BLUE, wire=2.2)
    fx = tx + 0.04 * s
    d = (f"M{f(fx - 0.17 * s)} {f(ty + 0.06 * s)}A{f(0.17 * s)} {f(0.17 * s)} 0 0 1 {f(fx + 0.17 * s)} {f(ty + 0.06 * s)}"
         f"V{f(ty + 0.42 * s)}C{f(fx + 0.4 * s)} {f(ty + 0.36 * s)} {f(fx + 0.66 * s)} {f(ty + 0.46 * s)} {f(fx + 0.66 * s)} {f(ty + 0.76 * s)}"
         f"V{f(ty + 1.3 * s)}H{f(fx - 0.2 * s)}L{f(fx - 0.38 * s)} {f(ty + 0.86 * s)}C{f(fx - 0.44 * s)} {f(ty + 0.7 * s)} {f(fx - 0.26 * s)} {f(ty + 0.62 * s)} {f(fx - 0.17 * s)} {f(ty + 0.74 * s)}Z")
    enamel(ic, d, "#f0c8a8")
    enamel(ic, f"M{f(fx - 0.1 * s)} {f(ty + 0.02 * s)}A{f(0.1 * s)} {f(0.1 * s)} 0 0 1 {f(fx + 0.1 * s)} {f(ty + 0.02 * s)}V{f(ty + 0.14 * s)}H{f(fx - 0.1 * s)}Z", WHITE, wire=1.6)


def padlock(ic, cx, cy, s):
    enamel(ic, f"M{f(cx - 0.44 * s)} {f(cy - 0.04 * s)}V{f(cy - 0.4 * s)}A{f(0.44 * s)} {f(0.44 * s)} 0 0 1 {f(cx + 0.44 * s)} {f(cy - 0.4 * s)}V{f(cy - 0.04 * s)}"
                 f"H{f(cx + 0.26 * s)}V{f(cy - 0.4 * s)}A{f(0.26 * s)} {f(0.26 * s)} 0 0 0 {f(cx - 0.26 * s)} {f(cy - 0.4 * s)}V{f(cy - 0.04 * s)}Z", "#9aa0a8")
    enamel(ic, rrect(cx - 0.66 * s, cy - 0.1 * s, 1.32 * s, 1.0 * s, 0.14 * s), YEL)
    enamel(ic, circle(cx, cy + 0.3 * s, 0.13 * s) + " " + poly([(cx - 0.07 * s, cy + 0.34 * s), (cx + 0.07 * s, cy + 0.34 * s), (cx + 0.1 * s, cy + 0.64 * s), (cx - 0.1 * s, cy + 0.64 * s)]), INK, wire=2)


def panes4(ic, cx, cy, s):
    """Four desktops in a 2×2 grid, the current one bright, a small window on it."""
    for k in range(4):
        x = cx - 0.9 * s + (k % 2) * 0.94 * s
        y = cy - 0.72 * s + (k // 2) * 0.76 * s
        enamel(ic, rrect(x, y, 0.86 * s, 0.68 * s, 0.08 * s), "#7ab8f0" if k == 1 else "#5a6270")
        if k == 1:
            enamel(ic, rrect(x + 0.18 * s, y + 0.16 * s, 0.5 * s, 0.36 * s, 0.04 * s), WHITE, wire=1.8)
            enamel(ic, rrect(x + 0.18 * s, y + 0.16 * s, 0.5 * s, 0.1 * s, 0.04 * s), "#9aa0a8", wire=1.4)


def person_cloud(ic, cx, cy, s):
    """A cloud with a person's head and shoulders in front of it."""
    d = (f"M{f(cx - 0.5 * s)} {f(cy + 0.1 * s)}A{f(0.3 * s)} {f(0.3 * s)} 0 0 1 {f(cx - 0.42 * s)} {f(cy - 0.48 * s)}A{f(0.42 * s)} {f(0.42 * s)} 0 0 1 {f(cx + 0.32 * s)} {f(cy - 0.6 * s)}"
         f"A{f(0.34 * s)} {f(0.34 * s)} 0 0 1 {f(cx + 0.7 * s)} {f(cy + 0.1 * s)}Z")
    enamel(ic, d, "#9ac8f0")
    px, py = cx + 0.02 * s, cy + 0.1 * s
    enamel(ic, f"M{f(px - 0.56 * s)} {f(py + 0.86 * s)}C{f(px - 0.56 * s)} {f(py + 0.4 * s)} {f(px - 0.3 * s)} {f(py + 0.28 * s)} {f(px)} {f(py + 0.28 * s)}"
                 f"C{f(px + 0.3 * s)} {f(py + 0.28 * s)} {f(px + 0.56 * s)} {f(py + 0.4 * s)} {f(px + 0.56 * s)} {f(py + 0.86 * s)}Z", BLUE)
    enamel(ic, circle(px, py, 0.26 * s), "#f0c8a8")


def eye_half(ic, cx, cy, s):
    """An eye with its lid half shut: privacy."""
    w, h = 0.92 * s, 0.56 * s
    eye = f"M{f(cx - w)} {f(cy)}Q{f(cx)} {f(cy - h * 1.6)} {f(cx + w)} {f(cy)}Q{f(cx)} {f(cy + h * 1.6)} {f(cx - w)} {f(cy)}Z"
    enamel(ic, eye, WHITE)
    enamel(ic, circle(cx, cy + 0.06 * s, 0.34 * s), TEAL, wire=2.4)
    enamel(ic, circle(cx, cy + 0.06 * s, 0.14 * s), INK, wire=1.8)
    lid = f"M{f(cx - w)} {f(cy)}Q{f(cx)} {f(cy - h * 1.6)} {f(cx + w)} {f(cy)}Q{f(cx)} {f(cy - h * 0.2)} {f(cx - w)} {f(cy)}Z"
    enamel(ic, lid, PUR)
    for k in range(5):
        x = cx - 0.6 * s + k * 0.3 * s
        y = cy - 0.08 * s + abs(k - 2) * 0.05 * s
        wire_line(ic, f"M{f(x)} {f(y)}L{f(x + (k - 2) * 0.05 * s)} {f(y + 0.2 * s)}", 2)


def drive_pulse(ic, cx, cy, s):
    """A drive box with a heartbeat trace running across its face."""
    enamel(ic, rrect(cx - 0.9 * s, cy - 0.6 * s, 1.8 * s, 1.2 * s, 0.14 * s), "#9aa0a8")
    enamel(ic, rrect(cx - 0.74 * s, cy - 0.44 * s, 1.48 * s, 0.7 * s, 0.06 * s), INK, wire=2.4)
    wire_line(ic, f"M{f(cx - 0.66 * s)} {f(cy - 0.08 * s)}H{f(cx - 0.3 * s)}L{f(cx - 0.18 * s)} {f(cy - 0.34 * s)}L{f(cx - 0.02 * s)} {f(cy + 0.16 * s)}"
                  f"L{f(cx + 0.12 * s)} {f(cy - 0.2 * s)}L{f(cx + 0.22 * s)} {f(cy - 0.08 * s)}H{f(cx + 0.66 * s)}", 3)
    ic.path(f"M{f(cx - 0.66 * s)} {f(cy - 0.08 * s)}H{f(cx - 0.3 * s)}L{f(cx - 0.18 * s)} {f(cy - 0.34 * s)}L{f(cx - 0.02 * s)} {f(cy + 0.16 * s)}"
            f"L{f(cx + 0.12 * s)} {f(cy - 0.2 * s)}L{f(cx + 0.22 * s)} {f(cy - 0.08 * s)}H{f(cx + 0.66 * s)}", stroke="#5ae07a", sw=1.6, extra=' stroke-linejoin="round"')
    enamel(ic, circle(cx + 0.62 * s, cy + 0.42 * s, 0.08 * s), GRN, wire=1.8)
    for k in range(4):
        enamel(ic, rrect(cx - 0.7 * s + k * 0.2 * s, cy + 0.36 * s, 0.12 * s, 0.12 * s, 0.03 * s), "#5a6270", wire=1.4)


def platter(ic, cx, cy, s):
    """A disk platter seen from above, split into coloured partitions, the head arm reaching over it."""
    from .kit import ring_sector
    for a0, a1, col in ((-90, 60, BLUE), (60, 170, ORA), (170, 270, GRN)):
        enamel(ic, ring_sector(cx - 0.12 * s, cy + 0.06 * s, 0.84 * s, 0.2 * s, a0, a1), col, wire=2.6)
    enamel(ic, circle(cx - 0.12 * s, cy + 0.06 * s, 0.14 * s), "#9aa0a8", wire=2.2)
    enamel(ic, poly([(cx + 0.78 * s, cy + 0.84 * s), (cx + 0.92 * s, cy + 0.7 * s), (cx + 0.14 * s, cy - 0.3 * s), (cx + 0.04 * s, cy - 0.22 * s)]), "#9aa0a8", wire=2.2)
    enamel(ic, circle(cx + 0.84 * s, cy + 0.76 * s, 0.14 * s), INK, wire=2)


def door_in(ic, cx, cy, s):
    """An open door with an arrow going in."""
    enamel(ic, rrect(cx - 0.2 * s, cy - 0.9 * s, 0.98 * s, 1.8 * s, 0.06 * s), INK)
    enamel(ic, poly([(cx - 0.2 * s, cy - 0.9 * s), (cx + 0.36 * s, cy - 0.72 * s), (cx + 0.36 * s, cy + 0.98 * s), (cx - 0.2 * s, cy + 0.9 * s)]), "#c87a3a")
    enamel(ic, circle(cx + 0.24 * s, cy + 0.06 * s, 0.06 * s), YEL, wire=1.6)
    enamel(ic, poly([(cx - 0.96 * s, cy - 0.1 * s), (cx - 0.5 * s, cy - 0.1 * s), (cx - 0.5 * s, cy - 0.34 * s), (cx - 0.08 * s, cy + 0.04 * s),
                     (cx - 0.5 * s, cy + 0.42 * s), (cx - 0.5 * s, cy + 0.18 * s), (cx - 0.96 * s, cy + 0.18 * s)]), GRN)


def _globe(ic, x, y, r, col):
    enamel(ic, circle(x, y, r), col)
    wire_line(ic, f"M{f(x - r)} {f(y)}H{f(x + r)}", 1.8)
    wire_line(ic, f"M{f(x)} {f(y - r)}C{f(x - r * 0.7)} {f(y - r * 0.4)} {f(x - r * 0.7)} {f(y + r * 0.4)} {f(x)} {f(y + r)}", 1.8)
    wire_line(ic, f"M{f(x)} {f(y - r)}C{f(x + r * 0.7)} {f(y - r * 0.4)} {f(x + r * 0.7)} {f(y + r * 0.4)} {f(x)} {f(y + r)}", 1.8)


def globes_relay(ic, cx, cy, s):
    """Two globes, a relay box between them, the line running through it."""
    wire_line(ic, f"M{f(cx - 0.6 * s)} {f(cy + 0.36 * s)}Q{f(cx)} {f(cy - 0.6 * s)} {f(cx + 0.6 * s)} {f(cy + 0.36 * s)}", 3)
    _globe(ic, cx - 0.6 * s, cy + 0.4 * s, 0.38 * s, TEAL)
    _globe(ic, cx + 0.6 * s, cy + 0.4 * s, 0.38 * s, BLUE)
    enamel(ic, rrect(cx - 0.26 * s, cy - 0.66 * s, 0.52 * s, 0.4 * s, 0.08 * s), ORA)
    enamel(ic, circle(cx, cy - 0.46 * s, 0.08 * s), WHITE, wire=1.6)


def gears2(ic, cx, cy, s):
    """Two meshing gears."""
    for (x, y, r, n, col, off) in ((cx - 0.3 * s, cy - 0.2 * s, 0.56 * s, 10, BLUE, 0), (cx + 0.46 * s, cy + 0.5 * s, 0.4 * s, 8, ORA, 22.5)):
        pts = []
        for k in range(n * 4):
            a = math.radians(off + k * 360 / (n * 4))
            rr = r if (k % 4) in (1, 2) else r * 0.78
            pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
        enamel(ic, poly(pts) + " " + circle(x, y, r * 0.28), col, "evenodd", wire=2.4)


def splash(ic, cx, cy, s):
    """A drop landing in water: a crown of splash and a few droplets flying up."""
    enamel(ic, ellipse(cx, cy + 0.6 * s, 0.9 * s, 0.26 * s), "#7ab8f0")
    crown = (f"M{f(cx - 0.62 * s)} {f(cy + 0.58 * s)}L{f(cx - 0.72 * s)} {f(cy - 0.06 * s)}L{f(cx - 0.42 * s)} {f(cy + 0.24 * s)}L{f(cx - 0.3 * s)} {f(cy - 0.36 * s)}"
             f"L{f(cx - 0.08 * s)} {f(cy + 0.14 * s)}L{f(cx + 0.1 * s)} {f(cy - 0.44 * s)}L{f(cx + 0.26 * s)} {f(cy + 0.16 * s)}L{f(cx + 0.46 * s)} {f(cy - 0.26 * s)}"
             f"L{f(cx + 0.5 * s)} {f(cy + 0.26 * s)}L{f(cx + 0.74 * s)} {f(cy - 0.02 * s)}L{f(cx + 0.62 * s)} {f(cy + 0.58 * s)}Q{f(cx)} {f(cy + 0.74 * s)} {f(cx - 0.62 * s)} {f(cy + 0.58 * s)}Z")
    enamel(ic, crown, "#3a8ad8")
    for (x, y) in ((-0.72, -0.06), (-0.3, -0.36), (0.1, -0.44), (0.46, -0.26), (0.74, -0.02)):
        enamel(ic, circle(cx + x * s, cy + (y - 0.1) * s, 0.08 * s), "#7ab8f0", wire=1.8)
    for (x, y, r) in ((-0.5, -0.7, 0.08), (0.1, -0.86, 0.1), (0.62, -0.66, 0.07)):
        enamel(ic, circle(cx + x * s, cy + y * s, r * s), "#7ab8f0", wire=2)


def cards_raised(ic, cx, cy, s):
    """A row of four cards, the second one lifted and lit: switching between windows."""
    for k in range(4):
        x = cx - 0.92 * s + k * 0.48 * s
        up = k == 1
        y = cy - (0.42 if up else 0.1) * s
        enamel(ic, rrect(x, y, 0.42 * s, 0.6 * s, 0.06 * s), ORA if up else "#9aa0a8", wire=2.4)
        enamel(ic, rrect(x + 0.06 * s, y + 0.06 * s, 0.3 * s, 0.08 * s, 0.03 * s), WHITE, wire=1.4)
    enamel(ic, rrect(cx - 0.92 * s, cy + 0.66 * s, 1.84 * s, 0.12 * s, 0.06 * s), INK, wire=2)
    enamel(ic, poly([(cx - 0.6 * s, cy + 0.44 * s), (cx - 0.5 * s, cy + 0.6 * s), (cx - 0.7 * s, cy + 0.6 * s)]), ORA, wire=1.6)


def _person(ic, x, y, s, body, skin="#f0c8a8"):
    enamel(ic, f"M{f(x - 0.42 * s)} {f(y + 0.9 * s)}C{f(x - 0.42 * s)} {f(y + 0.5 * s)} {f(x - 0.24 * s)} {f(y + 0.36 * s)} {f(x)} {f(y + 0.36 * s)}"
                 f"C{f(x + 0.24 * s)} {f(y + 0.36 * s)} {f(x + 0.42 * s)} {f(y + 0.5 * s)} {f(x + 0.42 * s)} {f(y + 0.9 * s)}Z", body)
    enamel(ic, circle(x, y + 0.1 * s, 0.2 * s), skin)


def people2(ic, cx, cy, s):
    _person(ic, cx + 0.34 * s, cy - 0.5 * s, 1.0 * s, GRN, "#c8946a")
    _person(ic, cx - 0.3 * s, cy - 0.3 * s, 1.1 * s, BLUE)


def windows_overlap(ic, cx, cy, s):
    for k, col in enumerate(("#9aa0a8", "#7ab8f0")):
        x, y = cx - 0.9 * s + k * 0.56 * s, cy - 0.78 * s + k * 0.5 * s
        enamel(ic, rrect(x, y, 1.24 * s, 1.06 * s, 0.1 * s), WHITE if k else "#d8dce4")
        enamel(ic, rrect(x, y, 1.24 * s, 0.26 * s, 0.1 * s), col, wire=2.2)
        for j, c2 in enumerate((RED, YEL, GRN)):
            ic.path(circle(x + 0.14 * s + j * 0.14 * s, y + 0.13 * s, 0.045 * s), fill=c2)


def window_move(ic, cx, cy, s):
    """A small window with four arrows pointing out from it: move and resize."""
    enamel(ic, rrect(cx - 0.46 * s, cy - 0.38 * s, 0.92 * s, 0.76 * s, 0.08 * s), WHITE)
    enamel(ic, rrect(cx - 0.46 * s, cy - 0.38 * s, 0.92 * s, 0.2 * s, 0.08 * s), "#7ab8f0", wire=2)
    for ang in (0, 90, 180, 270):
        a = math.radians(ang)
        ca, sa = math.cos(a), math.sin(a)
        def P(u, v):
            return (cx + u * ca - v * sa, cy + u * sa + v * ca)
        enamel(ic, poly([P(0.62 * s, -0.16 * s), P(0.62 * s, 0.16 * s), P(0.96 * s, 0)]), ORA, wire=2.2)


def tag_globe(ic, cx, cy, s):
    """A shipping tag with a globe printed on it: a web keyword."""
    d = poly([(cx - 0.9 * s, cy - 0.24 * s), (cx - 0.52 * s, cy - 0.66 * s), (cx + 0.9 * s, cy - 0.66 * s), (cx + 0.9 * s, cy + 0.66 * s),
              (cx - 0.52 * s, cy + 0.66 * s), (cx - 0.9 * s, cy + 0.24 * s)])
    enamel(ic, d + " " + circle(cx - 0.56 * s, cy, 0.1 * s), YEL, "evenodd")
    _globe(ic, cx + 0.28 * s, cy, 0.46 * s, TEAL)
    wire_line(ic, f"M{f(cx - 0.66 * s)} {f(cy)}C{f(cx - 0.9 * s)} {f(cy - 0.3 * s)} {f(cx - 0.96 * s)} {f(cy - 0.7 * s)} {f(cx - 0.7 * s)} {f(cy - 0.9 * s)}", 2.4)


def power(ic, cx, cy, s):
    """The power symbol: a broken ring with a bar through its gap, as a filled outline."""
    from .kit import ring_sector
    enamel(ic, ring_sector(cx, cy + 0.08 * s, 0.82 * s, 0.56 * s, -60, 240), RED)
    enamel(ic, rrect(cx - 0.13 * s, cy - 0.94 * s, 0.26 * s, 0.9 * s, 0.13 * s), RED)


def play_ring(ic, cx, cy, s):
    enamel(ic, circle(cx, cy, 0.9 * s), GRN)
    enamel(ic, circle(cx, cy, 0.7 * s), WHITE, wire=2.2)
    enamel(ic, poly([(cx - 0.24 * s, cy - 0.42 * s), (cx + 0.46 * s, cy), (cx - 0.24 * s, cy + 0.42 * s)]), GRN)


def arrows_circle(ic, cx, cy, s):
    """Two curved arrows chasing each other round a circle: refresh / update."""
    from .kit import ring_sector
    for a0, col in ((-80, BLUE), (100, TEAL)):
        enamel(ic, ring_sector(cx, cy, 0.8 * s, 0.54 * s, a0, a0 + 130), col)
        a = math.radians(a0 + 130)
        tip = math.radians(a0 + 160)
        enamel(ic, poly([(cx + 0.98 * s * math.cos(a), cy + 0.98 * s * math.sin(a)), (cx + 0.36 * s * math.cos(a), cy + 0.36 * s * math.sin(a)),
                         (cx + 0.67 * s * math.cos(tip), cy + 0.67 * s * math.sin(tip))]), col)


def x_cross(ic, cx, cy, s):
    """An X of two crossed strokes, one thick and one thin, like a serif X."""
    w1, w2 = 0.22 * s, 0.12 * s
    enamel(ic, poly([(cx - 0.72 * s, cy - 0.86 * s), (cx - 0.72 * s + w1 * 1.4, cy - 0.86 * s), (cx + 0.72 * s, cy + 0.86 * s), (cx + 0.72 * s - w1 * 1.4, cy + 0.86 * s)]), INK)
    enamel(ic, poly([(cx + 0.72 * s, cy - 0.86 * s), (cx + 0.72 * s - w2 * 1.4, cy - 0.86 * s), (cx - 0.72 * s, cy + 0.86 * s), (cx - 0.72 * s + w2 * 1.4, cy + 0.86 * s)]), ORA)


# -- emblems added in round SKEUOPEAR SR3 (2026-12-01) for the set-* parts the user sent back ("Redo all three") ---------
def keys_leap(ic, cx, cy, s):
    """Three keycaps in a row and an orange arrow leaping from the first straight to the last: a short cut."""
    from .kit import ring_sector
    for k, dx in enumerate((-0.66, 0.0, 0.66)):
        x, y = cx + dx * s, cy + 0.46 * s
        enamel(ic, rrect(x - 0.27 * s, y - 0.27 * s, 0.54 * s, 0.54 * s, 0.1 * s), "#8a909a")
        enamel(ic, rrect(x - 0.19 * s, y - 0.24 * s, 0.38 * s, 0.36 * s, 0.07 * s), WHITE if k != 1 else "#d8d4c8", wire=2.2)
    acx, acy, ro, ri = cx, cy + 0.06 * s, 0.7 * s, 0.5 * s
    enamel(ic, ring_sector(acx, acy, ro, ri, 196, 318), ORA)
    a = math.radians(318)
    mx, my = acx + (ro + ri) / 2 * math.cos(a), acy + (ro + ri) / 2 * math.sin(a)
    enamel(ic, poly([(mx - 0.26 * s, my - 0.02 * s), (mx + 0.2 * s, my - 0.14 * s), (mx + 0.08 * s, my + 0.3 * s)]), ORA)


def plugs_spark(ic, cx, cy, s):
    """Two cable plugs meeting nose to nose, a yellow spark leaping the gap between them: a live connection."""
    for sx in (-1, 1):
        xc = cx + sx * 0.9 * s
        enamel(ic, rrect(xc - 0.1 * s, cy - 0.2 * s, 0.2 * s, 0.4 * s, 0.06 * s), BLUE)
        x0 = cx + sx * 0.72 * s
        enamel(ic, rrect(min(x0, x0 - sx * 0.4 * s), cy - 0.38 * s, 0.4 * s, 0.76 * s, 0.12 * s), INK)
        x1 = cx + sx * 0.32 * s
        enamel(ic, rrect(min(x1, x1 - sx * 0.14 * s), cy - 0.22 * s, 0.14 * s, 0.44 * s, 0.05 * s), "#c8ccd2", wire=2.2)
    enamel(ic, poly([(cx + 0.1 * s, cy - 0.78 * s), (cx - 0.2 * s, cy + 0.08 * s), (cx + 0.05 * s, cy + 0.08 * s),
                     (cx - 0.1 * s, cy + 0.78 * s), (cx + 0.2 * s, cy - 0.08 * s), (cx - 0.05 * s, cy - 0.08 * s)]), YEL, wire=2.2)


# -- emblems added in round SKEUOPEAR SR4 (2026-12-01) ----------------------------------------------------------------
def exit_run(ic, cx, cy, s):
    """The green exit sign: a white figure running out through a doorway, an arrow pointing the way out."""
    enamel(ic, rrect(cx - 0.96 * s, cy - 0.74 * s, 1.92 * s, 1.48 * s, 0.14 * s), GRN)
    P = lambda u, v: f"{f(cx + u * s)} {f(cy + v * s)}"
    # the doorway: a white frame, open at the floor
    ic.path(f"M{P(0.3, 0.6)}V{f(cy - 0.58 * s)}H{f(cx + 0.82 * s)}V{f(cy + 0.6 * s)}H{f(cx + 0.72 * s)}V{f(cy - 0.48 * s)}"
            f"H{f(cx + 0.4 * s)}V{f(cy + 0.6 * s)}Z", fill=WHITE)
    rc = ' stroke-linecap="round" stroke-linejoin="round"'
    ic.path(circle(cx - 0.02 * s, cy - 0.4 * s, 0.13 * s), fill=WHITE)
    ic.path(f"M{P(-0.06, -0.2)}L{P(-0.26, 0.14)}", stroke=WHITE, sw=0.2 * s, extra=rc)
    ic.path(f"M{P(-0.08, -0.16)}L{P(0.12, -0.02)}L{P(0.22, -0.2)}", stroke=WHITE, sw=0.11 * s, extra=rc)
    ic.path(f"M{P(-0.12, -0.14)}L{P(-0.36, -0.06)}L{P(-0.5, 0.08)}", stroke=WHITE, sw=0.11 * s, extra=rc)
    ic.path(f"M{P(-0.26, 0.14)}L{P(0.0, 0.26)}L{P(0.0, 0.52)}", stroke=WHITE, sw=0.12 * s, extra=rc)
    ic.path(f"M{P(-0.26, 0.14)}L{P(-0.44, 0.36)}L{P(-0.7, 0.42)}", stroke=WHITE, sw=0.12 * s, extra=rc)
    # the way-out arrow above the runner
    ic.path(poly([(cx - 0.78 * s, cy - 0.6 * s), (cx - 0.46 * s, cy - 0.6 * s), (cx - 0.46 * s, cy - 0.68 * s),
                  (cx - 0.28 * s, cy - 0.54 * s), (cx - 0.46 * s, cy - 0.4 * s), (cx - 0.46 * s, cy - 0.48 * s),
                  (cx - 0.78 * s, cy - 0.48 * s)]), fill=WHITE)


def sunrise(ic, cx, cy, s):
    """The sun coming up behind two rolling hills, its rays fanning out: the day starting."""
    h = cy + 0.24 * s
    rays = ""
    for ang in (210, 240, 270, 300, 330):
        a = math.radians(ang)
        tip = (cx + 0.98 * s * math.cos(a), h + 0.98 * s * math.sin(a))
        l = (cx + 0.64 * s * math.cos(a - 0.17), h + 0.64 * s * math.sin(a - 0.17))
        r = (cx + 0.64 * s * math.cos(a + 0.17), h + 0.64 * s * math.sin(a + 0.17))
        rays += poly([l, tip, r]) + " "
    enamel(ic, rays, ORA)
    enamel(ic, f"M{f(cx - 0.52 * s)} {f(h + 0.1 * s)}A{f(0.52 * s)} {f(0.52 * s)} 0 0 1 {f(cx + 0.52 * s)} {f(h + 0.1 * s)}Z", YEL)
    P = lambda u, v: f"{f(cx + u * s)} {f(cy + v * s)}"
    enamel(ic, f"M{P(-0.96, 0.86)}V{f(cy + 0.3 * s)}C{P(-0.6, 0.06)} {P(-0.2, 0.18)} {P(0.1, 0.4)}C{P(0.4, 0.22)} {P(0.76, 0.1)} {P(0.96, 0.24)}"
                 f"V{f(cy + 0.86 * s)}Z", "#7ac05a")
    enamel(ic, f"M{P(-0.96, 0.86)}V{f(cy + 0.62 * s)}C{P(-0.5, 0.4)} {P(0.3, 0.42)} {P(0.96, 0.6)}V{f(cy + 0.86 * s)}Z", GRN)


def steps_up(ic, cx, cy, s):
    """A flight of three stairs, an orange arrow climbing over them to the top: moving up a version."""
    P = lambda u, v: (cx + u * s, cy + v * s)
    enamel(ic, poly([P(-0.92, 0.88), P(-0.92, 0.48), P(-0.34, 0.48), P(-0.34, 0.08), P(0.24, 0.08), P(0.24, -0.32),
                     P(0.92, -0.32), P(0.92, 0.88)]), BLUE)
    enamel(ic, rrect(cx - 0.92 * s, cy + 0.48 * s, 1.84 * s, 0.1 * s, 0.03 * s), TEAL, wire=1.6)
    enamel(ic, rrect(cx - 0.34 * s, cy + 0.08 * s, 1.26 * s, 0.1 * s, 0.03 * s), TEAL, wire=1.6)
    enamel(ic, rrect(cx + 0.24 * s, cy - 0.32 * s, 0.68 * s, 0.1 * s, 0.03 * s), TEAL, wire=1.6)
    # the arrow: a shaft at 45° from the lowest step towards the top right, a broad head
    a = math.radians(-45)
    ux, uy, nx, ny = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
    x0, y0 = cx - 0.78 * s, cy + 0.2 * s
    L1, L2, w, hw = 0.8 * s, 1.1 * s, 0.1 * s, 0.3 * s
    pts = [(x0 + nx * w, y0 + ny * w), (x0 + ux * L1 + nx * w, y0 + uy * L1 + ny * w), (x0 + ux * L1 + nx * hw, y0 + uy * L1 + ny * hw),
           (x0 + ux * L2, y0 + uy * L2), (x0 + ux * L1 - nx * hw, y0 + uy * L1 - ny * hw), (x0 + ux * L1 - nx * w, y0 + uy * L1 - ny * w),
           (x0 - nx * w, y0 - ny * w)]
    enamel(ic, poly(pts), ORA)


def screen_x(ic, cx, cy, s):
    """A display on its stand with a bold X filling the screen: the X display server."""
    enamel(ic, rrect(cx - 0.18 * s, cy + 0.42 * s, 0.36 * s, 0.34 * s, 0.04 * s), "#9aa0a8", wire=2.2)
    enamel(ic, rrect(cx - 0.56 * s, cy + 0.72 * s, 1.12 * s, 0.16 * s, 0.08 * s), "#9aa0a8", wire=2.2)
    enamel(ic, rrect(cx - 0.94 * s, cy - 0.86 * s, 1.88 * s, 1.32 * s, 0.12 * s), INK)
    enamel(ic, rrect(cx - 0.78 * s, cy - 0.72 * s, 1.56 * s, 1.04 * s, 0.06 * s), BLUE, wire=2.2)
    w, hx, hy, yc = 0.11 * s, 0.4 * s, 0.4 * s, cy - 0.2 * s
    for sx in (-1, 1):
        enamel(ic, poly([(cx - sx * hx - w, yc - hy), (cx - sx * hx + w, yc - hy), (cx + sx * hx + w, yc + hy), (cx + sx * hx - w, yc + hy)]),
               ORA if sx > 0 else YEL, wire=2.2)
