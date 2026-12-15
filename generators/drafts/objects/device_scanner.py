"""Scanner (the device; the Scanner app already has a flatbed, a hand scanner and a slide scanner).
a  Sheet-fed scanner — a slim portable bar with a page passing through it, a line of green light where it reads the page.
   (round 2, SKEUOPEAR SR2, 2026-12-01: graphite end caps, feed slot, rubber rollers, power + Wi-Fi lamps, scan key with a page glyph, the cable as a rod)
b  Book scanner — an open book lying in a V-shaped cradle, an overhead arm with a camera head throwing light down on it.
c  3D scanner — a small vase on a turntable, a red laser line drawn across it from the scanning head on its post.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, poly, shade, f
from .shapes import ellipse
from .devkit import lamp, label_lines
from . import kit2
from .kit2 import level_line

TITLES = {"a": "Sheet-fed scanner", "b": "Book scanner", "c": "3D scanner"}


def page(ic: Icon, pts, lines_box=None):
    ic.solid(poly(pts), ic.lin([(0, "#ffffff"), (1, "#e3e6e9")], 0, pts[0][1], 0, pts[2][1]), "#5a5f66", 0.9)
    if lines_box:
        x, y, w, n = lines_box
        for k in range(n):
            ic.path(rrect(x, y + k * 8, w - (k % 3) * 14, 3, 1.5), fill="#9aa0a7")


def a() -> str:
    ic = Icon()
    ic.contact(128, 230, 100, 6, 0.5)
    # the page passing through the bar: blank above, scanned (its copy lit on the bar's glass) below
    page(ic, [(64, 14), (192, 14), (192, 226), (64, 226)])
    for k in range(5):
        ic.path(rrect(78, 30 + k * 11, 100 - (k % 3) * 22, 4, 2), fill="#9aa0a7")
    ic.path(rrect(78, 150, 64, 40, 2), fill=ic.lin([(0, "#2f78d6"), (1, "#8cc4f2")], 0, 150, 0, 190))
    for k in range(3):
        ic.path(rrect(78, 198 + k * 9, 100 - k * 26, 4, 2), fill="#9aa0a7")
    # the cable out of the right end cap (a rod, behind the bar), down off the desk
    kit2.rod(ic, "M232 132C246 140 250 170 248 236", core=5, rim=1.6, dark="#0b0c0e", body="#3a3d42", light="#8e939a")
    # portable sheet-fed bar across the page: aluminium body, graphite end caps (a change of shade, no second outline)
    X, Y, W, H = 12, 96, 232, 50
    ic.solid(rrect(X, Y, W, H, 25), ic.lin([(0, "#f4f5f7"), (0.45, "#c9ccd1"), (1, "#6a6f76")], 0, Y, 0, Y + H), "#2a2c30", 1.2)
    for (cx_, sgn) in ((X, 1), (X + W, -1)):
        x0 = cx_ if sgn > 0 else cx_ - 28
        ic.path(rrect(x0, Y, 28, H, 25), fill=ic.lin([(0, "#6a6f76"), (0.4, "#3a3d42"), (1, "#16171a")], 0, Y, 0, Y + H))
        ic.path(rrect(x0 + (14 if sgn > 0 else 0), Y, 14, H, 0), fill=ic.lin([(0, "#6a6f76"), (0.4, "#3a3d42"), (1, "#16171a")], 0, Y, 0, Y + H))
    level_line(ic, X + 30, Y + 2, X + W - 30, Y + 2, "#ffffff", 1.2)
    # feed slot on top: the page goes in here
    ic.path(rrect(58, Y + 4, 140, 5, 2.5), fill="#2a2c30")
    # exit slot with the reading light and four rubber rollers
    ic.path(rrect(X + 40, Y + H - 15, W - 80, 7, 3.5), fill="#16171a")
    ic.path(rrect(X + 44, Y + H - 13.2, W - 88, 3.4, 1.7), fill="#9af2b0")
    for k in range(4):
        ic.path(rrect(X + 60 + k * 36, Y + H - 15, 12, 7, 2), fill="#3a3d42")
    ic.path(rrect(X + 44, Y + H - 4, W - 88, 10, 0), fill=ic.lin([(0, "#9af2b0", 0.6), (1, "#9af2b0", 0)], 0, Y + H - 4, 0, Y + H + 6))
    # keys and lamps: power lamp and Wi-Fi lamp on the left cap, the scan key with its page glyph on the body
    lamp(ic, X + 14, Y + 18, 3, "#5fe07a")
    lamp(ic, X + 14, Y + 32, 3, "#58a8f2")
    KX, KY = X + W - 52, Y + 18
    ic.solid(rrect(KX - 13, KY - 8, 26, 16, 8), ic.lin([(0, "#f4f5f7"), (1, "#9aa0a7")], 0, KY - 8, 0, KY + 8), "#2a2c30", 0.9)
    ic.path(rrect(KX - 4, KY - 5, 8, 10, 1), fill="#3a3d42")
    ic.path(rrect(KX - 2.5, KY - 3.4, 5, 7, 0.6), fill="#e8eaee")
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 228, 112, 7, 0.6)
    # arm: a post at the back right with the camera head over the book
    ic.solid(rrect(204, 26, 14, 182, 4), ic.lin([(0, "#7b8087"), (0.4, "#f4f5f7"), (1, "#5a5f66")], 204, 0, 218, 0), "#1d1f22", 1.2)
    ic.solid(rrect(104, 22, 112, 14, 6), ic.lin([(0, "#f4f5f7"), (1, "#8f949b")], 0, 22, 0, 36), "#1d1f22", 1.2)
    ic.solid(rrect(100, 30, 56, 26, 8), ic.lin([(0, "#3a3d42"), (1, "#121315")], 0, 30, 0, 56), "#000", 1.2)
    ic.path(ellipse(128, 56, 14, 4), fill="#58c8f2")
    # light falling on the pages
    ic.path(poly([(116, 56), (140, 56), (220, 160), (36, 160)]), fill=ic.lin([(0, "#fff6d0", 0.5), (1, "#fff6d0", 0)], 0, 56, 0, 160))
    # cradle and open book in a V
    ic.solid(poly([(16, 178), (128, 208), (240, 178), (240, 196), (128, 226), (16, 196)]), ic.lin([(0, "#4a4d52"), (1, "#121315")], 0, 178, 0, 226), "#000", 1.3)
    for s in (-1, 1):
        ic.solid(poly([(128, 196), (128 + s * 104, 168), (128 + s * 108, 112), (128, 140)]), ic.lin([(0, "#7a2a20"), (1, "#4a160e")], 0, 112, 0, 196), "#2a0804", 1.1)
        ic.solid(poly([(128, 190), (128 + s * 98, 162), (128 + s * 100, 112), (128, 136)]), ic.lin([(0, "#fffaf0"), (1, "#e8dfcc")], 0, 112, 0, 190), "#6a5a40", 0.9)
        for k in range(7):
            t = 0.12 + k * 0.11
            y0 = 140 + (112 - 140) * 0 + k * 7.6
            ic.path(f"M{f(128 + s * 10)} {f(144 + k * 7)}L{f(128 + s * 88)} {f(120 + k * 6.4)}", stroke="#9a9488", sw=2)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(118, 228, 100, 8, 0.55)
    # scanner head on its post at the right
    ic.solid(rrect(204, 40, 16, 178, 4), ic.lin([(0, "#5a5f66"), (0.4, "#c9ccd1"), (1, "#2a2c30")], 204, 0, 220, 0), "#000", 1.2)
    ic.solid(rrect(190, 70, 44, 54, 10), ic.lin([(0, "#3a3d42"), (1, "#121315")], 0, 70, 0, 124), "#000", 1.3)
    ic.path(circle(198, 90, 6), fill="#c8281e")
    ic.path(circle(198, 90, 3), fill="#ffb0a0")
    ic.path(circle(198, 110, 5), fill=ic.rad([(0, "#5a6aa0"), (1, "#05060a")], 197, 108, 6))
    # turntable
    ic.solid(ellipse(104, 204, 86, 20), ic.lin([(0, "#3a3d42"), (1, "#0b0c0e")], 0, 184, 0, 224), "#000", 1.3)
    ic.path(ellipse(104, 198, 80, 16), fill=ic.lin([(0, "#8f949b"), (1, "#4a4d52")], 0, 182, 0, 214))
    for k in range(24):
        a = math.radians(k * 15)
        ic.path(f"M{f(104 + 72 * math.cos(a))} {f(198 + 14 * math.sin(a))}L{f(104 + 78 * math.cos(a))} {f(198 + 15.5 * math.sin(a))}", stroke="#3a3d42", sw=1)
    # a glazed vase on the table
    vase = "M84 196C70 180 64 150 80 126C88 112 92 100 90 82H118C116 100 120 112 128 126C144 150 138 180 124 196Z"
    ic.solid(vase, ic.lin([(0, "#2a6a8a"), (0.3, "#7ac0e0"), (0.6, "#3a8ab0"), (1, "#1a3a5a")], 64, 0, 144, 0), "#0a1a2a", 1.3)
    ic.path(ellipse(104, 82, 14, 4), fill="#0a1a2a")
    ic.path("M80 140C76 160 80 178 88 188", stroke="#fff", sw=3, op=0.55, extra=' stroke-linecap="round"')
    # laser fan and the line it draws over the vase
    ic.path(poly([(198, 90), (66, 130), (66, 168)]), fill=ic.lin([(0, "#ff3a2a", 0.5), (1, "#ff3a2a", 0.1)], 198, 0, 66, 0))
    ic.path("M74 150C90 158 116 158 134 148", stroke="#ff3a2a", sw=2.4, extra=' stroke-linecap="round"')
    ic.path("M74 150C90 158 116 158 134 148", stroke="#ffd0c8", sw=0.9, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
