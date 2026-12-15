"""Settings › Login Screen (preferences-system-login): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with an open door and a green arrow going in.
b  Doormat — a coir doormat with WELCOME woven in a dark band, a pair of yellow rain boots standing on it.
c  Turnstile — a chrome three-arm turnstile on its steel cabinet, a green arrow lit on its top: one person at a time.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import letters
from . import setkit as T

TITLES = {"a": "Tile", "b": "Doormat", "c": "Turnstile"}


def a() -> str:
    return T.tile(Icon(), T.door_in)


def boot(ic, x, y, flip=1):
    s = flip
    shaft = f"M{x - 18 * s} {y - 96}H{x + 18 * s}V{y - 26}C{x + 18 * s} {y - 10} {x + 40 * s} {y - 12} {x + 46 * s} {y - 4}V{y + 4}H{x - 20 * s}Z"
    ic.solid(shaft, ic.lin([(0, "#ffe060"), (0.5, "#f0b818"), (1, "#a87008")], x - 20, 0, x + 46, 0) if s > 0 else
             ic.lin([(0, "#a87008"), (0.5, "#f0b818"), (1, "#ffe060")], x - 46, 0, x + 20, 0), "#3a2804", 1.3)
    ic.solid(rrect(min(x - 22 * s, x + 48 * s), y - 2, 70, 9, 3), "#2a2420", "#000", 1)
    ic.path(rrect(min(x - 20 * s, x + 20 * s), y - 96, 40, 10, 3), fill="#c88a10")
    ic.path(f"M{x - 12 * s} {y - 84}V{y - 34}", stroke="#fff4b0", sw=3, op=0.7, extra=' stroke-linecap="round"')


def b() -> str:
    ic = Icon()
    ic.contact(128, 220, 120, 8, 0.45)
    mat = poly([(34, 96), (222, 96), (248, 214), (8, 214)])
    ic.solid(poly([(8, 214), (248, 214), (248, 222), (8, 222)]), "#7a5426", "#2a1a08", 1)
    ic.solid(mat, ic.lin([(0, "#c89a5a"), (1, "#a87a3a")], 0, 140, 0, 214), "#2a1a08", 1.4)
    for k in range(60):
        x = 14 + (k * 37) % 228
        y = 102 + (k * 23) % 108
        ic.path(f"M{x} {y}l2 4", stroke="#7a5426", sw=1.2, op=0.7)
    band = poly([(18, 166), (238, 166), (244, 200), (12, 200)])
    ic.path(band, fill="#3a2410")
    ic.add(letters.paths("WELCOME", 128, 183, 20, "#e8c890", maxw=196))
    # boots standing on the right of the mat
    ic.path(ellipse(186, 158, 50, 6), fill="#000", op=0.3)
    with ic.group(transform="translate(118 26) scale(0.7)"):
        boot(ic, 60, 190)
        boot(ic, 120, 184)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 228, 110, 8, 0.5)
    # cabinet
    ic.solid(rrect(40, 104, 70, 120, 6), ic.lin([(0, "#e8eaee"), (0.4, "#a8adb4"), (1, "#4a4e56")], 40, 0, 110, 0), "#14161a", 1.4)
    ic.solid(poly([(40, 104), (110, 104), (124, 92), (54, 92)]), ic.lin([(0, "#ffffff"), (1, "#c8ccd2")], 0, 92, 0, 104), "#14161a", 1.2)
    ic.solid(poly([(110, 104), (124, 92), (124, 212), (110, 224)]), ic.lin([(0, "#6a6e76"), (1, "#2a2c30")], 110, 0, 124, 0), "#14161a", 1.2)
    # lit green arrow window on top front, card reader below
    ic.solid(rrect(52, 112, 46, 24, 3), "#0a0c0e", "#000", 1)
    ic.path(poly([(60, 120), (78, 120), (78, 114), (92, 124), (78, 134), (78, 128), (60, 128)]), fill="#40e070")
    ic.solid(rrect(56, 150, 38, 26, 3), "#2a2c30", "#000", 1)
    ic.path(rrect(62, 156, 26, 4, 1), fill="#ff6a30")
    # the hub on the cabinet's side, and three arms (one level, toward us; two angled back)
    hx, hy = 128, 150
    for (x1, y1, w) in ((148, 108, 7), (150, 188, 7)):
        ic.path(f"M{hx} {hy}L{x1} {y1}", stroke="#14161a", sw=w + 2.4, extra=' stroke-linecap="round"')
        ic.path(f"M{hx} {hy}L{x1} {y1}", stroke="#a8adb4", sw=w, extra=' stroke-linecap="round"')
    ic.solid(ellipse(hx, hy, 14, 18), ic.rad([(0, "#ffffff"), (0.6, "#a8adb4"), (1, "#3a3e44")], hx - 4, hy - 6, 18), "#14161a", 1.2)
    ic.path(f"M{hx + 6} {hy}H246", stroke="#14161a", sw=14, extra=' stroke-linecap="round"')
    ic.path(f"M{hx + 6} {hy}H246", stroke="url(#arm)", sw=11, extra=' stroke-linecap="round"')
    ic.defs.append('<linearGradient id="arm" gradientUnits="userSpaceOnUse" x1="0" y1="144" x2="0" y2="156"><stop offset="0" stop-color="#ffffff"/><stop offset="0.5" stop-color="#a8adb4"/><stop offset="1" stop-color="#3a3e44"/></linearGradient>')
    # base plate
    ic.solid(rrect(34, 220, 96, 8, 2), "#3a3e44", "#000", 1)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
