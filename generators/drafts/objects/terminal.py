"""Terminal: three different objects.
a  Aluminium & glass — a machined aluminium display with a black glass screen and a clean white prompt (the 10.8 product look).
b  Retro CRT — a putty-coloured video terminal with a curved green phosphor screen, vents and a power light.
c  Teleprinter paper — a sheet of fanfold printout with tractor holes, green bars and the last line waiting at the prompt.
"""
from __future__ import annotations
from .kit import Icon, rrect, rrect_top, top_sheet, inset, circle, poly, f

TITLES = {"a": "Aluminium & glass", "b": "Retro CRT", "c": "Teleprinter paper"}


def chevron(x, y, w, h):
    """The '>' of a prompt as a polyline (drawn with a stroke of the caller's width)."""
    return f"M{f(x)} {f(y)}L{f(x + w)} {f(y + h / 2)}L{f(x)} {f(y + h)}"


def a() -> str:
    ic = Icon()
    ic.contact(128, 214, 106, 10, 0.55)
    X, Y, W, H, R = 22, 42, 212, 166, 16
    # machined bezel: dark rim, banded aluminium, light inner edge
    ic.path(rrect(X - 1.5, Y - 1.5, W + 3, H + 3, R + 1.5), fill="#16171a", op=0.9)
    ic.path(rrect(X, Y, W, H, R), fill=ic.lin([(0, "#f7f8fa"), (0.42, "#dfe2e6"), (0.5, "#c6cacf"), (1, "#b7bbc1")], 0, Y, 0, Y + H))
    ic.path(inset(X, Y, W, H, R, 1.2), stroke=ic.lin([(0, "#fff", 0.95), (0.35, "#fff", 0.25), (1, "#fff", 0.5)], 0, Y, 0, Y + H), sw=1.6)
    # recess around the glass: shade on the upper lip, light on the lower one
    sx, sy, sw_, sh, sr = 37, 57, 182, 136, 6
    ic.path(rrect(sx - 3, sy - 3, sw_ + 6, sh + 6, sr + 3), fill=ic.lin([(0, "#5c6067"), (0.5, "#8d9198"), (1, "#fbfcfd")], 0, sy - 3, 0, sy + sh + 3))
    screen = rrect(sx, sy, sw_, sh, sr)
    ic.path(screen, fill=ic.lin([(0, "#2c3036"), (0.35, "#101215"), (1, "#020203")], 0, sy, 0, sy + sh))
    ic.path(rrect_top(sx, sy, sw_, 14, sr), fill=ic.lin([(0, "#000", 0.6), (1, "#000", 0)], 0, sy, 0, sy + 14))
    # prompt: a mitred chevron and a bar, crisp white
    px, py = 56, 76
    ic.path(chevron(px, py, 20, 24), stroke="#f4f6f8", sw=7.5, extra=' stroke-linejoin="miter" stroke-linecap="butt"')
    ic.path(rrect(px + 30, py + 19, 22, 7, 0.8), fill="#f4f6f8")
    # the glass reflection: one clean diagonal sheet
    ic.path(top_sheet(sx, sy, sw_, sr, 30, 98),
            fill=ic.lin([(0, "#fff", 0.16), (1, "#fff", 0.03)], 0, sy, 0, sy + 98))
    ic.path(screen, stroke="#000", sw=1.2, op=0.8)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 220, 100, 9, 0.55)
    # plinth
    base = poly([(66, 192), (190, 192), (204, 216), (52, 216)])
    ic.path(base, fill=ic.lin([(0, "#a59a80"), (1, "#7d735d")], 0, 192, 0, 216), stroke="#4a4232", sw=1.5)
    ic.path("M54 214.5H202", stroke="#000", sw=1, op=0.25)
    # body
    X, Y, W, H, R = 28, 24, 200, 174, 28
    ic.path(rrect(X - 1.5, Y - 1.5, W + 3, H + 3, R + 1.5), fill="#4f4736")
    body = rrect(X, Y, W, H, R)
    ic.path(body, fill=ic.lin([(0, "#f4eedf"), (0.55, "#e2d8c1"), (1, "#c9bc9f")], 0, Y, 0, Y + H))
    ic.path(inset(X, Y, W, H, R, 1.3), stroke=ic.lin([(0, "#fff", 0.9), (0.5, "#fff", 0.15), (1, "#fff", 0.35)], 0, Y, 0, Y + H), sw=1.6)
    # chin: vents and power light
    for i in range(6):
        vx = 50 + i * 11
        ic.path(rrect(vx, 172, 6, 14, 3), fill="#8f846b")
        ic.path(f"M{vx + 1} {186.6}H{vx + 5}", stroke="#fff", sw=1, op=0.6)
    ic.path(circle(198, 179, 6.5), fill="#5d5442")
    ic.path(circle(198, 179, 5), fill=ic.rad([(0, "#d9ffc8"), (0.45, "#5fd35a"), (1, "#1f7a24")], 196.5, 177, 6))
    ic.path(circle(196.8, 177.2, 1.6), fill="#fff", op=0.85)
    # screen well (deep bevel) and the curved glass
    gx, gy, gw, gh, gr = 50, 44, 156, 114, 22
    ic.path(rrect(gx - 6, gy - 6, gw + 12, gh + 12, gr + 6), fill=ic.lin([(0, "#6e6552"), (0.55, "#b3a888"), (1, "#fbf6ea")], 0, gy - 6, 0, gy + gh + 6))
    glass = rrect(gx, gy, gw, gh, gr)
    ic.path(glass, fill=ic.rad([(0, "#15422a"), (0.6, "#0b2a1a"), (1, "#03100a")], 128, 101, 100, sx=1.0, sy=0.78))
    g = "#7dfca5"
    for x0, y0, w_ in ((66, 60, 64), (66, 74, 96), (66, 88, 46)):
        ic.path(rrect(x0, y0, w_, 6, 1.5), fill=g, op=0.42)
    px, py = 66, 106
    ic.path(chevron(px, py, 13, 18), stroke=g, sw=11, op=0.12, extra=' stroke-linejoin="round" stroke-linecap="round"')
    ic.path(chevron(px, py, 13, 18), stroke="#a8ffc4", sw=5.5, extra=' stroke-linejoin="miter"')
    ic.path(rrect(86, 104, 11, 22, 1), fill=g, op=0.25)
    ic.path(rrect(87.5, 105.5, 8, 19, 0.8), fill="#a8ffc4")
    # the bulge of the tube: a soft highlight across the top, darker corners
    ic.path(f"M{gx} {gy + 52}V{gy + gr}A{gr} {gr} 0 0 1 {gx + gr} {gy}H{gx + gw - gr}A{gr} {gr} 0 0 1 {gx + gw} {gy + gr}"
            f"V{gy + 46}C{gx + 110} {gy + 30} {gx + 46} {gy + 30} {gx} {gy + 52}Z",
            fill=ic.lin([(0, "#fff", 0.22), (1, "#fff", 0.02)], 0, gy, 0, gy + 50))
    ic.path(glass, stroke="#000", sw=1.4, op=0.75)
    ic.path(rrect_top(X, Y, W, 30, R), fill=ic.lin([(0, "#fff", 0.35), (1, "#fff", 0)], 0, Y, 0, Y + 30), op=0.6)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 100, 8, 0.5)
    X0, X1, T, B = 44, 212, 26, 206
    # the folded stack under the sheet: each fold shows as a thin edge, alternately lit and shaded
    for i, (dy, tone) in enumerate(((16, "#c9c8bf"), (12, "#efeee6"), (8, "#d4d3ca"), (4, "#f5f4ec"))):
        ic.path(rrect(X0 - 4 + i, B + dy - 6, X1 - X0 + 8 - 2 * i, 8, 1.5), fill=tone, stroke="#77766c", sw=0.9)
    # sheet with real tractor holes (even-odd), green bars and two tear-off perforations
    holes = " ".join(circle(cx, cy, 3.3) for cy in range(36, B, 13) for cx in (X0 + 8, X1 - 8))
    sheet = rrect(X0, T, X1 - X0, B - T, 2) + " " + holes
    ic.path(sheet, fill=ic.lin([(0, "#fdfdf9"), (1, "#ecebe3")], 0, T, 0, B), extra=' fill-rule="evenodd"')
    for k, y in enumerate(range(T + 4, B, 14)):
        if k % 2 == 0:
            ic.path(rrect(X0 + 17, y, X1 - X0 - 34, min(14, B - 2 - y), 0), fill="#cfe8c9", op=0.85)
    ink = "#2d3a48"
    rows = [(70, 34, 66), (70, 48, 92), (70, 62, 54), (70, 76, 80), (70, 132, 74), (70, 146, 98), (70, 160, 40)]
    for x0, y0, w_ in rows:
        ic.path(rrect(x0, y0 + 3, w_, 6, 1), fill=ink, op=0.55)
    ic.path(chevron(70, 174, 10, 14), stroke=ink, sw=4.2, extra=' stroke-linejoin="miter"')
    ic.path(rrect(86, 175, 8, 13, 0.6), fill=ink)
    # fold across the middle: shade above the crease, light below, and the perforation
    fy = 108
    ic.path(rrect(X0, fy - 16, X1 - X0, 16, 0), fill=ic.lin([(0, "#000", 0), (1, "#000", 0.12)], 0, fy - 16, 0, fy))
    ic.path(rrect(X0, fy, X1 - X0, 10, 0), fill=ic.lin([(0, "#fff", 0.7), (1, "#fff", 0)], 0, fy, 0, fy + 10))
    ic.path(f"M{X0} {fy}H{X1}", stroke="#8c8b80", sw=1.2, extra=' stroke-dasharray="4 3"')
    for x in (X0 + 16.5, X1 - 16.5):
        ic.path(f"M{x} {T}V{B}", stroke="#9a998e", sw=1, extra=' stroke-dasharray="3 3"')
    ic.path(sheet, stroke="#6d6c62", sw=1.3, extra=' fill-rule="evenodd"', fill="none")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
