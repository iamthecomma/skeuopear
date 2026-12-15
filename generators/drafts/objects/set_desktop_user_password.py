"""Settings › Password & Account (preferences-desktop-user-password): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a gold padlock.
b  Speakeasy hatch — a studded oak door with its little sliding hatch open, two eyes peering out: "what's the password?"
c  Locked diary — a small red leather diary with gilt page edges, its brass strap lock shut, the tiny key on a ribbon.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Speakeasy hatch", "c": "Locked diary"}


def a() -> str:
    return T.tile(Icon(), T.padlock)


def b() -> str:
    ic = Icon()
    ic.contact(128, 234, 96, 6, 0.45)
    # oak door: vertical planks under an arched top, iron straps and studs
    door = "M38 232V92C38 44 80 16 128 16C176 16 218 44 218 92V232Z"
    ic.solid(door, ic.lin([(0, "#a87040"), (0.5, "#7a4a22"), (1, "#4a2a10")], 38, 0, 218, 0), "#1a0c04", 1.5)
    for x in (70, 102, 134, 166, 198):
        ic.path(f"M{x} {24 if 80 < x < 180 else 40}V232", stroke="#3a1e0a", sw=1.6)
    for y in (64, 196):
        ic.solid(rrect(40, y, 176, 12, 2), ic.lin([(0, "#4a4e56"), (1, "#14161a")], 0, y, 0, y + 12), "#000", 1)
        for k in range(8):
            ic.solid(circle(52 + k * 22, y + 6, 3), ic.rad([(0, "#c8ccd2"), (1, "#3a3e44")], 51 + k * 22, y + 5, 3.4), "#000", 0.6)
    # the hatch: iron frame, open, dark inside, two eyes and brows looking sideways
    ic.solid(rrect(84, 92, 88, 56, 4), ic.lin([(0, "#5a5e66"), (1, "#1a1c20")], 0, 92, 0, 148), "#000", 1.4)
    ic.path(rrect(92, 100, 72, 40, 2), fill=ic.lin([(0, "#0a0604"), (1, "#2a1a10")], 0, 100, 0, 140))
    for x in (114, 142):
        ic.solid(ellipse(x, 122, 10, 6), "#f4ecd8", "#000", 0.8)
        ic.path(circle(x + 4, 122, 4), fill="#3a2a1a")
        ic.path(circle(x + 4, 122, 1.8), fill="#000")
        ic.path(f"M{x - 11} 112Q{x} {106 if x < 128 else 109} {x + 11} 110", stroke="#3a2a1a", sw=3, extra=' stroke-linecap="round"')
    # its sliding cover pushed aside on a rail
    ic.path("M80 88H200M80 152H200", stroke="#14161a", sw=3)
    ic.solid(rrect(172, 92, 32, 56, 3), ic.lin([(0, "#6a6e76"), (1, "#24262c")], 172, 0, 204, 0), "#000", 1.2)
    ic.solid(rrect(184, 114, 8, 12, 3), "#c8ccd2", "#000", 0.8)
    # ring handle and a keyhole lower down
    ic.solid(ring(70, 150, 13, 9), ic.lin([(0, "#c8ccd2"), (1, "#3a3e44")], 57, 137, 83, 163), "#000", 1, extra=' fill-rule="evenodd"')
    ic.solid(circle(70, 136, 5), "#3a3e44", "#000", 0.8)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 222, 100, 9, 0.5)
    with ic.group(transform="rotate(-8 128 128)"):
        # back cover, gilt page block, front cover
        ic.solid(rrect(48, 40, 156, 178, 8), "#5a0e10", "#1a0204", 1.4)
        ic.solid(poly([(56, 46), (196, 46), (202, 52), (202, 212), (56, 212)]), ic.lin([(0, "#fff0b0"), (0.5, "#d8a838"), (1, "#8a6010")], 196, 0, 204, 0), "#3a2804", 1)
        for k in range(14):
            ic.path(f"M198 {54 + k * 11}H202", stroke="#8a6010", sw=0.8)
        ic.solid(rrect(40, 34, 154, 176, 8), ic.lin([(0, "#d84a4a"), (0.5, "#a81e22"), (1, "#6a0c10")], 40, 34, 194, 210), "#1a0204", 1.4)
        ic.path(rrect(52, 46, 130, 152, 4), stroke="#e8c050", sw=1.6)
        ic.path(rrect(56, 50, 122, 144, 3), stroke="#e8c050", sw=0.8)
        ic.path("M48 35.5H186", stroke="#ff9a9a", sw=1.2)
        # a gilt heart-lily ornament in the middle of the cover
        ic.path("M117 98C117 86 100 86 100 100C100 112 117 120 117 128C117 120 134 112 134 100C134 86 117 86 117 98Z", fill="#e8c050")
        ic.path("M108 140H126M117 132V150", stroke="#e8c050", sw=2.4)
        # spine shading at the left
        ic.path(rrect(40, 34, 14, 176, 6), fill="#000", op=0.25)
        # strap from the back over the front edge to the lock plate
        ic.solid(rrect(160, 110, 50, 24, 4), ic.lin([(0, "#8a1418"), (1, "#4a0608")], 0, 110, 0, 134), "#1a0204", 1.2)
        ic.solid(rrect(162, 102, 40, 40, 6), ic.lin([(0, "#fff0b0"), (0.5, "#d8a838"), (1, "#7a5408")], 162, 102, 202, 142), "#3a2804", 1.2)
        ic.path(circle(182, 118, 4.4) + " " + poly([(179, 120), (185, 120), (186, 132), (178, 132)]), fill="#2a1a04")
    # the little key hanging on a ribbon over the top edge
    ic.path("M146 20C150 40 136 54 140 70", stroke="#2a3a8a", sw=4, extra=' stroke-linecap="round"')
    ic.solid(ring(140, 78, 8, 4.5), ic.lin([(0, "#fff0b0"), (1, "#7a5408")], 132, 70, 148, 86), "#3a2804", 1, extra=' fill-rule="evenodd"')
    ic.solid(poly([(138, 86), (142, 86), (142, 108), (148, 108), (148, 112), (142, 112), (142, 116), (146, 116), (146, 120), (138, 120)]),
             ic.lin([(0, "#fff0b0"), (1, "#7a5408")], 138, 0, 148, 0), "#3a2804", 1)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
