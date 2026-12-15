"""Pager widget (switch between desktops / activities): three different objects.
a  Four screens — a graphite frame holding four small desktops in a grid, one lit brighter where you are, tiny windows on each.
b  Tabbed notebook — a cloth-bound notebook with four coloured index tabs, the second tab pulled forward.
c  Four-pane window — a white-painted sash window of four panes, a different sky in each pane.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, shade, f
from .shapes import ellipse
from .devkit import screen_picture, label_lines

TITLES = {"a": "Four screens", "b": "Tabbed notebook", "c": "Four-pane window"}


def a() -> str:
    ic = Icon()
    ic.contact(128, 224, 112, 7, 0.6)
    X, Y, W, H = 14, 26, 228, 192
    ic.solid(rrect(X, Y, W, H, 14), ic.lin([(0, "#4a4d52"), (1, "#121315")], 0, Y, 0, Y + H), "#000", 1.4)
    scenes = ("dusk", "day", "sea", "day")
    for i in range(4):
        x = X + 12 + (i % 2) * 106
        y = Y + 12 + (i // 2) * 88
        cur = i == 1
        ic.path(rrect(x - 3, y - 3, 104, 82, 5), fill="#58c8f2" if cur else "#050506")
        screen_picture(ic, x, y, 98, 76, 3, scenes[i])
        if not cur:
            ic.path(rrect(x, y, 98, 76, 3), fill="#000", op=0.35)
        for (wx, wy, ww, wh) in ((x + 10, y + 12, 44, 32), (x + 44, y + 30, 46, 34))[: 1 + i % 2]:
            ic.solid(rrect(wx, wy, ww, wh, 2), "#e3e6e9", "#1d1f22", 0.8)
            ic.path(rrect(wx, wy, ww, 7, 2), fill="#9aa0a7")
            for k, col in enumerate(("#ff5f57", "#febc2e", "#28c840")):
                ic.path(circle(wx + 4 + k * 4.4, wy + 3.5, 1.4), fill=col)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(120, 228, 104, 7, 0.55)
    X, Y, W, H = 26, 22, 176, 206
    # tabs sticking out of the right edge (behind the cover)
    tabs = ("#d8352a", "#f2c14a", "#3fbf5a", "#3b8ed8")
    for k, col in enumerate(tabs):
        y = Y + 22 + k * 44
        dx = 20 if k == 1 else 0
        ic.solid(rrect(X + W - 10 + dx, y, 44, 34, 6), ic.lin([(0, shade(col, 0.3)), (1, shade(col, -0.3))], 0, y, 0, y + 34), shade(col, -0.6), 1.1)
        ic.path(rrect(X + W + 14 + dx, y + 12, 12, 10, 2), fill="#fff", op=0.8)
    # page block, then the cloth cover
    ic.solid(rrect(X + 6, Y + 6, W, H - 6, 6), "#f4efe2", "#5a5040", 1)
    for k in range(10):
        ic.path(f"M{X + W + 2} {Y + 14 + k * 19}H{X + W + 5}", stroke="#c8bea8", sw=1)
    ic.solid(rrect(X, Y, W, H, 8), ic.lin([(0, "#3a5a7a"), (1, "#1a2a3a")], X, Y, X + W, Y + H), "#06101a", 1.4)
    for k in range(40):
        ic.path(f"M{X + 4} {Y + 6 + k * 5}H{X + W - 4}", stroke="#2a4a6a", sw=0.8)
    ic.path(rrect(X, Y, 26, H, 8), fill="#7a2a20")
    ic.path(f"M{X + 26} {Y + 2}V{Y + H - 2}", stroke="#3a0a06", sw=1.6)
    ic.solid(rrect(X + 54, Y + 40, 96, 44, 3), "#f4efe2", "#3a3020", 1)
    label_lines(ic, X + 64, Y + 52, [70, 48], 12, 5, "#5a5040")
    ic.path(rrect(X + W - 14, Y, 8, H, 0), fill="#1a1208")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 104, 6, 0.5)
    X, Y, W, H = 22, 14, 212, 212
    WHITE = "#f2efe6"
    ic.solid(rrect(X, Y, W, H, 4), ic.lin([(0, "#ffffff"), (1, "#c8c2b4")], X, Y, X + W, Y + H), "#3a3830", 1.4)
    skies = ([(0, "#2f78d6"), (1, "#bfe2fb")], [(0, "#2d4a8c"), (0.6, "#e9895a"), (1, "#ffd28a")],
             [(0, "#0a1430"), (1, "#2a3a6a")], [(0, "#8a9aa8"), (1, "#d8dce0")])
    pw, ph = (W - 36) / 2, (H - 36) / 2
    for i in range(4):
        x = X + 14 + (i % 2) * (pw + 8)
        y = Y + 14 + (i // 2) * (ph + 8)
        ic.path(rrect(x - 1.2, y - 1.2, pw + 2.4, ph + 2.4, 1), fill="#6a6458")
        ic.path(rrect(x, y, pw, ph, 0.5), fill=ic.lin(skies[i], 0, y, 0, y + ph))
        if i == 0:
            ic.path(circle(x + pw * 0.7, y + ph * 0.32, 12), fill="#fffbe6")
        elif i == 1:
            ic.path(circle(x + pw * 0.4, y + ph * 0.62, 14), fill="#fff4c8")
        elif i == 2:
            ic.path(circle(x + pw * 0.65, y + ph * 0.3, 10), fill="#f4f0dc")
            ic.path(circle(x + pw * 0.69, y + ph * 0.27, 9), fill="#1a2648")
            for k in range(6):
                ic.path(circle(x + 10 + (k * 23) % (pw - 20), y + 12 + (k * 17) % (ph - 30), 1.3), fill="#ffffff")
        else:
            for k in range(8):
                xx = x + 8 + k * 11
                ic.path(f"M{xx} {y + 8}L{xx - 6} {y + ph - 8}", stroke="#5a6a7a", sw=1.4, op=0.7)
        ic.path(poly([(x, y), (x + pw * 0.4, y), (x, y + ph * 0.5)]), fill="#fff", op=0.18)
    # sill
    ic.solid(rrect(X - 8, Y + H - 6, W + 16, 14, 3), ic.lin([(0, "#ffffff"), (1, "#b8b2a4")], 0, Y + H - 6, 0, Y + H + 8), "#3a3830", 1.2)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
