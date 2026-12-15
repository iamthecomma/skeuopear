"""Keyboard: three different objects (also input-keyboard-virtual).
a  Mechanical keyboard — a walnut-framed board in perspective, cream keycaps with an orange escape and a teal return key.
b  Split keyboard — two graphite halves tented apart, each on its own leather palm rest, a coiled cable joining them.
c  Glass keyboard — keys of light on a black glass panel (the virtual keyboard), one key glowing as it is touched.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, shade, f
from .shapes import ellipse

TITLES = {"a": "Mechanical keyboard", "b": "Split keyboard", "c": "Glass keyboard"}
WALNUT = "#6e4126"
CREAM = "#efe6d0"


def keys_persp(ic: Icon, top, bot, xl_top, xl_bot, rows, cols, cap, colour_at=None, gap=1.2):
    """Rows of keycaps on a plane seen from the front-top: each row wider than the one behind it."""
    for r in range(rows):
        t0, t1 = r / rows, (r + 1) / rows
        y0, y1 = top + (bot - top) * t0 + gap, top + (bot - top) * t1 - gap
        xl = xl_top + (xl_bot - xl_top) * (t0 + t1) / 2
        xr = 256 - xl
        kw = (xr - xl) / cols
        for c in range(cols):
            x0 = xl + c * kw + gap
            col = colour_at(r, c) if colour_at else cap
            ic.path(rrect(x0, y0 + 2.2, kw - 2 * gap, y1 - y0, 2.4), fill=shade(col, -0.45))
            ic.path(rrect(x0, y0, kw - 2 * gap, y1 - y0 - 1.4, 2.4), fill=ic.lin([(0, shade(col, 0.3)), (1, col)], 0, y0, 0, y1))


def a() -> str:
    ic = Icon()
    ic.contact(128, 206, 120, 8, 0.6)
    ic.solid(poly([(34, 70), (222, 70), (250, 186), (6, 186)]), ic.lin([(0, shade(WALNUT, 0.25)), (1, shade(WALNUT, -0.35))], 0, 70, 0, 186), "#1e0f05", 1.4)
    ic.solid(poly([(6, 186), (250, 186), (246, 200), (10, 200)]), ic.lin([(0, shade(WALNUT, -0.2)), (1, shade(WALNUT, -0.55))], 0, 186, 0, 200), "#1e0f05", 1.2)
    ic.path(poly([(42, 78), (214, 78), (238, 178), (18, 178)]), fill="#2a1a0e")

    def colour(r, c):
        if r == 0 and c == 0:
            return "#e8743a"
        if r == 2 and c == 11:
            return "#2aa8a0"
        if r == 4 and 3 <= c <= 8:
            return "#d8ccb0"
        return CREAM
    keys_persp(ic, 80, 176, 44, 20, 5, 12, CREAM, colour)
    ic.path("M36 71.6H220", stroke="#d8a878", sw=1.1)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 214, 120, 7, 0.55)
    ic.path("M110 150C120 180 136 180 146 150", stroke="#050506", sw=5)
    ic.path("M110 150C120 180 136 180 146 150", stroke="#58c8f2", sw=2.6)
    for s in (-1, 1):
        with ic.group(transform=f"rotate({s * 12} {128 + s * 64} 130)"):
            x0 = 128 + s * 64 - 56
            # palm rest
            ic.solid(rrect(x0 + 4, 156, 104, 34, 14), ic.lin([(0, "#8a5a34"), (1, "#4a2a14")], 0, 156, 0, 190), "#1e0f05", 1.2)
            ic.path(rrect(x0 + 8, 160, 96, 26, 11), stroke="#e8c898", sw=1, extra=' stroke-dasharray="3.5 2.5"')
            ic.solid(rrect(x0, 70, 112, 92, 12), ic.lin([(0, "#5a5f66"), (0.5, "#3a3d42"), (1, "#16171a")], 0, 70, 0, 162), "#000", 1.4)
            ic.path(f"M{x0 + 12} 71.6H{x0 + 100}", stroke="#9aa0a7", sw=1)
            for r in range(4):
                for c in range(5):
                    kx, ky = x0 + 9 + c * 19.4, 80 + r * 19
                    col = "#e8743a" if (r, c) == ((0, 0) if s < 0 else (2, 4)) else "#d9dce0"
                    ic.path(rrect(kx, ky + 1.6, 17, 16, 3), fill="#0b0c0e")
                    ic.path(rrect(kx, ky, 17, 15, 3), fill=ic.lin([(0, shade(col, 0.2)), (1, shade(col, -0.15))], 0, ky, 0, ky + 15))
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 200, 118, 7, 0.5)
    X, Y, W, H = 8, 70, 240, 124
    ic.solid(rrect(X, Y, W, H, 14), ic.lin([(0, "#2a2c30"), (1, "#050506")], 0, Y, 0, Y + H), "#000", 1.4)
    ic.path(rrect(X + 4, Y + 4, W - 8, H - 8, 11), fill=ic.lin([(0, "#16181c"), (1, "#0b0c0e")], 0, Y, 0, Y + H))
    # keys of light: outlines in a cool blue, letters as small bars
    rows = [(10, 0), (10, 6), (9, 16), (7, 26)]
    kw, kh = 20.4, 20
    for r, (n, off) in enumerate(rows):
        for c in range(n):
            x, y = X + 14 + off + c * (kw + 2), Y + 12 + r * (kh + 4)
            lit = (r, c) == (1, 4)
            ic.path(rrect(x, y, kw, kh, 4), fill="#1a3a5a" if not lit else "#58c8f2")
            ic.path(rrect(x + 1.2, y + 1.2, kw - 2.4, kh - 2.4, 3), fill="#0e1a28" if not lit else "#bfeaff")
            ic.path(rrect(x + kw / 2 - 3, y + kh / 2 - 1.2, 6, 2.4, 1.2), fill="#58c8f2" if not lit else "#0e3a5a")
    ic.path(rrect(X + 56, Y + 108, 128, 8, 4), fill="#1a3a5a")
    # a soft glow around the touched key (radial, light colour only)
    gx, gy = X + 14 + 6 + 4 * (kw + 2) + kw / 2, Y + 12 + (kh + 4) + kh / 2
    ic.path(circle(gx, gy, 26), fill=ic.rad([(0, "#58c8f2", 0.45), (1, "#58c8f2", 0)], gx, gy, 26))
    ic.path(f"M{X + 18} {Y + 2}H{X + W - 18}", stroke="#8a8f96", sw=1)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
