"""Document viewer (Okular): three different objects.
a  Reading glasses — tortoiseshell glasses lying on a printed page with a picture and columns of text.
b  Lectern — an open book resting on a walnut reading stand, its pages curving up from the spine.
c  Clipboard — a document on a masonite clipboard under a steel clip, one line marked with a yellow highlighter.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, f, shade, mix
from .shapes import ellipse

TITLES = {"a": "Reading glasses", "b": "Lectern", "c": "Clipboard"}


def text_lines(ic, x, y, w, n, step=7.5, ink="#4a4a55", h=2.4):
    for i in range(n):
        ww = w * (0.55 if i % 5 == 4 else 0.92 if i % 2 else 1)
        ic.path(rrect(x, y + i * step, ww, h, h / 2), fill=ink)


def a() -> str:
    ic = Icon()
    ic.contact(128, 224, 104, 7, 0.45)
    # the page, slightly turned
    with ic.group(transform="rotate(-4 128 128)"):
        ic.path(rrect(44, 26, 172, 198, 2), fill="#000", op=0.25)
        ic.solid(rrect(40, 22, 172, 198, 2), ic.lin([(0, "#ffffff"), (1, "#eeebe3")], 0, 22, 0, 220), "#6f6650", 0.9)
        ic.path(rrect(54, 36, 144, 7, 2), fill="#2a2a33")
        # a picture block with a small landscape, then two columns of text
        ic.path(rrect(54, 52, 68, 50, 1), fill=ic.lin([(0, "#6fb0e8"), (1, "#cfe8fb")], 0, 52, 0, 90))
        ic.path("M54 90C70 78 84 80 96 88C106 82 116 82 122 86V102H54Z", fill="#4f9a4a")
        ic.path(circle(108, 64, 6), fill="#ffd95a")
        text_lines(ic, 130, 54, 68, 7, 7)
        text_lines(ic, 54, 112, 68, 13, 7.6)
        text_lines(ic, 130, 112, 68, 13, 7.6)
    # the glasses lying across the lower half: two round lenses, a bridge, temples folded in
    shell = lambda x0, y0, x1, y1: ic.lin([(0, "#c8823a"), (0.3, "#6e3410"), (0.55, "#a85a20"), (0.8, "#4a1e06"), (1, "#8a4a18")], x0, y0, x1, y1)
    for cx in (88, 168):
        cy = 166
        ic.path(ellipse(cx + 4, cy + 30, 34, 6), fill="#000", op=0.18)
    ic.path("M108 196L58 206M188 196L232 188", stroke="#2a1204", sw=7.4, extra=' stroke-linecap="round"')
    ic.path("M108 196L58 206M188 196L232 188", stroke=shell(58, 186, 232, 206), sw=5, extra=' stroke-linecap="round"')
    for cx in (88, 168):
        cy = 166
        # glass: magnifies the text under it a little (lines drawn larger inside the lens)
        ic.path(circle(cx, cy, 29), fill="#f6f3ec")
        for i in range(5):
            yy = cy - 18 + i * 9
            half = (29 ** 2 - (yy - cy + 1.6) ** 2) ** 0.5 - 5
            if half > 4:
                ic.path(rrect(cx - half, yy, half * (1.7 if i % 2 else 2), 3.4, 1.7), fill="#55555f")
        ic.path(circle(cx, cy, 29), fill=ic.rad([(0, "#bfe0ff", 0.12), (1, "#5a8ab8", 0.3)], cx - 8, cy - 10, 34))
        ic.solid(circle(cx, cy, 34) + " " + circle(cx, cy, 28.5), shell(cx - 34, cy - 34, cx + 34, cy + 34), "#2a1204", 1.2,
                 extra=' fill-rule="evenodd"')
        ic.path(f"M{cx - 20} {cy - 14}A24 24 0 0 1 {cx - 4} {cy - 24}", stroke="#fff", sw=3, op=0.75, extra=' stroke-linecap="round"')
    # the bridge
    ic.solid("M118 160C124 152 132 152 138 160L136 165C131 159 125 159 120 165Z", shell(118, 152, 138, 165), "#2a1204", 1)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 226, 70, 7, 0.55)
    walnut = lambda x0, y0, x1, y1: ic.lin([(0, "#b77a44"), (0.5, "#7a4520"), (1, "#3e1e08")], x0, y0, x1, y1)
    # stand: a column on a round foot
    ic.path(ellipse(128, 216, 52, 9), fill="#1f0e04")
    ic.solid("M80 214C80 206 100 202 128 202C156 202 176 206 176 214Z", walnut(0, 202, 0, 216), "#1f0e04", 1.2)
    ic.solid("M118 202V150H138V202Z", ic.lin([(0, "#5a2e10"), (0.35, "#c08850"), (1, "#3e1e08")], 118, 0, 138, 0), "#1f0e04", 1.2)
    for k in range(4):
        ic.path(f"M118 {160 + k * 11}H138", stroke=mix("#2a1206", "#9a6232", 0.4), sw=1)
    # the slanted desk top (seen from the front, slanting away) and its book ledge
    ic.solid(poly([(34, 150), (222, 150), (204, 84), (52, 84)]), walnut(0, 84, 0, 150), "#1f0e04", 1.4)
    ic.solid(rrect(28, 148, 200, 10, 3), walnut(0, 148, 0, 158), "#1f0e04", 1.2)
    ic.path("M31 149.6H225", stroke="#f4c890", sw=1.1, op=0.6)
    # the open book: two pages curving up from the spine, a cloth cover showing under them
    ic.solid("M44 148C60 140 100 140 128 146C156 140 196 140 212 148L206 92C190 84 156 84 128 92C100 84 66 84 50 92Z",
             ic.lin([(0, "#8a2a24"), (1, "#4a0e0a")], 0, 84, 0, 148), "#1c0302", 1.2)
    left = "M52 140C70 132 104 132 126 140L126 88C104 76 72 76 56 84Z"
    right = "M130 140C152 132 186 132 204 140L200 84C184 76 152 76 130 88Z"
    ic.solid(left, ic.lin([(0, "#ffffff"), (0.75, "#f3efe4"), (1, "#c9c2b0")], 56, 0, 126, 0), "#6f6650", 0.9)
    ic.solid(right, ic.lin([(0, "#c9c2b0"), (0.25, "#f3efe4"), (1, "#ffffff")], 130, 0, 204, 0), "#6f6650", 0.9)
    for i in range(7):
        y = 94 + i * 6.3
        ic.path(f"M64 {f(y + 2 - i * 0.2)}C82 {f(y - 3)} 104 {f(y - 3)} {118 - (i == 6) * 18} {f(y + 1.5)}", stroke="#55555f", sw=2)
        ic.path(f"M138 {f(y + 1.5)}C152 {f(y - 3)} 174 {f(y - 3)} {192 - (i == 6) * 20} {f(y + 2 - i * 0.2)}", stroke="#55555f", sw=2)
    ic.path("M128 92V142", stroke="#8a826e", sw=1.6)
    ic.path("M126 92C110 84 84 82 60 88", stroke="#fff", sw=1, op=0.8)
    # a ribbon bookmark hanging over the ledge
    ic.solid("M156 138L162 138L162 172L159 167L156 172Z", ic.lin([(0, "#e8b23a"), (1, "#9a6a10")], 156, 0, 162, 0), "#4a3004", 0.7)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 92, 7, 0.5)
    # masonite board
    ic.solid(rrect(40, 24, 176, 202, 10), ic.lin([(0, "#b27a46"), (0.5, "#8a5a30"), (1, "#5e3818")], 40, 24, 216, 226), "#2a1608", 1.4)
    ic.path("M50 25.8H206", stroke="#f0c896", sw=1.3, op=0.6)
    # the document (two sheets, the back one peeking)
    ic.solid(rrect(56, 48, 150, 168, 2), "#e8e4d8", "#6f6650", 0.8)
    ic.solid(rrect(52, 44, 150, 170, 2), ic.lin([(0, "#ffffff"), (1, "#efece4")], 0, 44, 0, 214), "#6f6650", 0.9)
    ic.path(rrect(64, 64, 92, 6, 2), fill="#2a2a33")
    text_lines(ic, 64, 80, 126, 4, 8)
    # the highlighted line: a yellow marker band behind one line (opaque, drawn under the ink)
    ic.path("M62 116.5L192 115.5L193 125.5L62 126.5Z", fill="#ffe65a")
    ic.path(rrect(64, 119, 120, 2.6, 1.3), fill="#4a4a55")
    text_lines(ic, 64, 136, 126, 4, 8)
    # a small chart in the lower part (bars, repeated)
    ic.path("M64 204H190", stroke="#8a8a94", sw=1)
    for k, h in enumerate((18, 30, 22, 38, 28, 44)):
        x = 70 + k * 20
        ic.path(rrect(x, 204 - h, 12, h, 1), fill=ic.lin([(0, "#6aa8e8"), (1, "#2f6ab0")], 0, 204 - h, 0, 204))
    # steel clip: a curved plate with a rolled lever on top
    ic.solid("M86 18H170C176 18 178 22 178 26V40C178 46 172 50 166 50H90C84 50 78 46 78 40V26C78 22 80 18 86 18Z",
             ic.lin([(0, "#f2f4f6"), (0.45, "#b5bbc2"), (1, "#5d636a")], 0, 18, 0, 50), "#1d1f22", 1.3)
    ic.path("M86 20.6H170", stroke="#fff", sw=1.2, op=0.85)
    ic.solid(rrect(96, 8, 64, 14, 7), ic.lin([(0, "#e6e9ec"), (0.5, "#9aa1a9"), (1, "#4a5056")], 0, 8, 0, 22), "#1d1f22", 1.1)
    ic.path(circle(90, 34, 3), fill="#4a4f55")
    ic.path(circle(166, 34, 3), fill="#4a4f55")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
