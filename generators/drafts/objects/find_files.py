"""Find files (KFind): three different objects.
a  Magnifier on a card — a brass-rimmed reading magnifier lying on an index card, the lines under the glass enlarged.
b  Flashlight — a red torch lying on its side, its beam spreading out and lighting up a sheet in the dark.
c  Card catalogue — an oak drawer pulled out of its cabinet, one card standing up higher than the rest: found it.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, f, shade, mix
from .shapes import ellipse

TITLES = {"a": "Magnifier on a card", "b": "Flashlight", "c": "Card catalogue"}
BRASS = [(0, "#fff0bd"), (0.35, "#d6a54a"), (0.7, "#8a6018"), (1, "#4a3006")]


def a() -> str:
    ic = Icon()
    ic.contact(128, 222, 104, 8, 0.45)
    # the index card: cream with a red top rule and blue lines
    with ic.group(transform="rotate(-6 120 140)"):
        ic.path(rrect(26, 68, 188, 132, 3), fill="#000", op=0.25)
        ic.solid(rrect(22, 64, 188, 132, 3), ic.lin([(0, "#fffdf4"), (1, "#efe9d6")], 0, 64, 0, 196), "#6f6650", 0.9)
        ic.path("M22 84H210", stroke="#d8443a", sw=1.6)
        for i in range(7):
            ic.path(f"M22 {98 + i * 13}H210", stroke="#9cc0e0", sw=1)
        for i in range(6):
            ic.path(rrect(32, 91 + i * 13, 120 if i % 2 else 150, 3, 1.5), fill="#3a3a48")
    # the magnifier: handle to the lower right, a big lens over the card
    cx, cy, r = 104, 118, 56
    ic.path("M146 160L212 222", stroke="#1a0c04", sw=22, extra=' stroke-linecap="round"')
    ic.path("M146 160L212 222", stroke=ic.lin([(0, "#3a1a08"), (0.4, "#8a4a20"), (1, "#2a1206")], 140, 170, 160, 150), sw=18,
            extra=' stroke-linecap="round"')
    ic.path("M150 158L208 212", stroke="#d89a62", sw=2.4, op=0.5, extra=' stroke-linecap="round"')
    ic.solid(rrect(-9, -11, 18, 22, 3) if False else poly([(140, 150), (156, 166), (148, 174), (132, 158)]), ic.lin(BRASS, 132, 150, 156, 174),
             "#2a1a02", 1)
    ic.path(circle(cx + 3, cy + 6, r + 6), fill="#000", op=0.25)
    # magnified lines inside the glass (bigger, so they look enlarged)
    ic.path(circle(cx, cy, r - 4), fill="#fbf7ea")
    for i, y in enumerate((cy - 34, cy - 10, cy + 14)):
        half = ((r - 8) ** 2 - (y - cy) ** 2) ** 0.5
        ic.path(f"M{f(cx - half)} {f(y - 6)}H{f(cx + half)}", stroke="#9cc0e0", sw=1.6)
        w = half * (1.4 if i % 2 else 1.7)
        ic.path(rrect(cx - half + 6, y - 2, max(10, min(w, 2 * half - 14)), 6, 3), fill="#3a3a48")
    ic.path(circle(cx, cy, r - 4), fill=ic.rad([(0, "#fff", 0.0), (0.8, "#bfe0ff", 0.12), (1, "#4a7ab0", 0.35)], cx - 14, cy - 16, r))
    ic.solid(ring(cx, cy, r + 4, r - 4), ic.lin(BRASS, cx - r, cy - r, cx + r, cy + r), "#2a1a02", 1.3, extra=' fill-rule="evenodd"')
    ic.path(f"M{cx - 40} {cy - 18}A44 44 0 0 1 {cx - 16} {cy - 42}", stroke="#fff", sw=4, op=0.7, extra=' stroke-linecap="round"')
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(120, 222, 108, 8, 0.5)
    # the lit sheet at the far end of the beam, on a dark floor
    ic.path(ellipse(176, 150, 70, 52), fill=ic.rad([(0, "#fff6c8", 0.7), (0.6, "#ffe48a", 0.35), (1, "#ffe48a", 0)], 176, 150, 70, sy=0.75))
    with ic.group(transform="rotate(8 180 150)"):
        ic.path(rrect(152, 108, 60, 80, 2), fill="#000", op=0.25)
        ic.solid(rrect(148, 104, 60, 80, 2), ic.lin([(0, "#ffffff"), (1, "#f6ecc8")], 0, 104, 0, 184), "#6f6650", 0.8)
        for i in range(7):
            ic.path(rrect(156, 114 + i * 9, 40 if i % 3 == 2 else 44, 3, 1.5), fill="#4a4a55")
    # the beam: a translucent cone from the lens to the sheet
    ic.path("M92 120L238 70L242 216L92 150Z", fill=ic.rad([(0, "#fff8d8", 0.8), (0.55, "#fff8d8", 0.3), (1, "#fff8d8", 0)], 96, 136, 156))
    # torch body: red barrel with a chrome head, lying at a slight angle
    with ic.group(transform="rotate(-6 64 136)"):
        ic.solid(rrect(14, 118, 70, 36, 10), ic.lin([(0, "#ff8a7a"), (0.3, "#e0392b"), (0.7, "#9a1a10"), (1, "#5a0a04")], 0, 118, 0, 154),
                 "#2a0402", 1.4)
        for k in range(6):
            ic.path(f"M{24 + k * 7} 121V151", stroke=mix("#5a0a04", "#e0392b", 0.55), sw=1.6)
        ic.solid(rrect(44, 112, 16, 10, 3), ic.lin([(0, "#3a3d42"), (1, "#111214")], 0, 112, 0, 122), "#000", 1)
        ic.solid("M84 116L104 106V166L84 156Z", ic.lin([(0, "#f2f4f6"), (0.45, "#b5bbc2"), (1, "#4a5056")], 0, 106, 0, 166), "#1d1f22", 1.3)
        ic.solid(ellipse(104, 136, 7, 30), ic.rad([(0, "#ffffff"), (0.5, "#fff3b0"), (1, "#e0b040")], 102, 132, 26, sy=3), "#4a3006", 1.2)
        ic.path("M18 121.4H80", stroke="#ffc8be", sw=1.4, op=0.6, extra=' stroke-linecap="round"')
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 224, 112, 8, 0.6)
    oak = lambda x0, y0, x1, y1: ic.lin([(0, "#e2b47a"), (0.5, "#c08a4e"), (1, "#7a4e22")], x0, y0, x1, y1)
    # cabinet behind: the opening the drawer came out of, and the drawer below it
    ic.solid(rrect(40, 30, 176, 92, 4), oak(0, 30, 0, 122), "#2a1606", 1.4)
    ic.path(rrect(54, 44, 148, 66, 2), fill="#1a0c04")
    ic.solid(rrect(40, 120, 176, 30, 2), oak(0, 120, 0, 150), "#2a1606", 1.2)
    ic.solid(rrect(110, 128, 36, 12, 3), ic.lin(BRASS, 0, 128, 0, 140), "#2a1a02", 0.9)
    # the pulled drawer, coming towards us (perspective: wider and lower)
    ic.solid(poly([(54, 100), (202, 100), (230, 196), (26, 196)]), ic.lin([(0, "#7a4e22"), (1, "#a8763e")], 0, 100, 0, 196), "#2a1606", 1.3)
    # the cards standing in the drawer: rows of cream cards (repetition), one standing up tall
    for i in range(9):
        t = i / 8
        y = 108 + t * 70
        l = 58 - t * 28 + 6
        r = 198 + t * 28 - 6
        top = y - 18
        if i == 5:
            continue
        ic.solid(poly([(l, top), (r, top), (r, y), (l, y)]), ic.lin([(0, "#fffdf2"), (1, "#e2d9be")], 0, top, 0, y), "#6f6650", 0.6)
        ic.path(f"M{f(l + 2)} {f(top + 1.4)}H{f(r - 2)}", stroke="#fff", sw=0.9)
    # the found card, raised high, with a red tab and typed lines
    t = 5 / 8
    y = 108 + t * 70
    l, r = 58 - t * 28 + 6, 198 + t * 28 - 6
    hh = 66
    ic.path(rrect(l + 3, y - hh + 4, r - l, hh, 2), fill="#000", op=0.25)
    ic.solid(rrect(l, y - hh, r - l, hh, 2), ic.lin([(0, "#ffffff"), (1, "#efe8d2")], 0, y - hh, 0, y), "#6f6650", 0.9)
    ic.solid(rrect(r - 46, y - hh - 12, 34, 14, 2), ic.lin([(0, "#f0584a"), (1, "#a8201a")], 0, y - hh - 12, 0, y - hh + 2), "#3a0806", 0.9)
    ic.path(f"M{l} {y - hh + 14}H{r}", stroke="#d8443a", sw=1.4)
    for i in range(3):
        ic.path(rrect(l + 10, y - hh + 22 + i * 11, (r - l) * (0.5 if i % 2 else 0.7), 3, 1.5), fill="#3a3a48")
    # drawer front with a brass label holder and pull
    ic.solid(rrect(22, 192, 212, 26, 3), oak(0, 192, 0, 218), "#2a1606", 1.3)
    ic.path("M25 193.8H231", stroke="#ffe0b5", sw=1.2, op=0.6)
    ic.solid(rrect(104, 197, 48, 14, 1.5), ic.lin(BRASS, 0, 197, 0, 211), "#2a1a02", 0.9)
    ic.path(rrect(108, 200, 40, 8, 1), fill="#fbf8ee")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
