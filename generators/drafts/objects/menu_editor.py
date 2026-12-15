"""Menu editor (KMenuEdit): three different objects.
a  Menu folder — an open oxblood leather menu, gold corners, a cream card listing dishes with dotted leaders to the prices.
b  Chalkboard sign — a wooden A-frame pavement sign, a slate board with a chalk list and a chalk tray.
c  Letter board — a black felt letter board in an oak frame, white letters pressed into the grooves, spare letters below.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, f, shade

TITLES = {"a": "Menu folder", "b": "Chalkboard sign", "c": "Letter board"}


def a() -> str:
    ic = Icon()
    ic.contact(128, 222, 116, 9, 0.6)
    leather = lambda x0, x1: ic.lin([(0, "#a83a2a"), (0.5, "#7a1e14"), (1, "#4a0e08")], x0, 30, x1, 220)
    # the two covers of the open folder, slightly V-shaped
    L = [(12, 44), (126, 36), (126, 216), (12, 208)]
    R = [(130, 36), (244, 44), (244, 208), (130, 216)]
    ic.solid(poly(L), leather(12, 126), "#1a0402", 1.5)
    ic.solid(poly(R), leather(130, 244), "#1a0402", 1.5)
    ic.solid(rrect(124, 34, 8, 184, 3), ic.lin([(0, "#3a0a04"), (0.5, "#8a2a1a"), (1, "#3a0a04")], 124, 0, 132, 0), "#1a0402", 1)
    # gold tooled border on each cover
    for pts in (L, R):
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pts
        ins = [(x0 + 6, y0 + 7), (x1 - 6, y1 + 7), (x2 - 6, y2 - 7), (x3 + 6, y3 - 7)] if x0 < 100 else \
              [(x0 + 6, y0 + 7), (x1 - 6, y1 + 7), (x2 - 6, y2 - 7), (x3 + 6, y3 - 7)]
        ic.path(poly(ins), fill="none", stroke="#e8c45a", sw=1.4)
    # cream cards tucked in: left = title card, right = dish list
    card = ic.lin([(0, "#fffaf0"), (1, "#e6dcc4")], 0, 50, 0, 200)
    ic.solid(poly([(26, 58), (114, 52), (114, 198), (26, 192)]), card, "#6a5a3a", 1)
    ic.solid(poly([(142, 52), (230, 58), (230, 192), (142, 198)]), card, "#6a5a3a", 1)
    # left card: a title band and a little fork-and-knife device drawn as shapes
    ic.path(rrect(44, 80, 52, 8, 4), fill="#7a1e14")
    ic.path(rrect(52, 94, 36, 4, 2), fill="#a8946a")
    ic.solid("M62 120V150H66V120Q66 112 64 108Q62 112 62 120Z", "#8a6a1a", "#4a3a0a", 0.6)
    ic.solid("M74 108V122Q74 128 77 128V150H81V128Q84 128 84 122V108H82V120H80V108H78V120H76V108Z", "#8a6a1a", "#4a3a0a", 0.6)
    # right card: dishes with dotted leaders and prices
    for k in range(6):
        y = 74 + k * 19
        w = (30, 22, 26, 18, 28, 20)[k]
        ic.path(rrect(152, y, w, 5, 2.5), fill="#3a2a1a")
        for d in range(int((200 - (156 + w)) / 5)):
            ic.path(circle(158 + w + d * 5, y + 4, 0.9), fill="#8a7a5a")
        ic.path(rrect(204, y, 16, 5, 2.5), fill="#7a1e14")
    # gold corner protectors on the outer corners
    for (x, y), sx, sy in (((12, 44), 1, 1), ((244, 44), -1, 1), ((12, 208), 1, -1), ((244, 208), -1, -1)):
        ic.solid(poly([(x, y), (x + sx * 18, y), (x, y + sy * 18)]), ic.lin([(0, "#fff0a8"), (1, "#b8860a")], x, y, x + sx * 18, y + sy * 18),
                 "#4a3002", 0.9)
    # a silk cord bookmark hanging from the spine
    ic.path("M128 210C130 222 124 232 132 240", stroke="#2a0a04", sw=4.4, extra=' stroke-linecap="round"')
    ic.path("M128 210C130 222 124 232 132 240", stroke="#e8c45a", sw=2.6, extra=' stroke-linecap="round"')
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 230, 104, 7, 0.6)
    wood = lambda x0, x1: ic.lin([(0, "#e8b47a"), (0.45, "#b07a42"), (1, "#5e3412")], x0, 0, x1, 0)
    # back leg peeking out behind (the other half of the A)
    ic.solid(poly([(176, 24), (190, 24), (234, 226), (220, 226)]), ic.lin([(0, "#7a4a1e"), (1, "#4a2a0e")], 176, 0, 234, 0), "#1f0e04", 1.2)
    # front frame: a trapezoid, wider at the bottom
    frame = poly([(64, 20), (192, 20), (226, 224), (30, 224)])
    ic.solid(frame, wood(30, 226), "#1f0e04", 1.5)
    ic.path("M68 22.2H188", stroke="#ffe8c8", sw=1.3, op=0.8)
    # the slate board inside the frame
    board = poly([(74, 32), (182, 32), (204, 176), (52, 176)])
    ic.path(board, fill=ic.lin([(0, "#3a3f3c"), (1, "#1a1e1c")], 0, 32, 0, 176))
    ic.path(board, fill="none", stroke="#0e100f", sw=1.6)
    # chalk smudge (faint, translucent), title underline, list rows with bullets
    ic.path("M80 120C110 108 150 130 190 116L194 140C150 150 110 132 70 146Z", fill="#ffffff", op=0.06)
    ic.path("M96 48C108 44 120 52 132 46S152 50 160 46", stroke="#f6f4ea", sw=3.4, extra=' stroke-linecap="round" stroke-linejoin="round"')
    ic.path("M92 60H166", stroke="#f6c8d0", sw=1.6, extra=' stroke-linecap="round"')
    for k in range(4):
        y = 80 + k * 22
        x0 = 82 - k * 3.2
        w = (68, 52, 74, 58)[k]
        ic.path(circle(x0, y, 3), fill=("#f6e08a", "#a8e0f6", "#f6c8d0", "#c8f0b0")[k])
        ic.path(f"M{x0 + 10} {y}C{x0 + 20} {y - 4} {x0 + 30} {y + 3} {x0 + 40} {y - 1}S{x0 + 10 + w - 10} {y + 2} {x0 + 10 + w} {y - 1}",
                stroke="#eeece4", sw=2.4, extra=' stroke-linecap="round"')
    # chalk tray across the bottom of the board, with a stick of chalk
    ic.solid(rrect(46, 176, 164, 12, 2), wood(46, 210), "#1f0e04", 1.2)
    ic.solid(rrect(150, 170, 26, 7, 3.5), ic.lin([(0, "#ffffff"), (1, "#c8c4b8")], 0, 170, 0, 177), "#6a6658", 0.8)
    # hinge at the top
    ic.solid(rrect(170, 14, 22, 12, 3), ic.lin([(0, "#e6e9ec"), (1, "#5a6067")], 0, 14, 0, 26), "#141517", 1)
    return ic.svg()


def glyph(ch, x, y, w, h) -> str:
    P = lambda pts: "M" + " L".join(f"{f(x + px * w)} {f(y + py * h)}" for px, py in pts) + "Z"
    if ch == "M":
        return P([(0, 1), (0, 0), (0.22, 0), (0.5, 0.45), (0.78, 0), (1, 0), (1, 1), (0.78, 1), (0.78, 0.4), (0.5, 0.82), (0.22, 0.4), (0.22, 1)])
    if ch == "E":
        return P([(0, 0), (1, 0), (1, 0.2), (0.26, 0.2), (0.26, 0.4), (0.86, 0.4), (0.86, 0.6), (0.26, 0.6), (0.26, 0.8), (1, 0.8), (1, 1), (0, 1)])
    if ch == "N":
        return P([(0, 1), (0, 0), (0.24, 0), (0.76, 0.62), (0.76, 0), (1, 0), (1, 1), (0.76, 1), (0.24, 0.38), (0.24, 1)])
    if ch == "U":
        X = lambda v: f(x + v * w); Y = lambda v: f(y + v * h)
        return (f"M{X(0)} {Y(0)}H{X(0.25)}V{Y(0.62)}A{f(0.25 * w)} {f(0.2 * h)} 0 0 0 {X(0.75)} {Y(0.62)}V{Y(0)}H{X(1)}V{Y(0.62)}"
                f"A{f(0.5 * w)} {f(0.38 * h)} 0 0 1 {X(0)} {Y(0.62)}Z")
    raise ValueError(ch)


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 112, 8, 0.6)
    # oak frame, then the felt with its grooves
    ic.solid(rrect(14, 22, 228, 176, 5), ic.lin([(0, "#f0c890"), (0.5, "#c8924e"), (1, "#7a4a1a")], 14, 22, 242, 198), "#2a1406", 1.5)
    ic.path("M20 24.2H236", stroke="#fff0d8", sw=1.3, op=0.8)
    ic.path(rrect(26, 34, 204, 152, 2), fill="#0c0c0e")
    ic.path(rrect(28, 36, 200, 148, 1), fill=ic.lin([(0, "#2a2a2e"), (1, "#151518")], 0, 36, 0, 184))
    for k in range(18):
        y = 40 + k * 8
        ic.path(f"M29 {y}H227", stroke="#060608", sw=1.6)
        ic.path(f"M29 {y + 1.4}H227", stroke="#3a3a40", sw=0.7)
    # the word on the board
    white = ic.lin([(0, "#ffffff"), (1, "#d8d8d0")], 0, 52, 0, 84)
    for i, ch in enumerate("MENU"):
        ic.solid(glyph(ch, 52 + i * 40, 54, 30, 30), white, "#000", 0.9)
    # rows below: little letter tiles standing for words
    for r, words in enumerate(((3, 5, 2), (4, 3, 4), (2, 6))):
        x = 48
        y = 104 + r * 24
        for n in words:
            for k in range(n):
                ic.solid(rrect(x, y, 8, 12, 1), white, "#000", 0.6)
                x += 10
            x += 10
        ic.path(rrect(186, y, 22, 12, 1), fill="#f2c21a")
    # spare letters lying on the shelf below the board
    ic.solid(rrect(20, 198, 216, 14, 3), ic.lin([(0, "#e8b47a"), (1, "#7a4a1a")], 0, 198, 0, 212), "#2a1406", 1.2)
    for i, (ch, dx, rot) in enumerate((("E", 64, -14), ("M", 150, 10))):
        with ic.group(transform=f"rotate({rot} {dx + 10} 200)"):
            ic.solid(glyph(ch, dx, 188, 20, 20), white, "#000", 0.9)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
