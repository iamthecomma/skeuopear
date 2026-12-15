"""Documents that belong to one program (Blender, Kdenlive, GPX tracks, passes, VPN profiles …): three different objects.
a  Printed page — a project printout: the program's tile in the corner, a route on a small map, a curve and notes; the type on a slate band.
b  Clasp envelope — a manila envelope closed with a brass butterfly clasp, the type on its window label.
c  Ring binder — a blue vinyl binder with a clear spine pocket and a finger hole, the type on the pocket's card.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, f, shade, mix
from . import doc as D
from . import letters as L

TITLES = {"a": "Printed page", "b": "Clasp envelope", "c": "Ring binder"}
SLATE = "#5a6878"
LABEL = "GPX"


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    # the program's tile (a generic one: a gear on a gradient)
    ic.solid(rrect(60, 30, 34, 34, 8), ic.lin([(0, "#f0a85a"), (1, "#c0602a")], 0, 30, 0, 64), "#4a1e04", 0.9)
    ic.path(circle(77, 47, 9) + " " + circle(77, 47, 4), fill="#ffffff", extra=' fill-rule="evenodd"')
    for k in range(8):
        ic.path(f"M77 47m-2 -12h4v5h-4Z", fill="#ffffff", extra=f' transform="rotate({k * 45} 77 47)"')
    ic.path(rrect(102, 36, 54, 6, 3), fill="#2a2a33")
    ic.path(rrect(102, 48, 36, 3.4, 1.7), fill="#8a8a94")
    # a small map with a route
    ic.path(rrect(60, 74, 76, 62, 2), fill="#e6eed8", stroke="#9aa890", sw=1)
    ic.path("M60 118C78 112 84 122 100 116S124 104 136 108V136H60Z", fill="#bcd8f0")
    ic.path("M84 74V136M60 96H136", stroke="#ffffff", sw=2.4)
    ic.path("M68 128C76 112 90 108 96 96S118 84 128 82", stroke="#d0402e", sw=2.2, extra=' stroke-linecap="round" stroke-dasharray="5 3"')
    ic.path(circle(68, 128, 3.4), fill="#2f8a4c")
    ic.path("M128 82m-3.4 0a3.4 3.4 0 1 0 6.8 0a3.4 3.4 0 1 0 -6.8 0Z", fill="#d0402e")
    # a curve beside it
    ic.path("M144 136V76M144 136H196", stroke="#8a8f96", sw=1)
    ic.path("M146 126C156 124 160 96 170 98S184 86 194 80", stroke="#3a78c8", sw=2, extra=' stroke-linecap="round"')
    D.lines(ic, 60, 146, 136, 4, 8, short=4)
    D.foot_label(ic, LABEL, SLATE, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 234, 96, 7, 0.5)
    manila = ic.lin([(0, "#f2d79a"), (1, "#d4b06a")], 0, 20, 0, 232)
    ic.solid(rrect(34, 20, 188, 212, 3), manila, "#6a4e18", 1.2)
    ic.path("M37 21.4H219", stroke="#fff4d0", sw=1.2, op=0.8)
    # the flap folded over the top, a gummed edge, its shadow
    ic.path("M34 96L128 112L222 96V100L128 117L34 100Z", fill="#000", op=0.12)
    ic.solid("M34 20H222V96L128 112L34 96Z", ic.lin([(0, "#e8c886"), (1, "#c8a25a")], 0, 20, 0, 112), "#6a4e18", 1.1)
    ic.path("M38 94L128 109L218 94", stroke="#a88440", sw=1)
    # butterfly clasp: a brass eyelet with two prongs folded over the flap's hole
    ic.solid(circle(128, 100, 10), ic.lin([(0, "#fbe6a0"), (1, "#a8862a")], 0, 90, 0, 110), "#4a3208", 1)
    ic.path(circle(128, 100, 3.6), fill="#6a4e18")
    ic.solid("M128 100L104 92Q100 100 104 108Z", ic.lin([(0, "#fbe6a0"), (1, "#b8902a")], 0, 92, 0, 108), "#4a3208", 0.9)
    ic.solid("M128 100L152 92Q156 100 152 108Z", ic.lin([(0, "#fbe6a0"), (1, "#b8902a")], 0, 92, 0, 108), "#4a3208", 0.9)
    # window label
    ic.solid(rrect(64, 140, 128, 60, 4), ic.lin([(0, "#ffffff"), (1, "#eeeae0")], 0, 140, 0, 200), "#6a6050", 0.9)
    ic.add(L.label(LABEL, 128, 162, 20, "#22222a", 110))
    ic.path(rrect(84, 182, 88, 3.4, 1.7), fill="#6a6a72")
    ic.path(rrect(96, 190, 64, 3.4, 1.7), fill="#9a9aa4")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 238, 82, 7, 0.55)
    vinyl = ic.lin([(0, "#1a3a78"), (0.2, "#3a6ac8"), (0.5, "#2a58b0"), (1, "#122a5a")], 64, 0, 200, 0)
    # binder seen from the spine side: the spine face and the front cover's edge
    ic.solid("M180 18L204 28V232L180 244Z", ic.lin([(0, "#2a58b0"), (1, "#0e2050")], 180, 0, 204, 0), "#06102a", 1.2)
    ic.solid(rrect(60, 18, 124, 226, 6), vinyl, "#06102a", 1.3)
    ic.path("M66 19.4H178", stroke="#a8c8f8", sw=1.2, op=0.6)
    for x in (70, 174):
        ic.path(f"M{x} 22V240", stroke="#0e2050", sw=1, op=0.6)
    # clear pocket with its card and the type
    ic.solid(rrect(80, 46, 84, 112, 3), ic.lin([(0, "#ffffff"), (1, "#eceae4")], 0, 46, 0, 158), "#8a8f96", 0.9)
    ic.path("M80 60H164", stroke="#d0402e", sw=1.6)
    ic.add(L.label(LABEL, 122, 90, 22, "#22222a", 70))
    ic.path(rrect(94, 112, 56, 3.4, 1.7), fill="#6a6a72")
    ic.path(rrect(100, 122, 44, 3.4, 1.7), fill="#9a9aa4")
    ic.path(rrect(78, 44, 88, 116, 4), fill="#cfe2ff", op=0.22)
    ic.path("M84 46H120L84 120Z", fill="#ffffff", op=0.3)
    # finger hole with a metal ring
    ic.solid(circle(122, 202, 16) + " " + circle(122, 202, 11), ic.lin([(0, "#f4f6f8"), (1, "#7a8088")], 0, 186, 0, 218), "#2a2e34", 1,
             extra=' fill-rule="evenodd"')
    ic.path(circle(122, 202, 11), fill=ic.lin([(0, "#06102a"), (1, "#1a3a78")], 0, 191, 0, 213))
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
