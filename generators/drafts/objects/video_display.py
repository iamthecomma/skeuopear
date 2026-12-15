"""Display: three different objects, each showing a picture.
a  Studio display — a slim black-glass panel on a wide aluminium neck and a flat foot plate, a daylight landscape on it.
b  Walnut cabinet — a mid-century screen set in a walnut cabinet on tapered legs, brass knobs and a slatted speaker beside it.
c  Pivot display — a white display turned to portrait on its round pedestal, showing a page of text with a picture.
"""
from __future__ import annotations
from .kit import Icon, rrect, inset, circle, poly, shade, f
from .devkit import screen_picture, label_lines, lamp

TITLES = {"a": "Studio display", "b": "Walnut cabinet", "c": "Pivot display"}
WALNUT = "#7a4a2a"


def a() -> str:
    ic = Icon()
    ic.contact(128, 222, 70, 7, 0.6)
    # foot: a flat aluminium plate seen from just above, and a wide neck rising from its back edge
    ic.solid(poly([(84, 200), (172, 200), (186, 220), (70, 220)]), ic.lin([(0, "#f4f5f7"), (1, "#a9aeb5")], 0, 200, 0, 220), "#2a2d31", 1.2)
    ic.path("M72 218.6H184", stroke="#6a6f76", sw=1)
    ic.solid(rrect(108, 150, 40, 54, 3), ic.lin([(0, "#8d939a"), (0.3, "#eef0f2"), (0.7, "#c3c7cc"), (1, "#7b8087")], 108, 0, 148, 0), "#2a2d31", 1.1)
    ic.path(rrect(114, 186, 28, 8, 4), fill="#3a3d42")
    # the panel: black glass with a thin aluminium edge
    X, Y, W, H = 18, 30, 220, 140
    ic.solid(rrect(X, Y, W, H, 8), ic.lin([(0, "#d9dce0"), (1, "#8d939a")], 0, Y, 0, Y + H), "#16171a", 1.3)
    ic.path(rrect(X + 2.5, Y + 2.5, W - 5, H - 5, 6), fill="#0b0c0e")
    screen_picture(ic, X + 12, Y + 12, W - 24, H - 30, 2, "day")
    lamp(ic, X + W / 2, Y + H - 9, 1.8, "#f2f2f2")
    ic.path(f"M{X + 8} {Y + 1.5}H{X + W - 8}", stroke="#fff", sw=1.1, extra=' stroke-linecap="round"')
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 224, 100, 7, 0.55)
    # tapered legs
    for x0, lean in ((50, -8), (198, 8)):
        ic.solid(poly([(x0 - 5, 186), (x0 + 5, 186), (x0 + 3 + lean, 222), (x0 - 1 + lean, 222)]),
                 ic.lin([(0, shade(WALNUT, 0.1)), (1, shade(WALNUT, -0.5))], x0 - 5, 0, x0 + 5, 0), "#24130a", 1)
        ic.path(rrect(x0 - 2 + lean, 216, 6, 6, 1.5), fill="#c99a3e")
    # cabinet
    X, Y, W, H = 18, 40, 220, 150
    ic.solid(rrect(X, Y, W, H, 14), ic.lin([(0, shade(WALNUT, 0.3)), (0.5, WALNUT), (1, shade(WALNUT, -0.4))], 0, Y, 0, Y + H), "#24130a", 1.4)
    for i in range(6):                      # grain running across the cabinet (opaque, a shade off the wood)
        gy = Y + 14 + i * 24
        ic.path(f"M{X + 8} {gy}C{X + 70} {gy - 5} {X + 140} {gy + 6} {X + W - 8} {gy - 2}", stroke=shade(WALNUT, -0.22 if i % 2 else 0.14), sw=1.2)
    ic.path(f"M{X + 10} {Y + 1.6}H{X + W - 10}", stroke=shade(WALNUT, 0.6), sw=1.3, extra=' stroke-linecap="round"')
    # the screen in a cream mask, with rounded tube corners
    sx, sy, sw_, sh = X + 16, Y + 16, 140, 118
    ic.path(rrect(sx - 4, sy - 4, sw_ + 8, sh + 8, 22), fill=ic.lin([(0, "#f4eedf"), (1, "#bfb39a")], 0, sy, 0, sy + sh))
    ic.path(rrect(sx, sy, sw_, sh, 18), fill="#141210")
    screen_picture(ic, sx + 4, sy + 4, sw_ - 8, sh - 8, 15, "dusk")
    # the bulge of the tube: lighter centre, darker corners
    ic.path(rrect(sx + 4, sy + 4, sw_ - 8, sh - 8, 15), fill=ic.rad([(0, "#fff", 0.08), (0.7, "#000", 0), (1, "#000", 0.35)], sx + sw_ / 2, sy + sh / 2, sw_ * 0.62, sy=0.85))
    # control panel: brass knobs and a slatted speaker
    kx = X + W - 34
    for ky in (Y + 30, Y + 64):
        ic.path(circle(kx, ky, 12), fill="#24130a")
        ic.path(circle(kx, ky, 10.8), fill=ic.rad([(0, "#fff1c2"), (0.55, "#d9a845"), (1, "#7a5212")], kx - 4, ky - 4, 15))
        ic.path(f"M{kx} {ky - 9}V{ky - 3}", stroke="#5a3c0c", sw=2, extra=' stroke-linecap="round"')
    for k in range(6):
        sy2 = Y + 90 + k * 8
        ic.path(rrect(kx - 18, sy2, 36, 4, 2), fill="#1a0e06")
        ic.path(f"M{kx - 17} {sy2 + 5}H{kx + 17}", stroke=shade(WALNUT, 0.45), sw=0.9)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 64, 6, 0.6)
    # round pedestal and the neck
    ic.solid("M78 214C78 206 100 202 128 202C156 202 178 206 178 214C178 222 156 226 128 226C100 226 78 222 78 214Z",
             ic.lin([(0, "#ffffff"), (1, "#bfc4ca")], 0, 202, 0, 226), "#3a3d42", 1.2)
    ic.solid(rrect(118, 176, 20, 32, 6), ic.lin([(0, "#f4f5f7"), (0.5, "#d9dce0"), (1, "#9aa0a7")], 118, 0, 138, 0), "#3a3d42", 1)
    # pivot hub on the back, showing at the panel's side
    # white portrait panel
    X, Y, W, H = 62, 12, 132, 176
    ic.solid(rrect(X, Y, W, H, 12), ic.lin([(0, "#ffffff"), (0.7, "#eef0f2"), (1, "#c9cdd2")], 0, Y, 0, Y + H), "#3a3d42", 1.3)
    ic.path(inset(X, Y, W, H, 12, 1.2), stroke="#fff", sw=1.2)
    sx, sy, sw_, sh = X + 9, Y + 9, W - 18, H - 26
    ic.path(rrect(sx, sy, sw_, sh, 3), fill="#1a1b1e")
    # the page on screen: a document with a heading, a picture and lines of text
    px, py, pw, ph = sx + 2, sy + 2, sw_ - 4, sh - 4
    ic.path(rrect(px, py, pw, ph, 2), fill="#fbfbf8")
    label_lines(ic, px + 10, py + 10, [pw * 0.6], 0, 6, "#2a2c30")
    screen_picture(ic, px + 10, py + 24, pw - 20, 50, 2, "sea")
    label_lines(ic, px + 10, py + 84, [pw - 20, pw - 26, pw - 20, pw - 34, pw - 22, pw - 44], 9, 3, "#8a8d92")
    lamp(ic, X + W / 2, Y + H - 8.5, 1.8, "#9aa0a7")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
