"""Dialog positive / OK: three different objects that say yes (a signs, b objects, c lights, like the other dialogs).
a  OK sign — a round green enamel sign with a raised white tick, bolted to a galvanised post.
b  Approved stamp — a wooden rubber stamp standing on a sheet it has just inked with a green tick.
c  Traffic light at green — the same painted signal head as the error dialog, its bottom lamp lit green.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse, post, mix
from .emblems import mark
from .dialog_question import enamel_round_sign

TITLES = {"a": "OK sign", "b": "Approved stamp", "c": "Traffic light at green"}
GREEN = "#2f9a44"
WOOD = "#8a5a30"


def a() -> str:
    ic = Icon()
    ic.contact(128, 220, 40, 6, 0.55)
    post(ic, 128, 160, 216)
    enamel_round_sign(ic, 128, 94, 84, GREEN, "check", 0.66)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 228, 116, 7, 0.5)
    # the sheet, with the green tick printed in a ring
    ic.solid(poly([(20, 150), (228, 138), (244, 220), (12, 230)]), ic.lin([(0, "#ffffff"), (1, "#e8e4da")], 0, 138, 0, 230), "#5a5648", 1.1)
    ic.path(ellipse(76, 190, 44, 26), stroke=GREEN, sw=5)
    with ic.group(transform="translate(76 190) scale(1 0.62) translate(-76 -190)"):
        for d, rule in mark("check", 76, 190, 34):
            ic.path(d, fill=GREEN, op=0.92, extra=f' fill-rule="{rule}"')
    # the stamp: rubber foot, wooden block, turned handle with a knob
    SX = 166
    ic.path(ellipse(SX, 196, 46, 12), fill="#000", op=0.3)
    ic.solid(rrect(SX - 44, 168, 88, 22, 3), ic.lin([(0, shade(GREEN, -0.2)), (1, shade(GREEN, -0.6))], 0, 168, 0, 190), "#0a2a10", 1.2)
    ic.solid(rrect(SX - 48, 140, 96, 30, 5), ic.lin([(0, shade(WOOD, 0.35)), (1, shade(WOOD, -0.3))], 0, 140, 0, 170), "#2a1606", 1.3)
    for k in range(3):
        ic.path(f"M{SX - 42} {148 + k * 7}H{SX + 42}", stroke=shade(WOOD, -0.15), sw=0.9)
    ic.solid(f"M{SX - 12} 140L{SX - 8} 86H{SX + 8}L{SX + 12} 140Z", ic.lin([(0, shade(WOOD, -0.3)), (0.4, shade(WOOD, 0.35)), (1, shade(WOOD, -0.45))], SX - 12, 0, SX + 12, 0), "#2a1606", 1.2)
    ic.solid(circle(SX, 70, 22), ic.rad([(0, shade(WOOD, 0.5)), (0.7, WOOD), (1, shade(WOOD, -0.45))], SX - 7, 62, 28), "#2a1606", 1.3)
    ic.path(f"M{SX - 13} 62A16 16 0 0 1 {SX - 2} 52", stroke="#fff", sw=2.6, op=0.5, extra=' stroke-linecap="round"')
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 222, 56, 7, 0.55)
    X0, X1, Y0, Y1 = 96, 160, 20, 196
    lamps = [58, 110, 162]
    ic.path(rrect(119.5, Y1 - 2, 17, 26, 1.5), fill="#151a17")
    ic.path(rrect(121, Y1 - 2, 14, 24, 1), fill=ic.lin([(0, "#2c3631"), (0.3, "#5d6b63"), (1, "#141a16")], 121, 0, 135, 0))
    ic.path(rrect(100, 214, 56, 7, 2.5), fill="#141816")
    ic.path(rrect(101.2, 214, 53.6, 5.6, 2), fill=ic.lin([(0, "#56625b"), (1, "#252c28")], 0, 214, 0, 220))
    ic.path(circle(128, lamps[2], 70), fill=ic.rad([(0, "#3aff7a", 0.5), (0.45, "#3aff7a", 0.16), (1, "#3aff7a", 0)], 128, lamps[2], 70))
    ic.path(rrect(X0 - 9.5, Y0 + 9.5, X1 - X0 + 19, Y1 - Y0 - 7, 7), fill="#0b0f0d")
    ic.path(rrect(X0 - 8, Y0 + 11, X1 - X0 + 16, Y1 - Y0 - 10, 6), fill=ic.lin([(0, "#3a4a42"), (1, "#18201c")], X0 - 8, 0, X1 + 8, 0))
    ic.path(rrect(X0 - 1.5, Y0 - 1.5, X1 - X0 + 3, Y1 - Y0 + 3, 15), fill="#070908")
    ic.path(rrect(X0, Y0, X1 - X0, Y1 - Y0, 14), fill=ic.lin([(0, "#4d5f55"), (0.35, "#2d3a33"), (1, "#141a17")], X0, 0, X1, 0))
    ic.path(f"M{X0 + 14} {Y0 + 1.2}H{X1 - 14}", stroke="#8fa298", sw=1.2, op=0.7)
    ic.path(f"M{X0 + 1.2} {Y0 + 14}V{Y1 - 14}", stroke="#7d9086", sw=1.1, op=0.45)
    lit = ("#eafff0", "#3ae07a", "#0a8a3a")
    dark = [("#7a2a1c", "#3e0e08", "#1c0603"), ("#7a5a1c", "#3e2a08", "#1c1203")]
    for i, ly in enumerate(lamps):
        r = 19
        ic.path(circle(128, ly, r + 4), fill="#090b0a")
        ic.path(ring(128, ly, r + 3.2, r + 0.6), fill=ic.lin([(0, "#55655c"), (1, "#121614")], 0, ly - r, 0, ly + r), extra=' fill-rule="evenodd"')
        c0, c1, c2 = lit if i == 2 else dark[i]
        ic.path(circle(128, ly, r), fill=ic.rad([(0, c0), (0.45 if i == 2 else 0.2, c1), (1, c2)], 124, ly - 4, r * 1.2))
        for k in (5, 9.5, 14):
            ic.path(circle(128, ly, k), stroke=mix("#ffffff", c1, 0.35 if i == 2 else 0.12), sw=0.8)
        ic.path(ellipse(122, ly - 9, 8, 4.2), fill="#fff", op=0.55 if i == 2 else 0.18)
        vo, vi = r + 9, r + 3
        hood = (f"M{128 - vo} {ly + 2}A{vo} {vo} 0 0 1 {128 + vo} {ly + 2}L{128 + vi} {ly + 2}"
                f"A{vi} {vi} 0 0 0 {128 - vi} {ly + 2}Z")
        ic.path(hood, fill="#050605", stroke="#050605", sw=2.6, extra=' stroke-linejoin="round"')
        ic.path(hood, fill=ic.lin([(0, "#56685e"), (0.5, "#25302a"), (1, "#0e1210")], 128 - vo, ly - vo, 128 + vo, ly))
        ic.path(f"M{128 - vo + 1.3} {ly}A{vo - 1.3} {vo - 1.3} 0 0 1 {128} {ly - vo + 1.3}", stroke="#a4b6ac", sw=1.1, op=0.6)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
