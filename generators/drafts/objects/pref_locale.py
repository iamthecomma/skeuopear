"""Language & Region (preferences-desktop-locale) — round AC (IC3, 2026-11-25). The user picked a (the Glossy 10.8 flag:
"improve on that, but looks cool"); b and c were recolours of a, so they are two new objects:
a  Waving flag — the blue-and-white flag of the earlier round, now real cloth: folds lit and shaded across it, stitched
   hoist, a turned pole with a brass ball finial.
b  Passport — a burgundy passport lying open: the visa page full of coloured entry stamps (round, oval, boxed).
c  Travel suitcase — an old tan suitcase with leather corners and straps, covered in round and oval travel labels.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse, bolt
from . import kit2

TITLES = {"a": "Waving flag", "b": "Passport", "c": "Travel suitcase"}
RIM = "#15181b"


def _wave(x, k=1.0):
    return 7 * math.sin((x - 64) / 150 * 2 * math.pi * 1.1) * k


def a() -> str:
    ic = Icon()
    ic.contact(70, 230, 44, 6, 0.5)
    # the pole: a turned white-metal rod, a foot, a brass ball on top
    ic.solid(rrect(54, 30, 12, 196, 4), ic.lin([(0, "#7a8188"), (0.3, "#f4f6f8"), (1, "#5a6067")], 54, 0, 66, 0), RIM, 1.1)
    ic.solid(ellipse(60, 226, 22, 6), ic.lin([(0, "#8a9198"), (1, "#2c3035")], 38, 0, 82, 0), RIM, 1.0)
    ic.path(circle(60, 24, 11), fill=RIM)
    ic.path(circle(60, 24, 9.6), fill=ic.rad([(0, "#fff4c0"), (0.4, "#e0b24a"), (1, "#7a5214")], 56, 20, 13))
    # the cloth: sampled along x, the top and bottom edges waving together
    x0, x1, top, h = 66, 230, 40, 104
    xs = [x0 + (x1 - x0) * i / 96 for i in range(97)]
    def band(t0, t1):
        up = [(x, top + h * t0 + _wave(x) + (x - x0) * 0.06) for x in xs]
        dn = [(x, top + h * t1 + _wave(x) + (x - x0) * 0.06) for x in reversed(xs)]
        return poly(up + dn)
    cloth = band(0, 1)
    ic.solid(cloth, "#ffffff", RIM, 1.2)
    ic.path(band(0, 1 / 3), fill=ic.lin([(0, "#5aa0e8"), (1, "#2a6cc0")], 0, top, 0, top + h / 3 + 10))
    ic.path(band(2 / 3, 1), fill=ic.lin([(0, "#4a90da"), (1, "#1f5aa8")], 0, top + h * 2 / 3, 0, top + h + 14))
    # folds: one soft light/shade layer across the whole cloth, following the wave (light: translucent, one layer)
    stops = []
    for i in range(9):
        t = i / 8
        x = x0 + (x1 - x0) * t
        s = math.cos((x - 64) / 150 * 2 * math.pi * 1.1)
        stops.append((t, "#ffffff" if s > 0 else "#0a1a30", abs(s) * 0.28))
    ic.path(cloth, fill=ic.lin(stops, x0, 0, x1, 0))
    # the hoist: a doubled, stitched sleeve along the pole (plumb)
    ic.path(rrect(64, top - 2, 10, h + 6, 2), fill=ic.lin([(0, "#c8d4e0"), (1, "#8a9aac")], 64, 0, 74, 0))
    for yy in range(int(top + 4), int(top + h), 8):
        ic.path(rrect(70, yy, 2, 4, 1), fill="#5a6a80")
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 214, 112, 9, 0.5)
    # the open passport lying flat: burgundy cover showing round the pages, two pages, the gutter
    ic.solid(rrect(14, 46, 228, 162, 10), ic.lin([(0, "#8a2030"), (1, "#4a0c16")], 0, 46, 0, 208), RIM, 1.3)
    for px, w in ((22, 106), (128, 106)):
        ic.path(rrect(px, 52, w, 148, 4), fill=ic.lin([(0, "#f2efe4"), (1, "#d8d2c0")], px, 0, px + w, 0) if px > 100 else
                ic.lin([(0, "#d8d2c0"), (1, "#f2efe4")], px, 0, px + w, 0))
    # a fine guilloche wash on the pages: level hairlines, low contrast
    for yy in range(60, 198, 6):
        kit2.level_line(ic, 26, yy, 124, yy, "#cfe0d8", 1.0)
        kit2.level_line(ic, 132, yy, 230, yy, "#e4d8e8", 1.0)
    ic.path(rrect(124, 52, 8, 148, 2), fill=ic.lin([(0, "#a8a294", 0.9), (0.5, "#6a6458", 0.9), (1, "#a8a294", 0.9)], 124, 0, 132, 0))
    # the stamps: rings, ovals and boxes in ink colours, each with a few level bars of "text"
    stamps = (("ring", 66, 92, 26, "#2a50a8"), ("box", 172, 88, 30, "#c0302a"), ("oval", 182, 152, 28, "#1f8a50"),
              ("ring", 76, 160, 24, "#8a3aa8"), ("box", 60, 128, 0, ""), )
    for kind, cx, cy, r, col in stamps:
        if not col:
            continue
        if kind == "ring":
            ic.path(circle(cx, cy, r) + " " + circle(cx, cy, r - 4), fill=col, op=0.85, extra=' fill-rule="evenodd"')
            ic.path(circle(cx, cy, r - 9) + " " + circle(cx, cy, r - 11.4), fill=col, op=0.85, extra=' fill-rule="evenodd"')
        elif kind == "oval":
            ic.path(ellipse(cx, cy, r + 10, r - 6) + " " + ellipse(cx, cy, r + 6, r - 10), fill=col, op=0.85, extra=' fill-rule="evenodd"')
        else:
            ic.path(rrect(cx - r, cy - r * 0.7, 2 * r, 1.4 * r, 3) + " " + rrect(cx - r + 4, cy - r * 0.7 + 4, 2 * r - 8, 1.4 * r - 8, 1),
                    fill=col, op=0.85, extra=' fill-rule="evenodd"')
        for k, w in ((-1, 0.9), (0, 1.2), (1, 0.8)):
            ic.path(rrect(cx - r * 0.45 * w, cy + k * 6 - 1.5, r * 0.9 * w, 3, 1), fill=col, op=0.85)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 108, 9, 0.55)
    # the handle on top (a leather loop on two brass lugs)
    ic.solid("M98 52C98 30 158 30 158 52H146C146 42 110 42 110 52Z", ic.lin([(0, "#6a3a18"), (1, "#3a1c08")], 0, 32, 0, 52), RIM, 1.2)
    for lx in (94, 150):
        ic.solid(rrect(lx, 48, 12, 12, 3), "#d8aa44", RIM, 1.0)
    # the case: tan vulcanised fibre, a lid seam, leather corners
    X, Y, W, H = 18, 56, 220, 160
    ic.solid(rrect(X, Y, W, H, 12), ic.lin([(0, "#e0b070"), (0.5, "#c8904a"), (1, "#8a5a26")], 0, Y, 0, Y + H), RIM, 1.3)
    ic.path(rrect(X + 4, Y + 4, W - 8, 6, 3), fill="#f0d0a0", op=0.8)
    ic.path(rrect(X, Y + 30, W, 6, 0), fill="#6a3e14", op=0.7)                      # lid seam (level band)
    for (cx, cy, sx, sy) in ((X, Y, 1, 1), (X + W, Y, -1, 1), (X, Y + H, 1, -1), (X + W, Y + H, -1, -1)):
        ic.path(f"M{cx} {cy + sy * 30}V{cy + sy * 12}Q{cx} {cy} {cx + sx * 12} {cy}H{cx + sx * 30}Z", fill="#5a2e10")
    # two straps round the case (plumb), each with a brass buckle at the seam
    for sx in (70, 170):
        ic.path(rrect(sx, Y, 16, H, 1), fill=ic.lin([(0, "#7a4420"), (1, "#4a240c")], sx, 0, sx + 16, 0))
        ic.solid(rrect(sx - 3, Y + 24, 22, 18, 3), "#e0b24a", RIM, 1.0)
        ic.path(rrect(sx + 2, Y + 29, 12, 8, 2), fill="#7a4420")
    # travel labels: round, oval and rectangular, each with a picture band and printed bars (stuck on flat: no tilt)
    labels = (("round", 46, 118, 22, "#e04a3a", "#f6e8c0"), ("oval", 126, 104, 26, "#2a70c8", "#fff4d8"),
              ("rect", 124, 168, 30, "#2a9a5a", "#f8f0d8"), ("round", 210, 140, 20, "#f0a020", "#2a3a6a"),
              ("rect", 44, 182, 20, "#8a3aa8", "#f6ecd8"))
    for kind, cx, cy, r, c1, c2 in labels:
        if kind == "round":
            ic.solid(circle(cx, cy, r), c1, RIM, 0.8)
            ic.path(circle(cx, cy, r * 0.62), fill=c2)
        elif kind == "oval":
            ic.solid(ellipse(cx, cy, r * 1.3, r * 0.8), c2, RIM, 0.8)
            ic.path(ellipse(cx, cy, r * 1.3 - 5, r * 0.8 - 5) + " " + ellipse(cx, cy, r * 1.3 - 9, r * 0.8 - 9), fill=c1, extra=' fill-rule="evenodd"')
        else:
            ic.solid(rrect(cx - r, cy - r * 0.6, 2 * r, 1.2 * r, 3), c2, RIM, 0.8)
            ic.path(rrect(cx - r, cy - r * 0.6, 2 * r, r * 0.5, 3), fill=c1)
        ic.path(rrect(cx - r * 0.45, cy + (2 if kind != "rect" else r * 0.2), r * 0.9, 3, 1), fill=shade(c1, -0.3))
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
