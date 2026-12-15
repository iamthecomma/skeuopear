"""Launchers and shortcuts (.desktop, .lnk): three different objects.
a  Printed page — a launcher's entry printed out: the app's tile, then key = value lines; the type on a blue band.
b  Ticket — two "admit one" tickets with perforated stubs, the type printed large on the front one.
c  Toy rocket — a tin rocket with fins and a porthole standing on its launch pad in a puff of smoke, the type on the pad.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse
from . import doc as D
from . import letters as L

TITLES = {"a": "Printed page", "b": "Ticket", "c": "Toy rocket"}
BLUE = "#3a6fc0"
LABEL = "APP"


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    # the app's tile: a rounded square with a little rocket in it
    ic.solid(rrect(60, 30, 52, 52, 12), ic.lin([(0, "#7ab4f0"), (1, "#2a5aa8")], 0, 30, 0, 82), "#0e2a5a", 1)
    ic.path("M62 34.4Q86 30 110 34.4", stroke="#fff", sw=1.2, op=0.5)
    ic.solid("M86 40C96 48 98 62 94 72H78C74 62 76 48 86 40Z", ic.lin([(0, "#ffffff"), (1, "#c8d0da")], 76, 0, 98, 0), "#0e2a5a", 0.8)
    ic.path(circle(86, 56, 4), fill="#3a6fc0")
    ic.solid("M78 64L70 76H80ZM94 64L102 76H92Z", "#e0503c", "#4a0e08", 0.6)
    ic.path("M82 74L86 82L90 74Z", fill="#ffb03a")
    # [Desktop Entry] then key = value lines
    ic.path(rrect(124, 40, 34, 5, 2.5), fill="#2a2a33")
    ic.path(rrect(124, 52, 22, 3.4, 1.7), fill="#8a8a94")
    for i in range(10):
        y = 94 + i * 9
        kw = (18, 26, 14, 22, 30, 16, 24, 20, 12, 28)[i]
        ic.path(rrect(60, y, kw, 3.4, 1.7), fill=BLUE)
        ic.path(f"M{63 + kw} {y + 1}h3v1.4h-3Z", fill="#8a8a94")
        ic.path(rrect(70 + kw, y, 40 + (i * 13) % 50, 3.4, 1.7), fill="#4a4a55")
    D.foot_label(ic, LABEL, BLUE, box)
    return ic.svg()


def star(cx, cy, r, ri=None):
    import math
    ri = ri or r * 0.45
    pts = []
    for k in range(10):
        a = math.radians(-90 + k * 36)
        rr = r if k % 2 == 0 else ri
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return poly(pts)


def ticket(ic: Icon, x, y, w, h, col, text=None, lit=True):
    """IC2 (2026-11-25, "improve the details and edges"): printed borders 2.2 wide (were 1.2 hairlines on rounded
    corners), the perforation = crisp plumb slots (were specks), stars on the stub,
    a serial-number strip; the front ticket lies straight, the back one clearly tilted (guide Q5)."""
    stub = w * 0.28
    notch = 7
    body = (f"M{x} {y}H{x + w}V{y + h / 2 - notch}A{notch} {notch} 0 0 0 {x + w} {y + h / 2 + notch}V{y + h}H{x}"
            f"V{y + h / 2 + notch}A{notch} {notch} 0 0 0 {x} {y + h / 2 - notch}Z")
    ic.solid(body, ic.lin([(0, shade(col, 0.18)), (0.5, col), (1, shade(col, -0.18))], 0, y, 0, y + h), shade(col, -0.6), 1.2)
    if lit:                          # only on a level ticket: beside a slanted rim it is a double line (guide Q1)
        ic.path(f"M{x + 3} {y + 2}H{x + w - 3}", stroke="#fff", sw=1.4, op=0.45)
    # perforation between stub and ticket: plumb slots
    px = x + w - stub
    for k in range(int((h - 16) // 8)):
        ic.path(rrect(px - 1.2, y + 10 + k * 8, 2.4, 4.4, 1.2), fill=shade(col, -0.5))
    # printed borders (2.2 wide), stars on the stub, a serial number strip
    ic.path(rrect(x + 8, y + 8, w - stub - 16, h - 16, 3), fill="none", stroke="#ffffff", sw=2.2, op=0.8)
    ic.path(rrect(px + 8, y + 8, stub - 16, h - 16, 3), fill="none", stroke="#ffffff", sw=2.2, op=0.8)
    sx = px + stub / 2
    for k in range(3):
        ic.path(star(sx, y + h * (0.3 + k * 0.2), 6.4), fill="#ffffff", op=0.9)
    if text:
        ic.add(L.label(text, x + (w - stub) / 2, y + h * 0.43, h * 0.34, "#ffffff", w - stub - 30, under=shade(col, -0.55)))
        bx = x + (w - stub) / 2
        ic.path(rrect(bx - 30, y + h * 0.71, 60, 7, 3.5), fill="#ffffff", op=0.88)
        for k in range(6):
            ic.path(rrect(bx - 25 + k * 9, y + h * 0.71 + 2, 5, 3, 1), fill=shade(col, -0.3))


def b() -> str:
    ic = Icon()
    ic.contact(128, 212, 104, 9, 0.5)
    with ic.group(transform="rotate(-18 128 128)"):
        ticket(ic, 34, 58, 192, 86, "#3a78c8", lit=False)
    ticket(ic, 22, 104, 212, 96, "#d04a32", LABEL)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 100, 8, 0.55)
    # smoke puffs round the base
    for (x, y, r, c) in ((70, 206, 22, "#d8dadc"), (186, 208, 20, "#d0d2d6"), (100, 214, 24, "#eceef0"), (156, 214, 24, "#e6e8ea"),
                         (128, 210, 22, "#f6f7f8")):
        ic.solid(circle(x, y, r), ic.rad([(0, "#ffffff"), (1, c)], x - r * 0.3, y - r * 0.4, r * 1.2), "#8a8e94", 0.8)
    # the pad: a steel disc on a short drum
    ic.solid("M58 204V214A70 12 0 0 0 198 214V204Z", ic.lin([(0, "#4a4f56"), (0.4, "#c8ced6"), (1, "#3a3e44")], 58, 0, 198, 0), "#16181b", 1)
    ic.path(ellipse(128, 204, 70, 12), fill=ic.lin([(0, "#e8ebee"), (1, "#8a9098")], 0, 192, 0, 216), stroke="#16181b", sw=1.6)
    # fins (behind and in front), body, nose cone, porthole
    ic.solid("M96 150L66 196H98Z", ic.lin([(0, "#e85a44"), (1, "#8a1a10")], 66, 0, 98, 0), "#3a0604", 1)
    ic.solid("M160 150L190 196H158Z", ic.lin([(0, "#c8402e"), (1, "#6a0e08")], 158, 0, 190, 0), "#3a0604", 1)
    body = "M128 18C160 44 166 112 158 196H98C90 112 96 44 128 18Z"
    ic.solid(body, ic.lin([(0, "#7a8088"), (0.25, "#e8ebee"), (0.45, "#ffffff"), (0.75, "#aab1b8"), (1, "#5a6068")], 92, 0, 164, 0), "#16181b", 1.3)
    ic.solid("M128 18C144 30 152 48 155 64H101C104 48 112 30 128 18Z",
             ic.lin([(0, "#8a1a10"), (0.35, "#f0604a"), (0.6, "#d03a2a"), (1, "#6a0e08")], 100, 0, 156, 0), "#3a0604", 1)
    ic.path("M100 64H156", stroke="#16181b", sw=1.4)
    for y in (64, 180):
        ic.path(f"M{98 if y > 100 else 101} {y}H{158 if y > 100 else 155}", stroke="#5a6068", sw=1)
    ic.solid(circle(128, 96, 16), ic.lin([(0, "#f4f6f8"), (1, "#7a8088")], 0, 80, 0, 112), "#16181b", 1)
    ic.path(circle(128, 96, 11), fill=ic.rad([(0, "#bfe4ff"), (0.6, "#3a8ad8"), (1, "#123a78")], 124, 92, 14))
    ic.path("M121 91A9 9 0 0 1 130 87", stroke="#fff", sw=2, op=0.8, extra=' stroke-linecap="round"')
    # the centre fin, seen edge-on, in front
    ic.solid("M124 160H132V200H124Z", ic.lin([(0, "#e85a44"), (1, "#8a1a10")], 124, 0, 132, 0), "#3a0604", 0.9)
    # rivets
    for y in (122, 140, 158):
        for x in (106, 150):
            ic.path(circle(x, y, 1.6), fill="#6a7078")
    D.plate(ic, 128, 236, 64, 16, LABEL, screws=False)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
