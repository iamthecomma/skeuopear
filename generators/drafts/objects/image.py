"""Images (PNG, JPEG, GIF, WEBP …) — Mountain Lion file type, redrawn in round AC (IC2, 2026-11-25): three objects.
a  Printed page — a photo print laid on the page: lake, mountains and sun, a caption under it; the type on a teal band.
b  Darkroom print — a wet black-and-white print hanging from a line by two wooden pegs, a drop at its foot, the type
   pencilled in its margin.
c  Locket — a gold oval locket lying open: a little photo in one half, the type engraved in the other.
d  35 mm slide — the slide planned first: a white card mount with a colour transparency in its window, the type printed on the mount (XI2).
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse
from . import doc as D
from . import letters as L
from . import kit2

TITLES = {"a": "Printed page", "b": "Darkroom print", "c": "Locket", "d": "35 mm slide"}
TEAL = "#2aa19a"
LABEL = "PNG"


def landscape(ic: Icon, x, y, w, h, mono=False):
    """A photo: sky, sun, mountains, a lake. mono = a black-and-white print."""
    m = (lambda c: c) if not mono else (lambda c: _grey(c))
    ic.solid(rrect(x, y, w, h, 1), ic.lin([(0, m("#4a7ad0")), (1, m("#bcd8f4"))], 0, y, 0, y + h * 0.6), "#1a1c22", 0.8)
    ic.path(circle(x + w * 0.72, y + h * 0.28, h * 0.11), fill=m("#fff2b0"))
    ic.path(poly([(x, y + h * 0.62), (x + w * 0.22, y + h * 0.3), (x + w * 0.4, y + h * 0.52), (x + w * 0.58, y + h * 0.22),
                  (x + w, y + h * 0.6), (x + w, y + h * 0.66), (x, y + h * 0.66)]), fill=m("#4a5a7a"))
    ic.path(poly([(x + w * 0.51, y + h * 0.3), (x + w * 0.58, y + h * 0.22), (x + w * 0.65, y + h * 0.31)]), fill="#ffffff")
    ic.path(rrect(x, y + h * 0.66, w, h * 0.34, 0), fill=ic.lin([(0, m("#5a9ad0")), (1, m("#2a5a8a"))], 0, y + h * 0.66, 0, y + h))
    for k in range(3):
        ic.path(rrect(x + w * (0.2 + k * 0.22), y + h * (0.76 + k * 0.06), w * 0.16, 2.4, 1.2), fill=m("#bcdcf4"), op=0.8)


def _grey(c):
    h = c.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    v = round(0.3 * r + 0.59 * g + 0.11 * b)
    v = min(255, round(v * 0.96 + 6))
    return f"#{v:02x}{round(v * 0.97):02x}{round(v * 0.92):02x}"


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    ic.path(rrect(58, 28, 70, 8, 2), fill="#2a2a33")
    ic.solid(rrect(58, 64, 140, 106, 2), "#ffffff", "#8a8a94", 0.8)
    landscape(ic, 64, 70, 128, 88)
    ic.path(rrect(64, 162, 72, 3, 1.5), fill="#8a8a94")
    ic.path(rrect(58, 176, 110, 3, 1.5), fill="#5a5a66")
    D.foot_label(ic, LABEL, TEAL, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    # the line, level across the top
    kit2.rod(ic, "M0 46H256", core=4, rim=1.5, dark="#1a1a1a", body="#c8c0b0", light="#ffffff")
    # the print: fibre paper with a white border, the picture in black and white
    ic.solid(rrect(46, 52, 164, 168, 2), ic.lin([(0, "#fbfaf6"), (1, "#e4e2da")], 0, 52, 0, 220), "#4a4a50", 1.2)
    ic.path("M48 54H208", stroke="#ffffff", sw=1.6, op=0.9)
    landscape(ic, 58, 64, 140, 112, mono=True)
    ic.add(L.label(LABEL, 128, 198, 24, shade(TEAL, -0.2), 100))
    # a drop gathering at the bottom edge (gravity)
    ic.solid("M168 220C168 220 160 230 160 235A8 8 0 0 0 176 235C176 230 168 220 168 220Z",
             ic.lin([(0, "#e8f4fa"), (1, "#8ab0c8")], 160, 222, 176, 243), "#4a5a68", 0.9)
    ic.path(ellipse(165, 233, 2.2, 3.2), fill="#ffffff", op=0.8)
    # two wooden pegs over the line, gripping the print's top edge
    for x in (78, 178):
        ic.solid(rrect(x - 8, 26, 16, 52, 4), ic.lin([(0, "#f0c890"), (0.5, "#c8904e"), (1, "#8a5a28")], x - 8, 0, x + 8, 0),
                 "#3a2208", 1.2)
        ic.path(rrect(x - 1, 30, 2.4, 44, 1), fill="#6a4018")
        ic.solid(rrect(x - 10, 40, 20, 8, 2), ic.lin([(0, "#f4f6f8"), (1, "#7a8088")], 0, 40, 0, 48), "#1d1f22", 0.9)
    return ic.svg()


def _half(ic: Icon, cx, cy, rx, ry):
    """One half of the locket: a dark rim, a gold band ≥ 8 lit from the top-left, returns the inner radii."""
    ic.path(ellipse(cx, cy, rx + 1.2, ry + 1.2), fill="#3a2404")
    ic.path(ellipse(cx, cy, rx, ry), fill=ic.lin([(0, "#fff4c0"), (0.4, "#e8b84a"), (1, "#7a5010")], cx - rx, cy - ry, cx + rx, cy + ry))
    return rx - 10, ry - 10


def c() -> str:
    ic = Icon()
    ic.contact(128, 224, 108, 7, 0.5)
    cy, rx, ry = 132, 54, 72
    # the bail on the left half's top and the hinge knuckles between the halves
    kit2.rod(ic, "M74 54A10 10 0 1 1 74 53.9", core=5, rim=1.5, dark="#3a2404", body="#d8a83c", light="#fff4c0")
    lx, ly = _half(ic, 74, cy, rx, ry)
    # the photo inside (a landscape drawn into the oval by geometry: sky, sun, a hill bounded by the oval's own arc);
    # it meets the gold band directly: no thin dark ring between them (guide Q2)
    ix, iy = lx, ly
    ic.path(ellipse(74, cy, ix, iy), fill=ic.lin([(0, "#4a7ad0"), (1, "#d8ecfa")], 0, cy - iy, 0, cy + 10))
    ic.path(circle(88, cy - 22, 9), fill="#fff2b0")
    yh, ye = cy + 6, cy + 18
    dxh = ix * math.sqrt(1 - ((yh - cy) / iy) ** 2)
    dxe = ix * math.sqrt(1 - ((ye - cy) / iy) ** 2)
    ic.path(f"M{f(74 - dxh)} {f(yh)}Q{f(70)} {f(cy - 18)} {f(74 + dxe)} {f(ye)}A{f(ix)} {f(iy)} 0 0 1 {f(74 - dxh)} {f(yh)}Z",
            fill=ic.lin([(0, "#5a9a4a"), (1, "#2a5a2a")], 0, cy, 0, cy + iy))
    ic.path(ellipse(74, cy - 30, 18, 10), fill="#ffffff", op=0.18)                # glass glint
    # the other half: polished inside with the type engraved
    gx, gy = _half(ic, 182, cy, rx, ry)
    ic.path(ellipse(182, cy, gx, gy), fill=ic.lin([(0, "#fff0b0"), (0.5, "#d8a83c"), (1, "#8a5a14")], 182 - gx, cy - gy, 182 + gx, cy + gy))
    ic.add(L.label(LABEL, 182, cy, 26, "#5a3a08", 70, under="#fff4c8"))
    for x in (128,):
        for y in (cy - 22, cy + 6):
            ic.solid(rrect(x - 6, y, 12, 16, 4), ic.lin([(0, "#fff4c0"), (1, "#8a5a14")], x - 6, 0, x + 6, 0), "#3a2404", 1.0)
    return ic.svg()



def d() -> str:
    """Round Answers XI2 (pack IC2 c-swaps): the 35 mm slide planned first — a white card mount with a colour transparency
    in its window, the mount's thickness shown on its lower and right sides (≥ 4 units, parallel: guide Q5)."""
    ic = Icon()
    ic.contact(132, 226, 100, 7, 0.5)
    x0, y0, s_, t = 34, 30, 184, 6
    # the mount's thickness (a darker extrusion below/right), then the mount face
    ic.solid(rrect(x0 + t, y0 + t, s_, s_, 14), "#9a968c", "#3a3a36", 1.2)
    face = rrect(x0, y0, s_, s_, 14) + " " + rrect(66, 82, 120, 80, 3)
    ic.solid(face, ic.lin([(0, "#ffffff"), (0.6, "#eeece6"), (1, "#d6d2c8")], x0, y0, x0 + s_, y0 + s_), "#4a4a46", 1.2,
             extra=' fill-rule="evenodd"')
    # the transparency in the window (film colours, lit from behind: brighter than a print)
    landscape(ic, 66, 82, 120, 80)
    ic.path(rrect(66, 82, 120, 3, 0), fill="#000000", op=0.25)            # the mount's edge shades the film's top
    # printed on the mount: the frame number and a few lines (level), the type in bold
    ic.path(rrect(54, 46, 56, 6, 3), fill="#8a8a94")
    ic.path(rrect(54, 58, 36, 4, 2), fill="#b0b0b8")
    ic.path(circle(196, 52, 6), fill=TEAL)
    ic.add(L.label(LABEL, 126, 190, 24, shade(TEAL, -0.25), 110))
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c, "d": d}
