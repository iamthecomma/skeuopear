"""KDE Connect (phone ↔ computer link): three different objects.
a  Tin-can telephone — two ribbed tin cans lying on their sides, open ends outward, joined by a taut waxed string.
b  Phone on a dock — a phone standing in a walnut charging cradle, its screen lit with a link card, the cable running off.
c  Walkie-talkie pair — two chunky rubber-cased radios (yellow and orange) with antennas and grilles, one in front of the other.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, f, shade
from .shapes import ellipse

TITLES = {"a": "Tin-can telephone", "b": "Phone on a dock", "c": "Walkie-talkie pair"}


def tin_can(ic, L, R, label):
    """A tin can lying along +x: open end (rim + dark mouth) at x=0, closed bottom at x=L; ribs and a paper label."""
    rx = R * 0.32
    tin = ic.lin([(0, "#f4f6f8"), (0.3, "#c4cad0"), (0.75, "#70767d"), (1, "#3e4248")], 0, -R, 0, R)
    body = f"M0 {f(-R)}H{f(L)}A{f(rx)} {f(R)} 0 0 1 {f(L)} {f(R)}H0Z"
    ic.solid(body, tin, "#1d1f22", 1.3)
    lab = ic.lin([(0, shade(label, 0.4)), (0.35, label), (0.8, shade(label, -0.45)), (1, shade(label, -0.65))], 0, -R, 0, R)
    lx0, lx1 = L * 0.3, L * 0.78
    ic.path(f"M{f(lx0)} {f(-R)}H{f(lx1)}A{f(rx)} {f(R)} 0 0 1 {f(lx1)} {f(R)}H{f(lx0)}A{f(rx)} {f(R)} 0 0 0 {f(lx0)} {f(-R)}Z", fill=lab)
    ic.path(f"M{f(lx0 + 6)} {f(-R * 0.15)}H{f(lx1 - 4)}", stroke="#fff", sw=R * 0.16, op=0.85)
    for x in [L * t for t in (0.1, 0.18, 0.86, 0.94)]:
        ic.path(f"M{f(x)} {f(-R)}A{f(rx)} {f(R)} 0 0 1 {f(x)} {f(R)}", stroke="#5a6067", sw=1.1)
        ic.path(f"M{f(x + 1.6)} {f(-R)}A{f(rx)} {f(R)} 0 0 1 {f(x + 1.6)} {f(R)}", stroke="#ffffff", sw=0.9, op=0.6)
    ic.path(f"M3 {f(-R + 1.8)}H{f(L - 2)}", stroke="#fff", sw=1.3, op=0.75)
    # open mouth: rolled rim, dark inside, a lit sliver of the far wall
    ic.solid(ellipse(0, 0, rx, R), ic.lin([(0, "#f4f6f8"), (1, "#6a7077")], 0, -R, 0, R), "#1d1f22", 1.2)
    ic.path(ellipse(0.6, 0, rx - 3.2, R - 3.6), fill=ic.lin([(0, "#16181b"), (1, "#4a4f55")], 0, -R, 0, R))
    ic.path(f"M{f(-rx + 5)} {f(R * 0.1)}A{f(rx - 5)} {f(R * 0.72)} 0 0 0 {f(rx * 0.2)} {f(R * 0.8)}", stroke="#c4cad0", sw=2, op=0.8)


def a() -> str:
    ic = Icon()
    ic.contact(128, 226, 112, 8, 0.55)
    # string first (it runs into the can bottoms), a shadow under it, then a light thread on top
    p0, p1 = (120, 147), (159, 102)
    d = f"M{p0[0]} {p0[1]}C134 134 148 116 {p1[0]} {p1[1]}"
    ic.path(d, stroke="#3a2a10", sw=4.2, extra=' stroke-linecap="round"')
    ic.path(d, stroke="#f0e2c0", sw=2.4, extra=' stroke-linecap="round"')
    # far can (top right), mirrored so its mouth faces right
    with ic.group(transform="translate(230 64) rotate(-28) scale(-1 1)"):
        tin_can(ic, 72, 30, "#2e9a48")
    # near can (bottom left), mouth facing the viewer's left
    with ic.group(transform="translate(32 194) rotate(-28)"):
        tin_can(ic, 86, 40, "#d8302a")
    # knots where the string enters each bottom
    for x, y in ((120, 147), (159, 102)):
        ic.solid(circle(x, y, 3.6), "#e8d6aa", "#3a2a10", 1)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(122, 222, 96, 9, 0.6)
    # cable: from the back of the dock, looping off to the right, with a plug
    ic.path("M170 206C210 210 232 196 236 170C238 156 232 146 226 140", stroke="#0e0f11", sw=7.4, extra=' stroke-linecap="round"')
    ic.path("M170 206C210 210 232 196 236 170C238 156 232 146 226 140", stroke="#f2f3f5", sw=5, extra=' stroke-linecap="round"')
    ic.path("M174 204C208 207 228 194 232 170", stroke="#fff", sw=1.4, op=0.8, extra=' stroke-linecap="round"')
    with ic.group(transform="rotate(-50 226 140)"):
        ic.solid(rrect(214, 120, 22, 26, 4), ic.lin([(0, "#f6f7f8"), (1, "#a8adb3")], 214, 0, 236, 0), "#1d1f22", 1.1)
        ic.solid(rrect(219, 110, 12, 11, 2), ic.lin([(0, "#e6e9ec"), (1, "#7a8088")], 219, 0, 231, 0), "#1d1f22", 1)
    # walnut cradle: a sloped block with a lip
    wood = ic.lin([(0, "#d8a068"), (0.5, "#9a5e2a"), (1, "#5a300e")], 0, 170, 0, 218)
    ic.solid("M40 214L58 176H186L204 214Z", wood, "#1f0e04", 1.4)
    ic.path("M60 178.6H184", stroke="#ffe0b8", sw=1.3, op=0.7)
    for k in range(4):
        ic.path(f"M{70 + k * 30} {186 + k % 2 * 8}C{90 + k * 30} {184 + k % 2 * 8} {104 + k * 30} {190 + k % 2 * 8} {118 + k * 30} {188 + k % 2 * 8}",
                stroke="#6a3812", sw=1, op=0.6)
    # the phone, leaning back a little in the cradle
    with ic.group(transform="rotate(-8 122 180)"):
        ic.solid(rrect(76, 28, 92, 164, 16), ic.lin([(0, "#4a4e55"), (0.5, "#1c1e22"), (1, "#0c0d0f")], 76, 0, 168, 0), "#000", 1.5)
        ic.path("M92 29.8H152", stroke="#8a9098", sw=1.2, op=0.8)
        # screen
        sx, sy, sw_, sh = 82, 36, 80, 148
        ic.path(rrect(sx, sy, sw_, sh, 11), fill=ic.lin([(0, "#2e6ad8"), (0.6, "#1a3e8a"), (1, "#0e1e48")], 0, sy, 0, sy + sh))
        ic.path(circle(122, 44, 2.6), fill="#05070a")
        # link card: a white rounded card with a small laptop and phone joined by a dotted line
        ic.solid(rrect(90, 88, 64, 48, 8), ic.lin([(0, "#ffffff"), (1, "#dfe6ef")], 0, 88, 0, 136), "#0e1e48", 1)
        ic.solid(rrect(97, 102, 22, 15, 1.5), ic.lin([(0, "#7ab0f0"), (1, "#2e6ad8")], 0, 102, 0, 117), "#1a2a44", 0.8)
        ic.path("M94 119H122L120 122H96Z", fill="#5a6470")
        ic.solid(rrect(137, 100, 11, 20, 2.5), ic.lin([(0, "#7ab0f0"), (1, "#2e6ad8")], 0, 100, 0, 120), "#1a2a44", 0.8)
        for k in range(3):
            ic.path(circle(126 + k * 4, 111, 1.3), fill="#2e9a48")
        # two rows of quiet lines below
        ic.path(rrect(92, 146, 60, 5, 2.5), fill="#bcd2f2", op=0.75)
        ic.path(rrect(92, 156, 40, 5, 2.5), fill="#bcd2f2", op=0.55)
        # glass sheen along the left edge
        ic.path("M84 50Q84 38 96 38H104L84 120Z", fill="#fff", op=0.12)
    # front lip of the cradle (over the phone's foot)
    ic.solid("M50 214L60 194H184L194 214Z", ic.lin([(0, "#e8b47a"), (0.6, "#a86a32"), (1, "#5e3412")], 0, 194, 0, 214), "#1f0e04", 1.3)
    ic.path("M62 196H182", stroke="#fff0d8", sw=1.2, op=0.75)
    ic.path(circle(176, 204, 2.4), fill="#3ad86a")
    return ic.svg()


def radio(ic, x, y, case, dark):
    """A handheld radio: rubber case with a knob and a stubby antenna on top, a slotted grille, a small lit display."""
    ic.solid(rrect(x + 46, y - 66, 13, 78, 6), ic.lin([(0, "#3a3d42"), (0.4, "#16171a"), (1, "#050506")], x + 46, 0, x + 59, 0), "#000", 1.2)
    ic.path(f"M{x + 49} {y - 60}V{y}", stroke="#6a6f76", sw=1.2, op=0.7)
    ic.solid(rrect(x + 16, y - 16, 16, 20, 3), ic.lin([(0, "#3a3d42"), (1, "#0e0f11")], 0, y - 16, 0, y + 4), "#000", 1.1)
    for k in range(4):
        ic.path(f"M{x + 18 + k * 4} {y - 14}V{y + 2}", stroke="#5a5f66", sw=1)
    body = rrect(x, y, 76, 140, 14)
    ic.solid(body, ic.lin([(0, shade(case, 0.35)), (0.35, case), (1, shade(case, -0.45))], x, 0, x + 76, 0), shade(case, -0.75), 1.5)
    ic.path(f"M{x + 12} {y + 1.8}H{x + 64}", stroke="#fff", sw=1.3, op=0.7)
    # black face plate
    ic.solid(rrect(x + 10, y + 14, 56, 112, 8), ic.lin([(0, "#3a3d42"), (1, "#121315")], 0, y + 14, 0, y + 126), "#000", 1.1)
    # display
    ic.solid(rrect(x + 18, y + 22, 40, 20, 3), ic.lin([(0, "#d8f0a8"), (1, "#8ab84a")], 0, y + 22, 0, y + 42), "#0e1404", 0.9)
    for k in range(3):
        ic.path(rrect(x + 23 + k * 11, y + 29, 7, 8, 1), fill="#2e4a14")
    # grille: rows of slots
    for k in range(7):
        ic.path(rrect(x + 18, y + 52 + k * 8.6, 40, 4.4, 2.2), fill="#050506")
        ic.path(f"M{x + 20} {y + 57.4 + k * 8.6}H{x + 56}", stroke="#5a5f66", sw=0.8)
    # push-to-talk on the side and a red light on the top
    ic.solid(rrect(x - 6, y + 40, 8, 30, 3), ic.lin([(0, shade(dark, -0.4)), (1, dark)], x - 6, 0, x + 2, 0), "#000", 1)
    ic.solid(circle(x + 38, y + 8, 3.2), ic.rad([(0, "#ffd0c8"), (0.5, "#ff3a2a"), (1, "#8a0a04")], x + 37, y + 7, 4), "#3a0402", 0.8)


def c() -> str:
    ic = Icon()
    ic.contact(128, 222, 108, 9, 0.6)
    with ic.group(transform="rotate(10 160 150)"):
        radio(ic, 128, 64, "#f08a1a", "#3a1a04")
    with ic.group(transform="rotate(-8 90 160)"):
        radio(ic, 52, 82, "#f2c21a", "#3a2a04")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
