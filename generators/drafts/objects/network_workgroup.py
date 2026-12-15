"""Network workgroup (network-workgroup, the machines on your local network; round AC IC1, 2026-11-25). The user: "be creative".
a  Network switch — a slim grey switch seen from above-front, its port lamps lit, three coloured cables plugged in and
   running off to the machines around you.
b  Meeting table — a round walnut table with three leather chairs drawn up to it, a notepad and two laptops open on it:
   a group working together.
c  Bee skep — a coiled-straw beehive on its board, bees coming and going: a colony that works as one.
"""
from __future__ import annotations
import math

from .kit import Icon, circle, f, mix, poly, rrect, shade
from . import kit2, placekit as K

TITLES = {"a": "Network switch", "b": "Meeting table", "c": "Bee skep"}
WOOD = [(0, "#f0c890"), (0.5, "#b47a40"), (1, "#5a300e")]


def d(p) -> str:
    return K.to_d(p, 50, 50, 100)


def a() -> str:
    ic = Icon()
    x0, x1, yt, yb, dep = 22, 234, 84, 130, 34
    ic.contact(128, 136, 112, 8, 0.6)
    rim = "#121417"
    ic.solid(poly([(x0, yt), (x1, yt), (x1 - 14, yt - dep * 0.55), (x0 + 14, yt - dep * 0.55)]),
             ic.lin([(0, "#e4e8ec"), (1, "#a9b0b8")], 0, yt - dep, 0, yt), rim, 1.2)
    ic.solid(rrect(x0, yt, x1 - x0, yb - yt, 3), ic.lin([(0, "#9aa1a9"), (1, "#4a5058")], 0, yt, 0, yb), rim, 1.3)
    kit2.level_line(ic, x0 + 4, yt + 2, x1 - 4, yt + 2, "#f4f6f8", 1.0, op=0.8)
    # eight ports with a lamp over each
    plugged = {1: ("#e8c22a", "C{x} 170 40 196 14 236"), 4: ("#2a72d0", "C{x} 178 132 206 128 250"),
               6: ("#d8402a", "C{x} 172 214 192 244 228")}
    for k in range(8):
        px = x0 + 18 + k * 24
        ic.path(rrect(px - 2, yt + 10, 6, 4, 1.5), fill=("#4ade6a" if k in plugged else "#f0b030" if k == 0 else "#2e3238"))
        ic.solid(rrect(px - 6, yt + 18, 18, 16, 1.5), "#141618", rim, 0.6)
        for j in range(4):
            ic.path(rrect(px - 3 + j * 3.6, yt + 20, 1.6, 4, 0.5), fill="#c8a040")
    # three cables: plugged into the front, they drop out of their boots and run off towards the machines around you
    for k, (col, tail) in plugged.items():
        px = x0 + 18 + k * 24 + 3
        kit2.rod(ic, f"M{px} {yt + 34}" + tail.format(x=px), core=8, rim=1.6, dark=shade(col, -0.7), body=col, light=shade(col, 0.55))
        ic.solid(rrect(px - 11, yt + 12, 22, 28, 3), ic.lin([(0, shade(col, 0.4)), (1, shade(col, -0.35))], 0, yt + 12, 0, yt + 40),
                 shade(col, -0.7), 1)
        ic.path(rrect(px - 7, yt + 15, 14, 3, 1.5), fill=shade(col, 0.65), op=0.85)
    return ic.svg()


def b() -> str:
    ic = Icon()
    cx, cy, rx, ry = 128, 152, 96, 36
    ic.contact(cx, 224, 70, 7, 0.55)
    leather = lambda x0, x1: ic.lin([(0, "#e0604a"), (0.5, "#a8281c"), (1, "#5a0e08")], x0, 0, x1, 0)
    # three chairs behind the table: backs rise above the far edge
    for x, w in ((66, 50), (128, 54), (190, 50)):
        ic.solid(rrect(x - w / 2, 66, w, 74, 14), leather(x - w / 2, x + w / 2), "#2a0604", 1.2)
        ic.path(rrect(x - w / 2 + 6, 72, w - 12, 8, 4), fill="#f08a70", op=0.55)
        for j in range(3):
            ic.path(circle(x - 12 + j * 12, 92, 2.6), fill="#3a0a06")
    # pedestal and foot
    ic.solid(rrect(cx - 10, cy + 20, 20, 44, 4), ic.lin(WOOD, cx - 10, 0, cx + 10, 0), "#2a1404", 1.1)
    ic.solid(K.to_d(K.disc(50, 50, 50, 18), cx, 216, 90), ic.lin(WOOD, cx - 45, 0, cx + 45, 0), "#2a1404", 1.1)
    # the table: edge band ≥ 8, then the top
    edge = K.U(K.disc(cx, cy, rx, ry), K.disc(cx, cy + 10, rx, ry))
    ic.solid(d(edge), ic.lin([(0, "#c88a4a"), (0.5, "#8a5222"), (1, "#4a2408")], cx - rx, 0, cx + rx, 0), "#2a1404", 1.3)
    ic.path(d(K.disc(cx, cy, rx, ry)), fill=ic.rad([(0, "#e8b47a"), (0.7, "#b47a40"), (1, "#8a5222")], cx - 20, cy - 10, rx * 1.1,
                                                    sy=ry / rx))
    # on the table: a yellow pad and two open laptops
    ic.solid(poly([(108, 150), (140, 146), (148, 162), (114, 166)]), "#f6e39a", "#6a5a1a", 0.8)
    for lx, flip in ((70, 1), (186, -1)):
        ic.solid(poly([(lx - 20, 154), (lx + 20, 154), (lx + 24, 166), (lx - 24, 166)]), ic.lin([(0, "#e6eaee"), (1, "#9aa1a9")], 0, 154, 0, 166),
                 "#1a1d21", 0.9)
        ic.solid(poly([(lx - 20, 154), (lx + 20, 154), (lx + 18, 128), (lx - 18, 128)]), ic.lin([(0, "#3e434a"), (1, "#1a1d21")], 0, 128, 0, 154),
                 "#0b0c0e", 0.9)
        ic.path(poly([(lx - 16, 151), (lx + 16, 151), (lx + 14.5, 131), (lx - 14.5, 131)]), fill=ic.lin([(0, "#7ab8f0"), (1, "#2f6fd0")], 0, 131, 0, 151))
    return ic.svg()


def c() -> str:
    ic = Icon()
    cx = 120
    ic.contact(cx, 222, 100, 8, 0.6)
    straw = lambda y0, y1: ic.lin([(0, "#fbe6a8"), (0.5, "#d8a850"), (1, "#8a5e1c")], 0, y0, 0, y1)
    ic.solid(rrect(20, 204, 200, 16, 3), ic.lin(WOOD, 0, 204, 0, 220), "#2a1404", 1.2)
    kit2.level_line(ic, 24, 206, 216, 206, "#ffe0b0", 1.0, op=0.8)
    # coils of straw: level bands narrowing towards the top, each its own rim, lit on top
    bands = 8
    for k in range(bands):
        t = k / bands
        y = 204 - (k + 1) * 19
        w = 86 * math.cos(t * math.pi / 2.25) + 10
        ic.solid(rrect(cx - w, y, 2 * w, 21, 10), straw(y, y + 21), "#4a2e08", 1.1)
        kit2.level_line(ic, cx - w + 8, y + 3, cx + w - 8, y + 3, "#fff2c8", 1.0, op=0.7)
        for j in range(int(w // 9)):                       # the binding stitches round each coil
            sx = cx - w + 12 + j * 18
            if sx < cx + w - 10:
                ic.path(rrect(sx, y + 6, 3, 10, 1.5), fill="#8a5e1c")
    # entrance
    ic.path("M104 204V194Q104 184 120 184Q136 184 136 194V204Z", fill="#1a1004")
    # three bees (striped bodies, glassy wings), level
    for bx, by, s in ((190, 88, 1.0), (204, 140, 0.85), (60, 60, 0.8)):
        ic.path(K.to_d(K.disc(50, 50, 30, 16), bx - 4 * s, by - 9 * s, 26 * s), fill="#ffffff", op=0.75)
        ic.path(K.to_d(K.disc(50, 50, 30, 16), bx + 5 * s, by - 10 * s, 26 * s), fill="#e8f4ff", op=0.75)
        body = K.disc(50, 50, 44, 26)
        ic.solid(K.to_d(body, bx, by, 26 * s), "#f0b818", "#1a1004", 0.9)
        for j in (-1, 1):
            ic.path(K.to_d(K.D(body, K.rect(0, 0, 44 + j * 14, 100), K.rect(52 + j * 14, 0, 100, 100)), bx, by, 26 * s), fill="#1a1004")
        ic.path(circle(bx - 11 * s, by, 4 * s), fill="#1a1004")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
