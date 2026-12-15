"""SIM card: three different objects.
a  SIM card — a white card with its clipped corner and a big gold contact pad divided into six plates.
b  SIM tray — the little steel tray pulled out of a phone's edge, a card seated in it, the eject pin lying beside.
c  Carrier card — a credit-card-sized blue carrier with the SIM's outline pressed out, half popped free.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, shade, f
from .shapes import ellipse
from .devkit import label_lines

TITLES = {"a": "SIM card", "b": "SIM tray", "c": "Carrier card"}
BLUE = "#2a62c4"


def sim_outline(X, Y, W, H, cut, r=8):
    return (f"M{X + cut} {Y}H{X + W - r}Q{X + W} {Y} {X + W} {Y + r}V{Y + H - r}Q{X + W} {Y + H} {X + W - r} {Y + H}H{X + r}"
            f"Q{X} {Y + H} {X} {Y + H - r}V{Y + cut}L{X + cut} {Y}Z")


def chip(ic: Icon, cx, cy, w, h):
    """The gold contact pad: a rounded rectangle cut into six plates by thin channels."""
    x0, y0 = cx - w / 2, cy - h / 2
    ic.solid(rrect(x0, y0, w, h, w * 0.14), ic.lin([(0, "#fff0b0"), (0.4, "#e8c05a"), (1, "#a8801e")], x0, y0, x0 + w, y0 + h), "#5a4210", 1.1)
    g = "#8a6414"
    ic.path(f"M{f(x0 + w * 0.5)} {f(y0)}V{f(y0 + h)}", stroke=g, sw=1.4)
    for t in (1 / 3, 2 / 3):
        ic.path(f"M{f(x0)} {f(y0 + h * t)}H{f(x0 + w * 0.36)}M{f(x0 + w * 0.64)} {f(y0 + h * t)}H{f(x0 + w)}", stroke=g, sw=1.4)
    ic.path(rrect(x0 + w * 0.36, y0 + h * 0.2, w * 0.28, h * 0.6, 3), stroke=g, sw=1.4)
    ic.path(f"M{f(x0 + 3)} {f(y0 + 2)}H{f(x0 + w * 0.45)}", stroke="#fffbe0", sw=1.2)


def a() -> str:
    ic = Icon()
    ic.contact(128, 228, 84, 7, 0.55)
    X, Y, W, H = 44, 28, 168, 196
    ic.solid(sim_outline(X, Y, W, H, 40, 10), ic.lin([(0, "#ffffff"), (1, "#d9dce0")], X, Y, X + W, Y + H), "#3a3d42", 1.4)
    chip(ic, 128, 112, 96, 76)
    label_lines(ic, X + 26, Y + 156, [90, 60], 10, 4, "#9aa0a7")
    ic.path(rrect(X + 120, Y + 150, 24, 24, 4), fill=BLUE)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 220, 116, 7, 0.55)
    # phone edge at the right
    ic.solid(rrect(196, 30, 54, 196, 18), ic.lin([(0, "#3a3d42"), (0.5, "#6a6f76"), (1, "#16171a")], 196, 0, 250, 0), "#000", 1.4)
    ic.path(rrect(196, 98, 10, 66, 2), fill="#050506")
    # the tray pulled out to the left
    TX, TY, TW, TH = 18, 98, 186, 66
    ic.solid(rrect(TX, TY, TW, TH, 10), ic.lin([(0, "#f4f5f7"), (0.5, "#b3b8be"), (1, "#6a6f76")], 0, TY, 0, TY + TH), "#1d1f22", 1.3)
    ic.path(circle(TX + 18, TY + TH / 2, 5), fill="#2a2c30")
    ic.path(rrect(TX + 38, TY + 8, 120, TH - 16, 4), fill="#5a5f66")
    ic.solid(sim_outline(TX + 42, TY + 12, 112, TH - 24, 14, 4), ic.lin([(0, "#ffffff"), (1, "#d9dce0")], 0, TY, 0, TY + TH), "#3a3d42", 1)
    chip(ic, TX + 104, TY + TH / 2, 52, 32)
    # eject pin lying below
    with ic.group(transform="rotate(-8 100 206)"):
        ic.solid("M30 200H120A10 10 0 1 1 120 212H30Z", ic.lin([(0, "#f4f5f7"), (1, "#7b8087")], 0, 200, 0, 212), "#1d1f22", 1.1)
        ic.solid(circle(146, 206, 18), ic.lin([(0, "#f4f5f7"), (1, "#7b8087")], 0, 188, 0, 224), "#1d1f22", 1.1)
        ic.path(circle(146, 206, 11), fill="#16171a")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 214, 118, 7, 0.55)
    X, Y, W, H = 12, 46, 232, 150
    ic.solid(rrect(X, Y, W, H, 12), ic.lin([(0, shade(BLUE, 0.35)), (0.5, BLUE), (1, shade(BLUE, -0.4))], X, Y, X + W, Y + H), "#06183a", 1.4)
    ic.path(f"M{X + 12} {Y + 1.6}H{X + W - 12}", stroke="#b8d0ff", sw=1.2)
    # printed waves on the carrier
    for k in range(4):
        ic.path(f"M{X + 10} {Y + 108 + k * 9}C{X + 70} {Y + 92 + k * 9} {X + 120} {Y + 126 + k * 9} {X + W - 10} {Y + 100 + k * 9}", stroke=shade(BLUE, 0.2 + k * 0.08), sw=2)
    label_lines(ic, X + 18, Y + 18, [70, 46], 10, 5, "#e8f0ff")
    # the hole the SIM came out of (dark), then the SIM itself, lifted out and tilted
    HX, HY = 128, 60
    ic.path(sim_outline(HX, HY, 92, 70, 18, 5), fill="#0b1a3a")
    with ic.group(transform=f"rotate(-14 {HX + 46} {HY + 35}) translate(-8 -16)"):
        ic.path(sim_outline(HX + 2, HY + 6, 92, 70, 18, 5), fill="#000", op=0.35)
        ic.solid(sim_outline(HX, HY, 92, 70, 18, 5), ic.lin([(0, "#ffffff"), (1, "#d9dce0")], 0, HY, 0, HY + 70), "#3a3d42", 1.2)
        chip(ic, HX + 50, HY + 36, 46, 36)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
