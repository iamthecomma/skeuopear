"""Video camera: three different objects.
a  Camcorder — a graphite handheld with a hand strap, a flip-out screen showing the picture, the lens hood at the front, a red record lamp.
b  Cinema camera — a black studio camera with two film reels on top, a matte box in front and a side crank, on a short tripod head.
c  Home movie camera — a cream-and-brown pistol-grip film camera with a zoom lens, an eyecup at the back and a trigger.
   (round 2, SKEUOPEAR SR2, 2026-12-01: grip raked 18° with finger grooves, leatherette grain, zoom/focus rings with scale, footage window, latch, run lamp, rocker)
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from .devkit import screen_picture, lamp
from .camera_photo import lens, CHROME

TITLES = {"a": "Camcorder", "b": "Cinema camera", "c": "Home movie camera"}
CREAM = "#e8dcc0"
BROWN = "#6a4a2e"


def reel(ic: Icon, cx, cy, r):
    ic.solid(circle(cx, cy, r), ic.lin([(0, "#4a4d52"), (1, "#121315")], 0, cy - r, 0, cy + r), "#000", 1.3)
    for k in range(5):
        a = math.radians(k * 72 - 90)
        ic.path(circle(cx + r * 0.55 * math.cos(a), cy + r * 0.55 * math.sin(a), r * 0.24), fill="#0b0c0e")
    ic.path(circle(cx, cy, r * 0.16), fill=ic.lin(CHROME, cx - 5, 0, cx + 5, 0))
    ic.path(ring(cx, cy, r - 2, r - 3.2), fill="#6a6f76", extra=' fill-rule="evenodd"')


def a() -> str:
    ic = Icon()
    ic.contact(128, 214, 112, 8, 0.6)
    # body: a long graphite box, lens hood at the left end
    ic.solid(rrect(52, 82, 170, 104, 20), ic.lin([(0, "#6a6f76"), (0.4, "#3a3d42"), (1, "#121315")], 0, 82, 0, 186), "#000", 1.4)
    ic.path("M72 83.6H202", stroke="#9aa0a7", sw=1.1)
    ic.solid(rrect(16, 92, 52, 84, 10), ic.lin([(0, "#3a3d42"), (1, "#0b0c0e")], 0, 92, 0, 176), "#000", 1.3)
    ic.path(ellipse(26, 134, 10, 36), fill="#0b0c0e")
    ic.path(ellipse(26, 134, 7, 30), fill=ic.rad([(0, "#4a5a90"), (1, "#05060a")], 24, 124, 30))
    ic.path(ellipse(23, 122, 2.6, 6), fill="#fff", op=0.7)
    # hand strap on the right side
    ic.solid("M120 96Q170 74 214 100L214 174Q170 152 120 170Z", ic.lin([(0, "#2a2c30"), (1, "#0d0e10")], 0, 80, 0, 174), "#000", 1.2)
    ic.path("M126 102Q170 82 208 104", stroke="#5a5f66", sw=1, extra=' stroke-dasharray="3 2.5"')
    ic.path("M126 164Q170 146 208 168", stroke="#5a5f66", sw=1, extra=' stroke-dasharray="3 2.5"')
    # flip-out screen, opened towards us on the left of the body
    ic.solid(poly([(76, 64), (136, 56), (136, 124), (76, 128)]), "#1d1f22", "#000", 1.3)
    ic.path(poly([(80, 68), (132, 61), (132, 119), (80, 123)]), fill="#0b0c0e")
    screen_picture(ic, 83, 67, 46, 50, 1.5, "dusk")
    lamp(ic, 196, 74, 3.4, "#f2574a")
    ic.solid(rrect(150, 66, 26, 12, 4), ic.lin(CHROME, 150, 0, 176, 0), "#1d1f22", 0.9)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 70, 6, 0.5)
    # tripod head and a short post
    ic.solid(rrect(118, 190, 20, 40, 3), ic.lin(CHROME, 118, 0, 138, 0), "#1d1f22", 1.1)
    ic.solid(rrect(92, 178, 72, 16, 4), ic.lin([(0, "#4a4d52"), (1, "#121315")], 0, 178, 0, 194), "#000", 1.2)
    ic.path("M164 186L208 206", stroke="#000", sw=7, extra=' stroke-linecap="round"')
    ic.path("M164 186L208 206", stroke="#5a5f66", sw=4, extra=' stroke-linecap="round"')
    # reels on top (back one first) joined by the magazine
    reel(ic, 168, 64, 40)
    reel(ic, 98, 56, 44)
    ic.solid(rrect(84, 96, 100, 18, 4), "#1d1f22", "#000", 1.1)
    # body and the matte box in front
    ic.solid(rrect(70, 108, 128, 72, 8), ic.lin([(0, "#4a4d52"), (1, "#121315")], 0, 108, 0, 180), "#000", 1.4)
    ic.path("M78 109.6H190", stroke="#8a8f96", sw=1)
    ic.solid(circle(198, 144, 12), ic.lin(CHROME, 186, 0, 210, 0), "#1d1f22", 1)
    ic.path("M198 144L222 136", stroke="#1d1f22", sw=4, extra=' stroke-linecap="round"')
    ic.solid(rrect(36, 116, 40, 56, 4), ic.lin([(0, "#3a3d42"), (1, "#0b0c0e")], 36, 0, 76, 0), "#000", 1.2)
    ic.solid(poly([(10, 102), (40, 118), (40, 170), (10, 186)]), ic.lin([(0, "#2a2c30"), (1, "#0b0c0e")], 0, 102, 0, 186), "#000", 1.2)
    ic.path(ellipse(24, 144, 7, 26), fill=ic.rad([(0, "#4a5a90"), (1, "#05060a")], 22, 134, 26))
    ic.path(ellipse(21, 134, 2, 5), fill="#fff", op=0.7)
    lamp(ic, 182, 122, 3, "#f2574a")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(140, 234, 92, 7, 0.55)
    # pistol grip, raked back ~18° like the real ones, finger grooves on its front edge, a black trigger above them
    g = "M124 148H168L194 220Q197 232 184 232H160Q150 232 147 222L141 204Q135 198 138 190L134 178Q128 172 131 164Z"
    ic.solid(g, ic.lin([(0, shade(BROWN, 0.3)), (0.5, BROWN), (1, shade(BROWN, -0.45))], 124, 0, 196, 0), "#1e1208", 1.2)
    for k in range(6):                                   # leatherette ribs: short level bands, each shifted with the rake
        y = 168 + k * 10
        x0 = 140 + (y - 150) * 0.33
        ic.path(rrect(x0 + 6, y, 24, 2.6, 1.3), fill=shade(BROWN, -0.35))
    ic.solid("M104 150H124V168Q116 176 108 170Q104 164 104 150Z", ic.lin([(0, "#4a4e54"), (1, "#0b0c0e")], 104, 0, 124, 0), "#000", 1)
    # body: cream top, brown leatherette band with a dotted grain, an eyecup at the back
    ic.solid(rrect(206, 82, 34, 40, 10), ic.lin([(0, "#3a3d42"), (1, "#0b0c0e")], 206, 0, 240, 0), "#000", 1.2)
    for k in range(3):
        ic.path(rrect(216 + k * 7, 84, 3, 36, 1.5), fill="#4a4e54")
    ic.path(ellipse(236, 102, 4, 13), fill="#1a1b1d")
    ic.solid(rrect(76, 64, 138, 90, 14), ic.lin([(0, shade(CREAM, 0.35)), (0.45, CREAM), (1, shade(CREAM, -0.3))], 0, 64, 0, 154), "#3a3020", 1.2)
    ic.path(rrect(76, 116, 138, 28, 0), fill=ic.lin([(0, shade(BROWN, 0.2)), (1, shade(BROWN, -0.3))], 0, 116, 0, 144))
    for r_ in range(3):
        for k in range(17):
            ic.path(rrect(82 + k * 7.6 + (r_ % 2) * 3.8, 120 + r_ * 8, 2.4, 2.4, 1.2), fill=shade(BROWN, -0.4))
    ic.path(rrect(88, 66, 114, 3, 1.5), fill="#fffaf0")
    # top: a black zoom rocker and the run lamp
    ic.solid(rrect(160, 54, 34, 12, 5), ic.lin([(0, "#4a4e54"), (1, "#0b0c0e")], 0, 54, 0, 66), "#000", 1)
    ic.path(rrect(164, 56, 12, 4, 2), fill="#6a6f76")
    ic.solid(circle(110, 60, 6), ic.rad([(0, "#ffb0a0"), (0.6, "#e0402a"), (1, "#7a1408")], 108, 58, 7), "#3a0a04", 0.9)
    # side: a footage window with its needle, the cartridge door's chrome latch
    ic.solid(rrect(132, 82, 46, 22, 5), "#2a2c30", "#1a1408", 1)
    for k in range(6):
        ic.path(rrect(137 + k * 7, 86, 2.4, 6 if k % 2 else 9, 0.8), fill="#d8d4c8")
    ic.path(poly([(160, 101), (163, 101), (156, 87), (155, 87)]), fill="#f2574a")
    ic.solid(rrect(188, 84, 14, 22, 3), ic.lin(CHROME, 188, 0, 202, 0), "#1d1f22", 0.9)
    ic.path(rrect(192, 90, 6, 10, 2), fill="#3a3d42")
    # the zoom lens: cream collar, smooth zoom ring with its scale, knurled focus ring, chrome hood, deep glass
    ic.solid(rrect(66, 82, 14, 66, 3), ic.lin([(0, shade(CREAM, 0.3)), (1, shade(CREAM, -0.35))], 0, 82, 0, 148), "#3a3020", 1.1)
    ic.solid(rrect(46, 78, 22, 74, 4), ic.lin([(0, "#4a4e54"), (0.3, "#2a2c30"), (1, "#0b0c0e")], 0, 78, 0, 152), "#000", 1.2)
    for k in range(5):
        ic.path(rrect(50 + k * 3.6, 82, 1.6, 6 if k % 2 else 10, 0.6), fill="#f4f5f7")
    ic.solid(rrect(24, 74, 24, 82, 5), ic.lin([(0, "#3a3d42"), (1, "#0b0c0e")], 0, 74, 0, 156), "#000", 1.2)
    for k in range(5):
        ic.path(rrect(27 + k * 4.4, 76, 2.4, 78, 1.2), fill="#4a4e54")
    ic.solid(rrect(10, 68, 18, 94, 6), ic.lin(CHROME, 0, 68, 0, 162), "#1d1f22", 1.2)
    ic.path(ellipse(12, 115, 7, 36), fill=ic.rad([(0, "#5a6aa0"), (0.5, "#23284a"), (1, "#05060a")], 10, 104, 34))
    ic.path(ellipse(10, 100, 2.6, 8), fill="#fff", op=0.75)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
