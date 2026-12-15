"""Bluetooth (preferences-system-bluetooth): three objects that pair over a short distance.
   (round 2, SKEUOPEAR SR3, 2026-12-01, the user: "didn't like any of these" — runestone, earbud case and key fob (round
   AC) and the glossy 10.8 variants before them are rejected and kept in history; never reuse them.)
a  Lapis tooth — a "blue tooth": a molar carved from polished lapis lazuli, gold pyrite flecks and pale calcite veins in
   the stone, the bind-rune inlaid in gold on its crown, standing on its two roots on a round walnut plinth.
b  Hearing aid — a behind-the-ear hearing aid that streams over Bluetooth: a sand-coloured curved shell with a volume
   rocker, microphone ports, a battery door and a blue lamp, its clear ear hook and tube running to a silicone dome.
c  Sport watch — a round steel watch on a slate-blue silicone strap, its dark screen showing the pairing mark between two
   pairs of signal arcs, a ridged crown and a pusher on the right, the strap's holes and keeper.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, circle, ring_sector, poly, f, shade, mix
from .shapes import ellipse, round_poly
from . import kit2
from . import placekit as PK
from .devkit import screw

TITLES = {"a": "Lapis tooth", "b": "Hearing aid", "c": "Sport watch"}
RIM = "#15181b"
BLUE = "#2a6ad8"


def _bindrune():
    """Harald's bind-rune (ᚼ + ᛒ): the Bluetooth mark, a filled outline on a 100 box."""
    return PK.U(PK.line([(50, 8), (50, 92)], 10),
                PK.line([(26, 30), (74, 70), (50, 92)], 10),
                PK.line([(26, 70), (74, 30), (50, 8)], 10))


def _inside(pts, x, y):
    n, c = len(pts), False
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i - 1], pts[i]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            c = not c
    return c


# ---------------------------------------------------------------------------------------------------------------- a
def a() -> str:
    ic = Icon()
    ic.contact(128, 226, 104, 10, 0.55)
    # the walnut plinth: side band, then the top
    ic.solid(f"M28 206A100 16 0 0 0 228 206V218A100 16 0 0 1 28 218Z",
             ic.lin([(0, "#4a2a16"), (0.3, "#8a5a36"), (0.7, "#6a4024"), (1, "#3a2010")], 28, 0, 228, 0), RIM, 1.2)
    ic.path(ellipse(128, 206, 100, 16), fill=ic.lin([(0, "#a8744a"), (1, "#7a4c2c")], 0, 190, 0, 222))
    for k, (y, w) in enumerate(((200, 120), (206, 160), (212, 112))):           # level grain on the top
        kit2.level_line(ic, 128 - w / 2, y, 128 + w / 2, y, "#6a4024", 1.0, 0.6)
    ic.path(ellipse(128, 205, 70, 9), fill="#3a2414", op=0.45)                  # the tooth's own shade on the plinth
    # the molar: crown with four cusps (two seen), a neck, two roots standing on the plinth
    tooth = [(54, 84), (56, 46), (80, 24), (104, 30), (128, 46), (152, 30), (176, 24), (200, 46), (202, 84),
             (192, 124), (184, 140), (194, 178), (184, 206), (164, 206), (156, 168), (140, 150), (128, 148), (116, 150),
             (100, 168), (92, 206), (72, 206), (62, 178), (72, 140), (64, 124)]
    d = round_poly(tooth, 14)
    ic.solid(d, ic.lin([(0, "#5a82e8"), (0.35, "#2a4cb8"), (0.7, "#1a3290"), (1, "#0c1a58")], 54, 24, 204, 206), RIM, 1.3)
    # form: the roots and the right side in shade, the furcation dark
    ic.path(round_poly([(140, 150), (156, 168), (164, 206), (184, 206), (194, 178), (184, 140), (192, 124), (170, 132)], 10),
            fill="#0a1440", op=0.35)
    ic.path(round_poly([(108, 156), (128, 150), (148, 156), (138, 168), (128, 162), (118, 168)], 5), fill="#08103a", op=0.5)
    # calcite veins: two pale tapered streaks (filled, not lines)
    ic.path(f"M70 112C92 104 104 118 124 110C142 103 156 112 176 104L178 108C158 117 142 109 126 116C106 124 92 110 72 117Z",
            fill="#9eb6e6", op=0.55)
    ic.path(f"M80 176C88 170 92 160 104 160L104 163C95 164 90 172 83 179Z", fill="#9eb6e6", op=0.45)
    # pyrite flecks: small opaque gold specks in a loop
    for k in range(70):
        x = 60 + (k * 41) % 140
        y = 32 + (k * 29) % 170
        if _inside(tooth, x, y) and _inside(tooth, x + 4, y + 4) and _inside(tooth, x - 4, y - 4):
            if 92 < x < 164 and 46 < y < 112:
                continue                                                     # keep the rune's field clear
            r = 1.4 if k % 3 else 2.2
            ic.path(circle(x, y, r), fill="#e8c860" if k % 2 else "#b08a2a")
    # the bind-rune inlaid in gold: a cut shadow, then the gold
    br = _bindrune()
    ic.path(PK.to_d(br, 128, 80, 66, -1.6, -1.6), fill="#06103a", extra=PK.EO)
    ic.path(PK.to_d(br, 128, 80, 66), fill=ic.lin([(0, "#fff0b0"), (0.45, "#e0b040"), (1, "#8a6010")], 100, 50, 156, 112),
            extra=PK.EO)
    # polish: a filled crescent on each cusp, a soft sheen down the left
    kit2.crescent(ic, 86, 60, 24, 6, 200, 280, "#ffffff", 0.4)
    kit2.crescent(ic, 172, 58, 24, 4, 225, 290, "#ffffff", 0.25)
    ic.path("M64 92C62 108 66 122 74 132L80 128C72 116 70 104 72 92Z", fill="#ffffff", op=0.22)
    return ic.svg()


# ---------------------------------------------------------------------------------------------------------------- b
SAND = "#d9c3a2"


def b() -> str:
    ic = Icon()
    ic.contact(128, 228, 104, 8, 0.5)
    # the ear hook (clear, hard) and the thin tube: rods over the top and down to the dome
    hook = "M120 50C122 30 140 20 160 22C186 24 204 44 206 72"
    tube = "M206 72C208 104 206 140 196 168"
    kit2.rod(ic, tube, core=4.4, rim=1.6, dark="#3a4650", body="#cfdbe2", light="#ffffff")
    kit2.rod(ic, hook, core=10, rim=1.8, dark="#3a4650", body="#c4d2dc", light="#ffffff")
    ic.path(rrect(198, 64, 16, 14, 4), fill="#8a9aa6")                     # the joint where tube meets hook
    ic.path(rrect(198, 64, 16, 5, 2.5), fill="#c8d4dc")
    # the silicone dome: a cone with vent petals, seen from the side
    ic.solid(round_poly([(178, 176), (214, 176), (226, 212), (196, 222), (166, 212)], 8),
             ic.lin([(0, "#e8eef2"), (0.5, "#b4c0c8"), (1, "#6a7680")], 166, 0, 226, 0), "#3a4650", 1.2)
    for k in range(4):
        x = 176 + k * 12
        ic.path(rrect(x, 192, 5, 20, 2.5), fill="#7a8892")
    ic.solid(rrect(186, 160, 20, 18, 4), ic.lin([(0, "#9aa8b2"), (1, "#5a6670")], 186, 0, 206, 0), "#3a4650", 1.0)
    # the shell: a tapered curved shell (the back bows out to the left), narrow at the hook, wide at the battery
    shell = ("M112 40C126 36 136 44 136 58C136 90 132 120 136 150C140 180 140 206 122 222C104 236 70 228 62 200"
             "C54 170 58 124 72 90C82 64 96 44 112 40Z")
    ic.solid(shell, ic.lin([(0, "#f4e6d0"), (0.4, SAND), (0.8, "#a08664"), (1, "#6a5638")], 58, 60, 142, 120), RIM, 1.3)
    # the battery door: the bottom in a darker shade under a seam, a steel hinge pin
    door = "M58.5 178C80 174 118 174 139.6 178C140.5 196 136 212 122 222C104 236 70 228 62 200C59.5 192 58.5 185 58.5 178Z"
    ic.path(door, fill=ic.lin([(0, "#bca684"), (0.5, "#9a8262"), (1, "#5e4a30")], 58, 0, 142, 0))
    ic.path("M58.5 175C80 171 118 171 139.4 175V178.4C118 174.4 80 174.4 58.5 178.4Z", fill="#4a3a26")
    screw(ic, 128, 192, 3.2, slot=False)
    # the volume rocker along the back
    ic.solid(rrect(72, 100, 12, 50, 6), ic.lin([(0, "#8a7656"), (0.4, "#5a4a32"), (1, "#3a2e1e")], 72, 0, 84, 0), RIM, 1.0)
    ic.path(rrect(73, 123, 10, 3, 1.5), fill="#2a2016")
    ic.path(rrect(74.5, 104, 4, 14, 2), fill="#b8a07a")
    # two microphone ports down the spine, the blue lamp near the hook
    for x, y in ((106, 54), (94, 70)):
        ic.path(circle(x, y, 4.2), fill="#2a2016")
        ic.path(circle(x + 0.6, y + 0.8, 2.2), fill="#6a5640")
    ic.path(circle(124, 74, 5.4), fill="#0e1a30")
    ic.path(circle(124, 74, 4.2), fill=ic.rad([(0, "#d6ecff"), (0.5, "#4a9cff"), (1, "#1a4ab0")], 123, 73, 5))
    # sheen down the back of the shell (a filled band, not a line)
    ic.path("M86 80C74 106 68 136 68 166L74 166C74 138 80 110 92 84Z", fill="#ffffff", op=0.4)
    return ic.svg()


# ---------------------------------------------------------------------------------------------------------------- c
STRAP = "#41566e"


def _strap(ic, top: bool):
    """One half of the silicone strap, running from a lug to a rounded tip (holes on the top half, buckle below)."""
    if top:
        d = rrect(96, 8, 64, 72, 12)
    else:
        d = rrect(96, 176, 64, 72, 12)
    ic.solid(d, ic.lin([(0, shade(STRAP, 0.35)), (0.3, STRAP), (0.75, shade(STRAP, -0.25)), (1, shade(STRAP, -0.55))],
                       96, 0, 160, 0), RIM, 1.3)
    if top:
        for k in range(4):
            y = 18 + k * 13
            ic.path(rrect(122, y, 12, 7, 3.5), fill="#1c2632")
            ic.path(rrect(123, y + 4.4, 10, 2.6, 1.3), fill=shade(STRAP, 0.25))
    else:
        # the buckle: a steel frame with its tongue, and the keeper below it
        ic.solid(rrect(90, 214, 76, 22, 7), ic.lin([(0, "#f4f6f8"), (0.4, "#b8bec6"), (1, "#5a6068")], 90, 0, 166, 0), RIM, 1.2)
        ic.path(rrect(100, 220, 56, 10, 4), fill=ic.lin([(0, "#2a3a4c"), (1, STRAP)], 0, 220, 0, 230))
        ic.path(rrect(124, 216, 8, 18, 3), fill="#d8dde2")
        ic.solid(rrect(98, 194, 60, 10, 4), ic.lin([(0, shade(STRAP, 0.2)), (1, shade(STRAP, -0.35))], 98, 0, 158, 0), RIM, 0.9)


def c() -> str:
    ic = Icon()
    ic.contact(128, 238, 70, 8, 0.45)
    _strap(ic, True)
    _strap(ic, False)
    cx, cy, R = 126, 128, 70
    # lugs: steel shoulders top and bottom
    for y0, y1 in ((52, 76), (180, 204)):
        ic.solid(rrect(92, y0, 72, y1 - y0, 8), ic.lin([(0, "#f2f4f6"), (0.45, "#a8aeb6"), (1, "#545a62")], 92, 0, 164, 0),
                 RIM, 1.2)
    # crown (ridged) and pusher on the right
    ic.solid(rrect(190, 112, 22, 32, 6), ic.lin([(0, "#f2f4f6"), (0.5, "#a0a6ae"), (1, "#4a5058")], 0, 112, 0, 144), RIM, 1.2)
    for k in range(4):
        ic.path(rrect(202 + k * 2.4 - 4, 115, 2, 26, 1), fill="#5a6068")
    ic.solid(rrect(186, 84, 18, 14, 5), ic.lin([(0, "#e8ebee"), (1, "#5a6068")], 0, 84, 0, 98), RIM, 1.0)
    # the case: one rim, a lit steel band, then a dark ceramic bezel with filled tick marks
    face = kit2.round_rim(ic, cx, cy, R, band=9, dark=RIM, lit="#f6f7f8", mid="#aab0b8", shade_="#4e545c")
    ic.path(circle(cx, cy, face), fill=ic.lin([(0, "#3a3f46"), (1, "#16181c")], cx - face, cy - face, cx + face, cy + face))
    for k in range(12):
        a = math.radians(k * 30 - 90)
        w, L = (3.2, 7) if k % 3 == 0 else (2.4, 5)
        r0 = face - 2
        p = [(cx + math.cos(a) * r0 - math.sin(a) * w / 2, cy + math.sin(a) * r0 + math.cos(a) * w / 2),
             (cx + math.cos(a) * r0 + math.sin(a) * w / 2, cy + math.sin(a) * r0 - math.cos(a) * w / 2),
             (cx + math.cos(a) * (r0 - L) + math.sin(a) * w / 2, cy + math.sin(a) * (r0 - L) - math.cos(a) * w / 2),
             (cx + math.cos(a) * (r0 - L) - math.sin(a) * w / 2, cy + math.sin(a) * (r0 - L) + math.cos(a) * w / 2)]
        ic.path(poly(p), fill="#c8ccd2" if k % 3 == 0 else "#7a8088")
    scr = face - 11
    ic.path(circle(cx, cy, scr + 1.2), fill="#000000")
    ic.path(circle(cx, cy, scr), fill=ic.rad([(0, "#14243c"), (0.7, "#0a1220"), (1, "#05080e")], cx, cy - 8, scr))
    # on the screen: the mark in a blue disc, two pairs of signal arcs, a row of progress dots
    ic.path(circle(cx, cy - 4, 22), fill=ic.lin([(0, "#5a9cff"), (1, "#1a4ab8")], cx - 20, cy - 26, cx + 20, cy + 18))
    br = _bindrune()
    ic.path(PK.to_d(br, cx, cy - 4, 30), fill="#ffffff", extra=PK.EO)
    for i, (r0, r1) in enumerate(((28, 33), (37, 42))):
        col = "#6aaaff" if i == 0 else "#3a6ab8"
        ic.path(ring_sector(cx, cy - 4, r1, r0, 140, 220), fill=col)
        ic.path(ring_sector(cx, cy - 4, r1, r0, -40, 40), fill=col)
    for k in range(3):
        ic.path(circle(cx - 12 + k * 12, cy + 32, 3.2), fill="#6aaaff" if k == 0 else "#2a3a58")
    # the crystal's sheen: one filled crescent at the top-left
    kit2.crescent(ic, cx, cy, scr - 1, 8, 190, 260, "#ffffff", 0.22)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
