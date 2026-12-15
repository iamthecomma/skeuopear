"""Settings › Shortcuts (preferences-desktop-keyboard-shortcut): three different objects.
   (round 2, SKEUOPEAR SR3, 2026-12-01, the user: "Redo all three" — the two keycaps + plus tile, the typewriter keys and
   the piano chord are rejected and kept in history; never reuse them.)
a  Tile — the cloisonné enamel tile (setkit.py) with three keycaps and an arrow leaping from the first to the last.
b  Macro pad — a graphite pad of nine backlit keys, each with its own lit symbol, a knurled knob and a lamp: one press
   runs a whole job.
c  Foot pedal — a cast-metal foot switch pointing at us, a ridged rubber tread on its sloping top, a chrome hinge and
   its cable at the far end.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse, round_poly
from . import setkit as T
from . import kit2

TITLES = {"a": "Tile", "b": "Macro pad", "c": "Foot pedal"}
RIM = "#141518"


def a() -> str:
    return T.tile(Icon(), T.keys_leap)


# ---------------------------------------------------------------------------------------------------------------- b
def _glyph(ic, k, x, y, col):
    """The lit symbol on key k (a filled shape, centred on x, y)."""
    if k == 0:
        ic.path(poly([(x - 6, y - 8), (x + 8, y), (x - 6, y + 8)]), fill=col)
    elif k == 1:
        ic.path(circle(x, y, 7.5), fill=col)
    elif k == 2:
        ic.path(rrect(x - 7, y - 8, 5, 16, 1.5), fill=col)
        ic.path(rrect(x + 2, y - 8, 5, 16, 1.5), fill=col)
    elif k == 3:
        ic.path(poly([(x, y - 10), (x + 3, y - 3), (x + 10, y), (x + 3, y + 3), (x, y + 10), (x - 3, y + 3), (x - 10, y),
                      (x - 3, y - 3)]), fill=col)
    elif k == 4:
        ic.path(rrect(x - 7, y - 7, 14, 14, 2), fill=col)
    elif k == 5:
        ic.path(poly([(x, y - 10), (x + 9, y), (x + 3.5, y), (x + 3.5, y + 9), (x - 3.5, y + 9), (x - 3.5, y), (x - 9, y)]), fill=col)
    elif k == 6:
        ic.path(poly([(x + 2, y - 11), (x - 7, y + 2), (x - 1, y + 2), (x - 3, y + 11), (x + 7, y - 2), (x + 1, y - 2)]), fill=col)
    elif k == 7:
        ic.path(poly([(x - 9, y), (x - 5, y - 4), (x - 2, y - 1), (x + 6, y - 9), (x + 10, y - 5), (x - 2, y + 7)]), fill=col)
    else:
        ic.path(rrect(x - 2.5, y - 9, 5, 18, 1.5), fill=col)
        ic.path(rrect(x - 9, y - 2.5, 18, 5, 1.5), fill=col)


def b() -> str:
    ic = Icon()
    ic.contact(128, 222, 112, 9, 0.55)
    X0, X1, Y0, Y1, T_ = 24, 232, 46, 196, 18
    ic.solid(rrect(X0, Y0 + 8, X1 - X0, Y1 - Y0 + T_ - 8, 16), ic.lin([(0, "#2a2c30"), (1, "#0c0d0f")], 0, Y1, 0, Y1 + T_), RIM, 1.3)
    ic.path(rrect(X0, Y0, X1 - X0, Y1 - Y0, 16), fill=ic.lin([(0, "#5a5e66"), (0.4, "#3a3d42"), (1, "#202226")], X0, Y0, X1, Y1))
    ic.path(rrect(X0 + 4, Y0 + 3, X1 - X0 - 8, 8, 4), fill="#8a9098", op=0.35)
    for x in (X0 + 10, X1 - 10):
        for y in (Y0 + 10, Y1 - 10):
            ic.path(circle(x, y, 3.4), fill="#16181b")
            ic.path(circle(x - 0.6, y - 0.6, 2), fill="#6a6e76")
    cols = ("#5ae07a", "#ff5a4a", "#ffc840", "#c88aff", "#5ac8ff", "#ff9a3a", "#ffe060", "#7aff9a", "#ff7ac8")
    K, G = 36, 7
    for k in range(9):
        i, j = k % 3, k // 3
        x, y = X0 + 16 + i * (K + G), Y0 + 14 + j * (K + G)
        c = cols[k]
        ic.path(rrect(x - 2, y - 1, K + 4, K + 5, 7), fill="#08090a")
        ic.path(rrect(x - 1, y, K + 2, K + 2, 7), fill=mix_(c, "#08090a", 0.35))           # backlight round the cap
        ic.path(rrect(x + 2, y + 1, K - 4, K - 5, 6), fill=ic.lin([(0, "#4a4e56"), (1, "#1e2024")], 0, y, 0, y + K))
        ic.path(rrect(x + 5, y + 3, K - 10, 6, 3), fill="#6a6e76")
        _glyph(ic, k, x + K / 2, y + K / 2, c)
    # knurled knob and a lamp on the right
    kx, ky = 200, 86
    face = kit2.round_rim(ic, kx, ky, 21, band=8, dark=RIM, lit="#e8ecf0", mid="#8a9098", shade_="#30343a")
    ic.path(circle(kx, ky, face), fill=ic.rad([(0, "#6a6e76"), (1, "#1a1c1f")], kx - 6, ky - 6, face * 1.4))
    ic.path(rrect(kx - 2, ky - face + 3, 4, 10, 2), fill="#ffffff")
    for x in (186, 200, 214):
        ic.path(circle(x, 150, 4.6), fill="#08090a")
    ic.path(circle(186, 150, 3.4), fill="#5ae07a")
    ic.path(circle(200, 150, 3.4), fill="#30343a")
    ic.path(circle(214, 150, 3.4), fill="#30343a")
    return ic.svg()


def mix_(top, under, a):
    from .kit import mix
    return mix(top, under, a)


# ---------------------------------------------------------------------------------------------------------------- c
def c() -> str:
    ic = Icon()
    ic.contact(128, 230, 104, 9, 0.55)
    # the cable from the far end, curling off to the right
    kit2.rod(ic, "M150 40C170 20 214 22 232 44", core=6, rim=1.6, dark=RIM, body="#30343a", light="#8a9098")
    # base plate, wider than the pedal, its front lip
    base = [(40, 52), (216, 52), (238, 214), (18, 214)]
    ic.solid(round_poly(base, 8), ic.lin([(0, "#3a3d42"), (1, "#16181b")], 0, 52, 0, 214), RIM, 1.3)
    ic.solid(poly([(18, 214), (238, 214), (238, 228), (18, 228)]), ic.lin([(0, "#2a2c30"), (1, "#0c0d0f")], 0, 214, 0, 228), RIM, 1.2)
    for x in (30, 226):
        ic.path(ellipse(x, 210, 6, 3), fill="#5a6068")
    # the hinge at the far end: a chrome barrel
    ic.solid(rrect(62, 40, 132, 18, 9), ic.lin([(0, "#f4f6f8"), (0.4, "#b8bec6"), (1, "#4a5058")], 0, 40, 0, 58), RIM, 1.2)
    # the pedal: its right side face (cast metal) and the sloping top coming towards us
    top = [(66, 52), (190, 52), (214, 196), (42, 196)]
    side = [(190, 52), (198, 60), (224, 192), (214, 196)]
    ic.solid(poly(side), ic.lin([(0, "#2a4a6a"), (1, "#10202e")], 190, 0, 224, 0), RIM, 1.1)
    ic.solid(poly(top), ic.lin([(0, "#7aa8d8"), (0.4, "#3a6a9a"), (1, "#1a3a5a")], 42, 52, 214, 196), RIM, 1.3)
    ic.path(poly([(76, 60), (180, 60), (198, 180), (58, 180)]), fill="#16181b")
    # the rubber tread: level ridges, closer together towards the far end
    for k in range(11):
        t0 = (k / 11) ** 1.25
        t1 = ((k + 0.55) / 11) ** 1.25
        y0, y1 = 66 + t0 * 108, 66 + t1 * 108
        def xl(y):
            return 66 - (y - 52) * 24 / 144 + 16
        def xr(y):
            return 190 + (y - 52) * 24 / 144 - 16
        ic.path(poly([(xl(y0), y0), (xr(y0), y0), (xr(y1), y1), (xl(y1), y1)]), fill="#3a3d42")
        ic.path(poly([(xl(y0), y0), (xr(y0), y0), (xr(y0), y0 + 2), (xl(y0), y0 + 2)]), fill="#6a6e76")
    # a toe plate at the near end, with two screws
    ic.solid(poly([(44, 186), (212, 186), (214, 198), (42, 198)]), ic.lin([(0, "#f4f6f8"), (1, "#8a9098")], 0, 186, 0, 198), RIM, 1.0)
    for x in (64, 192):
        ic.path(circle(x, 192, 3), fill="#3a3d42")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
