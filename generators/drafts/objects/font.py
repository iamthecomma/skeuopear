"""Fonts (OTF, TTF) — Mountain Lion file type, redrawn in round AC (IC2, 2026-11-25): three objects.
a  Printed page — a type specimen: a big A and a, the alphabet set under them, a row of weights; the type on a slate band.
b  Transfer sheet — a dry-transfer lettering sheet on its blue backing card, rows of black capitals with a few already
   rubbed off, a burnishing stick lying across it; the type in the sheet's header.
c  Neon sign — a pink glass-tube "Aa" glowing on a smoked backboard held off the wall by chrome standoffs, the type on a
   small plate.
d  Lettering stencil — the stencil planned first: a brass plate with a stencilled "Aa" cut through it, slate-blue paint showing through onto the paper under it, the type stamped in its corner (XI2).
"""
from __future__ import annotations
import re

from PySide6.QtCore import Qt
from .kit import Icon, rrect, poly, circle, f, shade, mix
from . import doc as D
from . import letters as L
from . import kit2
from . import placekit as PK

TITLES = {"a": "Printed page", "b": "Transfer sheet", "c": "Neon sign", "d": "Lettering stencil"}
SLATE = "#6b7a8f"
LABEL = "OTF"


def small_a():
    """A single-storey lowercase a (100-box): a round bowl and a stem on its right, one filled outline."""
    return PK.U(PK.D(PK.disc(42, 62, 30), PK.disc(42, 62, 17)), PK.rect(62, 30, 14, 62, 3))


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    ink = "#2a2a33"
    ic.add(L.paths("A", 92, 104, 72, ink))
    ic.path(PK.to_d(small_a(), 150, 112, 58), fill=ink, extra=' fill-rule="nonzero"')
    for row, text in enumerate(("ABCDEFGHIJ", "KLMNPRSTUV")):
        ic.add(L.paths(text, 128, 154 + row * 15, 10, "#4a4a55", 136))
    for i, w in enumerate((1.6, 2.6, 3.6, 5)):
        ic.path(rrect(60 + i * 36, 180, 28, w, w / 2), fill="#6a6a74")
    D.foot_label(ic, LABEL, SLATE, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(122, 226, 100, 7, 0.5)
    # backing card and the carrier sheet over it
    ic.solid(rrect(26, 26, 192, 196, 4), ic.lin([(0, "#5a8ad8"), (1, "#2a5aa8")], 26, 26, 218, 222), "#10244a", 1.2)
    ic.path(rrect(32, 32, 180, 184, 3), fill=ic.lin([(0, "#e8f0fa"), (1, "#c4d4ea")], 0, 32, 0, 216))
    ic.path("M34 34H210", stroke="#ffffff", sw=1.6, op=0.8)
    # header with the type
    ic.path(rrect(32, 32, 180, 36, 3), fill=ic.lin([(0, shade(SLATE, 0.1)), (1, shade(SLATE, -0.3))], 0, 32, 0, 68))
    ic.add(L.label(LABEL, 122, 50, 24, "#ffffff", 120, under=shade(SLATE, -0.5)))
    # rows of capitals; the rubbed-off ones leave a pale ghost on the carrier
    rows = ("ABCDE", "FGHIJ", "KLMNP", "RSTUV")
    gone = {(0, 1), (1, 3), (2, 0), (2, 4), (3, 2)}
    for r, text in enumerate(rows):
        for k, ch in enumerate(text):
            x, y = 54 + k * 34, 90 + r * 34
            ic.add(L.paths(ch, x, y, 24, "#b4c4dc" if (r, k) in gone else "#16181c"))
    # the burnisher lying across the lower right (clearly tilted): a turned wooden stick with a steel ball tip
    kit2.rod(ic, "M238 132L150 214", core=14, rim=1.6, dark="#2a1608", body="#c8884a", light="#f0c890")
    ic.solid(circle(146, 218, 8), ic.rad([(0, "#ffffff"), (0.5, "#b8bec6"), (1, "#5a6068")], 143, 215, 10), "#1d1f22", 1.1)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 222, 104, 6, 0.45)
    ic.solid(rrect(18, 36, 220, 172, 12), ic.lin([(0, "#3a3e46"), (0.5, "#24272c"), (1, "#141618")], 0, 36, 0, 208), "#000000", 1.2)
    ic.path("M30 39H226", stroke="#6a6e78", sw=1.6, op=0.6)
    for x, y in ((34, 52), (222, 52), (34, 192), (222, 192)):
        ic.solid(circle(x, y, 7), ic.rad([(0, "#ffffff"), (0.45, "#c8ced4"), (1, "#5a6068")], x - 2, y - 2, 9), "#0c0d10", 1.0)
    pink, deep = "#ff5aa8", "#a01a5a"
    A = "M60 156L90 62L120 156M72 120H108"
    bowl = "M196 128m-26 0a26 26 0 1 0 52 0a26 26 0 1 0 -52 0"
    stem = "M222 98V156"
    for d in (A, bowl, stem):
        ic.path(d, stroke=pink, sw=26, op=0.16, extra=' stroke-linecap="round" stroke-linejoin="round" data-qa="hairline glow"')
    for d in (A, bowl, stem):
        kit2.rod(ic, d, core=7, rim=1.6, dark=deep, body="#ffc4e0", light="#ffffff")
    # the little electrode caps where the tubes end, and the plate with the type
    for x, y in ((60, 156), (120, 156), (222, 156)):
        ic.solid(rrect(x - 5, y, 10, 10, 2), "#3a3e46", "#000000", 0.9)
    D.plate(ic, 128, 186, 92, 30, LABEL)
    return ic.svg()



def _stencil(text, cx, base, h, gap=7.0):
    """Stencil letters: Inter Bold outlines (letters.py v3 data) cut by one plumb bridge through each glyph's middle, so
    every counter stays joined to the plate. Returns a Qt path in 256 units."""
    from PySide6.QtGui import QTransform
    from . import placekit as PK
    G = L._inter()
    k = h / 100
    widths = [G[ch]["adv"] * k for ch in text]
    x = cx - sum(widths) / 2
    out = PK.P()
    for ch, w in zip(text, widths):
        g = PK.P()
        for sub in re.findall(r"M[^M]*", G[ch]["d"]):
            p = PK.P()
            nums = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", sub)]
            cmds = re.findall(r"[MLCZ]", sub)
            i = 0
            for c in cmds:
                if c == "M":
                    p.moveTo(nums[i], nums[i + 1]); i += 2
                elif c == "L":
                    p.lineTo(nums[i], nums[i + 1]); i += 2
                elif c == "C":
                    p.cubicTo(*nums[i:i + 6]); i += 6
                else:
                    p.closeSubpath()
            g.addPath(p)
        g.setFillRule(Qt.OddEvenFill)
        t = QTransform()
        t.translate(x, base - h)
        t.scale(k, k)
        g = t.map(g)
        mid = x + (G[ch]["x0"] + G[ch]["x1"]) / 2 * k
        g = PK.D(g, PK.rect(mid - gap / 2, base - h - 10, gap, h + 20))
        out = out.united(g)
        x += w
    return out.simplified()


def d() -> str:
    """Round Answers XI2 (pack IC2 c-swaps: "I'd like to have seen the versions"): the brass lettering stencil planned first."""
    from . import placekit as PK
    ic = Icon()
    ic.contact(128, 222, 112, 7, 0.5)
    # the sheet of paper under it, the letters painted through in slate blue (paint only shows through the cut-outs)
    ic.solid(rrect(22, 52, 212, 160, 3), ic.lin([(0, "#fbfaf6"), (1, "#e6e2d8")], 0, 52, 0, 212), "#6a665c", 1.2)
    ic.path(rrect(50, 70, 156, 112, 8), fill=ic.lin([(0, shade(SLATE, 0.2)), (1, shade(SLATE, -0.25))], 0, 70, 0, 182))
    # the brass plate with the stencil cut through it (outline + letter holes, even-odd), a hanging hole top-left
    letters = _stencil("Aa", 128, 172, 96)
    plate = rrect(34, 40, 188, 160, 10) + " " + PK.to_d(letters, 50, 50, 100) + " " + circle(52, 58, 7)
    ic.solid(plate, ic.lin([(0, "#fff2b8"), (0.35, "#e0b04a"), (0.8, "#a87418"), (1, "#7a5208")], 34, 40, 222, 200), "#3a2402", 1.2,
             extra=' fill-rule="evenodd"')
    kit2.level_line(ic, 44, 42.5, 212, 42.5, "#fffbe0", 1.6, op=0.8)
    # the type stamped into the plate's corner
    ic.add(L.label(LABEL, 186, 60, 20, "#5a3a08", 56))      # top-right corner, clear of the letters
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c, "d": d}
