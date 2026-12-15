"""Links and URL lists (URL, webloc, uri-*) — Mountain Lion file type, redrawn in round AC (IC2, 2026-11-25): three objects.
a  Printed page — a printed address list: each line an underlined blue link, a big chain mark beside them; the type on a
   blue band.
b  Chain links — two links of round steel wire locked through each other, a paper tag with the type hanging below.
c  Paper clip — a steel paper clip holding two index cards together, the type printed on the front card.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, f, shade, mix
from . import doc as D
from . import letters as L
from . import kit2
from . import placekit as PK

TITLES = {"a": "Printed page", "b": "Chain links", "c": "Paper clip"}
BLUE = "#2f78d0"
LABEL = "URL"


def chain_mark() -> object:
    """Two interlocked rounded links as one filled outline (100-box), turned 45° (clearly tilted, guide Q5)."""
    l1 = PK.D(PK.rect(8, 30, 52, 40, 20), PK.rect(20, 42, 28, 16, 8))
    l2 = PK.D(PK.rect(40, 30, 52, 40, 20), PK.rect(52, 42, 28, 16, 8))
    gap = PK.rect(34, 26, 12, 20)                  # where link 1 passes over link 2: cut link 2 there
    both = PK.U(l1, PK.D(l2, gap))
    return PK.rotated(both, -45)


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    ic.path(rrect(58, 28, 70, 8, 2), fill="#2a2a33")
    for i in range(8):
        y = 72 + i * 15
        w = (120, 96, 132, 84, 110, 126, 92, 104)[i]
        ic.path(rrect(60, y, 6, 6, 3), fill="#8a8a94")
        ic.path(rrect(72, y, w * 0.62, 4, 2), fill=BLUE)
        ic.path(rrect(72, y + 6, w * 0.62, 1.6, 0.8), fill=mix(BLUE, "#ffffff", 0.3))
    ic.path(PK.to_d(chain_mark(), 172, 102, 58), fill=ic.lin([(0, "#8ac0f8"), (1, "#1a4a92")], 150, 80, 196, 124),
            stroke="#123a78", sw=1.6, extra=' fill-rule="nonzero"')
    D.foot_label(ic, LABEL, BLUE, box)
    return ic.svg()


def b() -> str:
    """Two links of round steel wire (kit2.rod along stadium paths), the chain turned 35° (clearly, guide Q5). Interlocked:
    link B is drawn over link A, then the arc of A where it passes in front of B is drawn again with butt ends — the same
    rod over itself, so no cut edge shows. The tag hangs straight down from B's lowest point (gravity)."""
    ic = Icon()
    ic.contact(128, 238, 90, 7, 0.5)
    wire = dict(core=8.4, rim=1.6, dark="#16181b", body="#aab1b9", light="#f4f6f8")
    A = "M64 104H126A24 24 0 0 1 126 152H64A24 24 0 0 1 64 104Z"
    B = "M130 122H192A24 24 0 0 1 192 170H130A24 24 0 0 1 130 122Z"
    with ic.group(transform="rotate(35 128 128)"):
        kit2.rod(ic, A, **wire)
        kit2.rod(ic, B, **wire)
        kit2.rod(ic, "M144.4 112.6A24 24 0 0 1 149.6 132.2", cap="butt", **wire)
    # B's lowest point after the turn is about (156, 199): the string hangs plumb from there to the tag's eyelet
    # XI2: the tag swings from its eyelet (the user likes tags at an angle); string ends on the rotated hole
    D.tag(ic, 181, 226, 72, 30, LABEL, angle=20, string="M156 202L156 210")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 104, 8, 0.5)
    # two index cards, the back one offset up and right (parallel), the front one with the type
    ic.solid(rrect(56, 40, 176, 150, 3), ic.lin([(0, "#f4f8ff"), (1, "#d8e2f0")], 0, 40, 0, 190), "#5a6478", 1.1)
    for k in range(6):
        ic.path(f"M60 {72 + k * 18}H228", stroke="#a8c0e0", sw=1.2)
    ic.solid(rrect(24, 68, 176, 150, 3), ic.lin([(0, "#ffffff"), (1, "#eeebe4")], 0, 68, 0, 218), "#5a5a5e", 1.2)
    ic.path("M28 92H196", stroke=shade(BLUE, 0.1), sw=2.4)
    for k in range(1, 6):
        ic.path(f"M28 {92 + k * 21}H196", stroke="#a8c0e0", sw=1.2)
    ic.add(L.label(LABEL, 104, 140, 36, BLUE, 140))
    ic.path(rrect(64, 166, 80, 5, 2.5), fill=BLUE)
    ic.path(rrect(64, 174, 80, 2, 1), fill=mix(BLUE, "#ffffff", 0.3))
    # the paper clip over both top edges: one wire bent in three loops, drawn as a rod
    clip = "M170 132V46Q170 30 184 30Q198 30 198 46V118Q198 128 190 128Q182 128 182 118V56"
    kit2.rod(ic, clip, core=4.4, rim=1.5, body="#b8bec6", light="#ffffff")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
