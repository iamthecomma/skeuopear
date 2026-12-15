"""Certificates, keys and signatures (CRT, PGP, P12 …): three different objects.
a  Printed page — a certificate with a double ornamental border and a red wax seal with ribbon tails; the type on a red band.
b  Sealed scroll — a parchment scroll tied with a red ribbon, a wax seal pressed with the type hanging from it.
c  ID badge — an identity card in a clear holder on a lanyard: photo, chip and the type on its coloured band.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, f, shade, mix, polar
from .shapes import ellipse
from . import doc as D
from . import letters as L

TITLES = {"a": "Printed page", "b": "Sealed scroll", "c": "ID badge"}
WAX = "#b0261e"
LABEL = "CRT"


def seal(ic: Icon, cx, cy, r, text=None):
    """A blob of red wax with a wavy rim and a pressed ring (the type pressed into it when text is given)."""
    pts = []
    for k in range(36):
        a = k * 10
        rr = r * (1 + 0.06 * ((k * 7) % 5 - 2) / 2)
        pts.append(polar(cx, cy, rr, a))
    d = "M" + " ".join(f"{f(x)} {f(y)}" for x, y in pts) + "Z"
    ic.solid(d, ic.rad([(0, "#e85a48"), (0.6, WAX), (1, "#6a0c08")], cx - r * 0.3, cy - r * 0.35, r * 1.4), "#3a0402", 1.1)
    ic.path(circle(cx, cy, r * 0.74) + " " + circle(cx, cy, r * 0.66), fill="#7a1008", extra=' fill-rule="evenodd"')
    ic.path(f"M{f(cx - r * 0.66)} {f(cy + 1)}A{f(r * 0.66)} {f(r * 0.66)} 0 0 0 {f(cx + r * 0.66)} {f(cy + 1)}", stroke="#f08a78", sw=1, op=0.6)
    if text:
        ic.add(L.label(text, cx, cy, r * 0.42, "#7a1008", r * 1.15, under="#f08a78"))
    else:
        star = [polar(cx, cy, r * (0.42 if k % 2 == 0 else 0.18), -90 + k * 36) for k in range(10)]
        ic.path(poly(star), fill="#7a1008")


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    gold = "#b8862a"
    ic.path("M57 27H160V66H199V187H57Z", stroke=gold, sw=2.6, extra=' stroke-linejoin="round"')
    ic.path("M63 33H154V72H193V181H63Z", stroke=gold, sw=1, extra=' stroke-linejoin="round"')
    for x, y in ((57, 27), (57, 181), (193, 181)):
        ic.path(f"M{x} {y}h6v6h-6Z", fill=gold)
    ic.path(rrect(84, 48, 88, 8, 3), fill="#2a2620")
    ornament_y = 64
    ic.path(f"M108 {ornament_y}H148", stroke=gold, sw=1.4)
    D.lines(ic, 76, 76, 104, 5, 9, ink="#55504a", short=0)
    ic.path("M124 160C134 150 146 166 160 154", stroke="#2a3a6a", sw=1.6, extra=' stroke-linecap="round"')
    ic.path("M120 166H176", stroke="#55504a", sw=1)
    # ribbon tails then the seal
    ic.solid("M78 160L68 196L78 190L84 198L92 164Z", ic.lin([(0, "#d04038"), (1, "#7a1410")], 68, 0, 92, 0), "#3a0402", 0.8)
    ic.solid("M94 162L104 196L110 188L118 194L106 160Z", ic.lin([(0, "#d04038"), (1, "#7a1410")], 94, 0, 118, 0), "#3a0402", 0.8)
    seal(ic, 92, 152, 20)
    D.foot_label(ic, LABEL, WAX, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 212, 108, 8, 0.5)
    parch = lambda y0, y1: ic.lin([(0, "#c8a46a"), (0.3, "#fbf0d4"), (0.55, "#f0dcae"), (1, "#a8824a")], 0, y0, 0, y1)
    with ic.group(transform="rotate(-18 128 128)"):   # XI2: clearly tilted (Q5), was -14
        # the rolled body, its spiral ends
        ic.solid(rrect(18, 92, 220, 56, 28), parch(92, 148), "#5a3e14", 1.3)
        for k in range(6):
            x = 40 + k * 34
            ic.path(f"M{x} 95Q{x + 4} 120 {x} 145", stroke="#c8a46a", sw=0.8, op=0.6)
        for ex in (30, 226):
            ic.path(ellipse(ex, 120, 12, 28), fill=ic.lin([(0, "#fff6e0"), (1, "#c8a46a")], 0, 92, 0, 148), stroke="#5a3e14", sw=1.2)
            ic.path(f"M{ex} 120m-2 0a2 2 0 1 1 4 0a4.5 6 0 1 1 -9 0a7 11 0 1 1 14 0a9.5 16 0 1 1 -19 0", stroke="#a8824a", sw=1)
        ic.path(rrect(40, 93.5, 176, 3, 1.5), fill="#fff", op=0.45)   # XI2: band, not a hairline (turns with the scroll: Q4)
        # ribbon round the middle and a bow
        ic.solid("M118 91H136V149H118Z", ic.lin([(0, "#7a1410"), (0.5, "#e04a3e"), (1, "#7a1410")], 118, 0, 136, 0), "#3a0402", 1)
        ic.solid("M127 96C108 72 86 82 100 98C108 106 120 100 127 96Z", ic.lin([(0, "#e85a4c"), (1, "#8a1a12")], 0, 76, 0, 104), "#3a0402", 1)
        ic.solid("M127 96C146 72 168 82 154 98C146 106 134 100 127 96Z", ic.lin([(0, "#e85a4c"), (1, "#8a1a12")], 0, 76, 0, 104), "#3a0402", 1)
        ic.solid(rrect(121, 90, 12, 12, 4), "#c8322a", "#3a0402", 0.9)
    # tails hanging down to the seal (not rotated: they hang)
    ic.solid("M122 140L110 196L120 192Z", ic.lin([(0, "#d04038"), (1, "#7a1410")], 110, 0, 122, 0), "#3a0402", 0.8)
    ic.solid("M132 138L150 194L140 192Z", ic.lin([(0, "#d04038"), (1, "#7a1410")], 132, 0, 150, 0), "#3a0402", 0.8)
    seal(ic, 130, 196, 28, LABEL)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 238, 78, 6, 0.5)
    # lanyard from the top, through a metal clip
    for d in ("M84 0L114 70", "M172 0L142 70"):
        ic.path(d, stroke="#0e2a5a", sw=15)
        ic.path(d, stroke="#2f63b8", sw=12)
        ic.path(d, stroke="#6a98e0", sw=1.2, extra=' stroke-dasharray="5 4"')
    ic.solid(rrect(112, 64, 32, 26, 6) + " " + rrect(120, 70, 16, 10, 3), ic.lin([(0, "#f4f6f8"), (1, "#7a8088")], 0, 64, 0, 90),
             "#2a2e34", 1, extra=' fill-rule="evenodd"')
    ic.solid(rrect(122, 86, 12, 16, 3), ic.lin([(0, "#e8eaec"), (1, "#6a7078")], 0, 86, 0, 102), "#2a2e34", 0.9)
    # the clear holder with a slot, the card inside
    ic.solid(rrect(46, 96, 164, 140, 10), "#dfeaf2", "#5a6878", 1.2)
    ic.path(rrect(106, 102, 44, 6, 3), fill="#5a6878")
    ic.solid(rrect(54, 112, 148, 116, 6), "#ffffff", "#8a8f96", 0.8)
    ic.path("M54 118a6 6 0 0 1 6 -6h136a6 6 0 0 1 6 6v20h-148Z", fill=ic.lin([(0, "#3a7ad0"), (1, "#1f4f98")], 0, 112, 0, 138))
    ic.add(L.label(LABEL, 128, 125, 14, "#ffffff", 120, under="#10306a"))
    # photo (a person's silhouette on blue), name lines, chip
    ic.solid(rrect(64, 146, 46, 56, 3), ic.lin([(0, "#b8d0ea"), (1, "#7a9ac0")], 0, 146, 0, 202), "#4a5a70", 0.8)
    ic.path(circle(87, 166, 11), fill="#4a5a70")
    ic.path("M68 202C68 186 78 180 87 180C96 180 106 186 106 202Z", fill="#4a5a70")
    ic.path(rrect(120, 152, 70, 6, 3), fill="#2a2a33")
    ic.path(rrect(120, 164, 50, 4, 2), fill="#8a8a94")
    ic.path(rrect(120, 174, 58, 4, 2), fill="#8a8a94")
    ic.solid(rrect(150, 188, 26, 20, 3), ic.lin([(0, "#fbe6a0"), (1, "#b8862a")], 0, 188, 0, 208), "#6a4a10", 0.8)
    ic.path("M150 198H176M163 188V208M156 192V204M170 192V204", stroke="#8a6410", sw=0.9)
    # glare on the holder
    ic.path("M60 100H120L76 232H50V110Z", fill="#ffffff", op=0.18)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
