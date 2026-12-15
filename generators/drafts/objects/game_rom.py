"""Game files (cartridge ROMs, WAD, PGN, Kolf courses …): three different objects.
a  Printed page — a pixel-art robot (our own) and a row of coins drawn square by square, a score line; the type on a violet band.
b  Cartridge — a grey plastic game cartridge with a ribbed grip, a bright label sticker and gold edge contacts; the type on it.
c  EPROM chip — a ceramic chip with a quartz window over the die and two rows of legs, the type printed on it.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, f, shade, mix
from . import doc as D
from . import letters as L

TITLES = {"a": "Printed page", "b": "Cartridge", "c": "EPROM chip"}
VIOLET = "#5b46a8"
LABEL = "ROM"
HERO = [  # 10 x 12 pixel hero, our own: a little teal robot (o orange, k dark, t teal, w white, g grey, y yellow)
    "....o.....",
    "....k.....",
    "..kkkkkk..",
    ".kttttttk.",
    ".ktwwtwwtk",
    ".ktwktwktk",
    ".kttoootk.",
    "..kkkkkk..",
    ".gkttttkg.",
    "g.ktyytk.g",
    "..kttttk..",
    "..kk..kk..",
]
PAL = {"o": "#f0903a", "k": "#1e2a33", "t": "#2fb0a0", "w": "#ffffff", "g": "#9aa4ae", "y": "#f8d84a"}


def pixels(ic: Icon, x, y, px, rows=HERO):
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in PAL:
                ic.path(f"M{f(x + i * px)} {f(y + j * px)}h{f(px + 0.2)}v{f(px + 0.2)}h{f(-px - 0.2)}Z", fill=PAL[ch])


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    ic.path("M58 28H158V60H198V184H58Z", fill="#1e2a4a")
    ic.path("M58 164H198V184H58Z", fill="#4a8a2a")
    for k in range(10):
        ic.path(f"M{58 + k * 14} 164h7v7h-7Z", fill="#6ab03a")
    pixels(ic, 74, 70, 7.4)
    for k in range(3):
        x = 154 + k * 14
        ic.path(f"M{x} 112h8v12h-8Z", fill="#f8d84a")
        ic.path(f"M{x + 2} 114h3v8h-3Z", fill="#fff4b0")
    ic.path(rrect(66, 36, 40, 5, 2), fill="#ffffff")
    ic.path(rrect(112, 36, 24, 5, 2), fill="#f8d84a")
    D.foot_label(ic, LABEL, VIOLET, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 238, 92, 7, 0.55)
    grey = ic.lin([(0, "#a8aab0"), (0.4, "#8a8c92"), (1, "#5a5c62")], 36, 0, 220, 0)
    shell = "M44 22H196L212 38V222H44Z"
    ic.solid(shell, grey, "#1e1f22", 1.4)
    ic.path("M46 23.4H195", stroke="#e8e9ec", sw=1.2, op=0.8)
    # ribbed grip at the top
    for k in range(7):
        ic.path(rrect(62 + k * 20, 30, 12, 26, 3), fill=ic.lin([(0, "#6a6c72"), (1, "#b8bac0")], 0, 30, 0, 56))
    # recessed label area and the sticker
    ic.path(rrect(58, 66, 140, 128, 4), fill="#6a6c72")
    ic.solid(rrect(62, 70, 132, 120, 3), ic.lin([(0, "#3a5ad0"), (1, "#1a2a78")], 0, 70, 0, 190), "#0e1440", 0.8)
    # IC2 (2026-11-25, "improve detail and edges"): level sunset stripes (the slanted ones stair-stepped, guide Q5),
    # sparkles instead of 2-unit specks, the type band cap 22 (was 13), an embossed insert arrow under the sticker
    for k, col in enumerate(("#f2a03a", "#e0582e", "#b8304a")):
        ic.path(f"M62 {128 + k * 8}H194V{136 + k * 8}H62Z", fill=col)
    pixels(ic, 92, 80, 5.6)
    for sx, sy, r in ((162, 88, 6), (178, 108, 4.4), (156, 118, 3.6)):
        ic.path(f"M{sx} {sy - r}L{sx + r * 0.3} {sy - r * 0.3}L{sx + r} {sy}L{sx + r * 0.3} {sy + r * 0.3}L{sx} {sy + r}"
                f"L{sx - r * 0.3} {sy + r * 0.3}L{sx - r} {sy}L{sx - r * 0.3} {sy - r * 0.3}Z", fill="#ffffff", op=0.9)
    ic.path("M62 152H194V190H62Z", fill=ic.lin([(0, "#2a2b30"), (1, "#141518")], 0, 152, 0, 190))
    ic.path("M62 153H194", stroke="#f8d84a", sw=2)
    ic.add(L.label(LABEL, 128, 172, 22, "#ffffff", 110, under="#000000"))
    ic.path("M118 200H138L128 212Z", fill="#6e7076")
    ic.path("M120 201H136L128 209Z", fill="#9a9ca2")
    # the edge connector below, gold fingers
    ic.solid("M64 222H192V240H64Z", "#2a6a3a", "#0e2a14", 1)
    for k in range(16):
        ic.path(f"M{68 + k * 7.6:.1f} 224h4.6v14h-4.6Z", fill=ic.lin([(0, "#fbe6a0"), (1, "#b8862a")], 0, 224, 0, 238))
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 104, 8, 0.5)
    # legs on both long sides (drawn first, the body covers their roots)
    for k in range(12):
        x = 40 + k * 16
        for y0, y1 in ((62, 46), (194, 210)):
            ic.solid(f"M{x - 3.4} {y0}V{(y0 + y1) / 2}L{x - 1.6} {y1}H{x + 1.6}L{x + 3.4} {(y0 + y1) / 2}V{y0}Z",
                     ic.lin([(0, "#f4f6f8"), (1, "#8a9098")], x - 4, 0, x + 4, 0), "#2a2e34", 0.7)
    # ceramic body
    ic.solid(rrect(24, 58, 208, 140, 6), ic.lin([(0, "#f4ede0"), (0.5, "#e2d8c4"), (1, "#bcb098")], 0, 58, 0, 198), "#4a4232", 1.3)
    ic.path("M30 60.4H226", stroke="#fff", sw=1.2, op=0.8)
    ic.path("M24 120a8 8 0 0 0 0 16", fill="#8a8068")
    # gold seal ring and the quartz window with the die
    ic.solid(rrect(94, 82, 68, 68, 10), ic.lin([(0, "#fbe6a0"), (1, "#b8862a")], 0, 82, 0, 150), "#5a4010", 1)
    ic.path(rrect(100, 88, 56, 56, 6), fill=ic.lin([(0, "#2a2e3a"), (1, "#121420")], 0, 88, 0, 144))
    ic.solid(rrect(110, 98, 36, 36, 1), ic.lin([(0, "#a8b8c8"), (1, "#5a6a80")], 110, 98, 146, 134), "#1e2430", 0.6)
    for k in range(5):
        ic.path(f"M114 {103 + k * 6.6}H142", stroke="#3a4a60", sw=1.2)
        ic.path(f"M{116 + k * 6} 100V132", stroke="#8a9ab0", sw=0.8)
    for k in range(6):
        ic.path(f"M{104 + k * 9.6:.1f} 90L{112 + k * 6} 98", stroke="#d8c8a0", sw=0.6)
    ic.path("M102 92L128 92L104 128Z", fill="#ffffff", op=0.18)
    # printed type and part number
    ic.add(L.label(LABEL, 196, 104, 15, "#3a3328", 50))
    ic.path(rrect(176, 120, 40, 3.4, 1.7), fill="#6a6250")
    ic.path(rrect(176, 130, 30, 3.4, 1.7), fill="#6a6250")
    ic.path(circle(40, 182, 4), fill="#bcb098")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
