"""Source code and data files (PY, JS, JSON, C, XML …): three different objects.
a  Printed page — a listing with a line-number gutter and indented, syntax-coloured code; the type on a slate band.
b  Punched card — a pair of manila program cards with their printed columns and rectangular holes, the type printed at the top.
c  Flowchart stencil — a green plastic flowchart template over paper, its shape cut-outs showing the page; the type on it.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse
from . import doc as D
from . import letters as L

TITLES = {"a": "Printed listing", "b": "Punched card", "c": "Flowchart stencil"}
SLATE = "#46586e"
LABEL = "PY"
SYNTAX = ("#b0303a", "#2d6ed2", "#2f8a4c", "#8a4fc8", "#c87a1a")


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    ic.path("M58 28H76V184H58Z", fill="#eef0f3")
    ic.path("M76 28V184", stroke="#c8ccd2", sw=1)
    indent = (0, 1, 2, 2, 3, 3, 2, 1, 1, 2, 2, 1, 0, 0, 1, 1, 0)
    widths = (52, 40, 62, 30, 44, 56, 28, 46, 38, 60, 34, 30, 20, 48, 54, 26, 18)
    for i, (ind, w) in enumerate(zip(indent, widths)):
        y = 32 + i * 9
        if y > 180:
            break
        ic.path(rrect(62, y, 8 if i >= 9 else 5, 3, 1), fill="#9aa0a8")
        x = 82 + ind * 9
        kw = 12 + (i % 3) * 4
        avail = (164 if y < 64 else 194) - x          # the text stops short of the turned corner
        w = min(w, (avail - kw - 6) / 0.75)
        # keyword, then name, then the rest of the line: three colours per line
        ic.path(rrect(x, y, kw, 3.4, 1.7), fill=SYNTAX[i % 5])
        ic.path(rrect(x + kw + 3, y, w * 0.45, 3.4, 1.7), fill="#2a2a33")
        if w > 30:
            ic.path(rrect(x + kw + 6 + w * 0.45, y, w * 0.3, 3.4, 1.7), fill=SYNTAX[(i + 2) % 5])
    D.foot_label(ic, LABEL, SLATE, box)
    return ic.svg()


def card(ic: Icon, x, y, w, h, holes_seed, label=None):
    shape = poly([(x + 14, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y + 14)])
    ic.solid(shape, ic.lin([(0, "#f8ecc4"), (1, "#e6d29a")], 0, y, 0, y + h), "#6a5420", 1)
    ic.path(rrect(x + 15, y + 1, w - 16, 2.4, 1.2), fill="#fff", op=0.5)   # XI2: a band, so it stays clean when the card turns
    # printed column digits (tiny marks in rows) and a header strip
    ic.path(f"M{x + 6} {y + 22}H{x + w - 6}", stroke="#b08a3a", sw=0.8)
    for r in range(8):
        yy = y + 28 + r * ((h - 34) / 8)
        for k in range(30):
            xx = x + 8 + k * ((w - 16) / 30)
            ic.path(f"M{f(xx)} {f(yy)}h1.6v2.2h-1.6Z", fill="#c8a85a")
    # the punched holes: one or two per column
    for k in range(30):
        xx = x + 7.6 + k * ((w - 16) / 30)
        for r in {(k * holes_seed) % 8, (k * 3 + holes_seed) % 8} if k % 3 else {(k + holes_seed) % 8}:
            yy = y + 26.6 + r * ((h - 34) / 8)
            ic.path(f"M{f(xx)} {f(yy)}h3.2v5.4h-3.2Z", fill="#1e1a12")
    if label:
        ic.add(L.label(label, x + 40, y + 12, 11, "#5a3a10", 50))
        ic.path(rrect(x + 72, y + 9.5, 60, 4, 2), fill="#a8823a")


def b() -> str:
    ic = Icon()
    ic.contact(128, 206, 110, 9, 0.5)
    with ic.group(transform="rotate(16 128 128)"):      # XI2: back card clearly turned, front card straight (Q5; were 8/-6)
        card(ic, 22, 70, 210, 104, 5)
    with ic.group():
        card(ic, 20, 78, 214, 108, 3, LABEL)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 230, 104, 8, 0.5)
    ic.solid(rrect(30, 40, 196, 188, 1.5), ic.lin([(0, "#ffffff"), (1, "#ecebe6")], 0, 40, 0, 228), D.RIM, 0.9)
    # pencilled flowchart on the paper (visible through the cut-outs and the plastic)
    ic.path("M76 76V100M76 124V146", stroke="#6a6a72", sw=1.2)
    with ic.group(transform="rotate(-16 128 128)"):   # XI2: clearly tilted (Q5), was -8
        holes = [
            rrect(46, 54, 56, 24, 12),                                      # terminator
            rrect(48, 98, 52, 28, 1),                                       # process
            poly([(74, 140), (104, 160), (74, 180), (44, 160)]),            # decision
            poly([(124, 54), (176, 54), (166, 78), (114, 78)]),             # input / output
            circle(146, 112, 16),                                           # connector
            "M126 140H176V168C166 162 150 176 126 168Z",                    # document
        ]
        outer = rrect(26, 34, 196, 168, 12)
        ic.path(outer + " " + " ".join(holes), fill="#2f9a6a", op=0.55, extra=' fill-rule="evenodd"')
        ic.path(outer + " " + " ".join(holes), fill="none", stroke="#0e4a30", sw=1.4, extra=' stroke-linejoin="round"')
        ic.path(rrect(38, 35.2, 172, 2.4, 1.2), fill="#c8f8e0", op=0.6)   # XI2: band (Q4)
        for k in range(24):
            ic.path(f"M{34 + k * 8} 202v-{5 if k % 2 else 9}", stroke="#0e4a30", sw=1)
        ic.add(L.label(LABEL, 186, 140, 22, "#ffffff", 50, under="#0e4a30"))
        ic.path(rrect(166, 172, 42, 3, 1.5), fill="#e8fff4", op=0.9)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
