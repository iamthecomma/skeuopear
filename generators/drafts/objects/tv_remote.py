"""TV remote: three different objects.
a  Classic remote — a long black remote with rubber keys: a red power key, a number pad and a row of coloured keys.
b  Slim remote — a white pebble-shaped remote with a big blue ring of arrows around its centre key and a few round keys.
c  Space-age clicker — a chunky walnut-and-cream remote from the fifties with four big piano keys and a chrome nose.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse, round_poly

TITLES = {"a": "Classic remote", "b": "Slim remote", "c": "Space-age clicker"}
WALNUT = "#6e4126"


def key(ic: Icon, x, y, w, h, col, r=3):
    ic.path(rrect(x, y + 1.4, w, h, r), fill="#050506")
    ic.path(rrect(x, y, w, h, r), fill=ic.lin([(0, shade(col, 0.3)), (1, shade(col, -0.2))], 0, y, 0, y + h))


def a() -> str:
    ic = Icon()
    ic.contact(128, 234, 52, 6, 0.6)
    with ic.group(transform="rotate(-18 128 128)"):
        X, Y, W, H = 92, 12, 72, 228
        ic.solid(rrect(X, Y, W, H, 18), ic.lin([(0, "#2a2c30"), (0.3, "#4a4d52"), (1, "#0d0e10")], X, 0, X + W, 0), "#000", 1.4)
        ic.path(rrect(X + 22, Y + 8, 28, 6, 3), fill="#5a0a0a")
        key(ic, X + 12, Y + 22, 16, 12, "#d8352a", 6)
        for r in range(4):
            for c in range(3):
                key(ic, X + 12 + c * 17, Y + 48 + r * 17, 14, 12, "#5a5f66")
        ic.path(circle(X + W / 2, Y + 142, 20), fill="#050506")
        ic.path(circle(X + W / 2, Y + 141, 19), fill=ic.lin([(0, "#6a6f76"), (1, "#2a2c30")], 0, Y + 122, 0, Y + 160))
        ic.path(circle(X + W / 2, Y + 141, 8), fill="#3a3d42")
        for c, col in enumerate(("#d8352a", "#3fbf5a", "#f2c14a", "#3b8ed8")):
            key(ic, X + 10 + c * 13.5, Y + 176, 11, 8, col)
        for r in range(2):
            key(ic, X + 12, Y + 192 + r * 14, 18, 10, "#5a5f66")
            key(ic, X + W - 30, Y + 192 + r * 14, 18, 10, "#5a5f66")
        ic.path(f"M{X + 8} {Y + 20}V{Y + H - 20}", stroke="#8a8f96", sw=1.2, op=0.6)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 234, 50, 6, 0.55)
    with ic.group(transform="rotate(14 128 128)"):
        d = "M128 14C160 14 168 30 168 60V190C168 224 154 240 128 240C102 240 88 224 88 190V60C88 30 96 14 128 14Z"
        ic.solid(d, ic.lin([(0, "#c9ccd1"), (0.3, "#ffffff"), (0.7, "#e3e6e9"), (1, "#8f949b")], 88, 0, 168, 0), "#3a3d42", 1.4)
        cx, cy = 128, 76
        ic.path(ring(cx, cy, 30, 18), fill=ic.lin([(0, "#7ac0f6"), (1, "#2a6ab8")], 0, cy - 30, 0, cy + 30), extra=' fill-rule="evenodd"')
        for (dx, dy, rot) in ((0, -24, 0), (24, 0, 90), (0, 24, 180), (-24, 0, 270)):
            ic.path(poly([(cx + dx - 4, cy + dy + 2), (cx + dx + 4, cy + dy + 2), (cx + dx, cy + dy - 3)]), fill="#e8f6ff",
                    extra=f' transform="rotate({rot} {cx + dx} {cy + dy})"')
        ic.solid(circle(cx, cy, 15), ic.lin([(0, "#ffffff"), (1, "#c9ccd1")], 0, cy - 15, 0, cy + 15), "#5a5f66", 1)
        for (kx, ky) in ((110, 128), (146, 128), (110, 158), (146, 158)):
            ic.solid(circle(kx, ky, 10), ic.lin([(0, "#f4f5f7"), (1, "#b3b8be")], 0, ky - 10, 0, ky + 10), "#5a5f66", 1)
        ic.path("M101 128h18M146 120v16M138 128h16", stroke="#5a5f66", sw=2, extra=' stroke-linecap="round"')
        ic.path("M104 158h12", stroke="#5a5f66", sw=2, extra=' stroke-linecap="round"')
        ic.path("M100 60C100 36 108 24 124 22", stroke="#fff", sw=3, op=0.9, extra=' stroke-linecap="round"')
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 220, 104, 9, 0.6)
    # chrome nose on the left, a walnut body, cream top deck with four piano keys
    ic.solid(rrect(14, 96, 40, 76, 16), ic.lin([(0, "#ffffff"), (0.4, "#c3c7cc"), (1, "#5a5f66")], 0, 96, 0, 172), "#1d1f22", 1.3)
    ic.path(ellipse(18, 134, 6, 22), fill=ic.rad([(0, "#ffe0a0"), (1, "#c8781e")], 16, 126, 22))
    body = round_poly([(40, 86), (232, 78), (244, 206), (40, 194)], 16)
    ic.solid(body, ic.lin([(0, shade(WALNUT, 0.35)), (0.5, WALNUT), (1, shade(WALNUT, -0.45))], 0, 78, 0, 206), "#1e0f05", 1.4)
    for k in range(8):
        y = 94 + k * 14
        ic.path(f"M46 {y}C110 {y - 6} 170 {y + 6} 236 {y - 4}", stroke=shade(WALNUT, -0.2 if k % 2 else 0.15), sw=0.9)
    ic.solid(round_poly([(60, 92), (222, 86), (226, 142), (60, 148)], 10), ic.lin([(0, "#f4ead2"), (1, "#d8c8a0")], 0, 86, 0, 148), "#3a2a10", 1.2)
    for k in range(4):
        x = 70 + k * 38
        ic.path(rrect(x, 100 - k * 1.4, 32, 40, 6), fill="#3a2a10")
        ic.path(rrect(x + 1, 99 - k * 1.4, 30, 37, 5), fill=ic.lin([(0, "#ffffff"), (1, "#e3d8bc")], 0, 99, 0, 136))
        ic.path(rrect(x + 10, 106 - k * 1.4, 12, 3, 1.5), fill=("#d8352a", "#2a2c30", "#2a2c30", "#2a2c30")[k])
    ic.path("M64 160H226", stroke="#c8a070", sw=1.2, op=0.6)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
