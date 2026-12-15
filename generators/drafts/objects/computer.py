"""Computer: three different objects.
a  Tower and display — a graphite tower with its drive bay and lit power ring, standing beside a black display with a sea view.
b  All-in-one — a white gloss computer that is all screen, a speaker chin with a lamp, leaning on its sloped foot.
c  Home computer — a cream keyboard wedge: rows of keys in perspective, orange function keys, a vent and a striped badge.
"""
from __future__ import annotations
from .kit import Icon, rrect, inset, circle, ring, poly, shade, f
from .devkit import screen_picture, label_lines, lamp

TITLES = {"a": "Tower and display", "b": "All-in-one", "c": "Home computer"}
CREAM = "#e8dcc0"


def a() -> str:
    ic = Icon()
    ic.contact(124, 222, 112, 8, 0.6)
    # display: foot, neck, panel
    ic.solid(poly([(56, 204), (124, 204), (134, 218), (46, 218)]), ic.lin([(0, "#5a5f66"), (1, "#1f2124")], 0, 204, 0, 218), "#060607", 1.1)
    ic.solid(rrect(80, 160, 20, 46, 3), ic.lin([(0, "#2a2d31"), (0.4, "#5a5f66"), (1, "#1a1b1e")], 80, 0, 100, 0), "#060607", 1)
    X, Y, W, H = 12, 54, 156, 112
    ic.solid(rrect(X, Y, W, H, 7), ic.lin([(0, "#3a3d42"), (1, "#141517")], 0, Y, 0, Y + H), "#000", 1.3)
    ic.path(f"M{X + 6} {Y + 1.5}H{X + W - 6}", stroke="#8d939a", sw=1.1, extra=' stroke-linecap="round"')
    screen_picture(ic, X + 8, Y + 8, W - 16, H - 22, 2, "sea")
    # tower
    TX, TY, TW, TH = 178, 36, 64, 182
    ic.solid(rrect(TX, TY, TW, TH, 7), ic.lin([(0, "#6a6f76"), (0.3, "#43474d"), (1, "#1d1f22")], TX, 0, TX + TW, 0), "#000", 1.3)
    ic.path(f"M{TX + 5} {TY + 1.6}H{TX + TW - 5}", stroke="#c3c8ce", sw=1.2, extra=' stroke-linecap="round"')
    # drive bay with its eject slot
    ic.solid(rrect(TX + 8, TY + 16, TW - 16, 18, 2), ic.lin([(0, "#2a2d31"), (1, "#3d4046")], 0, TY + 16, 0, TY + 34), "#000", 0.8)
    ic.path(f"M{TX + 12} {TY + 25}H{TX + TW - 18}", stroke="#0b0c0d", sw=2)
    ic.path(rrect(TX + TW - 15, TY + 22, 5, 5, 1), fill="#8d939a")
    # power button with a lit blue ring
    pcx, pcy = TX + TW / 2, TY + 64
    ic.path(circle(pcx, pcy, 11), fill="#0b0c0d")
    ic.path(ring(pcx, pcy, 9.6, 7), fill="#7cc8ff", extra=' fill-rule="evenodd"')
    ic.path(circle(pcx, pcy, 6.4), fill=ic.rad([(0, "#9aa0a7"), (1, "#2a2d31")], pcx - 2, pcy - 2, 8))
    # vent slots down the lower front
    for k in range(9):
        vy = TY + 92 + k * 9
        ic.path(rrect(TX + 12, vy, TW - 24, 4, 2), fill="#0b0c0d")
        ic.path(f"M{TX + 13} {vy + 5}H{TX + TW - 13}", stroke="#5a5f66", sw=0.9)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 222, 84, 8, 0.6)
    # sloped foot behind, seen below the body
    ic.solid(poly([(102, 168), (154, 168), (176, 218), (80, 218)]), ic.lin([(0, "#c9cdd2"), (0.5, "#f4f5f7"), (1, "#b3b8be")], 80, 0, 176, 0), "#3a3d42", 1.2)
    ic.path("M82 216.6H174", stroke="#8d939a", sw=1)
    # the body: white gloss, all screen with a chin
    X, Y, W, H = 18, 22, 220, 170
    ic.solid(rrect(X, Y, W, H, 14), ic.lin([(0, "#ffffff"), (0.75, "#eef0f2"), (1, "#c3c7cc")], 0, Y, 0, Y + H), "#3a3d42", 1.4)
    ic.path(inset(X, Y, W, H, 14, 1.2), stroke="#fff", sw=1.3)
    sx, sy, sw_, sh = X + 10, Y + 10, W - 20, 124
    ic.path(rrect(sx, sy, sw_, sh, 4), fill="#0d0e10")
    screen_picture(ic, sx + 3, sy + 3, sw_ - 6, sh - 6, 2, "dusk")
    # the chin: a row of speaker holes either side of the lamp
    cy = Y + H - 18
    for k in range(10):
        for side in (-1, 1):
            hx = X + W / 2 + side * (22 + k * 7)
            ic.path(circle(hx, cy, 1.8), fill="#8d939a")
    lamp(ic, X + W / 2, cy, 3.2, "#5fe07a")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 214, 114, 8, 0.6)
    # the raised back with a vent grille and a striped badge
    ic.solid(poly([(44, 64), (212, 64), (218, 88), (38, 88)]), ic.lin([(0, shade(CREAM, -0.05)), (1, shade(CREAM, -0.25))], 0, 64, 0, 88), "#4f4736", 1.2)
    for k in range(14):
        ic.path(rrect(54 + k * 7, 70, 3.4, 12, 1.7), fill=shade(CREAM, -0.5))
    for i, col in enumerate(("#e2832a", "#c8322a", "#7a4a2a")):
        ic.path(poly([(170 + i * 9, 82), (176 + i * 9, 70), (182 + i * 9, 70), (176 + i * 9, 82)]), fill=col)
    # the top surface with the keyboard well
    top = poly([(38, 88), (218, 88), (238, 174), (18, 174)])
    ic.solid(top, ic.lin([(0, shade(CREAM, 0.25)), (1, CREAM)], 0, 88, 0, 174), "#4f4736", 1.2)
    well = poly([(46, 94), (210, 94), (226, 168), (30, 168)])
    ic.path(well, fill=shade(CREAM, -0.45))
    # keys: four rows in perspective, each row wider and taller towards the front
    rows = 4
    for r in range(rows):
        t0, t1 = r / rows, (r + 1) / rows
        y0 = 96 + t0 * 70 + 1
        y1 = 96 + t1 * 70 - 2
        xl, xr = 46 - 16 * (t0 + t1) / 2 + 3, 210 + 16 * (t0 + t1) / 2 - 3
        n = 12
        kw = (xr - xl) / n
        k = 0
        while k < n:
            span = 6 if (r == 3 and k == 3) else 1
            col = "#e2832a" if (k >= n - 2 and r < 3) else ("#b9ab8c" if (k == 0 or (r == 3 and k > 8)) else "#f7f0df")
            x0 = xl + k * kw + 1
            w = kw * span - 2
            h = y1 - y0
            ic.path(rrect(x0, y0 + 1.6, w, h, 2.4), fill=shade(col, -0.45))
            ic.path(rrect(x0, y0, w, h - 1.2, 2.4), fill=ic.lin([(0, shade(col, 0.4)), (1, col)], 0, y0, 0, y0 + h))
            ic.path(rrect(x0 + 2, y0 + 1.6, w - 4, h - 6, 1.6), fill=shade(col, 0.15))
            k += span
    # the front face: a darker band with the power lamp
    ic.solid(poly([(18, 174), (238, 174), (238, 196), (18, 196)]), ic.lin([(0, shade(CREAM, -0.2)), (1, shade(CREAM, -0.4))], 0, 174, 0, 196), "#4f4736", 1.2)
    ic.path("M20 175.4H236", stroke="#fff", sw=1, op=0.8)
    lamp(ic, 214, 185, 3.2, "#ff5a4a")
    label_lines(ic, 32, 183, [40], 0, 3, shade(CREAM, -0.55))
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
