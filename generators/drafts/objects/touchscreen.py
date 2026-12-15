"""Touchscreen: three objects you work by touching the glass.
   (round 2, SKEUOPEAR SR3, 2026-12-01, the user: "Redo all three" — the information kiosk, the shop terminal and the
   wall panel are rejected and kept in history; never reuse them. Tablets, pen displays and folio stands live elsewhere.)
a  Pocket organiser — a graphite PDA standing up: a grey-green LCD with the day's appointments, the handwriting area
   with a fresh ink stroke, four round app keys and a rocker, the steel stylus pulled half out of its silo.
b  Touch table — a low coffee table whose top is one big screen, seen from above: a map with a river and a park, a photo
   card being turned, two touch points spreading rings, a walnut frame and chrome legs.
c  Fridge with a screen — a cream kitchen fridge with a touch panel set into its upper door (shopping list, weather),
   a long chrome handle, the freezer drawer with its own handle, a vent grille and feet.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse, round_poly
from . import kit2
from . import letters as L
from .devkit import screw

TITLES = {"a": "Pocket organiser", "b": "Touch table", "c": "Fridge with a screen"}
RIM = "#15171a"


def touch(ic: Icon, cx, cy, r, col="#e8f6ff"):
    """A touch point: a bright dot and two FILLED rings spreading from it (no thin stroked circles, guide Q2)."""
    ic.path(ring(cx, cy, r, r - 3.2), fill=col, op=0.35, extra=' fill-rule="evenodd"')
    ic.path(ring(cx, cy, r * 0.62, r * 0.62 - 3.2), fill=col, op=0.6, extra=' fill-rule="evenodd"')
    ic.path(circle(cx, cy, r * 0.22), fill="#ffffff")


# ---------------------------------------------------------------------------------------------------------------- a
LCD = "#a8b894"
INK = "#2a3424"


def a() -> str:
    ic = Icon()
    ic.contact(128, 238, 78, 7, 0.55)
    X0, X1, Y0, Y1 = 58, 190, 34, 236
    # the stylus, pulled half out of its silo at the top right (drawn first: the body hides its lower half)
    kit2.rod(ic, "M178 50V8", core=7, rim=1.6, dark=RIM, body="#b8bec6", light="#ffffff", cap="butt")
    ic.solid(rrect(172.5, 4, 11, 14, 4), ic.lin([(0, "#4a4e54"), (1, "#101214")], 172, 0, 184, 0), RIM, 1.0)
    # body: a thick side on the right, the face
    ic.solid(rrect(X0, Y0, X1 - X0 + 8, Y1 - Y0, 18), ic.lin([(0, "#2a2c30"), (1, "#0c0d0f")], X0, 0, X1 + 8, 0), RIM, 1.3)
    ic.path(rrect(X0, Y0, X1 - X0, Y1 - Y0, 18), fill=ic.lin([(0, "#7a7e86"), (0.3, "#5a5e66"), (1, "#32353a")], X0, Y0, X1, Y1))
    ic.path(rrect(X0 + 3, Y0 + 3, X1 - X0 - 6, 10, 5), fill="#9aa0a8", op=0.5)
    # the screen: a dark bezel, the grey-green LCD with the day view
    SX0, SX1, SY0, SY1 = X0 + 14, X1 - 14, Y0 + 18, Y0 + 116
    ic.path(rrect(SX0 - 5, SY0 - 5, SX1 - SX0 + 10, SY1 - SY0 + 10, 5), fill="#16181b")
    ic.path(rrect(SX0, SY0, SX1 - SX0, SY1 - SY0, 2), fill=ic.lin([(0, "#bccaa8"), (1, LCD)], SX0, SY0, SX1, SY1))
    ic.path(rrect(SX0, SY0, SX1 - SX0, 12, 1), fill=INK)                                       # title bar
    ic.add(L.paths("MON", SX0 + 18, SY0 + 6, 7, LCD))
    for k in range(6):
        y = SY0 + 20 + k * 13
        ic.path(rrect(SX0 + 4, y, 9 if k % 2 else 6, 5, 1), fill=INK)
        kit2.level_line(ic, SX0 + 18, y + 9, SX1 - 4, y + 9, "#7a8a6a", 1.0)
    ic.path(rrect(SX0 + 20, SY0 + 32, 60, 10, 1.5), fill=INK)
    ic.path(rrect(SX0 + 20, SY0 + 71, 44, 10, 1.5), fill=INK)
    ic.path(rrect(SX0 + 24, SY0 + 35.5, 34, 3.4, 1.2), fill=LCD)
    ic.path(rrect(SX0 + 24, SY0 + 74.5, 22, 3.4, 1.2), fill=LCD)
    # the handwriting area: printed frame, two silk-screen keys, an ink stroke being written
    GY0, GY1 = SY1 + 10, SY1 + 50
    ic.path(rrect(SX0 - 2, GY0, SX1 - SX0 + 4, GY1 - GY0, 4), fill="#26282c")
    ic.path(rrect(SX0 + 18, GY0 + 3, SX1 - SX0 - 36, GY1 - GY0 - 6, 2), fill=ic.lin([(0, "#bccaa8"), (1, "#98a884")], 0, GY0, 0, GY1))
    kit2.level_line(ic, 128, GY0 + 6, 128, GY1 - 6, "#6a7a5a", 1.0)
    ic.path(circle(SX0 + 8, GY0 + 12, 4.4), fill="#9aa0a8")
    ic.path(rrect(SX0 + 4, GY0 + 24, 8, 8, 1.5), fill="#9aa0a8")
    ic.path(circle(SX1 - 8, GY0 + 12, 4.4), fill="#9aa0a8")
    ic.path(rrect(SX1 - 12, GY0 + 24, 8, 8, 1.5), fill="#9aa0a8")
    ic.path("M92 180C96 168 104 166 106 174C108 182 100 190 96 186C92 182 104 170 114 176L113 179C105 175 99 181 99 183"
            "C101 186 104 180 103 175C102 170 97 172 95 181Z", fill=INK)
    # four round app keys and the rocker
    KY = GY1 + 20
    for x in (X0 + 22, X0 + 48, X1 - 48, X1 - 22):
        ic.solid(circle(x, KY, 9), ic.rad([(0, "#9aa0a8"), (0.6, "#4a4e56"), (1, "#202226")], x - 3, KY - 4, 12), RIM, 1.0)
        ic.path(circle(x, KY, 3.2), fill="#202226")
    kit2.round_rim(ic, 128, KY, 13, band=8, dark=RIM, lit="#b8bec6", mid="#5a5e66", shade_="#1a1c1f")
    ic.path(circle(128, KY, 5), fill=ic.rad([(0, "#6a6e76"), (1, "#202226")], 126, KY - 2, 6))
    return ic.svg()


# ---------------------------------------------------------------------------------------------------------------- b
def b() -> str:
    ic = Icon()
    ic.contact(128, 226, 118, 10, 0.5)
    # legs (front two whole, back two peeking), drawn first
    for x0, y0, y1 in ((48, 120, 200), (208, 120, 200)):
        ic.solid(rrect(x0 - 5, y0, 10, y1 - y0, 3), ic.lin([(0, "#5a6068"), (0.3, "#f2f4f6"), (1, "#40454c")], x0 - 5, 0, x0 + 5, 0),
                 RIM, 1.1)
    for x0 in (26, 230):
        ic.solid(rrect(x0 - 6, 150, 12, 74, 3), ic.lin([(0, "#5a6068"), (0.3, "#f2f4f6"), (1, "#40454c")], x0 - 6, 0, x0 + 6, 0),
                 RIM, 1.1)
        ic.path(ellipse(x0, 224, 9, 3), fill="#2a2c30")
    # the top: a walnut frame in perspective (wider at the front), its front edge thickness
    top = [(52, 40), (204, 40), (246, 140), (10, 140)]
    ic.solid(poly([(10, 140), (246, 140), (246, 154), (10, 154)]), ic.lin([(0, "#4a2a16"), (0.4, "#8a5a36"), (1, "#3a2010")], 10, 0, 246, 0),
             RIM, 1.3)
    ic.solid(poly(top), ic.lin([(0, "#a8744a"), (1, "#6a4024")], 0, 40, 0, 140), RIM, 1.3)
    scr = [(62, 48), (194, 48), (230, 132), (26, 132)]
    ic.path(poly(scr), fill="#0a0c10")
    s2 = [(66, 51), (190, 51), (225, 129), (31, 129)]
    # the map: water, a park, land; drawn as shapes inside the screen trapezoid (all straight along its edges)
    ic.path(poly(s2), fill=ic.lin([(0, "#e8e2cc"), (1, "#d8d0b4")], 0, 51, 0, 129))
    ic.path(poly([(96, 51), (122, 51), (100, 90), (124, 129), (94, 129), (74, 90)]), fill=ic.lin([(0, "#7ab8e8"), (1, "#3a86c8")], 0, 51, 0, 129))
    ic.path(poly([(150, 60), (182, 60), (194, 86), (160, 86)]), fill="#8ac870")
    for k in range(3):                                                                    # roads
        y = 66 + k * 22
        xl = 66 - (y - 51) * 35 / 78 + 3
        xr = 190 + (y - 51) * 35 / 78 - 3
        ic.path(rrect(xl, y, xr - xl, 4, 1), fill="#ffffff")
    ic.path(poly([(134, 51), (140, 51), (152, 129), (146, 129)]), fill="#f0c860")
    # a photo card being turned (clearly: 24 degrees) and a pin
    with ic.group(transform="rotate(24 186 110)"):
        ic.path(rrect(164, 92, 46, 34, 2), fill="#1a1c1f")
        ic.path(rrect(166, 94, 42, 30, 1.5), fill="#fbfbf6")
        ic.path(rrect(169, 97, 36, 21, 1), fill=ic.lin([(0, "#f8b860"), (1, "#c84a6a")], 169, 97, 205, 118))
        ic.path(poly([(172, 118), (184, 104), (198, 118)]), fill="#3a2a5a")
    ic.path(circle(84, 74, 7), fill="#e04a3a")
    ic.path(circle(84, 74, 2.6), fill="#ffffff")
    touch(ic, 110, 112, 18)
    touch(ic, 186, 110, 16)
    # glass sheen: one diagonal filled sheet across the far half
    ic.path(poly([(66, 51), (120, 51), (78, 129), (31, 129)]), fill="#ffffff", op=0.1)
    return ic.svg()


# ---------------------------------------------------------------------------------------------------------------- c
STEEL = [(0, "#e8eaec"), (0.35, "#c4c8cc"), (0.7, "#a4a9ae"), (1, "#7a7f85")]


def c() -> str:
    ic = Icon()
    ic.contact(124, 238, 92, 7, 0.55)
    X0, X1, Y0, Y1 = 40, 200, 8, 226
    MID = (X0 + X1) / 2
    # the depth on the right, then two tall doors side by side and the freezer drawer
    ic.solid(rrect(X0, Y0, X1 - X0 + 16, Y1 - Y0, 10), ic.lin([(0, "#8a8f95"), (1, "#4a4f55")], X1 - 6, 0, X1 + 16, 0), RIM, 1.3)
    for x0, x1 in ((X0, MID - 1.5), (MID + 1.5, X1)):
        ic.path(rrect(x0, Y0, x1 - x0, 146, 8), fill=ic.lin(STEEL, x0, Y0, x1 + 40, Y0 + 146))
    ic.path(rrect(X0, Y0 + 150, X1 - X0, Y1 - Y0 - 150, 6), fill=ic.lin(STEEL, X0, Y0 + 150, X1 + 40, Y1))
    ic.path(rrect(MID - 1.5, Y0, 3, 146, 1), fill="#2a2d31")
    ic.path(rrect(X0, Y0 + 146, X1 - X0, 4, 1), fill="#2a2d31")
    # brushed grain: faint level lines (opaque, low contrast)
    for k in range(12):
        y = Y0 + 10 + k * 12
        kit2.level_line(ic, X0 + 4, y, MID - 6, y, "#b4b8bd", 1.0)
    # kick plate with vent slots, two feet
    ic.path(rrect(X0 + 6, Y1 - 16, X1 - X0 - 12, 12, 3), fill="#2a2c30")
    for k in range(12):
        ic.path(rrect(X0 + 12 + k * 12.2, Y1 - 13, 7, 6, 2), fill="#0c0d0f")
    for x in (X0 + 14, X1 - 14):
        ic.solid(rrect(x - 8, Y1, 16, 6, 2), "#2a2c30", RIM, 1.0)
    # the touch panel on the right door
    PX0, PX1, PY0, PY1 = MID + 12, X1 - 10, Y0 + 20, Y0 + 116
    ic.solid(rrect(PX0, PY0, PX1 - PX0, PY1 - PY0, 5), "#0c0e12", RIM, 1.2)
    ic.path(rrect(PX0 + 3, PY0 + 3, PX1 - PX0 - 6, PY1 - PY0 - 6, 3),
            fill=ic.lin([(0, "#1a2a44"), (1, "#0c1424")], 0, PY0, 0, PY1))
    ic.path(circle(PX0 + 14, PY0 + 16, 6), fill="#ffc840")
    ic.path(ring(PX0 + 14, PY0 + 16, 10.5, 8.2), fill="#ffc840", op=0.7, extra=' fill-rule="evenodd"')
    ic.add(L.paths("24", PX0 + 44, PY0 + 16, 12, "#ffffff"))
    for k in range(3):
        y = PY0 + 36 + k * 14
        ic.path(rrect(PX0 + 8, y, 9, 9, 2), fill="#6ac86a" if k < 2 else "#3a4a64")
        if k < 2:
            ic.path(poly([(PX0 + 10, y + 4.5), (PX0 + 12, y + 2.5), (PX0 + 13.4, y + 4.4), (PX0 + 16.4, y + 1.4), (PX0 + 18, y + 3.2),
                          (PX0 + 13.4, y + 7.8)]), fill="#ffffff")
        ic.path(rrect(PX0 + 22, y + 2.5, (34, 26, 30)[k], 4, 2), fill="#8aa0c8" if k < 2 else "#e8eef8")
    touch(ic, PX0 + 40, PY0 + 78, 13, "#bfe0ff")
    # two long bar handles by the centre seam, one across the drawer
    for x in (MID - 14, MID + 4):
        ic.solid(rrect(x, Y0 + 30, 10, 96, 5), ic.lin([(0, "#5a6068"), (0.3, "#ffffff"), (0.6, "#b8bec6"), (1, "#40454c")],
                                                      x, 0, x + 10, 0), RIM, 1.1)
        for y in (Y0 + 26, Y0 + 124):
            ic.path(rrect(x + 2, y, 6, 6, 1), fill="#3a3d42")
    ic.solid(rrect(X0 + 30, Y0 + 160, X1 - X0 - 60, 10, 5), ic.lin([(0, "#ffffff"), (0.5, "#b8bec6"), (1, "#40454c")], 0, Y0 + 160,
                                                                  0, Y0 + 170), RIM, 1.1)
    # water and ice dispenser on the left door: a dark recess with a lever
    ic.solid(rrect(X0 + 14, Y0 + 56, 36, 50, 5), ic.lin([(0, "#16181b"), (1, "#3a3d42")], 0, Y0 + 56, 0, Y0 + 106), RIM, 1.0)
    ic.path(rrect(X0 + 24, Y0 + 62, 16, 26, 3), fill="#5a6068")
    ic.path(rrect(X0 + 20, Y0 + 98, 24, 4, 1.5), fill="#8a9096")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
