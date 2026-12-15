"""Settings › Privacy & Security (preferences-security): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with an eye whose lid is half shut.
b  Permission slip — a printed form with ticked boxes and a signature, a round red "APPROVED" rubber stamp pressed on it.
c  Door hanger — a "do not disturb" card hanging from a brass door knob on a panelled door.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import letters
from . import setkit as T

TITLES = {"a": "Tile", "b": "Permission slip", "c": "Door hanger"}


def a() -> str:
    return T.tile(Icon(), T.eye_half)


def b() -> str:
    ic = Icon()
    ic.contact(128, 226, 92, 8, 0.45)
    with ic.group(transform="rotate(-4 128 128)"):
        ic.solid(rrect(46, 18, 164, 206, 2), ic.lin([(0, "#fdfbf4"), (1, "#e8e2d0")], 0, 18, 0, 224), "#3a3428", 1.3)
        ic.path("M48 19.5H208", stroke="#fff", sw=1.2)
        ic.path(rrect(58, 30, 140, 22, 2), fill="#2a5ab8")
        ic.add(letters.paths("PERMISSION", 128, 41, 10, "#fff", maxw=124))
        for r in range(4):
            y = 70 + r * 24
            ic.solid(rrect(62, y - 7, 14, 14, 2), "#fff", "#3a3428", 1)
            ic.path(f"M65 {y}L69 {y + 4}L76 {y - 8}", stroke="#1a6a2a", sw=2.6, extra=' stroke-linecap="round" stroke-linejoin="round"')
            ic.path(f"M86 {y - 2}H{190 - (r % 2) * 30}", stroke="#8a8478", sw=2)
            ic.path(f"M86 {y + 5}H{160 - (r % 3) * 16}", stroke="#b8b2a4", sw=1.6)
        ic.path("M64 196H140", stroke="#3a3428", sw=1.2)
        ic.path("M70 190c6 -14 12 2 18 -6c4 -6 8 6 14 -2c4 -4 10 4 18 -4", stroke="#1a2a6a", sw=2, extra=' stroke-linecap="round"')
    # the round rubber stamp mark, a little tilted and uneven
    with ic.group(transform="rotate(-18 168 170)", op=0.88):
        ic.path(ring(168, 170, 34, 28), fill="#d02a2a", extra=' fill-rule="evenodd"')
        ic.path(ring(168, 170, 25, 23), fill="#d02a2a", extra=' fill-rule="evenodd"')
        ic.add(letters.paths("OK", 168, 170, 16, "#d02a2a"))
        for k in range(8):
            ic.path(circle(140 + (k * 13) % 56, 146 + (k * 23) % 48, 1.4), fill="#fdfbf4")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 236, 90, 5, 0.4)
    # a slice of a panelled door
    ic.solid(rrect(34, 8, 188, 232, 3), ic.lin([(0, "#3a5a8a"), (1, "#1e3458")], 34, 0, 222, 0), "#0a1222", 1.4)
    for (x, y, w, h) in ((50, 22, 72, 96), (134, 22, 72, 96), (50, 132, 72, 100), (134, 132, 72, 100)):
        ic.path(rrect(x, y, w, h, 2), fill="#0a1830", op=0.6)
        ic.path(rrect(x + 3, y + 3, w - 6, h - 6, 2), fill=ic.lin([(0, "#4a6a9a"), (1, "#28406a")], x, y, x + w, y + h))
    # the knob: round brass rose and knob
    kx, ky = 70, 128
    ic.solid(circle(kx, ky, 18), ic.lin([(0, "#fff0b0"), (0.5, "#c8a040"), (1, "#6a4a08")], kx - 18, ky - 18, kx + 18, ky + 18), "#2a1a04", 1.2)
    ic.solid(circle(kx, ky - 2, 13), ic.rad([(0, "#fff8d0"), (0.5, "#d8b050"), (1, "#7a5408")], kx - 5, ky - 7, 15), "#2a1a04", 1.2)
    # the hanger: card with a round hole over the knob's neck, swinging a little
    with ic.group(transform="rotate(6 70 130)"):
        card = f"M48 136H92V230H48Z"
        hole = circle(70, 150, 9)
        slot = poly([(68, 136), (72, 136), (72, 142), (68, 142)])
        ic.path("M46 136Q46 122 70 120Q94 122 94 136V232H46Z", fill="#000", op=0.25, extra=' transform="translate(4 4)"')
        d = "M44 138Q44 122 70 120Q96 122 96 138V230Q96 234 92 234H48Q44 234 44 230Z"
        ic.solid(d + " " + circle(70, 136, 9), ic.lin([(0, "#f4d040"), (1, "#d8a018")], 44, 0, 96, 0), "#3a2804", 1.2, extra=' fill-rule="evenodd"')
        ic.path(rrect(50, 158, 40, 4, 1), fill="#c83a2a")
        ic.add(letters.paths("DO NOT", 70, 176, 7.4, "#3a2004", maxw=38))
        ic.add(letters.paths("DISTURB", 70, 192, 7.4, "#3a2004", maxw=38))
        ic.path(ellipse(70, 214, 10, 6), fill="#3a2004")
        ic.path("M62 210Q70 204 78 210", stroke="#f4d040", sw=1.6)
    # the knob's neck passes through the hole: redraw its stem on top
    ic.solid(rrect(66, 128, 8, 12, 3), ic.lin([(0, "#fff0b0"), (1, "#6a4a08")], 66, 0, 74, 0), "#2a1a04", 0.8)
    ic.solid(circle(kx, ky - 2, 11), ic.rad([(0, "#fff8d0"), (0.5, "#d8b050"), (1, "#7a5408")], kx - 4, ky - 6, 13), "#2a1a04", 1.1)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
