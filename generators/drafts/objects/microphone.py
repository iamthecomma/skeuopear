"""Microphone: three different objects.
a  Studio condenser — a champagne body with a fine gold grille, hanging in a shock mount on its elastic cords and a short stand arm.
   (round 2, SKEUOPEAR SR, the user: "improve detail and edges, it needs to improve a lot": rebuilt from real proportions —
   a dome head whose mesh is rows of holes shaded like a cylinder, a centre ring and a seam band, a badge; the shock mount
   is two rings in perspective (back halves behind the body) with the elastic cords as kit2 rods.)
b  Ribbon microphone — a broadcast-era chrome head with ribbed horizontal slots, held in a black yoke on a round desk base.
c  Stage microphone — a black handheld mic with a ball grille of steel mesh, laid in its clip on a heavy round table stand.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from .kit2 import rod, crescent, level_line

TITLES = {"a": "Studio condenser", "b": "Ribbon microphone", "c": "Stage microphone"}
GOLD = "#d8b86a"


def _ring_arc(ic: Icon, cx, cy, rx, ry, front: bool):
    """One half of a shock-mount ring seen from slightly above: the back (upper) half or the front (lower) half."""
    sweep = 0 if front else 1
    d = f"M{f(cx - rx)} {f(cy)}A{f(rx)} {f(ry)} 0 0 {sweep} {f(cx + rx)} {f(cy)}"
    rod(ic, d, core=6.5, rim=1.6, dark="#050506", body="#2e3034" if front else "#1d1f22", light="#7b8087" if front else "#4a4d52")


def a() -> str:
    ic = Icon()
    ic.contact(128, 234, 64, 6, 0.55)
    BX, BW, HX, HW = 93, 70, 86, 84
    R = HW / 2
    rings = ((136, 66, 13), (186, 66, 13))
    # stand arm and its clamp below the mount
    ic.solid(rrect(121, 196, 14, 40, 3), ic.lin([(0, "#3a3d42"), (0.4, "#9aa0a7"), (1, "#1d1f22")], 121, 0, 135, 0), "#050506", 1.0)
    ic.solid(rrect(112, 200, 32, 14, 4), ic.lin([(0, "#4a4d52"), (1, "#18191c")], 0, 200, 0, 214), "#050506", 1.0)
    ic.solid(circle(152, 207, 7), ic.lin([(0, "#8f949b"), (1, "#2a2c30")], 145, 200, 159, 214), "#050506", 1.0)
    for cy, rx, ry in rings:
        _ring_arc(ic, 128, cy, rx, ry, front=False)
    # body: a champagne cylinder, a little narrower than the head
    ic.solid(rrect(BX, 116, BW, 86, 9), ic.lin([(0, "#6e5c36"), (0.28, "#f6e8c0"), (0.55, "#d6bf8c"), (1, "#5e4c28")], BX, 0, BX + BW, 0), "#2a2010", 1.2)
    ic.path(rrect(BX + 8, 122, 5, 72, 2.5), fill="#fffbe8", op=0.45)
    ic.solid(rrect(116, 152, 24, 12, 3), ic.lin([(0, "#3a3020"), (1, "#16110a")], 0, 150, 0, 162), "#16110a", 0.8)
    ic.path(circle(128, 158, 2.8), fill="#e8c878")
    # head: dark capsule basket, mesh holes in columns shaded across the cylinder, dome top
    head = f"M{HX} 114V70A{R} {R} 0 0 1 {HX + HW} 70V114Z"
    ic.solid(head, ic.lin([(0, "#5a4620"), (0.3, "#c8a860"), (0.6, "#9a7e3e"), (1, "#3a2c12")], HX, 0, HX + HW, 0), "#2a2010", 1.2)
    for col in range(13):
        x = HX + 6 + col * 6
        t = abs((x + 2 - (HX + HW * 0.32)) / (HW * 0.7))
        hole = shade("#1a1408", 0.25 * max(0, 1 - t))
        top = 70 - math.sqrt(max(0, (R - 5) ** 2 - (x + 2 - 128) ** 2)) + 3
        d = "".join(f"M{f(x)} {f(y)}h3.6v3.6h-3.6Z" for y in [74 + k * 6 for k in range(6)] + [70 - k * 6 for k in range(1, 7)] if y >= top)
        if d:
            ic.path(d, fill=hole)
    # centre ring and the seam band where the head meets the body
    ic.solid(rrect(HX - 1, 66, HW + 2, 8, 2), ic.lin([(0, "#6e5428"), (0.3, "#fff0c0"), (0.6, GOLD), (1, "#4a3814")], HX, 0, HX + HW, 0), "#2a2010", 0.8)
    ic.solid(rrect(HX - 2, 110, HW + 4, 10, 3), ic.lin([(0, "#6e5428"), (0.3, "#fff0c0"), (0.6, GOLD), (1, "#4a3814")], HX, 0, HX + HW, 0), "#2a2010", 1.0)
    crescent(ic, 128, 70, R - 1, 5, 200, 262, "#fff6dc", 0.55)
    # elastic cords from each ring to the body, crossing in an X, then the rings' front halves
    for cy, rx, ry in rings:
        for s_ in (-1, 1):
            rod(ic, f"M{f(128 + s_ * (rx - 3))} {f(cy + 2)}L{f(128 + s_ * (BW / 2 - 1))} {f(cy - 14)}",
                core=4, rim=1.5, dark="#3a0e08", body="#c8402e", light="#f08a6e")
        _ring_arc(ic, 128, cy, rx, ry, front=True)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 230, 74, 8, 0.6)
    # round desk base and a short black neck
    ic.solid(ellipse(128, 218, 64, 14), ic.lin([(0, "#4a4d52"), (1, "#0d0e10")], 0, 204, 0, 232), "#050506", 1.3)
    ic.path(ellipse(128, 214, 58, 9), fill=ic.lin([(0, "#5a5f66"), (1, "#1d1f22")], 0, 205, 0, 223))
    ic.solid(rrect(120, 168, 16, 46, 3), ic.lin([(0, "#121315"), (0.4, "#4a4d52"), (1, "#050506")], 120, 0, 136, 0), "#000", 1)
    # yoke: a black U holding the head by two knurled pivots
    ic.solid("M70 92V150Q70 172 92 172H164Q186 172 186 150V92H174V148Q174 160 162 160H94Q82 160 82 148V92Z",
             ic.lin([(0, "#3a3d42"), (1, "#0d0e10")], 0, 92, 0, 172), "#000", 1.2)
    # chrome head: a tall rounded capsule, ribbed with horizontal slots
    HX, HY, HW, HH = 84, 30, 88, 132
    ic.solid(rrect(HX, HY, HW, HH, 40), ic.lin([(0, "#6a6f76"), (0.22, "#ffffff"), (0.45, "#c3c7cc"), (0.7, "#eef0f2"), (1, "#5a5f66")], HX, 0, HX + HW, 0), "#1d1f22", 1.4)
    for k in range(13):
        y = HY + 16 + k * 8
        inset_ = 16 if k in (0, 12) else (8 if k in (1, 11) else 5)
        ic.path(rrect(HX + inset_, y, HW - 2 * inset_, 3.6, 1.8), fill="#2a2c30")
        ic.path(f"M{HX + inset_ + 2} {y + 4.6}H{HX + HW - inset_ - 2}", stroke="#ffffff", sw=0.9, op=0.8)
    ic.path(rrect(HX + 30, HY + 4, 28, 6, 3), fill="#fff", op=0.7)
    for px in (HX - 2, HX + HW + 2):
        ic.solid(circle(px, 100, 9), ic.rad([(0, "#e3e6e9"), (1, "#5a5f66")], px - 3, 96, 12), "#000", 1)
        for k in range(8):
            a_ = math.radians(k * 45)
            ic.path(f"M{f(px + 6 * math.cos(a_))} {f(100 + 6 * math.sin(a_))}L{f(px + 8.6 * math.cos(a_))} {f(100 + 8.6 * math.sin(a_))}", stroke="#3a3d42", sw=1)
    # a little red ON AIR lamp on the base
    ic.solid(rrect(160, 206, 18, 8, 3), ic.lin([(0, "#ff8a7a"), (1, "#c8281e")], 0, 206, 0, 214), "#3a0804", 0.8)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 92, 8, 0.6)
    # heavy round table stand: cast base, a short gooseneck with its clip
    ic.solid(ellipse(96, 212, 64, 14), ic.lin([(0, "#5a5f66"), (1, "#121315")], 0, 198, 0, 226), "#050506", 1.3)
    ic.path(ellipse(96, 208, 56, 8), fill=ic.lin([(0, "#7b8087"), (1, "#2a2c30")], 0, 200, 0, 216))
    ic.path("M96 206C96 176 104 160 122 146", stroke="#050506", sw=10, extra=' stroke-linecap="round"')
    for k in range(9):
        t = k / 8
        x = (1 - t) ** 3 * 96 + 3 * (1 - t) ** 2 * t * 96 + 3 * (1 - t) * t ** 2 * 104 + t ** 3 * 122
        y = (1 - t) ** 3 * 206 + 3 * (1 - t) ** 2 * t * 176 + 3 * (1 - t) * t ** 2 * 160 + t ** 3 * 146
        ic.path(circle(x, y, 4), fill=ic.rad([(0, "#c9ccd1"), (1, "#3a3d42")], x - 1.4, y - 1.4, 5))
    # the mic, laid diagonally: handle (black, tapering), a silver band, the ball grille up-right
    ang = -38
    with ic.group(transform=f"rotate({ang} 128 128)"):
        ic.solid("M30 116L120 120V136L30 140Q22 128 30 116Z", ic.lin([(0, "#4a4d52"), (0.45, "#1d1f22"), (1, "#050506")], 0, 112, 0, 144), "#000", 1.3)
        ic.path("M40 119L116 122", stroke="#8a8f96", sw=1, op=0.8)
        ic.solid(rrect(116, 114, 16, 28, 3), ic.lin([(0, "#f4f5f7"), (0.5, "#9aa0a7"), (1, "#4a4f55")], 0, 114, 0, 142), "#1d1f22", 1.1)
        # clip around the handle
        ic.solid(rrect(76, 110, 20, 36, 4), ic.lin([(0, "#3a3d42"), (1, "#0d0e10")], 0, 110, 0, 146), "#000", 1)
        gx, gy, gr = 160, 128, 32
        ic.solid(circle(gx, gy, gr), ic.rad([(0, "#ffffff"), (0.45, "#c3c7cc"), (1, "#4a4f55")], gx - 10, gy - 12, gr * 1.4), "#1d1f22", 1.3)
        # mesh: crossed arcs make the woven steel
        for k in range(-3, 4):
            ic.path(ellipse(gx, gy, abs(k) * 4.4 + 0.1, gr - 1.5), stroke="#5a5f66", sw=0.9)
            ic.path(ellipse(gx, gy, gr - 1.5, abs(k) * 4.4 + 0.1), stroke="#5a5f66", sw=0.9)
        ic.path(f"M{gx - 22} {gy - 10}A24 24 0 0 1 {gx - 4} {gy - 26}", stroke="#fff", sw=3, op=0.75, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
