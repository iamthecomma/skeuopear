"""Plain text (TXT) — Mountain Lion file type, redrawn in round AC (IC2, 2026-11-25): three objects.
a  Printed page — plain typewritten lines, nothing else; the type on a grey band.
b  Telegram — a buff telegram form, the message printed on paper tape strips pasted across it, the type in its class box.
c  Message in a bottle — a green glass bottle lying on its side with a rolled note inside, the cork in, a tag tied to its
   neck with the type.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, poly, circle, f, shade, mix
from . import doc as D
from . import letters as L
from . import kit2

TITLES = {"a": "Printed page", "b": "Telegram", "c": "Message in a bottle"}
GREY = "#8a8f96"
LABEL = "TXT"


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    for i in range(17):
        y = 30 + i * 9.6
        if i % 6 == 5:
            continue
        right = 160 if y < 60 else 198
        w = (right - 58) * (0.5 if i % 6 == 4 else (0.97, 0.9, 0.94, 0.86)[i % 4])
        ic.path(rrect(58, round(y / 2) * 2, w, 3, 1.2), fill="#4a4a55")
    D.foot_label(ic, LABEL, GREY, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 220, 104, 7, 0.5)
    ic.solid(rrect(22, 34, 212, 178, 2), ic.lin([(0, "#fbf0c8"), (1, "#e0cc98")], 0, 34, 0, 212), "#5a4a22", 1.2)
    ic.path("M24 36H232", stroke="#ffffff", sw=1.6, op=0.8)
    # header: the company band with the word printed in it, the class box with the type
    ic.path(rrect(32, 44, 128, 26, 1), fill="#8a2a22")
    ic.add(L.paths("TELEGRAM", 96, 57, 13, "#fbf0c8", 116))
    ic.solid(rrect(168, 42, 56, 32, 1), "#fffaf0", "#5a4a22", 0.8)
    ic.add(L.label(LABEL, 196, 58, 22, "#2a2a33", 46))
    for i in range(3):
        ic.path(rrect(32, 80 + i * 8, (150, 110, 132)[i], 2.4, 1), fill="#a89868")
    # the message: paper tape strips pasted on, capitals as dark blocks
    for i, n in enumerate((6, 5, 7, 4)):
        y = 114 + i * 22
        w = 176 if i != 3 else 112
        ic.solid(rrect(40, y, w, 14, 0.5), "#ffffff", "#8a8070", 0.6)
        x = 46
        for k in range(n):
            ww = (18, 26, 12, 22, 30, 16, 20)[(k + i) % 7]
            if x + ww > 40 + w - 6:
                break
            ic.path(rrect(x, y + 4, ww, 6, 0.5), fill="#1a1a22")
            x += ww + 6
    return ic.svg()


def c() -> str:
    """The bottle lies turned -25° (clearly, guide Q5). The tag hangs plumb from the neck (gravity): the neck point
    (186, 140) in the bottle's frame lands at about (186, 116) after the shift, turn and 1.15 scale."""
    ic = Icon()
    ic.contact(112, 214, 108, 9, 0.5)
    glass = "#2e8a5a"
    body = ("M60 100H150Q170 100 178 118H200V144H178Q170 156 150 156H60Q34 156 34 128Q34 100 60 100Z")
    with ic.group(transform="translate(-8 4) rotate(-25 128 128) translate(128 128) scale(1.15) translate(-128 -128)"):
        # the rolled note inside, seen through the glass
        ic.solid(rrect(56, 112, 92, 32, 3), ic.lin([(0, "#fffaf0"), (0.5, "#f0e4c4"), (1, "#c8b88a")], 0, 112, 0, 144), "#6a5a3a", 1.0)
        ic.path(rrect(96, 112, 8, 32, 0), fill="#c84a3a")
        # the glass over it: dark rim, a tinted body, a filled highlight band along the top
        ic.path(body, fill="none", stroke="#0e3a22", sw=2.4, extra=' stroke-linejoin="round"')
        ic.path(body, fill=ic.lin([(0, glass), (0.5, shade(glass, -0.3)), (1, shade(glass, -0.6))], 0, 100, 0, 156), op=0.55)
        ic.path("M62 106H148Q160 106 166 112H62Q50 112 46 120Q48 106 62 106Z", fill="#ffffff", op=0.55)
        ic.path("M60 148H148", stroke="#9ae8be", sw=2.4, op=0.35)
        # lip and cork
        ic.solid(rrect(196, 114, 8, 34, 2), ic.lin([(0, "#6ac08a"), (1, "#1e5a3a")], 0, 114, 0, 148), "#0e3a22", 1.0)
        ic.solid(rrect(204, 118, 20, 26, 4), ic.lin([(0, "#e8c494"), (0.5, "#c89a5e"), (1, "#8a6230")], 0, 118, 0, 144), "#3a2208", 1.1)
        for x, y in ((210, 124), (216, 134), (209, 138)):
            ic.path(circle(x, y, 1.4), fill="#6a4a22")
    ic.path("M186 116V170", stroke="#5a4a32", sw=2.2, extra=' data-qa="hairline plumb string"')
    D.tag(ic, 207, 184, 64, 30, LABEL)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
