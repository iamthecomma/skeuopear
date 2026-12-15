"""Formulas and geometry files (ODF formula, MathML, Kig, KmPlot …): three different objects.
a  Printed page — an integral, a fraction under a root, and the curve it describes plotted on axes; the type on a teal band.
b  Slide rule — a boxwood slide rule with its scales and a glass cursor with a red hairline, the type engraved at its end.
c  Teaching solids — a wooden cube, cone and sphere standing on a board, the type on a brass plate.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse
from . import doc as D
from . import letters as L

TITLES = {"a": "Printed page", "b": "Slide rule", "c": "Teaching solids"}
TEAL = "#2a8a8a"
LABEL = "ODF"


def integral(ic: Icon, x, y, h, fill):
    """An integral sign as a filled outline: a long S with ball terminals."""
    s = h / 100
    d = (f"M{f(x + 30 * s)} {f(y + 4 * s)}C{f(x + 40 * s)} {f(y - 2 * s)} {f(x + 50 * s)} {f(y + 6 * s)} {f(x + 46 * s)} {f(y + 12 * s)}"
         f"C{f(x + 42 * s)} {f(y + 8 * s)} {f(x + 36 * s)} {f(y + 6 * s)} {f(x + 32 * s)} {f(y + 14 * s)}"
         f"C{f(x + 26 * s)} {f(y + 30 * s)} {f(x + 26 * s)} {f(y + 70 * s)} {f(x + 18 * s)} {f(y + 88 * s)}"
         f"C{f(x + 12 * s)} {f(y + 102 * s)} {f(x + 0 * s)} {f(y + 98 * s)} {f(x + 2 * s)} {f(y + 90 * s)}"
         f"C{f(x + 6 * s)} {f(y + 92 * s)} {f(x + 12 * s)} {f(y + 94 * s)} {f(x + 14 * s)} {f(y + 86 * s)}"
         f"C{f(x + 20 * s)} {f(y + 66 * s)} {f(x + 20 * s)} {f(y + 30 * s)} {f(x + 28 * s)} {f(y + 8 * s)}Z")
    ic.path(d, fill=fill)
    ic.path(circle(x + 43 * s, y + 9 * s, 4.6 * s), fill=fill)
    ic.path(circle(x + 5 * s, y + 92 * s, 4.6 * s), fill=fill)


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    ink = "#25262c"
    with ic.group(transform="translate(0 20)"):
        integral(ic, 60, 36, 56, ink)
        ic.add(L.paths("F", 98, 64, 18, ink))
        ic.add(L.paths("X", 114, 64, 18, TEAL))
        ic.add(L.paths("2", 125, 52, 9, TEAL))
        ic.path("M136 62h10v3h-10ZM136 68h10v3h-10Z", fill=ink)          # equals sign
        # a root over a fraction
        ic.path("M150 66L156 62L162 80L170 40H198V43.6H172.6L162.6 86H160.4L153.6 66.8L151.6 68Z", fill=ink)
        ic.add(L.paths("A", 184, 52, 12, ink))
        ic.path("M174 62H198V64.6H174Z", fill=ink)
        ic.add(L.paths("B", 184, 74, 12, ink))
    # axes and the plotted curve
    ox, oy = 64, 166
    ic.path(f"M{ox} 124V188M{ox - 4} {oy}H196", stroke="#55555f", sw=1.4)
    for k in range(1, 9):
        ic.path(f"M{ox + k * 15} {oy - 2}v4", stroke="#55555f", sw=1)
    pts = " ".join(f"L{f(ox + t)} {f(oy - 26 * math.sin(t / 19) * math.exp(-t / 160))}" for t in range(0, 130, 3))
    ic.path(f"M{ox} {oy}{pts}", stroke=TEAL, sw=2.6, extra=' stroke-linejoin="round" stroke-linecap="round"')
    ic.path(f"M{ox} {oy}{pts}V{oy}Z", fill=TEAL, op=0.14)
    D.foot_label(ic, LABEL, TEAL, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 214, 108, 9, 0.5)
    with ic.group(transform="rotate(-24 128 128)"):
        wood = ic.lin([(0, "#fff4d6"), (0.5, "#f0dca8"), (1, "#c8a868")], 0, 96, 0, 160)
        # stock (top and bottom rails) and the slide between them
        ic.solid(rrect(4, 96, 248, 64, 4), wood, "#5a4418", 1.3)
        ic.path(rrect(8, 96, 240, 2.8, 1.4), fill="#fff", op=0.6)   # XI2: band, not a hairline (Q4)
        ic.solid("M4 116H252V140H4Z", ic.lin([(0, "#fffaf0"), (1, "#e8d8b0")], 0, 116, 0, 140), "#5a4418", 0.9)
        # scales: long and short ticks in repeating decades (log spacing)
        for row, (y, up) in enumerate(((112, True), (120, False), (136, True), (144, False))):
            for k in range(1, 60):
                x = 24 + 210 * math.log10(1 + k * 9 / 60)
                big = k % 6 == 0
                hh = 6 if big else 3
                yy = y - hh if up else y
                ic.path(f"M{f(x - 0.45)} {f(yy)}h0.9v{hh}h-0.9Z", fill="#2a2a2e")
        # the type engraved at the left end of the stock
        ic.add(L.label(LABEL, 30, 150, 10, "#7a2a10", 40))
        # the cursor: a clear window with metal ends, a red hairline down its middle
        ic.solid(rrect(132, 88, 30, 80, 3), "#dfeef8", "#3a4048", 1)
        ic.path(rrect(132, 88, 30, 80, 3), fill="#ffffff", op=0.25)
        ic.solid("M128 84H166V94H128Z", ic.lin([(0, "#eef0f2"), (1, "#7a8088")], 0, 84, 0, 94), "#2a2e34", 0.9)
        ic.solid("M128 162H166V172H128Z", ic.lin([(0, "#eef0f2"), (1, "#7a8088")], 0, 162, 0, 172), "#2a2e34", 0.9)
        ic.path("M146.4 94H147.6V162H146.4Z", fill="#d0201a")
        ic.path("M134 96L142 96L136 160H134Z", fill="#ffffff", op=0.45)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 220, 114, 9, 0.5)
    # the board
    ic.solid("M10 196L40 156H246L218 196Z", ic.lin([(0, "#c8935a"), (1, "#9a6532")], 0, 156, 0, 196), "#3a1e08", 1.2)
    ic.solid("M10 196H218V206H10Z", ic.lin([(0, "#8a5428"), (1, "#5a3214")], 0, 196, 0, 206), "#3a1e08", 1.2)
    ic.solid("M218 196L246 156V166L218 206Z", "#6a3c18", "#3a1e08", 1)
    for k in range(5):
        y = 162 + k * 7.5
        ic.path(f"M{f(36 - k * 5)} {f(y)}Q130 {f(y - 3)} {f(240 - k * 5)} {f(y + 1)}", stroke="#8a5428", sw=0.8, op=0.6)
    # cube (maple)
    cx, cy, s = 56, 182, 44
    ic.solid(poly([(cx, cy), (cx + s, cy), (cx + s, cy - s), (cx, cy - s)]), ic.lin([(0, "#f4d8a8"), (1, "#d8b07a")], cx, 0, cx + s, 0), "#4a2a0a", 1)
    ic.solid(poly([(cx, cy - s), (cx + 18, cy - s - 14), (cx + s + 18, cy - s - 14), (cx + s, cy - s)]), "#fbe8c4", "#4a2a0a", 1)
    ic.solid(poly([(cx + s, cy), (cx + s + 18, cy - 14), (cx + s + 18, cy - s - 14), (cx + s, cy - s)]),
             ic.lin([(0, "#c89a62"), (1, "#a87a44")], cx + s, 0, cx + s + 18, 0), "#4a2a0a", 1)
    # cone (painted red)
    ic.path(ellipse(146, 186, 28, 8), fill="#5a1008")
    ic.solid("M146 70L174 186A28 8 0 0 1 118 186Z", ic.lin([(0, "#8a1a10"), (0.35, "#e8584a"), (0.6, "#c03024"), (1, "#5a0a04")], 118, 0, 174, 0),
             "#2a0402", 1)
    ic.path("M144 78L126 180", stroke="#ffb8a8", sw=1.4, op=0.5)
    # sphere (painted blue)
    ic.path(ellipse(208, 172, 22, 5), fill="#000", op=0.3)
    ic.solid(circle(206, 146, 26), ic.rad([(0, "#bfe0ff"), (0.35, "#4a90e0"), (1, "#123a78")], 196, 134, 34, fx=196, fy=132), "#081a3a", 1)
    D.plate(ic, 116, 226, 84, 22, LABEL, metal=("#fbe6a8", "#d6ac4a", "#8a6420"), ink="#3a2808", rim="#4a3208")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
