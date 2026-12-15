"""Scanner: three different objects.
a  Flatbed — a warm white flatbed with its lid raised: a photo face down on the glass, the light bar sweeping under it.
b  Hand scanner — a yellow-and-black handheld reader throwing its red line across a barcode label (improved in round
   AC IC3: level label, the beam leaves the nose, bolder line, cleaner edges).
c  Slide scanner — a charcoal box with a lit slot: a 35 mm slide going in, its picture already on the little screen.
"""
from __future__ import annotations
from .kit import Icon, rrect, rrect_top, inset, circle, poly, f, shade

TITLES = {"a": "Flatbed", "b": "Hand scanner", "c": "Slide scanner"}


def a() -> str:
    ic = Icon()
    ic.contact(128, 222, 112, 9, 0.55)
    # the lid, raised: its white foam underside faces us; hinges at the bottom
    lid = "M44 22H212Q220 22 220 30L224 112H32L36 30Q36 22 44 22Z"
    ic.solid(lid, ic.lin([(0, "#e9e6df"), (1, "#c9c4b8")], 0, 22, 0, 112), "#3a372f", 1.4)
    ic.path("M46 34H210L213 104H43Z", fill=ic.lin([(0, "#fbfaf6"), (1, "#e2ded2")], 0, 34, 0, 104))
    ic.path("M46 34H210", stroke="#000", sw=1.4, op=0.18)
    for hx in (66, 190):
        ic.solid(rrect(hx - 10, 104, 20, 14, 3), ic.lin([(0, "#8d939a"), (1, "#3f444a")], 0, 104, 0, 118), "#1d1f22", 1)
    # base: the glass on top (seen from above the front), then the front face
    glass_top = poly([(30, 116), (226, 116), (238, 178), (18, 178)])
    ic.solid(glass_top, ic.lin([(0, "#f4f1ea"), (1, "#d6d0c2")], 0, 116, 0, 178), "#3a372f", 1.4)
    glass = poly([(40, 122), (216, 122), (225, 170), (31, 170)])
    ic.path(glass, fill=ic.lin([(0, "#1a2a3a"), (1, "#36506a")], 0, 122, 0, 170))
    # a photo lying face down: we see its back (white) with the scene showing faintly through the light
    photo = poly([(52, 128), (128, 128), (131, 160), (47, 160)])
    ic.solid(photo, "#f6f4ee", "#5a5648", 0.8)
    # the light bar under the glass, sweeping: a bright line with a soft glow either side
    ly0, ly1 = 140, 148
    ic.path(poly([(36.8, ly0 - 8), (219.2, ly0 - 8), (221.8, ly1 + 8), (34.2, ly1 + 8)]), fill=ic.lin([(0, "#9fe6ff", 0), (0.5, "#9fe6ff", 0.55), (1, "#9fe6ff", 0)], 0, ly0 - 8, 0, ly1 + 8))
    ic.path(poly([(38.3, ly0), (217.7, ly0), (218.6, ly1), (37.4, ly1)]), fill=ic.lin([(0, "#e8fbff"), (0.5, "#ffffff"), (1, "#bdefff")], 0, ly0, 0, ly1))
    ic.path(poly([(40, 122), (130, 122), (100, 170), (31, 170)]), fill=ic.lin([(0, "#fff", 0.16), (1, "#fff", 0.02)], 40, 122, 100, 170))
    # front face with a status light and a button
    front = "M18 178H238V198Q238 208 228 208H28Q18 208 18 198Z"
    ic.solid(front, ic.lin([(0, "#e6e2d8"), (0.5, "#cbc5b6"), (1, "#a39d8d")], 0, 178, 0, 208), "#3a372f", 1.4)
    ic.path("M22 180.4H234", stroke="#fff", sw=1.4, op=0.85)
    ic.path(rrect(176, 188, 40, 10, 5), fill=ic.lin([(0, "#8a8576"), (1, "#f4f1ea")], 0, 188, 0, 198))
    ic.path(rrect(178, 189.5, 36, 7, 3.5), fill=ic.lin([(0, "#5aa7e8"), (1, "#1f5fa8")], 0, 189.5, 0, 196.5))
    ic.path(circle(40, 193, 3.6), fill=ic.rad([(0, "#eaffd8"), (0.5, "#5fd35a"), (1, "#1f7a24")], 39, 192, 4.2), stroke="#1c3a12", sw=0.7)
    return ic.svg()


def b() -> str:
    """Improved in round AC (IC3): level label, simpler reader aimed down at it (the beam leaves its nose), a bold red
    line; highlights and grip ribs are filled shapes (no hairlines on diagonals)."""
    import math
    ic = Icon()
    ic.contact(128, 226, 112, 8, 0.5)
    # the parcel face and its label, level: thick black bars
    ic.solid(rrect(10, 140, 166, 84, 4), ic.lin([(0, "#d9ad73"), (1, "#a8783e")], 0, 140, 0, 224), "#3b2410", 1.3)
    ic.path(rrect(10, 172, 166, 16, 0), fill="#c8945a")
    ic.solid(rrect(24, 150, 136, 64, 4), ic.lin([(0, "#ffffff"), (1, "#ece9e1")], 0, 150, 0, 214), "#5a5648", 1.0)
    x = 34.0
    for i, w_ in enumerate([4, 2, 6, 2, 2, 4, 6, 2, 4, 2, 2, 6, 4, 2, 4, 2, 6, 2]):
        if i % 2 == 0:
            ic.path(rrect(x, 158, w_, 40, 0), fill="#1d1f22")
        x += w_ + 2.2
    for k, ch in enumerate(range(6)):
        ic.path(rrect(40 + k * 18, 202, 10, 6, 1), fill="#5a5d62")
    # the reader, turned so its nose points down-left at the label
    tx, ty, rot = 140, 60, -32
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    G = lambda px, py: (tx + px * ca - py * sa, ty + px * sa + py * ca)
    w0, w1 = G(-74, -16), G(-74, 16)
    # the beam: a soft fan from the window to the line, then the bold red line across the bars
    ic.path(poly([w0, (20, 180), (164, 180), w1]), fill=ic.lin([(0, "#ff3a2a", 0.42), (1, "#ff3a2a", 0.06)], w0[0], w0[1], 90, 180))
    ic.path(rrect(18, 174, 148, 12, 6), fill="#ff4a3a", op=0.35)
    ic.path(rrect(20, 178, 144, 4.4, 2.2), fill="#ff2a1a")
    with ic.group(transform=f"translate({tx} {ty}) rotate({rot})"):
        grip = "M8 14H46L62 86Q64 98 52 100H38Q28 100 26 90Z"
        ic.solid(grip, ic.lin([(0, "#3a3d42"), (0.5, "#1d1f22"), (1, "#070708")], 8, 0, 62, 0), "#000", 1.3)
        for k in range(4):
            ic.path(rrect(30 + k * 3.4, 40 + k * 13, 20, 5, 2.5), fill="#3e4248")
        ic.solid("M0 18Q-6 28 4 38L16 36Q8 28 12 18Z", ic.lin([(0, "#f2c43a"), (1, "#a8780a")], 0, 18, 0, 38), "#3b2a04", 1.1)
        head = "M-60 -24H38Q62 -24 62 0Q62 24 38 24H-60Z"
        ic.solid(head, ic.lin([(0, "#ffe070"), (0.45, "#f2b81c"), (1, "#a8780a")], 0, -24, 0, 24), "#3b2a04", 1.4)
        ic.path(rrect(-54, -19, 96, 6, 3), fill="#fff4c0", op=0.75)
        ic.solid(rrect(-76, -28, 24, 56, 8), ic.lin([(0, "#3a3d42"), (1, "#070708")], 0, -28, 0, 28), "#000", 1.3)
        ic.path(rrect(-78, -18, 7, 36, 3), fill=ic.lin([(0, "#ff8a76"), (0.5, "#e02a1a"), (1, "#6a0a04")], -78, -18, -71, 18))
        ic.solid(circle(34, -1, 5), ic.rad([(0, "#eaffd8"), (0.5, "#5fd35a"), (1, "#1f7a24")], 33, -2, 6), "#1c3a12", 0.8)
    return ic.svg()


def _slide(ic, x, y, w, rot=0):
    """A 35 mm slide: a white card mount with a rounded window and a picture in it."""
    with ic.group(transform=f"rotate({rot} {x + w / 2} {y + w / 2})"):
        ic.solid(rrect(x, y, w, w, w * 0.08), ic.lin([(0, "#ffffff"), (1, "#dcd8cc")], 0, y, 0, y + w), "#4a463a", 1)
        wx, wy, ww, wh = x + w * 0.2, y + w * 0.26, w * 0.6, w * 0.48
        ic.path(rrect(wx - 1, wy - 1, ww + 2, wh + 2, 2.5), fill="#4a463a")
        ic.path(rrect(wx, wy, ww, wh * 0.66, 1.5), fill=ic.lin([(0, "#e8853a"), (1, "#ffd27a")], 0, wy, 0, wy + wh * 0.66))
        ic.path(circle(wx + ww * 0.5, wy + wh * 0.62, wh * 0.2), fill="#fff2b0")
        ic.path(rrect(wx, wy + wh * 0.6, ww, wh * 0.4, 1.5), fill=ic.lin([(0, "#3a6fb0"), (1, "#173a6a")], 0, wy + wh * 0.6, 0, wy + wh))
        ic.path(f"M{f(x + w * 0.12)} {f(y + w * 0.1)}H{f(x + w * 0.5)}", stroke="#8a8676", sw=1.6, op=0.6, extra=' stroke-linecap="round"')


def c() -> str:
    ic = Icon()
    ic.contact(128, 222, 108, 9, 0.55)
    # the slide going in through the top slot (drawn first: the body hides its lower part)
    _slide(ic, 92, 34, 72)
    # body: a rounded charcoal box with a light glowing out of the slot
    X, Y, W, H = 38, 84, 180, 96
    ic.path(rrect(84, 80, 88, 14, 6), fill=ic.lin([(0, "#bdefff", 0), (1, "#bdefff", 0.7)], 0, 80, 0, 92))
    ic.solid(rrect(X, Y, W, H, 22), ic.lin([(0, "#6a6e75"), (0.35, "#3a3d42"), (1, "#141517")], 0, Y, 0, Y + H), "#000", 1.5)
    ic.path(inset(X, Y, W, H, 22, 1.3), stroke=ic.lin([(0, "#fff", 0.55), (0.4, "#fff", 0.06)], 0, Y, 0, Y + H), sw=1.4)
    ic.path(rrect(86, Y - 1, 84, 9, 4.5), fill="#050506")
    ic.path(rrect(90, Y + 2, 76, 3, 1.5), fill=ic.lin([(0, "#e8fbff"), (1, "#7fd6ff")], 0, Y + 2, 0, Y + 5))
    ic.path(rrect_top(X + 8, Y + 10, W - 16, 22, 16), fill=ic.lin([(0, "#fff", 0.18), (1, "#fff", 0)], 0, Y + 10, 0, Y + 32))
    # front: a small preview window showing the slide's picture, a green light, an orange button
    ic.solid(rrect(56, Y + 26, 72, 46, 5), ic.lin([(0, "#0a0b0c"), (1, "#2a2d31")], 0, Y + 26, 0, Y + 72), "#000", 1)
    ic.path(rrect(60, Y + 30, 64, 24, 2), fill=ic.lin([(0, "#e8853a"), (1, "#ffd27a")], 0, Y + 30, 0, Y + 54))
    ic.path(circle(92, Y + 52, 6), fill="#fff2b0")
    ic.path(rrect(60, Y + 52, 64, 16, 2), fill=ic.lin([(0, "#3a6fb0"), (1, "#173a6a")], 0, Y + 52, 0, Y + 68))
    ic.path(poly([(60, Y + 30), (100, Y + 30), (74, Y + 68), (60, Y + 68)]), fill="#fff", op=0.12)
    ic.solid(rrect(150, Y + 50, 48, 14, 7), ic.lin([(0, "#ffb562"), (0.5, "#e8771c"), (1, "#8a4208")], 0, Y + 50, 0, Y + 64), "#3a1a04", 1)
    ic.path(f"M156 {Y + 52.6}H192", stroke="#fff", sw=1.2, op=0.6, extra=' stroke-linecap="round"')
    ic.path(circle(160, Y + 34, 3.6), fill=ic.rad([(0, "#eaffd8"), (0.5, "#5fd35a"), (1, "#1f7a24")], 159, Y + 33, 4.2), stroke="#0a1a06", sw=0.7)
    # two more slides waiting in front, one leaning on the other
    _slide(ic, 20, 156, 58, -17)
    _slide(ic, 182, 160, 54, 17)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
