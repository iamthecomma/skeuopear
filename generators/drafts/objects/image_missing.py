"""Image missing: three different objects with the picture gone.
a  Empty frame — a gilded frame hanging from a nail by its wire, nothing inside but the bare backing board and a paler patch.
b  Torn photo — the left half of a holiday photo, its white border and the ragged tear where the other half should be.
c  Cut film — a strip of negative film with one frame cut clean out of it, the two ends held apart.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, shade, f
from .shapes import ellipse
from .devkit import screen_picture

TITLES = {"a": "Empty frame", "b": "Torn photo", "c": "Cut film"}
GILT = "#d8a83a"


def a() -> str:
    ic = Icon()
    ic.contact(128, 232, 92, 6, 0.4)
    # nail and the wire
    ic.path("M52 82L128 22L204 82", stroke="#2a2c30", sw=2.6)
    ic.path("M52 82L128 22L204 82", stroke="#c9ccd1", sw=1.2)
    ic.solid(circle(128, 20, 6), ic.rad([(0, "#ffffff"), (1, "#5a5f66")], 126, 18, 8), "#1d1f22", 1)
    X, Y, W, H = 26, 66, 204, 160
    ic.solid(rrect(X, Y, W, H, 4), ic.lin([(0, shade(GILT, 0.5)), (0.5, GILT), (1, shade(GILT, -0.5))], X, Y, X + W, Y + H), "#3a2604", 1.5)
    # moulding: two inner steps
    ic.path(rrect(X + 10, Y + 10, W - 20, H - 20, 2), fill=ic.lin([(0, shade(GILT, -0.45)), (1, shade(GILT, 0.35))], X, Y, X + W, Y + H))
    for k in range(14):
        x = X + 16 + k * 13.2
        ic.path(circle(x, Y + 5, 2), fill=shade(GILT, 0.55))
        ic.path(circle(x, Y + H - 5, 2), fill=shade(GILT, -0.25))
    # bare backing board, a paler rectangle where the picture hung, two bent tacks
    BX, BY, BW, BH = X + 20, Y + 20, W - 40, H - 40
    ic.path(rrect(BX, BY, BW, BH, 1), fill=ic.lin([(0, "#8a7a5e"), (1, "#6a5a40")], 0, BY, 0, BY + BH))
    ic.path(rrect(BX + 12, BY + 10, BW - 24, BH - 20, 1), fill="#a8987a")
    for k in range(40):
        x = BX + 4 + (k * 37) % (BW - 8)
        y = BY + 4 + (k * 23) % (BH - 8)
        ic.path(circle(x, y, 0.9), fill="#5a4a30")
    for (tx, ty) in ((BX + 14, BY + 12), (BX + BW - 14, BY + BH - 12)):
        ic.path(f"M{tx} {ty}l6 -4", stroke="#3a3d42", sw=2.2, extra=' stroke-linecap="round"')
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(110, 226, 90, 7, 0.5)
    tear = [(156, 30), (148, 50), (160, 66), (146, 86), (154, 108), (142, 128), (156, 146), (144, 168), (152, 190), (140, 210), (150, 226)]
    with ic.group(transform="rotate(-6 110 128)"):
        pts = [(30, 30)] + tear + [(30, 226)]
        ic.solid(poly(pts), ic.lin([(0, "#ffffff"), (1, "#e3e0d8")], 0, 30, 0, 226), "#5a5648", 1.2)
        inner = [(44, 44)] + [(x - 12, y) for x, y in tear if 44 <= y <= 194] + [(44, 194)]
        ic.path(poly(inner), fill="#2f78d6")
        ic.path(poly([(44, 44)] + [(x - 12, y) for x, y in tear if 44 <= y <= 120] + [(130, 120), (44, 120)]), fill=ic.lin([(0, "#2f78d6"), (1, "#8cc4f2")], 0, 44, 0, 120))
        ic.path(poly([(44, 150), (80, 126), (112, 140), (130, 132)] + [(x - 12, y) for x, y in tear if 132 <= y <= 194] + [(44, 194)]), fill="#3d8c34")
        ic.path(poly([(44, 172), (90, 160), (134, 170)] + [(x - 12, y) for x, y in tear if 170 <= y <= 194] + [(44, 194)]), fill="#e8d8a8")
        ic.path(circle(90, 80, 14), fill="#fffbe6")
        # the torn fibres: a thin light band along the tear
        ic.path(poly(tear + [(x - 4, y) for x, y in reversed(tear)]), fill="#f6f2e8")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 116, 6, 0.45)
    AMBER = "#c86a1e"

    def strip(x0, x1, y0, frames, ang):
        with ic.group(transform=f"rotate({ang} {(x0 + x1) / 2} {y0 + 40})"):
            ic.solid(rrect(x0, y0, x1 - x0, 80, 2), ic.lin([(0, shade(AMBER, 0.2)), (1, shade(AMBER, -0.45))], 0, y0, 0, y0 + 80), "#2a1004", 1.3)
            for k in range(int((x1 - x0) // 12)):
                for yy in (y0 + 5, y0 + 69):
                    ic.path(rrect(x0 + 4 + k * 12, yy, 6, 6, 1.2), fill="#1a0a02")
            for (fx, scene) in frames:
                ic.path(rrect(fx, y0 + 16, 46, 48, 2), fill="#2a1406")
                ic.path(rrect(fx + 2, y0 + 18, 42, 44, 1.5), fill=ic.lin([(0, "#3a5a6a"), (1, "#8a6a3a")], 0, y0 + 18, 0, y0 + 62))
                ic.path(circle(fx + 30, y0 + 30, 5), fill="#1a2a3a")
                ic.path(f"M{fx + 2} {y0 + 52}Q{fx + 22} {y0 + 40} {fx + 44} {y0 + 50}V{y0 + 62}H{fx + 2}Z", fill="#d8c8a8")

    strip(4, 104, 70, [(8, 0), (58, 1)], -8)
    strip(152, 252, 90, [(156, 0), (206, 1)], 6)
    # the gap: the cut edges and the missing frame drawn only as a faint outline
    ic.path(rrect(108, 92, 40, 72, 2), stroke="#8a8f96", sw=1.6, extra=' stroke-dasharray="4 3"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
