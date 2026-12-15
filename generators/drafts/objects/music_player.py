"""Music player (Elisa): three different objects.
a  Jukebox — an arched cabinet with glowing coloured tubes round its window, a record inside, chrome grille below.
b  Turntable — a walnut record player seen from above: the black disc with its red label, the tone arm on the groove.
c  Cassette walkman — a blue pocket tape player with the cassette behind its window, orange headphones on a band.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, polar, poly, f, shade, mix
from .shapes import ellipse

TITLES = {"a": "Jukebox", "b": "Turntable", "c": "Cassette walkman"}


def a() -> str:
    ic = Icon()
    ic.contact(128, 224, 88, 8, 0.6)
    wood = ic.lin([(0, "#8a3a1a"), (0.3, "#d07a44"), (0.6, "#9a4a22"), (1, "#4a1806")], 42, 0, 214, 0)
    # cabinet: arched top, straight sides
    cab = "M42 214V104C42 50 82 22 128 22C174 22 214 50 214 104V214Z"
    ic.solid(cab, wood, "#200802", 1.5)
    # glowing tubes following the arch (three bands: orange, yellow, red), each its own filled arch band
    for k, (col, r_out, w) in enumerate((("#ff8a2a", 80, 7), ("#ffd23a", 71, 6), ("#ff4a3a", 63, 6))):
        ri = r_out - w
        band = (f"M{128 - r_out} 200V104A{r_out} {r_out} 0 0 1 {128 + r_out} 104V200H{128 + ri}V104A{ri} {ri} 0 0 0 {128 - ri} 104V200Z")
        ic.solid(band, ic.lin([(0, shade(col, 0.6)), (0.5, col), (1, shade(col, -0.3))], 128 - r_out, 0, 128 + r_out, 0), shade(col, -0.65), 0.8)
        ic.path(f"M{128 - r_out + w * 0.4} 196V104A{r_out - w * 0.6} {r_out - w * 0.6} 0 0 1 {128 - 10} {104 - r_out + w * 0.6}",
                stroke="#fff", sw=1.2, op=0.55)
    # the window: dark glass with a record lying behind it
    ic.solid("M74 132V104C74 74 98 56 128 56C158 56 182 74 182 104V132Z", ic.lin([(0, "#2a1a2a"), (1, "#0c060c")], 0, 56, 0, 132), "#000", 1.2)
    ic.path(ellipse(128, 118, 40, 10), fill="#0a0a0c")
    for r in (36, 30, 24):
        ic.path(ellipse(128, 118, r, r / 4), fill="none", stroke="#2a2a30", sw=0.8)
    ic.path(ellipse(128, 118, 11, 2.8), fill="#d8342a")
    ic.path("M84 100C90 80 104 68 120 64", stroke="#fff", sw=2.4, op=0.35, extra=' stroke-linecap="round"')
    # selector strip: a row of small cream title cards
    ic.solid(rrect(74, 138, 108, 18, 2), "#2a1206", "#1a0802", 1)
    for k in range(6):
        ic.path(rrect(78 + k * 17.2, 141, 14, 12, 1), fill=ic.lin([(0, "#fffbe8"), (1, "#e6dcb8")], 0, 141, 0, 153))
        ic.path(rrect(80 + k * 17.2, 145, 10, 1.6, 0.8), fill="#8a3a2a")
    # chrome grille: vertical bars (repetition) in a rounded frame
    ic.solid(rrect(74, 162, 108, 40, 6), ic.lin([(0, "#f2f4f6"), (1, "#7a8088")], 0, 162, 0, 202), "#1a1c1f", 1.1)
    for k in range(11):
        x = 80 + k * 9.6
        ic.path(rrect(x, 166, 4.6, 32, 2.3), fill=ic.lin([(0, "#3a3d42"), (0.5, "#9aa0a8"), (1, "#2a2d31")], x, 0, x + 4.6, 0))
    ic.path("M44.8 104C44.8 54 84 24.8 128 24.8", stroke="#ffd2a8", sw=1.4, op=0.55, extra=' stroke-linecap="round"')
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 224, 116, 8, 0.6)
    # plinth: a walnut box in slight perspective, an aluminium top plate
    ic.solid(poly([(20, 66), (236, 66), (248, 204), (8, 204)]), ic.lin([(0, "#e2e5e8"), (1, "#9aa1a8")], 0, 66, 0, 204), "#1d1f22", 1.4)
    ic.solid("M8 204H248V218Q248 222 244 222H12Q8 222 8 218Z", ic.lin([(0, "#a8683a"), (0.5, "#7a4420"), (1, "#3e1e08")], 0, 204, 0, 222),
             "#1f0e04", 1.3)
    ic.path("M22 68.4H234", stroke="#fff", sw=1.3, op=0.8)
    # platter and record (an ellipse: the top seen at an angle)
    cx, cy, rx, ry = 106, 138, 84, 58
    ic.path(ellipse(cx + 3, cy + 6, rx + 2, ry + 2), fill="#000", op=0.3)
    ic.path(ellipse(cx, cy + 3, rx + 2, ry + 2), fill="#6a7078")
    ic.solid(ellipse(cx, cy, rx, ry), ic.rad([(0, "#2a2a2e"), (0.7, "#121214"), (1, "#050506")], cx, cy, rx, sy=ry / rx), "#000", 1)
    for k in range(9):
        r = rx * (0.92 - k * 0.065)
        ic.path(ellipse(cx, cy, r, r * ry / rx), fill="none", stroke="#2c2c32" if k % 2 else "#1c1c20", sw=1.1)
    ic.path(f"M{cx - rx * 0.75} {cy - ry * 0.2}A{rx * 0.8} {ry * 0.8} 0 0 1 {cx - rx * 0.1} {cy - ry * 0.78}", stroke="#8a8a96", sw=3,
            op=0.45, extra=' stroke-linecap="round"')
    ic.solid(ellipse(cx, cy, 24, 16.5), ic.rad([(0, "#ff7a6a"), (1, "#b01e14")], cx - 6, cy - 6, 28, sy=0.7), "#3a0606", 0.8)
    ic.path(ellipse(cx, cy, 15, 10), fill="none", stroke="#ffd0c8", sw=0.9, op=0.7)
    ic.path(ellipse(cx, cy, 2.8, 2), fill="#d8dce0", stroke="#2a2d31", sw=0.6)
    # tone arm: pivot base at the right, a long arm reaching to the groove, a headshell
    px, py = 210, 92
    ic.solid(circle(px, py, 15), ic.rad([(0, "#ffffff"), (0.5, "#b5bbc2"), (1, "#4a5056")], px - 5, py - 5, 18), "#1d1f22", 1.2)
    ic.path(circle(px, py, 6), fill="#2a2d31")
    arm = "M206 96L150 168L156 172L214 100Z"
    ic.solid(arm, ic.lin([(0, "#f2f4f6"), (0.5, "#a8aeb5"), (1, "#5a6067")], 150, 0, 214, 0), "#1d1f22", 1)
    ic.solid(poly([(140, 166), (160, 170), (156, 186), (138, 180)]), ic.lin([(0, "#3a3d42"), (1, "#111214")], 0, 166, 0, 186), "#000", 1)
    ic.solid(rrect(214, 80, 18, 12, 3), ic.lin([(0, "#3a3d42"), (1, "#111214")], 0, 80, 0, 92), "#000", 1)
    # speed knob and a red start light
    ic.solid(circle(222, 186, 9), ic.rad([(0, "#fff"), (1, "#7a8088")], 219, 183, 11), "#1d1f22", 1)
    ic.path(circle(34, 188, 4), fill=ic.rad([(0, "#ffb0a0"), (1, "#c8261a")], 33, 187, 5))
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 224, 96, 8, 0.55)
    # headphone band arching behind the player, pads on either side
    ic.path("M44 150C40 60 216 60 212 150", stroke="#2a2d31", sw=12, extra=' stroke-linecap="round"')
    ic.path("M44 150C40 60 216 60 212 150", stroke=ic.lin([(0, "#c9cdd2"), (0.5, "#f2f4f6"), (1, "#7a8088")], 40, 0, 216, 0), sw=8,
            extra=' stroke-linecap="round"')
    for x in (30, 198):
        ic.solid(rrect(x, 132, 28, 52, 12), ic.lin([(0, "#ffb04a"), (0.5, "#f08a1c"), (1, "#a8500a")], x, 0, x + 28, 0), "#4a2002", 1.3)
        for k in range(5):
            ic.path(f"M{x + 6} {142 + k * 8}H{x + 22}", stroke=mix("#a8500a", "#f08a1c", 0.5), sw=1.4, extra=' stroke-linecap="round"')
    # the player body: blue metal, slight rounded box
    X, Y, W, H = 62, 96, 132, 122
    ic.solid(rrect(X, Y, W, H, 12), ic.lin([(0, "#5a9ae0"), (0.5, "#2f6ab4"), (1, "#163c6e")], 0, Y, 0, Y + H), "#0a1a30", 1.5)
    ic.path(f"M{X + 12} {Y + 2}H{X + W - 12}", stroke="#cfe6ff", sw=1.4, op=0.8)
    # cassette window: smoked glass with the tape inside (two reels, the tape window)
    ic.solid(rrect(X + 12, Y + 14, W - 24, 66, 6), ic.lin([(0, "#2a2c30"), (1, "#0c0d0f")], 0, Y + 14, 0, Y + 80), "#000", 1.1)
    ic.path(rrect(X + 18, Y + 20, W - 36, 54, 4), fill=ic.lin([(0, "#e8e2d0"), (1, "#bdb49a")], 0, Y + 20, 0, Y + 74))
    ic.path(rrect(X + 24, Y + 24, W - 48, 10, 2), fill="#d8342a")
    ic.path(rrect(X + 40, Y + 40, W - 80, 24, 5), fill="#2a2620")
    for cx in (X + 48, X + W - 48):
        ic.path(circle(cx, Y + 52, 9), fill="#5a4a3a")
        ic.path(circle(cx, Y + 52, 5), fill="#f3ecd8")
        for k in range(6):
            x0, y0 = polar(cx, Y + 52, 5, k * 60)
            x1, y1 = polar(cx, Y + 52, 2.5, k * 60)
            ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#5a4a3a", sw=1.2)
    ic.path(f"M{X + 16} {Y + 18}L{X + 60} {Y + 18}L{X + 20} {Y + 64}Z", fill="#fff", op=0.12)
    # transport keys along the bottom (repetition) with simple designed marks
    for k in range(4):
        kx = X + 14 + k * 27
        ic.solid(rrect(kx, Y + 88, 22, 22, 4), ic.lin([(0, "#f2f4f6"), (1, "#9aa1a9")], 0, Y + 88, 0, Y + 110), "#1d1f22", 1)
        cx, cy = kx + 11, Y + 99
        if k == 0:
            ic.path(poly([(cx - 5, cy - 5), (cx + 5, cy), (cx - 5, cy + 5)]), fill="#2a2d31")
        elif k == 1:
            ic.path(rrect(cx - 5, cy - 5, 10, 10, 1), fill="#2a2d31")
        elif k == 2:
            ic.path(poly([(cx - 6, cy - 5), (cx, cy), (cx - 6, cy + 5)]) + poly([(cx, cy - 5), (cx + 6, cy), (cx, cy + 5)]), fill="#2a2d31")
        else:
            ic.path(circle(cx, cy, 4.5), fill="#d8342a")
    # cable from the jack to the right pad
    ic.path(f"M{X + W - 10} {Y}C{X + W} {Y - 16} 214 120 212 132", stroke="#1a1c1f", sw=2.4)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
