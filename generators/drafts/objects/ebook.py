"""E-books and comics (EPUB, MOBI, CBZ, DjVu …): three different objects.
a  Printed page — a book's opening page: chapter number, title, an ornament, justified text, the folio; the type on an ochre band.
b  E-reader — a slim reader with a paper-white screen showing a page, the type as the running head.
c  Strapped books — three clothbound books held by a leather book strap with a brass buckle, the type gilt on a spine.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, f, shade, mix
from . import doc as D
from . import letters as L

TITLES = {"a": "Printed page", "b": "E-reader", "c": "Strapped books"}
OCHRE = "#b07a1e"
LABEL = "EPUB"


def ornament(ic: Icon, cx, cy, col):
    for dx in (-14, 14):
        ic.path(f"M{cx + dx - 9} {cy}L{cx + dx} {cy - 3.4}L{cx + dx + 9} {cy}L{cx + dx} {cy + 3.4}Z", fill=col)
    ic.path(f"M{cx} {cy - 5}L{cx + 5} {cy}L{cx} {cy + 5}L{cx - 5} {cy}Z", fill=col)


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    ink = "#2a2620"
    ic.add(L.paths("3", 128, 44, 16, OCHRE))
    ic.path(rrect(84, 60, 88, 6, 3), fill=ink)
    ic.path(rrect(98, 70, 60, 3, 1.5), fill="#8a8478")
    ornament(ic, 128, 84, OCHRE)
    D.lines(ic, 62, 98, 132, 10, 8, ink="#4a4640", short=5)
    ic.path(rrect(122, 180, 12, 3, 1.5), fill="#8a8478")
    D.foot_label(ic, LABEL, OCHRE, box)
    return ic.svg()


def b() -> str:
    """IC2 (2026-11-25, "improve the edges"): one shell silhouette (the back no longer peeks 4 units out beside the front:
    two rims along a rounded corner, guide Q1), no highlight hugging the top rim, the screen recessed with ONE dark edge,
    the type as the title of the open chapter (cap 22, readable at 32 px)."""
    ic = Icon()
    ic.contact(128, 238, 84, 7, 0.55)
    # graphite shell: one rim, the bevel is a gradient (light top-left to dark bottom-right), not a second contour
    ic.solid(rrect(40, 10, 176, 226, 20), ic.lin([(0, "#62676e"), (0.3, "#3a3e44"), (1, "#141618")], 40, 10, 216, 236), "#000", 1.3)
    ic.path(rrect(48, 18, 160, 210, 14), fill=ic.lin([(0, "#3e4248"), (1, "#202226")], 0, 18, 0, 228))
    # the recessed e-ink screen: a dark edge 3 units wide on the shell, then the page
    ic.path(rrect(57, 29, 142, 170, 3), fill="#0a0b0c")
    ic.path(rrect(60, 32, 136, 164, 1.5), fill=ic.lin([(0, "#f4f2ec"), (1, "#e0ddd4")], 0, 32, 0, 196))
    # chapter opening: the type as the title, an ornament, text lines, the reading-progress bar
    ic.add(L.label(LABEL, 128, 54, 22, "#2a2a2e", 100))
    ic.path(rrect(92, 72, 72, 2.4, 1.2), fill="#8a8a8e")
    ic.path("M128 68L134 74L128 80L122 74Z", fill="#4a4a4e")
    D.lines(ic, 72, 90, 112, 11, 8, ink="#3a3a3e", short=6)
    ic.path(rrect(72, 182, 112, 3, 1.5), fill="#b8b6ae")
    ic.path(rrect(72, 182, 46, 3, 1.5), fill="#3a3a3e")
    # page-turn rocker on the chin and a power light
    ic.solid(rrect(102, 208, 52, 14, 7), ic.lin([(0, "#1e2023"), (1, "#4a4e54")], 0, 208, 0, 222), "#000", 1.0)
    ic.path(rrect(108, 213, 40, 3, 1.5), fill="#5e636a")
    ic.path(circle(188, 215, 3.4), fill="#1b4a24")
    ic.path(circle(188, 215, 2.4), fill="#7ad08a")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 224, 110, 9, 0.55)
    books = (  # y, height, x-left, x-right, cloth colour
        (168, 44, 26, 222, "#2f5e8a"),
        (128, 40, 36, 214, "#8a2c22"),
        (92, 36, 30, 206, "#2f6a44"),
    )
    for y, h, xl, xr, col in books:
        # the page block behind (seen at the right end), then the spine facing us
        ic.solid(f"M{xr - 6} {y + 3}H{xr + 10}V{y + h - 3}H{xr - 6}Z", ic.lin([(0, "#f4ecd8"), (1, "#d8ccb0")], 0, y, 0, y + h), "#6a5a3a", 0.8)
        for k in range(4):
            ic.path(f"M{xr - 4} {y + 8 + k * (h - 16) / 3:.1f}H{xr + 9}", stroke="#c8bc9c", sw=0.8)
        ic.solid(rrect(xl, y, xr - xl, h, 6), ic.lin([(0, shade(col, 0.3)), (0.35, col), (1, shade(col, -0.45))], 0, y, 0, y + h),
                 shade(col, -0.7), 1.2)
        ic.path(f"M{xl + 6} {y + 1.4}H{xr - 6}", stroke="#fff", sw=1, op=0.45)
        # gilt bands near both ends
        for gx in (xl + 16, xr - 22):
            ic.path(f"M{gx} {y + 3}h3v{h - 6}h-3Z", fill="#e8c25a")
    # the type gilt on the middle spine, inside a frame
    ic.path("M92 136H158V160H92Z", fill="none", stroke="#e8c25a", sw=1.2)
    ic.add(L.label(LABEL, 125, 148, 13, "#f4d27a", 58, under="#4a0e08"))
    # the strap: leather around the stack, buckle on the front, handle on top
    strap = ic.lin([(0, "#a8622a"), (0.5, "#7a4214"), (1, "#4a2408")], 166, 0, 186, 0)
    ic.path("M172 92C172 60 182 44 176 40M188 92C188 60 178 44 184 40", stroke="#2a1404", sw=2.4, extra=' stroke-linecap="round"')   # XI2: ≥ 2.4 (Q4)
    ic.solid("M162 54C162 34 198 34 198 54V92H188V58C188 46 172 46 172 58V92H162Z", ic.lin([(0, "#b8723a"), (1, "#6a3410")], 0, 34, 0, 92),
             "#2a1404", 1.1)
    ic.solid("M166 86H186V214H166Z", strap, "#2a1404", 1.1)
    ic.path("M169 88V212", stroke="#e8b080", sw=0.8, op=0.6, extra=' stroke-dasharray="4 3"')
    ic.solid(rrect(158, 176, 36, 26, 4) + " " + rrect(164, 182, 24, 14, 2), ic.lin([(0, "#fbe6a0"), (0.5, "#d6a83a"), (1, "#8a6410")], 0, 176, 0, 202),
             "#4a3208", 1, extra=' fill-rule="evenodd"')
    ic.path("M176 180V198", stroke="#6a4a10", sw=3, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
