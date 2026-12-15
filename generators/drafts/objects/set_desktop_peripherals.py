"""Settings › Input devices (preferences-desktop-peripherals): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a two-pin plug about to meet its socket.
b  Power strip — a long white strip lying at an angle, four sockets, two black plugs pushed in, a lit red rocker switch.
c  Travel adapter — a white adapter cube with its pins slid out, two loose plug heads for other countries beside it.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Power strip", "c": "Travel adapter"}


def a() -> str:
    return T.tile(Icon(), T.plug_socket)


def b() -> str:
    ic = Icon()
    ic.contact(128, 196, 118, 12, 0.5)
    # the cord trailing off to the left
    ic.path("M44 150C20 160 14 190 34 214", stroke="#1a1a1a", sw=9, extra=' stroke-linecap="round"')
    ic.path("M44 150C20 160 14 190 34 214", stroke="#f2f2ee", sw=6, extra=' stroke-linecap="round"')
    with ic.group(transform="rotate(-18 128 140)"):
        # side of the strip (depth), then the top face
        ic.solid(rrect(20, 128, 220, 46, 14), ic.lin([(0, "#d8d6d0"), (1, "#9a988f")], 0, 128, 0, 174), "#3a3934", 1.4)
        ic.solid(rrect(20, 116, 220, 44, 14), ic.lin([(0, "#ffffff"), (0.7, "#efede6"), (1, "#d6d3ca")], 0, 116, 0, 160), "#3a3934", 1.4)
        ic.path("M34 117.5H226", stroke="#fff", sw=1.4)
        # rocker switch, lit
        ic.solid(rrect(30, 124, 22, 28, 5), "#2a1010", "#000")
        ic.path(rrect(33, 126, 16, 13, 3), fill=ic.lin([(0, "#ff8a7a"), (1, "#d82018")], 0, 126, 0, 139))
        ic.path(rrect(33, 139, 16, 10, 3), fill="#8a1410")
        # four sockets: round wells with two holes; 2 and 4 have plugs
        for k in range(4):
            x = 82 + k * 44
            ic.solid(ellipse(x, 138, 17, 15), ic.rad([(0, "#c8c6c0"), (1, "#e8e6e0")], x - 4, 134, 18), "#5a5952", 1)
            if k in (1, 3):
                continue
            for dx in (-6, 6):
                ic.path(ellipse(x + dx, 138, 2.4, 3.4), fill="#2a2a28")
            ic.path(ellipse(x, 128.5, 3, 1.6), fill="#8a8880")
        # plugs: chunky black bodies with grip ribs and a cable going up and back
        for k in (1, 3):
            x = 82 + k * 44
            ic.path(f"M{x} 112C{x} 90 {x + 10 * (k - 2)} 70 {x + 24} 50", stroke="#000", sw=10, extra=' stroke-linecap="round"')
            ic.path(f"M{x} 112C{x} 90 {x + 10 * (k - 2)} 70 {x + 24} 50", stroke="#2a2c30", sw=7, extra=' stroke-linecap="round"')
            ic.solid(rrect(x - 14, 108, 28, 34, 8), ic.lin([(0, "#4a4d54"), (0.4, "#26282c"), (1, "#0c0d0f")], x - 14, 0, x + 14, 0), "#000", 1.2)
            for j in range(4):
                ic.path(f"M{x - 9} {116 + j * 6}H{x + 9}", stroke="#0a0a0a", sw=1.6)
            ic.path(f"M{x - 10} 110H{x + 8}", stroke="#6a6e76", sw=1.2)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 214, 116, 10, 0.5)
    # the adapter cube in three-quarter view
    top = poly([(66, 74), (148, 60), (190, 82), (108, 98)])
    front = poly([(66, 74), (108, 98), (108, 190), (66, 166)])
    side = poly([(108, 98), (190, 82), (190, 172), (108, 190)])
    ic.solid(side, ic.lin([(0, "#f6f5f0"), (1, "#c8c6bd")], 108, 0, 190, 0), "#3a3934", 1.4)
    ic.solid(front, ic.lin([(0, "#d8d6ce"), (1, "#a8a69c")], 0, 74, 0, 190), "#3a3934", 1.4)
    ic.solid(top, ic.lin([(0, "#ffffff"), (1, "#e6e4dc")], 66, 60, 190, 98), "#3a3934", 1.4)
    # socket face on the side: a universal socket (round + slots) in a grey well
    ic.solid(poly([(122, 112), (176, 102), (176, 156), (122, 168)]), "#dcdad2", "#6a6960", 1)
    for (x, y) in ((138, 128), (160, 124)):
        ic.path(poly([(x - 3, y - 8), (x + 3, y - 9), (x + 3, y + 8), (x - 3, y + 9)]), fill="#2a2a28")
    ic.path(ellipse(149, 146, 4, 4.4), fill="#2a2a28")
    # slider on the front with its lit lamp
    ic.solid(poly([(78, 112), (96, 122), (96, 150), (78, 140)]), "#5a6270", "#1a1c20", 1)
    ic.path(poly([(82, 120), (92, 126), (92, 132), (82, 126)]), fill="#3a7ad8")
    ic.path(circle(86, 160, 3.4), fill="#40d860")
    # pins slid out from the bottom (two flat pins)
    for x, y in ((128, 186), (166, 179)):
        ic.solid(poly([(x - 4, y), (x + 4, y - 1.5), (x + 4, y + 28), (x - 4, y + 29.5)]), ic.lin([(0, "#f0f0f0"), (0.5, "#a8adb4"), (1, "#5a5f66")], x - 4, 0, x + 4, 0), "#2a2c30", 1)
    # loose plug head 1 (three square pins), lying left front
    ic.solid(rrect(14, 176, 50, 30, 7), ic.lin([(0, "#3a3d44"), (1, "#121316")], 0, 176, 0, 206), "#000", 1.2)
    for x, y, w, h in ((22, 160, 8, 18), (48, 160, 8, 18), (34, 150, 8, 28)):
        ic.solid(rrect(x, y, w, h, 1.5), ic.lin([(0, "#f0f0f0"), (1, "#7a7f86")], x, 0, x + w, 0), "#2a2c30", 1)
    ic.path("M18 178H60", stroke="#6a6e76", sw=1.2)
    # loose plug head 2 (two round pins), lying right front
    ic.solid(rrect(198, 168, 44, 40, 14), ic.lin([(0, "#3a3d44"), (1, "#121316")], 0, 168, 0, 208), "#000", 1.2)
    for x in (210, 230):
        ic.solid(rrect(x - 4, 140, 8, 30, 4), ic.lin([(0, "#f0f0f0"), (1, "#7a7f86")], x - 4, 0, x + 4, 0), "#2a2c30", 1)
    ic.path("M204 170H236", stroke="#6a6e76", sw=1.2)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
