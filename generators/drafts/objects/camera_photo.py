"""Photo camera: three objects that take a picture (the screenshot app already has an instant camera and a field camera).
   (round 2, SKEUOPEAR SR3, 2026-12-01, the user: "Redo all three" — the reflex camera, the coral compact and the
   twin-lens reflex are rejected and kept in history; never reuse them.)
a  Box camera — a brown leatherette box camera seen three-quarter: a cream art-deco face plate with black bands, a small
   lens in its round bezel, two little viewfinder windows, a leather handle on top and a winding key on the side.
b  Single-use camera — a cheap film camera in a printed card wrap (teal with an orange band): the black plastic body
   showing at the top, a big flash window, a ridged thumbwheel, a red flash lamp and the frame counter.
c  Prime lens — a big black lens standing on its chrome mount, seen from above: the front glass with its coloured
   coatings and six aperture blades, a ribbed rubber focus ring, the distance scale and the aperture ring.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, circle, poly, shade, f
from .shapes import ellipse, round_poly
from . import kit2
from . import letters as L
from .devkit import screw

TITLES = {"a": "Box camera", "b": "Single-use camera", "c": "Prime lens"}
RIM = "#16181b"
# shared with camera-video and camera-web (approved drawings): kept exactly as round AC drew them
CHROME = [(0, "#6a6f76"), (0.25, "#ffffff"), (0.55, "#c3c7cc"), (1, "#5a5f66")]


def lens(ic: Icon, cx, cy, r, ribs=True):
    """A lens seen head-on: barrel rings, a ribbed grip, deep glass with two reflections."""
    ic.solid(circle(cx, cy, r), ic.lin([(0, "#3a3d42"), (1, "#0b0c0e")], 0, cy - r, 0, cy + r), "#000", 1.3)
    if ribs:
        for k in range(48):
            a = math.radians(k * 7.5)
            ic.path(f"M{f(cx + r * 0.84 * math.cos(a))} {f(cy + r * 0.84 * math.sin(a))}L{f(cx + (r - 1.5) * math.cos(a))} {f(cy + (r - 1.5) * math.sin(a))}", stroke="#5a5f66", sw=1)
    ic.path(circle(cx, cy, r * 0.8), fill=ic.lin(CHROME, cx - r, cy - r, cx + r, cy + r))
    ic.path(circle(cx, cy, r * 0.7), fill="#0b0c0e")
    ic.path(circle(cx, cy, r * 0.6), fill=ic.rad([(0, "#5a6aa0"), (0.4, "#23284a"), (1, "#05060a")], cx - r * 0.2, cy - r * 0.2, r * 0.7))
    ic.path(circle(cx, cy, r * 0.28), fill=ic.rad([(0, "#2a2f55"), (1, "#05060a")], cx, cy, r * 0.28))
    ic.path(ellipse(cx - r * 0.22, cy - r * 0.26, r * 0.16, r * 0.1), fill="#fff", op=0.85)
    ic.path(circle(cx + r * 0.2, cy + r * 0.22, r * 0.05), fill="#c8a0ff", op=0.8)




def _glass(ic, cx, cy, r):
    """A small lens: one rim, a lit chrome band (kit2.round_rim), dark glass with a coloured coating and a pin of light."""
    face = kit2.round_rim(ic, cx, cy, r, band=max(8, r * 0.3))
    ic.path(circle(cx, cy, face), fill=ic.rad([(0, "#3a5a8a"), (0.45, "#141c2c"), (1, "#05070c")], cx - face * 0.3,
                                              cy - face * 0.3, face * 1.2))
    ic.path(circle(cx, cy, face * 0.55), fill=ic.rad([(0, "#6a3a8a"), (1, "#0a0c14")], cx + face * 0.15, cy + face * 0.2,
                                                     face * 0.6))
    kit2.crescent(ic, cx, cy, face - 1, max(3, face * 0.22), 195, 260, "#ffffff", 0.55)


# ---------------------------------------------------------------------------------------------------------------- a
def a() -> str:
    ic = Icon()
    ic.contact(124, 232, 104, 9, 0.55)
    FX0, FX1, FY0, FY1 = 36, 168, 64, 226
    DX, DY = 50, -26
    # the box: top and side faces in leatherette, then the front
    ic.path(round_poly([(FX0, FY0), (FX0 + DX, FY0 + DY), (FX1 + DX, FY0 + DY), (FX1 + DX, FY1 + DY), (FX1, FY1),
                        (FX0, FY1)], 4), fill=RIM, stroke=RIM, sw=2.6, extra=' stroke-linejoin="round"')
    ic.path(poly([(FX0, FY0), (FX0 + DX, FY0 + DY), (FX1 + DX, FY0 + DY), (FX1, FY0)]),
            fill=ic.lin([(0, "#7a5038"), (1, "#4a2c1a")], FX0, FY0 + DY, FX1 + DX, FY0))
    ic.path(poly([(FX1, FY0), (FX1 + DX, FY0 + DY), (FX1 + DX, FY1 + DY), (FX1, FY1)]),
            fill=ic.lin([(0, "#3a2214"), (1, "#24140a")], FX1, 0, FX1 + DX, 0))
    ic.path(poly([(FX0, FY0), (FX1, FY0), (FX1, FY1), (FX0, FY1)]), fill=ic.lin([(0, "#6a4630"), (1, "#3e2616")], FX0, 0, FX1, 0))
    # the leather handle on top (on the top face)
    ic.solid("M92 56C90 18 160 8 166 46L156 47C152 22 104 26 102 56Z",
             ic.lin([(0, "#8a5a36"), (0.5, "#5a3418"), (1, "#3a200e")], 92, 14, 166, 56), RIM, 1.2)
    for x, y in ((97, 56), (161, 47)):
        ic.solid(rrect(x - 7, y - 4, 14, 8, 3), ic.lin([(0, "#f0f2f4"), (1, "#6a7078")], x - 7, 0, x + 7, 0), RIM, 0.9)
    # pebble grain on the side and front borders: small opaque dimples in a loop
    for k in range(60):
        x = FX1 + 6 + (k * 17) % (DX - 10)
        y = FY0 + 4 + (k * 29) % (FY1 - FY0 - 30)
        yy = y + (x - FX1) * DY / DX
        ic.path(circle(x, yy, 1.4), fill="#4a2e1c" if k % 2 else "#1a0e06")
    # winding key on the side
    ic.solid(ellipse(FX1 + 26, 118, 10, 12), ic.lin([(0, "#f2f4f6"), (1, "#5a6068")], FX1 + 16, 0, FX1 + 36, 0), RIM, 1.0)
    ic.solid(rrect(FX1 + 22, 98, 10, 40, 4), ic.lin([(0, "#f2f4f6"), (0.5, "#b0b6be"), (1, "#4a5058")], FX1 + 22, 0, FX1 + 32, 0),
             RIM, 1.0)
    # the art-deco face plate: cream enamel with black bands, set into the front
    PX0, PX1, PY0, PY1 = FX0 + 12, FX1 - 12, FY0 + 12, FY1 - 14
    ic.solid(rrect(PX0, PY0, PX1 - PX0, PY1 - PY0, 6), ic.lin([(0, "#fbf3dc"), (1, "#d8c8a0")], PX0, PY0, PX1, PY1), RIM, 1.1)
    for k in range(5):
        y = PY0 + 92 + k * 10
        ic.path(rrect(PX0 + 4, y, PX1 - PX0 - 8, 4, 1), fill="#2a2420")
    ic.path(rrect(PX0 + 4, PY0 + 4, PX1 - PX0 - 8, 10, 2), fill="#2a2420")
    for k in range(6):
        ic.path(rrect(PX0 + 10 + k * 18, PY0 + 7, 8, 4, 1), fill="#d8b860")
    # two little viewfinder windows in the top corners
    for x in (PX0 + 18, PX1 - 18):
        ic.solid(rrect(x - 11, PY0 + 22, 22, 18, 3), ic.lin([(0, "#f0f2f4"), (1, "#6a7078")], x - 11, 0, x + 11, 0), RIM, 1.0)
        ic.path(rrect(x - 7, PY0 + 25, 14, 12, 2), fill=ic.lin([(0, "#5a7aa8"), (1, "#0a1020")], x - 7, PY0 + 25, x + 7, PY0 + 37))
        ic.path(rrect(x - 5, PY0 + 27, 4, 4, 1), fill="#e8f0ff")
    # the lens in its round bezel, the shutter lever beside it
    _glass(ic, (PX0 + PX1) / 2, PY0 + 60, 26)
    ic.solid(rrect(PX1 - 14, PY0 + 50, 10, 26, 3), ic.lin([(0, "#f4f6f8"), (1, "#6a7078")], PX1 - 14, 0, PX1 - 4, 0), RIM, 0.9)
    for x in (PX0 + 6, PX1 - 6):
        screw(ic, x, PY1 - 6, 2.6, slot=False)
    return ic.svg()


# ---------------------------------------------------------------------------------------------------------------- b
TEAL = "#1f8a96"
ORANGE = "#f08a24"


def b() -> str:
    ic = Icon()
    ic.contact(128, 214, 112, 9, 0.55)
    X0, X1, Y0, Y1 = 22, 234, 66, 200
    # the black plastic body showing above the wrap, the thumbwheel at the back right
    ic.solid(rrect(X0 + 4, Y0 - 16, X1 - X0 - 8, 40, 10), ic.lin([(0, "#4a4e54"), (1, "#16181b")], 0, Y0 - 16, 0, Y0 + 24),
             RIM, 1.2)
    ic.solid(rrect(186, 36, 38, 24, 6), ic.lin([(0, "#3a3e44"), (1, "#101214")], 0, 36, 0, 60), RIM, 1.1)
    for k in range(7):
        ic.path(rrect(190 + k * 5, 38, 2.4, 20, 1), fill="#6a7078")
    ic.solid(rrect(150, 46, 22, 12, 4), ic.lin([(0, "#e8ecf0"), (1, "#6a7078")], 0, 46, 0, 58), RIM, 1.0)      # shutter key
    ic.solid(rrect(40, 50, 26, 14, 3), "#1a1c20", RIM, 0.9)                                                      # counter
    ic.add(L.paths("24", 53, 57, 8, "#f4f4f0"))
    # the card wrap
    ic.solid(rrect(X0, Y0, X1 - X0, Y1 - Y0, 10), ic.lin([(0, shade(TEAL, 0.3)), (0.5, TEAL), (1, shade(TEAL, -0.45))],
                                                         0, Y0, 0, Y1), RIM, 1.3)
    ic.path(rrect(X0, 150, X1 - X0, 24, 1), fill=ic.lin([(0, "#ffb860"), (0.5, ORANGE), (1, "#b85a10")], 0, 150, 0, 174))
    for k in range(9):
        ic.path(rrect(X0 + 8 + k * 23, 156, 12, 12, 6), fill="#fff2d8")
    ic.add(L.paths("400", 96, 188, 12, "#ffffff"))
    ic.path(rrect(X0 + 1, Y0 + 2, X1 - X0 - 2, 6, 3), fill="#ffffff", op=0.25)
    # the flash window: a ribbed lens over a reflector
    ic.solid(rrect(160, 76, 62, 34, 4), ic.lin([(0, "#f4f6f8"), (1, "#8a9098")], 0, 76, 0, 110), RIM, 1.1)
    ic.path(rrect(164, 80, 54, 26, 2), fill=ic.lin([(0, "#fffef4"), (1, "#c8ccc0")], 0, 80, 0, 106))
    for k in range(8):
        ic.path(rrect(167 + k * 6.6, 81, 2.4, 24, 1), fill="#e0e2d8")
    # the viewfinder, the lens, the flash lamp
    ic.solid(rrect(40, 78, 30, 20, 3), "#101214", RIM, 1.0)
    ic.path(rrect(44, 82, 22, 12, 2), fill=ic.lin([(0, "#6a8ab8"), (1, "#0a1020")], 44, 82, 66, 94))
    ic.path(circle(118, 110, 36), fill="#101214")
    _glass(ic, 118, 110, 30)
    ic.path(circle(200, 132, 6), fill="#2a0a0a")
    ic.path(circle(200, 132, 4.4), fill=ic.rad([(0, "#ffc8b0"), (0.5, "#f03a20"), (1, "#8a0a00")], 199, 131, 5))
    ic.solid(rrect(160, 122, 28, 14, 7), ic.lin([(0, "#3a3e44"), (1, "#101214")], 0, 122, 0, 136), RIM, 0.9)       # flash key
    return ic.svg()


# ---------------------------------------------------------------------------------------------------------------- c
def _band(x0, x1, y, h, ry):
    rx = (x1 - x0) / 2
    return (f"M{f(x0)} {f(y)}A{f(rx)} {f(ry)} 0 0 0 {f(x1)} {f(y)}V{f(y + h)}"
            f"A{f(rx)} {f(ry)} 0 0 1 {f(x0)} {f(y + h)}Z")


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 92, 10, 0.55)
    cx = 128
    RY = 28
    black = lambda x0, x1, lo="#0c0d0f", hi="#5a5e64": ic.lin([(0, lo), (0.25, hi), (0.55, "#2a2c30"), (1, lo)], x0, 0, x1, 0)
    # outline of the whole lens first (one rim), then each band from the bottom up
    ic.path(_band(46, 210, 70, 140, RY) + ellipse(cx, 70, 82, RY), fill=RIM, stroke=RIM, sw=2.6,
            extra=' stroke-linejoin="round"')
    # chrome mount at the foot
    ic.path(_band(62, 194, 192, 18, RY - 4), fill=ic.lin([(0, "#5a6068"), (0.25, "#f4f6f8"), (0.6, "#a8aeb6"), (1, "#40454c")],
                                                         62, 0, 194, 0))
    # aperture ring with its f-number dots
    ic.path(_band(56, 200, 168, 26, RY - 2), fill=black(56, 200))
    for k in range(7):
        x = cx - 54 + k * 18
        y = 168 + 13 + (RY - 2) * math.sqrt(max(0.0, 1 - ((x - cx) / 72) ** 2))
        ic.path(circle(x, y, 2.4), fill="#e8e8e0" if k != 3 else "#f0a020")
    # distance scale band: lighter black with white numbers and an index
    ic.path(_band(50, 206, 136, 32, RY), fill=black(50, 206, "#16181b", "#6a6e74"))
    ic.add(L.paths("3  5  10", cx, 136 + RY + 18, 11, "#f2f2ea"))
    ic.path(rrect(cx - 1.5, 136 + RY + 3, 3, 6, 1), fill="#f0a020")
    # the focus ring: ribbed rubber (ribs foreshortened towards the sides)
    ic.path(_band(46, 210, 84, 52, RY), fill=black(46, 210, "#08090a", "#3a3d42"))
    for k in range(-8, 9):
        t = k / 9.4
        x = cx + 82 * math.sin(t * math.pi / 2)
        w = 4.2 * math.cos(t * math.pi / 2) + 0.8
        y = 84 + RY * math.sqrt(max(0.0, 1 - ((x - cx) / 82) ** 2))
        ic.path(rrect(x - w / 2, y + 2, w, 48, min(w / 2, 1.2)), fill="#4a4e54" if k < 0 else "#2a2c30")
    # gold line between the focus ring and the front rim
    ic.path(_band(46, 210, 78, 6, RY), fill=ic.lin([(0, "#6a4a10"), (0.3, "#f2d070"), (1, "#5a3a08")], 46, 0, 210, 0))
    # the front: a black rim, a chrome thread ring, the glass, six aperture blades deep inside
    ic.path(ellipse(cx, 70, 82, RY), fill=ic.lin([(0, "#6a6e74"), (1, "#16181b")], 46, 42, 210, 98))
    ic.path(ellipse(cx, 72, 70, RY - 5), fill=ic.lin([(0, "#2a2c30"), (0.5, "#c8ccd2"), (1, "#3a3d42")], 58, 50, 198, 94))
    ic.path(ellipse(cx, 73, 62, RY - 8), fill=ic.rad([(0, "#2a3a6a"), (0.5, "#0c1020"), (1, "#020306")], cx - 20, 64, 70,
                                                    sy=0.4))
    blades = []
    for k in range(6):
        a0 = math.radians(k * 60 + 15)
        a1 = math.radians(k * 60 + 75)
        r_out, r_in = 52, 22
        p = [(cx + r_out * math.cos(a0), 74 + r_out * math.sin(a0) * 0.36),
             (cx + r_out * math.cos(a1), 74 + r_out * math.sin(a1) * 0.36),
             (cx + r_in * math.cos(a1 + 0.5), 74 + r_in * math.sin(a1 + 0.5) * 0.36),
             (cx + r_in * math.cos(a0 + 0.5), 74 + r_in * math.sin(a0 + 0.5) * 0.36)]
        ic.path(poly(p), fill="#1e2026" if k % 2 else "#2a2c34")
    # coatings: a violet and a green reflection, filled
    ic.path("M92 64C104 56 124 54 140 56L138 60C124 58 106 60 96 66Z", fill="#b070ff", op=0.55)
    ic.path("M150 86C162 84 172 80 178 74L180 77C174 84 164 88 152 90Z", fill="#70e0a0", op=0.45)
    # sheen down the left of the barrel (a filled band)
    ic.path(f"M60 {100}H68V{196}H60Z", fill="#ffffff", op=0.12)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
