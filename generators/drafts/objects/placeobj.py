"""The objects that stand in front of the manila folder in design b of every special folder (placekit.py, round AC IC1).

Each function paints one object (with its own floor shadow) into an Icon on top of the folder front, on the right, the
way the approved KDE places do it (folder-temp's hourglass, recent-files' pocket watch). Rules kept: one object, opaque
parts each with one material and a rim, light from the top-left, no tilt between 0.5° and 15°, no thin strokes on curves
(rods via kit2.rod), symbols as filled outlines (placekit paths).
"""
from __future__ import annotations
import math

from PySide6.QtCore import Qt

from .kit import circle, f, mix, poly, rrect, shade
from .shapes import ellipse
from . import kit2
from . import placekit as K

WOOD = [(0, "#f0c890"), (0.5, "#b47a40"), (1, "#6a3c14")]
BRASS = [(0, "#fff0c2"), (0.45, "#d6a845"), (1, "#7a5210")]
STEEL = [(0, "#ffffff"), (0.5, "#b9c0c8"), (1, "#5d646c")]


def _sym(ic, name, cx, cy, size, fill, dx=0.0, dy=0.0):
    ic.path(K.to_d(K.symbol(name), cx, cy, size, dx, dy), fill=fill, extra=K.EO)


# ---------------------------------------------------------------------------------------------- applications
def letter_block(ic):
    """A painted wooden alphabet block: a cube seen from above-left, a raised red A on its front face, B and a star on the side."""
    ic.contact(176, 224, 50, 6, 0.55)
    x0, y0, s, d = 132, 140, 72, 26            # front face square, depth offset of the receding faces
    top = poly([(x0, y0), (x0 + s, y0), (x0 + s + d, y0 - d * 0.62), (x0 + d, y0 - d * 0.62)])
    side = poly([(x0 + s, y0), (x0 + s + d, y0 - d * 0.62), (x0 + s + d, y0 + s - d * 0.62), (x0 + s, y0 + s)])
    front = rrect(x0, y0, s, s, 2)
    ic.solid(side, ic.lin([(0, "#d9b27a"), (1, "#9a6c34")], x0 + s, 0, x0 + s + d, 0), "#3a2208", 1.2)
    ic.solid(top, ic.lin([(0, "#fbe6c0"), (1, "#e3c08a")], 0, y0 - d, 0, y0), "#3a2208", 1.2)
    ic.solid(front, ic.lin([(0, "#f3d6a4"), (1, "#d4aa6c")], 0, y0, 0, y0 + s), "#3a2208", 1.2)
    # a painted border on the front, the raised letter with its own shadow
    ic.path(rrect(x0 + 6, y0 + 6, s - 12, s - 12, 3), fill=ic.lin([(0, "#2f6fd0"), (1, "#1c4a94")], 0, y0, 0, y0 + s))
    ic.path(rrect(x0 + 11, y0 + 11, s - 22, s - 22, 2), fill=ic.lin([(0, "#f6dcae"), (1, "#dcb67a")], 0, y0, 0, y0 + s))
    _sym(ic, "applications", x0 + s / 2, y0 + s / 2, 44, "#6a0e10", 1.2, 1.8)
    _sym(ic, "applications", x0 + s / 2, y0 + s / 2, 44, ic.lin([(0, "#f05a4a"), (1, "#a81818")], 0, y0 + 14, 0, y0 + s - 14))
    # side face: a small painted star, top face: the wood's end grain rings as soft bands
    sx, sy = x0 + s + d / 2, y0 + s / 2 - d * 0.31
    ic.path(poly([K_pt(sx, sy, 11 if k % 2 == 0 else 4.6, -90 + k * 36) for k in range(10)]), fill="#2e9a48")
    ic.path(f"M{f(x0 + 3)} {f(y0 + 1.4)}H{f(x0 + s - 3)}", stroke="#fff6e0", sw=1.2, op=0.8)


def K_pt(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)


# ---------------------------------------------------------------------------------------------- burn
def cdr(ic):
    """A gold recordable disc standing on its edge against the folder, a red flame printed on its label side."""
    cx, cy, r = 178, 170, 48
    ic.contact(178, 222, 46, 5, 0.55)
    ic.path(circle(cx + 3, cy + 4, r + 1.5), fill="#3a2404", op=0.3)
    ic.path(circle(cx, cy, r + 1.2), fill="#3a2604")
    ic.path(circle(cx, cy, r), fill=ic.lin([(0, "#fff4c8"), (0.25, "#f2cf6a"), (0.5, "#c89428"), (0.72, "#f6dd8a"),
                                            (1, "#9a6a12")], cx - r, cy - r, cx + r, cy + r))
    kit2.crescent(ic, cx, cy, r - 2, 6, 190, 260, "#ffffff", 0.55)
    kit2.crescent(ic, cx, cy, r - 2, 5, 10, 80, "#fff2c0", 0.4)
    # printed flame on the label ring
    fl = K.U(K.polygon([(50, 4), (74, 40), (80, 66), (66, 92), (34, 92), (20, 66), (28, 42), (40, 56)], 9))
    fx, fy = cx - 16, cy - 18
    ic.path(K.to_d(fl, fx, fy, 38, 1, 1.5), fill="#5a1004", extra=K.EO)
    ic.path(K.to_d(fl, fx, fy, 38), fill=ic.lin([(0, "#ffd04a"), (0.5, "#f0742a"), (1, "#c0281a")], 0, fy - 19, 0, fy + 19), extra=K.EO)
    # clear hub with its hole
    ic.path(circle(cx, cy, 11), fill=ic.lin([(0, "#e8eef2"), (1, "#9aa6ae")], cx - 11, cy - 11, cx + 11, cy + 11))
    ic.path(circle(cx, cy, 4.5), fill="#2a1a04")


# ---------------------------------------------------------------------------------------------- desktop
def display(ic):
    """A small graphite display on its stand, a blue desktop with two windows on the screen."""
    ic.contact(176, 223, 50, 6, 0.55)
    ic.solid(rrect(150, 212, 52, 9, 4), ic.lin([(0, "#8a9098"), (1, "#3a3e44")], 0, 212, 0, 221), "#141618", 1.1)
    ic.solid(rrect(168, 186, 16, 28, 2), ic.lin(STEEL, 168, 0, 184, 0), "#141618", 1)
    ic.solid(rrect(122, 116, 108, 76, 7), ic.lin([(0, "#6a7078"), (1, "#24272b")], 0, 116, 0, 192), "#0e1012", 1.3)
    ic.path("M128 117.6H224", stroke="#a8b0b8", sw=1.2, op=0.8)
    sx, sy, sw_, sh = 130, 124, 92, 58
    ic.path(rrect(sx, sy, sw_, sh, 2), fill=ic.lin([(0, "#7ab8f0"), (0.6, "#2f6fd0"), (1, "#1c3f8a")], 0, sy, 0, sy + sh))
    ic.path(f"M{sx} {sy + 44}C{sx + 30} {sy + 30} {sx + 60} {sy + 50} {sx + sw_} {sy + 36}V{sy + sh}H{sx}Z", fill="#1a3a7a")
    for x, y, w, h in ((138, 132, 40, 28), (160, 146, 46, 26)):
        ic.solid(rrect(x, y, w, h, 2), "#f4f6f8", "#1a2a44", 0.7)
        ic.path(rrect(x, y, w, 5, 2), fill="#cdd3da")
        ic.path(rrect(x + 5, y + 10, w - 14, 2.4, 1.2), fill="#9aa4b0")
        ic.path(rrect(x + 5, y + 15, w - 20, 2.4, 1.2), fill="#9aa4b0")
    ic.path(rrect(sx, sy, sw_, 5, 1.5), fill="#e8ecf0", op=0.85)


# ---------------------------------------------------------------------------------------------- development
def hammer(ic):
    """A claw hammer lying across the front of the folder: hickory handle with a rubber grip, a forged steel head."""
    ic.contact(170, 216, 64, 6, 0.5)
    with ic.group(transform="rotate(-35 170 168)"):
        # handle (wood), grip (rubber)
        ic.solid(rrect(104, 160, 120, 16, 7), ic.lin([(0, "#f2d29a"), (0.5, "#c89452"), (1, "#7a4c1c")], 0, 160, 0, 176), "#3a2208", 1.2)
        ic.solid(rrect(104, 159, 50, 18, 8), ic.lin([(0, "#f0605a"), (0.5, "#b81e22"), (1, "#6a0a0c")], 0, 159, 0, 177), "#2a0404", 1.2)
        for k in range(5):
            ic.path(rrect(112 + k * 8, 160.5, 2.4, 15, 1.2), fill="#7a0e10")
        # head, across the end of the handle: striking face at the bottom, the split claw curving back at the top
        head = K.U(K.rect(36, 62, 28, 30, 5), K.rect(38, 30, 24, 36, 3),
                   K.polygon([(38, 34), (40, 18), (30, 6), (40, 4), (56, 16), (62, 34)], 4))
        head = K.D(head, K.polygon([(46, 8), (50, 10), (52, 30), (48, 30)], 1.2))
        d = K.to_d(head, 228, 166, 76)
        ic.solid(d, ic.lin([(0, "#ffffff"), (0.45, "#a8b0b8"), (1, "#3e444a")], 214, 0, 242, 0), "#141618", 1.2, extra=K.EO)


def fountain_pen(ic):
    """A black fountain pen with a gold clip and band lying across the front, its steel nib pointing down-left."""
    ic.contact(166, 214, 70, 6, 0.45)
    with ic.group(transform="rotate(-32 170 166)"):
        # nib, section, barrel, cap end
        ic.solid("M96 166L118 158.5V173.5Z", ic.lin([(0, "#fff6d0"), (1, "#c89428")], 0, 158, 0, 174),
                 "#3a2604", 1)
        ic.path("M100 166H116", stroke="#5a3c08", sw=1.2)
        ic.solid(rrect(116, 157, 18, 18, 4), ic.lin([(0, "#5a5e64"), (1, "#141618")], 0, 157, 0, 175), "#060708", 1.1)
        ic.solid(rrect(132, 153, 98, 26, 12), ic.lin([(0, "#6a7078"), (0.35, "#24272b"), (1, "#060708")], 0, 153, 0, 179), "#000", 1.2)
        ic.path(rrect(138, 156.5, 84, 4, 2), fill="#9aa2aa", op=0.7)
        ic.solid(rrect(176, 152, 9, 28, 2), ic.lin(BRASS, 0, 152, 0, 180), "#3a2604", 0.9)
        ic.solid(rrect(194, 147, 34, 8, 4), ic.lin(BRASS, 0, 147, 0, 155), "#3a2604", 1)
        ic.solid(circle(196, 151, 5), ic.lin(BRASS, 191, 146, 201, 156), "#3a2604", 1)


# ---------------------------------------------------------------------------------------------- download
def parcel(ic):
    """A cardboard parcel, taped shut, a black 'this way down' arrow printed on its front."""
    ic.contact(178, 224, 56, 6, 0.6)
    x0, y0, w, h, d = 128, 140, 84, 78, 24
    dy = d * 0.6
    ic.solid(poly([(x0 + w, y0), (x0 + w + d, y0 - dy), (x0 + w + d, y0 + h - dy), (x0 + w, y0 + h)]),
             ic.lin([(0, "#c8955a"), (1, "#8a5a2a")], x0 + w, 0, x0 + w + d, 0), "#3a2008", 1.2)
    ic.solid(poly([(x0, y0), (x0 + w, y0), (x0 + w + d, y0 - dy), (x0 + d, y0 - dy)]),
             ic.lin([(0, "#f0cc94"), (1, "#d6a86a")], 0, y0 - dy, 0, y0), "#3a2008", 1.2)
    ic.solid(rrect(x0, y0, w, h, 1.5), ic.lin([(0, "#e8bc7e"), (1, "#b88448")], 0, y0, 0, y0 + h), "#3a2008", 1.2)
    # brown tape across the top and down the front
    ic.path(poly([(x0 + w / 2 - 8, y0), (x0 + w / 2 + 8, y0), (x0 + w / 2 + 8 + d, y0 - dy), (x0 + w / 2 - 8 + d, y0 - dy)]),
            fill="#a8743a")
    ic.path(rrect(x0 + w / 2 - 8, y0, 16, 26, 0), fill=ic.lin([(0, "#b8844a"), (1, "#9a6630")], 0, y0, 0, y0 + 26))
    # the printed arrow + tray (the symbol), in black ink
    _sym(ic, "download", x0 + w / 2, y0 + 50, 38, "#2a1c10")
    ic.path(f"M{f(x0 + 2)} {f(y0 + 1.4)}H{f(x0 + w - 2)}", stroke="#ffe6bc", sw=1.2, op=0.8)


# ---------------------------------------------------------------------------------------------- locked
def padlock(ic):
    """A brass padlock hanging shut: a steel shackle, the brass body with a keyhole plate."""
    ic.contact(178, 224, 44, 5, 0.55)
    cx = 178
    kit2.rod(ic, f"M{cx - 24} 152V128A24 24 0 0 1 {cx + 24} 128V152", core=12, rim=1.6, dark="#141618", body="#a9b0b8",
             light="#ffffff", cap="butt")
    ic.solid(rrect(cx - 40, 144, 80, 74, 10), ic.lin([(0, "#fff0c2"), (0.35, "#e2b54e"), (1, "#7a5210")], cx - 40, 144, cx + 40, 218),
             "#3a2604", 1.3)
    ic.path(f"M{cx - 32} 146.4H{cx + 32}", stroke="#fff6d6", sw=1.4, op=0.85)
    ic.path(rrect(cx - 34, 206, 68, 6, 3), fill="#9a6a18", op=0.6)
    ic.solid(circle(cx, 178, 15), ic.lin([(0, "#7a5210"), (1, "#f6dd8a")], 0, 163, 0, 193), "#3a2604", 1)
    kh = K.U(K.disc(50, 38, 16), K.polygon([(40, 44), (60, 44), (66, 86), (34, 86)], 3))
    ic.path(K.to_d(kh, cx, 178, 26), fill="#1a1004", extra=K.EO)


# ---------------------------------------------------------------------------------------------- music
def record(ic):
    """A record half out of its printed sleeve: black vinyl with a red label, the sleeve in two colours."""
    ic.contact(176, 224, 54, 6, 0.6)
    cx, cy, r = 186, 150, 44
    ic.path(circle(cx, cy, r + 1.2), fill="#000")
    ic.path(circle(cx, cy, r), fill=ic.rad([(0, "#3a3e44"), (0.5, "#141618"), (0.8, "#24272b"), (1, "#0a0b0c")], cx, cy, r))
    kit2.crescent(ic, cx, cy, r - 4, 5, 200, 250, "#ffffff", 0.35)
    kit2.crescent(ic, cx, cy, r - 4, 5, 20, 70, "#ffffff", 0.25)
    ic.path(circle(cx, cy, 15), fill=ic.lin([(0, "#f05a4a"), (1, "#a81818")], 0, cy - 15, 0, cy + 15))
    ic.path(circle(cx, cy, 3), fill="#0a0b0c")
    # the sleeve in front, covering the lower half
    x0, y0, s = 132, 150, 76
    ic.solid(rrect(x0, y0, s, s - 8, 2), ic.lin([(0, "#9a2a8a"), (1, "#5a1450")], 0, y0, 0, y0 + s), "#1a0418", 1.3)
    ic.path(poly([(x0, y0 + 30), (x0 + s, y0 + 6), (x0 + s, y0 + 40), (x0, y0 + 64)]), fill="#e0a82a")
    _sym(ic, "music", x0 + s / 2, y0 + 34, 30, "#ffffff")
    ic.path(f"M{f(x0 + 2)} {f(y0 + 1.4)}H{f(x0 + s - 2)}", stroke="#e8a0dc", sw=1.2, op=0.8)


# ---------------------------------------------------------------------------------------------- network
def desk_globe(ic):
    """A desk globe: blue sea and green land on a sphere, a brass half-meridian, a turned walnut foot."""
    ic.contact(178, 224, 40, 5, 0.6)
    cx, cy, r = 178, 146, 40
    ic.solid(rrect(154, 206, 48, 14, 6), ic.lin(WOOD, 0, 206, 0, 220), "#2a1404", 1.2)
    ic.solid(rrect(172, 188, 12, 20, 3), ic.lin(WOOD, 172, 0, 184, 0), "#2a1404", 1)
    # the brass meridian half-ring behind (a band ≥ 8 wide, one rim)
    mer = K.D(K.disc(50, 50, 50), K.disc(50, 50, 40), K.rect(0, 0, 50, 100))
    ic.solid(K.to_d(mer, cx, cy, 2 * (r + 10)), ic.lin(BRASS, cx, cy - r, cx + r + 10, cy + r), "#3a2604", 1.1, extra=K.EO)
    ic.path(circle(cx, cy, r + 1.2), fill="#0a2440")
    ic.path(circle(cx, cy, r), fill=ic.rad([(0, "#8ad0ff"), (0.6, "#2a78c8"), (1, "#123a70")], cx - 14, cy - 16, r * 1.4))
    land = K.U(K.polygon([(28, 22), (52, 14), (62, 30), (50, 46), (40, 70), (28, 58), (20, 38)], 8),
               K.polygon([(64, 50), (82, 44), (90, 62), (76, 86), (64, 74)], 7))
    ic.path(K.to_d(land, cx, cy, 2 * r - 6), fill=ic.lin([(0, "#8ad070"), (1, "#2e7a30")], 0, cy - r, 0, cy + r), extra=K.EO)
    kit2.crescent(ic, cx, cy, r - 1, 7, 195, 260, "#ffffff", 0.45)
    ic.path(circle(cx, cy - r - 4, 4), fill=ic.lin(BRASS, cx - 4, 0, cx + 4, 0))


# ---------------------------------------------------------------------------------------------- pictures
def photo_frame(ic):
    """A walnut picture frame standing on its strut: a print of hills under a sun, a cream mat around it."""
    ic.contact(176, 224, 54, 6, 0.6)
    x0, y0, w, h = 126, 126, 102, 94
    ic.solid(rrect(x0, y0, w, h, 3), ic.lin(WOOD, x0, y0, x0 + w, y0 + h), "#2a1404", 1.3)
    ic.path(f"M{x0 + 3} {y0 + 1.4}H{x0 + w - 3}", stroke="#ffe0b0", sw=1.2, op=0.8)
    ic.path(rrect(x0 + 9, y0 + 9, w - 18, h - 18, 1), fill="#4a2a0e")
    ic.path(rrect(x0 + 11, y0 + 11, w - 22, h - 22, 1), fill="#f6efdc")
    px, py, pw, ph = x0 + 19, y0 + 19, w - 38, h - 38
    ic.path(rrect(px, py, pw, ph, 0.5), fill=ic.lin([(0, "#8ac8f0"), (1, "#d8eefa")], 0, py, 0, py + ph))
    ic.path(circle(px + pw - 16, py + 14, 7.5), fill="#ffd04a")
    ic.path(f"M{px} {py + ph * 0.62}C{px + 18} {py + ph * 0.38} {px + 30} {py + ph * 0.42} {px + 44} {py + ph * 0.58}"
            f"C{px + 52} {py + ph * 0.48} {px + 58} {py + ph * 0.46} {px + pw} {py + ph * 0.56}V{py + ph}H{px}Z", fill="#4a9a40")
    ic.path(f"M{px} {py + ph * 0.8}C{px + 24} {py + ph * 0.66} {px + 44} {py + ph * 0.7} {px + pw} {py + ph * 0.74}V{py + ph}H{px}Z",
            fill="#2e7a30")


# ---------------------------------------------------------------------------------------------- publicshare
def megaphone(ic):
    """A red-and-white megaphone held up and pointing out to the left: everyone can hear it, the folder is public."""
    ic.contact(176, 222, 60, 6, 0.5)
    with ic.group(transform="rotate(-24 178 160)"):
        ic.solid(rrect(196, 150, 34, 22, 6), ic.lin([(0, "#7a8088"), (1, "#24272b")], 0, 150, 0, 172), "#0e1012", 1.2)
        ic.solid(rrect(206, 166, 13, 34, 5), ic.lin([(0, "#3a3e44"), (1, "#141618")], 206, 0, 219, 0), "#060708", 1.1)
        cone = "M200 148L132 118Q124 116 124 126V196Q124 206 132 204L200 174Z"
        ic.solid(cone, ic.lin([(0, "#ff7a6a"), (0.45, "#d8282a"), (1, "#7a0a0c")], 0, 116, 0, 206), "#2a0404", 1.3)
        ic.path("M168 133L168 189L152 196L152 126Z", fill="#f4f0e8")
        ic.solid(rrect(118, 114, 16, 94, 7), ic.lin([(0, "#f4f6f8"), (0.5, "#b9c0c8"), (1, "#5d646c")], 118, 0, 134, 0), "#141618", 1.2)
        ic.path(rrect(121, 124, 10, 74, 5), fill="#1a1c1f")


# ---------------------------------------------------------------------------------------------- remote
def paper_plane(ic):
    """A paper aeroplane gliding in from far away, its folded wings in two shades of white."""
    ic.path(ellipse(176, 222, 48, 5), fill=ic.rad([(0, "#000", 0.35), (1, "#000", 0)], 176, 222, 48, sy=0.1))
    with ic.group(transform="rotate(-20 176 160)"):
        tip, tail = (232, 150), (120, 150)
        ic.solid(poly([tip, (126, 112), (150, 152)]), ic.lin([(0, "#ffffff"), (1, "#d8e0e8")], 126, 112, 232, 152), "#24303c", 1.2)
        ic.solid(poly([tip, (150, 152), (132, 168)]), ic.lin([(0, "#aab6c2"), (1, "#7a8a9a")], 0, 150, 0, 168), "#24303c", 1.2)
        ic.solid(poly([tip, (132, 168), (114, 196), (156, 160)]), ic.lin([(0, "#f4f6f8"), (1, "#c4ccd4")], 114, 160, 232, 196),
                 "#24303c", 1.2)


# ---------------------------------------------------------------------------------------------- saved-search
def magnifier(ic):
    """A reading magnifier lying across the folder: brass rim, glass catching the light, a turned walnut handle."""
    ic.contact(168, 220, 60, 6, 0.5)
    cx, cy, r = 160, 150, 34
    with ic.group(transform="rotate(-40 180 170)"):
        ic.solid(rrect(cx + r + 2, cy - 8, 60, 16, 8), ic.lin(WOOD, 0, cy - 8, 0, cy + 8), "#2a1404", 1.2)
        ic.solid(rrect(cx + r - 4, cy - 9, 12, 18, 2), ic.lin(BRASS, 0, cy - 9, 0, cy + 9), "#3a2604", 1)
    face = kit2.round_rim(ic, cx, cy, r, band=8, dark="#3a2604", lit="#fff0c2", mid="#d6a845", shade_="#7a5210")
    ic.path(circle(cx, cy, face), fill=ic.rad([(0, "#f4fbff"), (0.7, "#cfe6f2"), (1, "#9ec2d6")], cx - 8, cy - 10, face * 1.3))
    kit2.crescent(ic, cx, cy, face - 2, 6, 200, 255, "#ffffff", 0.8)


# ---------------------------------------------------------------------------------------------- smart
def gears(ic):
    """Two brass gear wheels meshing, the big one standing behind the small one: the folder works by its own rules."""
    ic.contact(176, 224, 56, 6, 0.55)
    def gear(cx, cy, size, teeth, rot, hub):
        g = K.D(K.U(K.disc(50, 50, 38), *[K.rotated(K.rect(43, 2, 14, 18, 3), rot + k * 360 / teeth) for k in range(teeth)]),
                K.disc(50, 50, hub))
        spokes = K.D(K.disc(50, 50, 28), K.disc(50, 50, hub + 6), *[K.rotated(K.rect(46, 18, 8, 24, 1), rot + k * 90) for k in range(4)])
        ic.solid(K.to_d(g, cx, cy, size), ic.lin(BRASS, cx - size / 2, cy - size / 2, cx + size / 2, cy + size / 2), "#3a2604", 1.2,
                 extra=K.EO)
        ic.path(K.to_d(spokes, cx, cy, size), fill="#8a5e16", extra=K.EO)
        ic.path(circle(cx, cy, size * hub / 100 - 0.5), fill="#2a1a04")
    gear(196, 146, 84, 12, 0, 9)
    gear(150, 186, 58, 9, 10, 10)


# ---------------------------------------------------------------------------------------------- templates
def cookie_cutter(ic):
    """A tin gingerbread-man cookie cutter standing on its edge: one shape, cut again and again — a template."""
    ic.contact(178, 224, 54, 6, 0.55)
    man = K.U(K.disc(50, 20, 15), K.rect(30, 32, 40, 38, 12), K.line([(20, 46), (80, 46)], 18),
              K.line([(40, 64), (30, 90)], 19), K.line([(60, 64), (70, 90)], 19))
    inner = K.U(K.disc(50, 20, 8.5), K.rect(37, 36, 26, 30, 7), K.line([(24, 46), (76, 46)], 7),
                K.line([(42, 66), (34, 86)], 8), K.line([(58, 66), (66, 86)], 8))
    band = K.D(man, inner)
    ic.path(K.to_d(band, 180, 160, 104, 3, 4), fill="#5a3c10", op=0.35, extra=K.EO)
    ic.solid(K.to_d(band, 180, 160, 104), ic.lin(STEEL, 128, 108, 232, 212), "#1a1c1f", 1.2, extra=K.EO)


# ---------------------------------------------------------------------------------------------- videos
def popcorn(ic):
    """A striped cinema popcorn carton, heaped with popped corn: the movies."""
    ic.contact(178, 224, 46, 6, 0.6)
    top, bot = 140, 220
    body = poly([(136, top), (220, top), (208, bot), (148, bot)])
    ic.path(body, fill="#2a0404", stroke="#2a0404", sw=2.6, extra=' stroke-linejoin="round"')
    # popped corn, heaped above the rim (each puff a cluster of three discs, cream with a golden core)
    rnd = [(146, 134, 11), (162, 126, 13), (180, 122, 14), (198, 128, 12), (212, 136, 10), (170, 140, 10), (192, 140, 11),
           (154, 142, 9), (208, 144, 8)]
    for x, y, r in rnd:
        ic.solid(K.to_d(K.U(K.disc(40, 50, 34), K.disc(64, 42, 30), K.disc(58, 66, 28)), x, y, 2 * r), ic.rad(
            [(0, "#fffdf2"), (0.7, "#f6e6b8"), (1, "#d8b060")], x - r * 0.3, y - r * 0.3, r * 1.3), "#5a4010", 0.8, extra=K.EO)
    # red and white stripes, clipped by geometry to the tapered box
    n = 7
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        xa0, xa1 = 136 + 84 * t0, 136 + 84 * t1
        xb0, xb1 = 148 + 60 * t0, 148 + 60 * t1
        col = ic.lin([(0, "#ff6a5a"), (1, "#a8141a")], 0, top, 0, bot) if k % 2 == 0 else ic.lin([(0, "#ffffff"), (1, "#d8d4cc")], 0, top, 0, bot)
        ic.path(poly([(xa0, top), (xa1, top), (xb1, bot), (xb0, bot)]), fill=col)
    ic.path(poly([(136, top), (220, top), (219, top + 8), (137, top + 8)]), fill="#7a0a0c", op=0.35)
    ic.path(body, fill=ic.lin([(0, "#fff", 0.0), (0.7, "#000", 0.0), (1, "#000", 0.25)], 136, 0, 220, 0))


# ---------------------------------------------------------------------------------------------- user-home
def house_model(ic):
    """A little painted wooden house: cream gable wall, red roof, a green door and a lit window, a brick chimney."""
    ic.contact(176, 224, 56, 6, 0.6)
    gx, gy, gw, gh = 132, 162, 60, 58            # gable wall (front), side wall recedes to the right
    sx = gx + gw + 30
    ic.solid(poly([(gx + gw, gy), (sx, gy - 14), (sx, gy + gh - 14), (gx + gw, gy + gh)]),
             ic.lin([(0, "#e8d6b0"), (1, "#a8946a")], gx + gw, 0, sx, 0), "#2a1a08", 1.2)
    ic.solid(rrect(sx - 22, 120, 11, 26, 1), ic.lin([(0, "#d0644a"), (1, "#8a2a1a")], sx - 22, 0, sx - 11, 0), "#2a0a04", 1)
    roof = poly([(gx + gw / 2, gy - 40), (gx + gw / 2 + 30, gy - 54), (sx + 6, gy - 12), (gx + gw + 6, gy + 2)])
    ic.solid(roof, ic.lin([(0, "#f06a50"), (1, "#a02818")], 0, gy - 54, 0, gy), "#2a0404", 1.2)
    ic.solid(poly([(gx - 6, gy + 2), (gx + gw / 2, gy - 40), (gx + gw + 6, gy + 2), (gx + gw, gy + 2), (gx + gw, gy + gh), (gx, gy + gh),
                   (gx, gy + 2)]), ic.lin([(0, "#fbf0d8"), (1, "#d8c49a")], 0, gy - 40, 0, gy + gh), "#2a1a08", 1.2)
    ic.path(poly([(gx - 6, gy + 2), (gx + gw / 2, gy - 40), (gx + gw + 6, gy + 2), (gx + gw + 1, gy + 6), (gx + gw / 2, gy - 32),
                  (gx - 1, gy + 6)]), fill=ic.lin([(0, "#f06a50"), (1, "#a02818")], 0, gy - 40, 0, gy + 6))
    ic.solid(rrect(gx + 8, gy + 24, 18, 34, 2), ic.lin([(0, "#4aa86a"), (1, "#1e5a32")], 0, gy + 24, 0, gy + gh), "#0a2a14", 1)
    ic.path(circle(gx + 22, gy + 42, 1.8), fill="#f6dd8a")
    ic.solid(rrect(gx + 34, gy + 22, 18, 18, 1.5), ic.lin([(0, "#fff2b0"), (1, "#f0b030")], 0, gy + 22, 0, gy + 40), "#2a1a08", 1)
    ic.path(rrect(gx + 42, gy + 22, 2.4, 18, 0), fill="#6a4a1a")
    ic.path(rrect(gx + 34, gy + 30, 18, 2.4, 0), fill="#6a4a1a")
    for k in range(3):
        y = gy + 8 + k * 14
        ic.path(poly([(gx + gw + 6, y + 4), (sx - 6, y - 10), (sx - 6, y - 7.6), (gx + gw + 6, y + 6.4)]), fill="#9a8660", op=0.6)


OBJECTS = {"applications": (letter_block, "Alphabet block"), "burn": (cdr, "Gold disc"), "desktop": (display, "Little display"),
           "development": (hammer, "Claw hammer"), "documents": (fountain_pen, "Fountain pen"), "download": (parcel, "Parcel"),
           "locked": (padlock, "Brass padlock"), "music": (record, "Record and sleeve"), "network": (desk_globe, "Desk globe"),
           "pictures": (photo_frame, "Picture frame"), "publicshare": (megaphone, "Megaphone"),
           "remote": (paper_plane, "Paper aeroplane"), "saved-search": (magnifier, "Magnifier"), "smart": (gears, "Brass gears"),
           "templates": (cookie_cutter, "Cookie cutter"), "videos": (popcorn, "Popcorn carton"), "user-home": (house_model, "House model")}
