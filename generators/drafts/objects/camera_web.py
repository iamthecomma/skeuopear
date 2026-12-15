"""Webcam: three different objects.
a  Eyeball webcam — a white ball camera with a glass eye and a green lamp, sitting on a hinged clip foot.
b  Bar webcam — a wide graphite bar clipped over the top edge of a display, its lens and privacy slider, the screen glowing below.
   (round 2, SKEUOPEAR SR2, 2026-12-01: round_rim lens, slot mic grilles, shutter in a slot, ridged hinge barrel + clip foot, a video call on screen)
c  Conference camera — a small box camera on a pocket tripod: a wide lens, two microphone grilles and a status light.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from .kit2 import level_line, round_rim, crescent
from .devkit import screen_picture, lamp
from .camera_photo import lens, CHROME

TITLES = {"a": "Eyeball webcam", "b": "Bar webcam", "c": "Conference camera"}


def a() -> str:
    ic = Icon()
    ic.contact(128, 232, 66, 7, 0.6)
    # clip foot: a hinged L of graphite plastic
    ic.solid(rrect(80, 196, 96, 22, 8), ic.lin([(0, "#5a5f66"), (1, "#1d1f22")], 0, 196, 0, 218), "#000", 1.2)
    ic.solid(rrect(98, 210, 60, 20, 6), ic.lin([(0, "#3a3d42"), (1, "#121315")], 0, 210, 0, 230), "#000", 1.1)
    ic.solid(rrect(118, 168, 20, 34, 4), ic.lin(CHROME, 118, 0, 138, 0), "#1d1f22", 1.1)
    # the ball: white gloss shell, a black face plate, the glass eye
    cx, cy, R = 128, 104, 80
    ic.solid(circle(cx, cy, R), ic.rad([(0, "#ffffff"), (0.6, "#e3e6e9"), (1, "#8f949b")], cx - 26, cy - 30, R * 1.35), "#2a2c30", 1.4)
    ic.solid(circle(cx, cy + 4, 52), ic.lin([(0, "#2a2c30"), (1, "#050506")], 0, cy - 48, 0, cy + 56), "#000", 1.2)
    lens(ic, cx, cy + 4, 32, ribs=False)
    lamp(ic, cx, cy + 44, 3, "#5fe07a")
    for k in range(5):
        ic.path(circle(cx - 36 + k * 2.4, cy + 30 - k * 4, 1.4), fill="#3a3d42")
    ic.path(f"M{cx - 56} {cy - 40}A78 78 0 0 1 {cx - 12} {cy - 74}", stroke="#fff", sw=4, op=0.85, extra=' stroke-linecap="round"')
    return ic.svg()


def _caller(ic, cx, top, s, shirt, hair):
    """A person on a video call, head and shoulders, no face drawn (a soft-lit silhouette in real colours)."""
    ic.path(f"M{f(cx - 34 * s)} {f(top + 92 * s)}C{f(cx - 34 * s)} {f(top + 60 * s)} {f(cx - 20 * s)} {f(top + 52 * s)} {f(cx)} {f(top + 52 * s)}"
            f"C{f(cx + 20 * s)} {f(top + 52 * s)} {f(cx + 34 * s)} {f(top + 60 * s)} {f(cx + 34 * s)} {f(top + 92 * s)}Z",
            fill=ic.lin([(0, shade(shirt, 0.25)), (1, shade(shirt, -0.3))], cx - 34 * s, 0, cx + 34 * s, 0))
    ic.path(rrect(cx - 7 * s, top + 40 * s, 14 * s, 14 * s, 4 * s), fill="#c08a68")
    ic.path(ellipse(cx, top + 28 * s, 17 * s, 20 * s), fill=ic.lin([(0, "#f0c8a8"), (1, "#c08a68")], cx - 17 * s, 0, cx + 17 * s, 0))
    ic.path(f"M{f(cx - 18 * s)} {f(top + 30 * s)}C{f(cx - 20 * s)} {f(top + 4 * s)} {f(cx + 20 * s)} {f(top + 2 * s)} {f(cx + 18 * s)} {f(top + 28 * s)}"
            f"C{f(cx + 10 * s)} {f(top + 16 * s)} {f(cx - 8 * s)} {f(top + 14 * s)} {f(cx - 18 * s)} {f(top + 30 * s)}Z", fill=hair)


def b() -> str:
    ic = Icon()
    ic.contact(128, 234, 104, 6, 0.4)
    # the display below: black bezel, a video call on screen (the caller, a self-view tile, a call bar)
    ic.solid(rrect(20, 96, 216, 136, 8), ic.lin([(0, "#2a2c30"), (1, "#121315")], 0, 96, 0, 232), "#000", 1.2)
    SX, SY, SW, SH = 30, 106, 196, 116
    ic.path(rrect(SX, SY, SW, SH, 2), fill=ic.lin([(0, "#e8d8c0"), (1, "#b8a08a")], 0, SY, 0, SY + SH))
    ic.path(rrect(SX + 16, SY + 12, 40, 54, 2), fill=ic.lin([(0, "#9ac0d8"), (1, "#6a98b8")], 0, SY + 12, 0, SY + 66))
    ic.path(rrect(SX + 34, SY + 12, 4, 54, 0), fill="#f4ece0")
    ic.path(rrect(SX + 150, SY + 30, 6, 40, 2), fill="#7a5a3a")
    ic.path(ellipse(SX + 153, SY + 26, 14, 10), fill="#5a9a4a")
    _caller(ic, SX + SW / 2 - 6, SY + 18, 1.06, "#3f6a9a", "#4a3020")
    # self-view tile and the call bar
    ic.solid(rrect(SX + SW - 50, SY + SH - 52, 42, 32, 3), "#5a6a7a", "#f4f5f7", 0.9)
    _caller(ic, SX + SW - 29, SY + SH - 48, 0.3, "#b8503a", "#2a1a10")
    ic.path(rrect(SX + 52, SY + SH - 20, 80, 16, 8), fill="#1a1c20", op=0.75)
    for k, col in enumerate(("#d8dadd", "#d8dadd", "#e0453a")):
        ic.path(rrect(SX + 60 + k * 24, SY + SH - 17, 16 if k < 2 else 18, 10, 5), fill=col)
    # the clip: a hinge barrel under the bar, its foot hanging over the bezel with a rubber pad
    ic.solid(rrect(106, 84, 44, 30, 5), ic.lin([(0, "#3a3d42"), (1, "#121315")], 0, 84, 0, 114), "#000", 1.2)
    ic.path(rrect(112, 104, 32, 6, 3), fill="#2a2c30")
    ic.solid(rrect(96, 80, 64, 12, 6), ic.lin([(0, "#8e939a"), (0.35, "#4a4e54"), (1, "#16171a")], 0, 80, 0, 92), "#000", 1)
    for k in range(5):
        level_line(ic, 104 + k * 12, 82, 104 + k * 12, 90, "#2a2c30", 1.0)
    # the bar camera on top of the bezel
    X, Y, W, H = 40, 36, 176, 50
    ic.solid(rrect(X, Y, W, H, 25), ic.lin([(0, "#6a6f76"), (0.4, "#3a3d42"), (1, "#121315")], 0, Y, 0, Y + H), "#000", 1.2)
    level_line(ic, X + 24, Y + 2, X + W - 24, Y + 2, "#b3b8be", 1.0)
    ic.path(rrect(X + 22, Y + 7, W - 44, H - 14, 18), fill=ic.lin([(0, "#16171a"), (1, "#050506")], 0, Y + 7, 0, Y + H - 7))
    # privacy shutter: a ridged knob riding in a slot on top of the bar
    ic.path(rrect(150, Y + 1, 34, 6, 3), fill="#0b0c0e")
    ic.solid(rrect(158, Y - 1, 16, 9, 3), ic.lin([(0, "#8e939a"), (1, "#3a3d42")], 0, Y - 1, 0, Y + 8), "#000", 0.8)
    for k in range(3):
        level_line(ic, 162 + k * 4, Y + 1, 162 + k * 4, Y + 6, "#2a2c30", 1.0)
    # two microphone grilles (slots), the lens (one rim, a lit chrome band, deep glass), the status lamp
    cx, cy = 128, Y + H / 2
    for gx in (X + 36, X + W - 62):
        for r_ in range(3):
            ic.path(rrect(gx, cy - 7 + r_ * 5.4, 26, 2.6, 1.3), fill="#3a3d42")
    face = round_rim(ic, cx, cy, 19, 8, 2.4, "#000000", "#f4f6f8", "#9aa0a7", "#3a3d42")
    ic.path(circle(cx, cy, face), fill=ic.rad([(0, "#5a6aa0"), (0.5, "#23284a"), (1, "#05060a")], cx - 3, cy - 3, face + 2))
    ic.path(circle(cx, cy, face * 0.45), fill="#05060a")
    ic.path(ellipse(cx - 4, cy - 4, 3.4, 2.4), fill="#fff", op=0.85)
    crescent(ic, cx, cy, 18.6, 3, 190, 260, "#ffffff", 0.6)
    lamp(ic, cx + 30, cy, 2.8, "#5fe07a")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 80, 6, 0.5)
    # pocket tripod: three legs from a ball head
    for (x1, y1) in ((70, 228), (186, 228), (134, 222)):
        ic.path(f"M128 164L{x1} {y1}", stroke="#000", sw=9, extra=' stroke-linecap="round"')
        ic.path(f"M128 164L{x1} {y1}", stroke="#5a5f66", sw=6, extra=' stroke-linecap="round"')
        ic.path(f"M128 164L{x1} {y1}", stroke="#9aa0a7", sw=1.6, op=0.8)
    ic.solid(circle(128, 160, 12), ic.rad([(0, "#f4f5f7"), (1, "#5a5f66")], 124, 155, 15), "#1d1f22", 1)
    # box camera: soft white top, dark front, wide lens
    X, Y, W, H = 40, 52, 176, 100
    ic.solid(rrect(X, Y, W, H, 16), ic.lin([(0, "#f4f5f7"), (0.3, "#d9dce0"), (1, "#8f949b")], 0, Y, 0, Y + H), "#2a2c30", 1.4)
    ic.solid(rrect(X + 8, Y + 14, W - 16, H - 22, 10), ic.lin([(0, "#2a2c30"), (1, "#0b0c0e")], 0, Y + 14, 0, Y + H), "#000", 1.1)
    lens(ic, 128, Y + 52, 32, ribs=False)
    for sx in (X + 30, X + W - 30):
        for r in range(4):
            for c_ in range(3):
                ic.path(circle(sx - 6 + c_ * 6, Y + 38 + r * 7, 1.6), fill="#4a4d52")
    lamp(ic, X + W - 30, Y + 78, 3, "#58c8f2")
    ic.path(f"M{X + 18} {Y + 2}H{X + W - 18}", stroke="#fff", sw=1.4)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
