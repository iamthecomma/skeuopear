"""Folder View widget (a folder's contents shown on the desktop): three different objects.
a  Desk tray — a smoked-glass tray standing on the desktop with a grid of small files and folders laid out in it.
b  Pin board — a cork board in a pine frame with paper cards, a photo and a folder pinned up with coloured pins.
c  Shadow box — a walnut box with nine little compartments, a different paper or object sitting in each.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, shade, f
from .shapes import ellipse
from .devkit import label_lines

TITLES = {"a": "Desk tray", "b": "Pin board", "c": "Shadow box"}
MANILA = "#e8c070"
WALNUT = "#6e4126"


def mini_folder(ic: Icon, x, y, w):
    h = w * 0.76
    ic.solid(f"M{f(x)} {f(y + h * 0.18)}V{f(y + 2)}Q{f(x)} {f(y)} {f(x + 2)} {f(y)}H{f(x + w * 0.38)}L{f(x + w * 0.46)} {f(y + h * 0.12)}H{f(x + w - 2)}Q{f(x + w)} {f(y + h * 0.12)} {f(x + w)} {f(y + h * 0.18)}V{f(y + h)}H{f(x)}Z",
             ic.lin([(0, shade(MANILA, 0.25)), (1, shade(MANILA, -0.25))], 0, y, 0, y + h), "#5a3a08", 0.9)


def mini_doc(ic: Icon, x, y, w, band="#3b6fd8"):
    h = w * 1.25
    ic.solid(poly([(x, y), (x + w * 0.7, y), (x + w, y + w * 0.3), (x + w, y + h), (x, y + h)]), "#fbfaf6", "#5a5f66", 0.8)
    for k in range(3):
        ic.path(rrect(x + w * 0.15, y + h * 0.3 + k * h * 0.15, w * 0.6, h * 0.06, 0.5), fill="#b3b8be")
    ic.path(rrect(x + 1, y + h * 0.78, w - 2, h * 0.16, 0.5), fill=band)


def a() -> str:
    ic = Icon()
    ic.contact(128, 226, 112, 6, 0.45)
    ic.solid(rrect(14, 30, 228, 190, 18), ic.lin([(0, "#5a6472"), (1, "#2a303a")], 0, 30, 0, 220), "#0b0e12", 1.4)
    ic.path(rrect(20, 36, 216, 178, 13), stroke="#9aa6b8", sw=1.2, op=0.6)
    ic.path(rrect(20, 36, 216, 26, 12), fill="#000", op=0.25)
    label_lines(ic, 32, 46, [70], 0, 5, "#d9dce0")
    items = ["f", "d", "f", "d", "d", "f", "d", "f", "f"]
    bands = ["#3b6fd8", "#3fbf5a", "#e8743a", "#8a5ad8", "#d8352a"]
    for i, kind in enumerate(items):
        x = 36 + (i % 3) * 66
        y = 74 + (i // 3) * 46
        if kind == "f":
            mini_folder(ic, x + 4, y + 4, 42)
        else:
            mini_doc(ic, x + 12, y, 26, bands[i % 5])
    ic.path("M30 38H220", stroke="#fff", sw=1, op=0.4)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 230, 112, 6, 0.55)
    X, Y, W, H = 12, 24, 232, 200
    PINE = "#d8a868"
    ic.solid(rrect(X, Y, W, H, 6), ic.lin([(0, shade(PINE, 0.25)), (1, shade(PINE, -0.35))], X, Y, X + W, Y + H), "#3a2410", 1.4)
    ic.path(rrect(X + 12, Y + 12, W - 24, H - 24, 2), fill=ic.lin([(0, "#c8945a"), (1, "#a8743e")], 0, Y, 0, Y + H))
    for k in range(120):
        x = X + 16 + (k * 41) % (W - 32)
        y = Y + 16 + (k * 29) % (H - 32)
        ic.path(circle(x, y, 1.1), fill=("#8a5a2a", "#d8a870")[k % 2])
    # cards: a note, a photo, a folder, a document
    with ic.group(transform="rotate(-6 70 80)"):
        ic.solid(rrect(34, 44, 76, 60, 2), "#fff6b0", "#6a5a20", 0.9)
        label_lines(ic, 42, 56, [56, 48, 58, 30], 10, 3.4, "#6a5a30")
    with ic.group(transform="rotate(5 180 90)"):
        ic.solid(rrect(136, 40, 88, 70, 2), "#ffffff", "#5a5648", 0.9)
        ic.path(rrect(142, 46, 76, 50, 1), fill=ic.lin([(0, "#2f78d6"), (0.6, "#8cc4f2"), (0.61, "#3d8c34"), (1, "#2a6a2a")], 0, 46, 0, 96))
    with ic.group(transform="rotate(4 80 170)"):
        mini_folder(ic, 36, 130, 90)
    with ic.group(transform="rotate(-4 180 170)"):
        mini_doc(ic, 152, 122, 60, "#e8743a")
    for (px, py, col) in ((72, 48, "#d8352a"), (180, 44, "#3b8ed8"), (80, 132, "#3fbf5a"), (182, 126, "#f2c14a")):
        ic.path(circle(px + 1.5, py + 2.5, 6), fill="#000", op=0.3)
        ic.solid(circle(px, py, 6), ic.rad([(0, shade(col, 0.6)), (1, shade(col, -0.3))], px - 2, py - 2, 8), shade(col, -0.6), 0.8)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 112, 6, 0.55)
    X, Y, W, H = 16, 16, 224, 210
    ic.solid(rrect(X, Y, W, H, 8), ic.lin([(0, shade(WALNUT, 0.35)), (1, shade(WALNUT, -0.35))], X, Y, X + W, Y + H), "#1e0f05", 1.4)
    cw, ch = (W - 32) / 3, (H - 32) / 3
    for i in range(9):
        x = X + 10 + (i % 3) * (cw + 6)
        y = Y + 10 + (i // 3) * (ch + 6)
        ic.path(rrect(x, y, cw, ch, 3), fill=ic.lin([(0, "#2a1608"), (1, "#5a341a")], 0, y, 0, y + ch))
        ic.path(f"M{f(x + 2)} {f(y + ch - 1.5)}H{f(x + cw - 2)}", stroke=shade(WALNUT, 0.45), sw=1.4)
        cx, cy = x + cw / 2, y + ch / 2
        kind = i % 4
        if kind == 0:
            mini_folder(ic, cx - 24, cy - 14, 48)
        elif kind == 1:
            mini_doc(ic, cx - 15, cy - 22, 30, ("#3b6fd8", "#3fbf5a", "#d8352a")[i % 3])
        elif kind == 2:
            ic.solid(rrect(cx - 22, cy - 16, 44, 34, 2), "#ffffff", "#5a5648", 0.8)
            ic.path(rrect(cx - 18, cy - 12, 36, 24, 1), fill=ic.lin([(0, "#e8895a"), (1, "#6a3f6e")], 0, cy - 12, 0, cy + 12))
        else:
            ic.solid(circle(cx, cy + 2, 20), ic.lin([(0, "#e8ecf0"), (0.5, "#b8c4d8"), (1, "#8a96a8")], cx - 20, cy - 18, cx + 20, cy + 22), "#3a3d42", 0.9)
            ic.path(circle(cx, cy + 2, 4), fill="#232427")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
