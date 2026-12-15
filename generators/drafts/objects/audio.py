"""Audio files (MP3, FLAC, OGG, WAV …) — Mountain Lion file type, redrawn in round AC (IC2, 2026-11-25): three objects.
a  Printed page — sheet music: two staves in 4/4, beamed and single notes; the type on a pink band.
b  Music-box movement — a brass pinned cylinder over a steel comb on a walnut base, the type on a brass plate.
c  Wax cylinder — a phonograph's brown wax cylinder lifted half out of its tall cardboard tube, the type on the tube's label.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse
from . import doc as D
from . import letters as L
from . import kit2

TITLES = {"a": "Printed page", "b": "Music-box movement", "c": "Wax cylinder"}
PINK = "#e2557b"
LABEL = "MP3"


def note(ic: Icon, x, y, ink, stem=24):
    """A filled note head (an ellipse turned -20°, clearly) and its plumb stem on the right."""
    ic.path(ellipse(x, y, 5.6, 4), fill=ink, extra=f' transform="rotate(-20 {f(x)} {f(y)})"')
    ic.path(rrect(x + 4.2, y - stem, 2.4, stem, 0), fill=ink)


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    ink = "#2a2a33"
    ic.path(rrect(58, 28, 70, 8, 2), fill=ink)
    for s, y0 in enumerate((76, 134)):
        for k in range(5):
            kit2.level_line(ic, 56, y0 + k * 8, 200, y0 + k * 8, "#6a6a74", 1.2)
        if s == 0:
            ic.add(L.paths("4", 66, y0 + 8, 13, ink))
            ic.add(L.paths("4", 66, y0 + 24, 13, ink))
        xs = (84, 102, 124, 142, 164, 182) if s == 0 else (66, 86, 104, 128, 150, 172)
        ys = (24, 20, 28, 16, 12, 20) if s == 0 else (20, 28, 12, 24, 16, 28)
        for i, (x, dy) in enumerate(zip(xs, ys)):
            note(ic, x, y0 + dy, ink)
        # beams joining pairs (level, 4 tall)
        for i in (0, 2, 4):
            x0, x1 = xs[i] + 4.2, xs[i + 1] + 6.6
            top = min(y0 + ys[i], y0 + ys[i + 1]) - 24
            ic.path(rrect(x0, top, x1 - x0, 4, 0), fill=ink)
            # the stems reach the beam
            for j in (i, i + 1):
                ic.path(rrect(xs[j] + 4.2, top, 2.4, y0 + ys[j] - top, 0), fill=ink)
        ic.path(rrect(198, y0, 2.4, 32, 0), fill=ink)                         # bar line
    D.foot_label(ic, LABEL, PINK, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 226, 108, 7, 0.5)
    brass = lambda y0, y1: ic.lin([(0, "#fff0b8"), (0.35, "#e0b04a"), (0.7, "#a87a28"), (1, "#5a3a08")], 0, y0, 0, y1)
    # walnut base and the plate
    ic.solid(rrect(14, 176, 228, 44, 4), ic.lin([(0, "#8a5a32"), (0.5, "#5a3418"), (1, "#3a200c")], 0, 176, 0, 220), "#1a0c04", 1.2)
    ic.path("M18 178H238", stroke="#c89a6a", sw=1.6, op=0.7)
    D.plate(ic, 128, 198, 96, 32, LABEL, metal=("#fbe6a8", "#d6ac4a", "#8a6420"), ink="#3a2808", rim="#4a3208")
    # the bedplate the parts stand on
    ic.solid(rrect(26, 158, 204, 18, 2), ic.lin([(0, "#e8ebee"), (1, "#7a8088")], 0, 158, 0, 176), "#1d1f22", 1.1)
    # bearing posts and the pinned cylinder between them
    for x in (34, 206):
        ic.solid(rrect(x, 76, 16, 84, 3), ic.lin([(0, "#fff0b8"), (0.5, "#c8962e"), (1, "#6a4810")], x, 0, x + 16, 0), "#4a3208", 1.1)
        ic.solid(circle(x + 8, 102, 4.5), ic.lin([(0, "#f4f6f8"), (1, "#5a6068")], x + 4, 98, x + 12, 106), "#1d1f22", 0.9)
    ic.solid(rrect(50, 78, 156, 48, 6), brass(78, 126), "#4a3208", 1.2)
    ic.path("M54 82H202", stroke="#fff8d8", sw=2, op=0.7)
    seed = 11
    for c in range(18):
        for r in range(4):
            seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
            if seed % 3 == 0:
                continue
            x, y = 58 + c * 8.4, 88 + r * 9 + (seed % 4)
            ic.path(circle(x, y, 1.6), fill="#3a2808")
            ic.path(circle(x - 0.5, y - 0.6, 0.9), fill="#fff4c8")
    # the steel comb: teeth rising to the cylinder, longest on the left (the bass)
    ic.solid(rrect(52, 140, 152, 20, 2), ic.lin([(0, "#f4f6f8"), (0.5, "#b8bec6"), (1, "#5a6068")], 0, 140, 0, 160), "#1d1f22", 1.1)
    for i in range(18):
        x = 56 + i * 8.2
        top = 124 + i * 0.5
        ic.path(rrect(x, top, 5.2, 141 - top, 1), fill=ic.lin([(0, "#ffffff"), (1, "#8a9098")], x, 0, x + 5.2, 0))
    for x in (70, 128, 186):
        ic.solid(circle(x, 150, 3.6), "#5a6068", "#1d1f22", 0.8)
    return ic.svg()


def c() -> str:
    ic = Icon()
    cx = 128
    ic.contact(cx, 226, 74, 7, 0.55)
    # the wax cylinder standing out of the tube (behind the tube's front rim): grooved brown wax, hollow core
    wx, wtop, wbot = 48, 46, 112
    tx, ttop, tbot = 62, 104, 214
    ic.path(ellipse(cx, ttop, tx, 14), fill="#2a160a", stroke="#1a0c04", sw=2.4)          # the tube's open mouth, inside
    ic.solid(f"M{cx - wx} {wtop}V{wbot}H{cx + wx}V{wtop}Z",
             ic.lin([(0, "#1a0e08"), (0.28, "#5a3a22"), (0.4, "#9a7a5a"), (0.55, "#3a2414"), (1, "#0a0604")], cx - wx, 0, cx + wx, 0),
             "#140a04", 1.2)
    for k in range(1, 10):
        ic.path(f"M{cx - wx + 1} {wtop + 4 + k * 6.6:.1f}H{cx + wx - 1}", stroke="#000000", sw=1.2, op=0.35)
    ic.path(ellipse(cx, wtop, wx, 12), fill=ic.lin([(0, "#8a6a4a"), (1, "#3a2414")], 0, wtop - 12, 0, wtop + 12), stroke="#140a04", sw=2.4)
    ic.path(ellipse(cx, wtop + 1, 30, 7), fill="#1a0c04")
    # the tube: cardboard cylinder with an open top rim, a paper label with the type
    card = ic.lin([(0, "#4a2a14"), (0.25, "#a86a3a"), (0.5, "#c8884e"), (0.8, "#7a4a24"), (1, "#3a2010")], cx - tx, 0, cx + tx, 0)
    ic.solid(f"M{cx - tx} {ttop}V{tbot}A{tx} 14 0 0 0 {cx + tx} {tbot}V{ttop}A{tx} 14 0 0 1 {cx - tx} {ttop}Z", card, "#1a0c04", 1.2)
    ic.path(f"M{cx - tx} {ttop}A{tx} 14 0 0 0 {cx + tx} {ttop}", stroke="#e8b07a", sw=2.4, op=0.7)
    ic.path(f"M{cx - tx + 1.2} {ttop + 28}H{cx + tx - 1.2}V{ttop + 80}A{tx} 14 0 0 1 {cx - tx + 1.2} {ttop + 80}Z",
            fill=ic.lin([(0, "#c8c0ae"), (0.3, "#fffaf0"), (0.6, "#f4ecd8"), (1, "#a8a08a")], cx - tx, 0, cx + tx, 0))
    ic.path(f"M{cx - tx + 1.2} {ttop + 28}H{cx + tx - 1.2}V{ttop + 34}H{cx - tx + 1.2}Z", fill=PINK)
    ic.add(L.label(LABEL, cx, ttop + 58, 28, shade(PINK, -0.35), 100))
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
