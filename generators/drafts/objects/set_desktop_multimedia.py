"""Settings › Multimedia (preferences-desktop-multimedia): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a film frame and a pair of beamed notes.
b  Stage spotlight — a black theatre lantern on its yoke and pipe clamp, an amber gel in its frame, a soft beam of light.
c  3D glasses — white card cinema glasses with one red and one cyan lens, the arms folded back.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Stage spotlight", "c": "3D glasses"}


def a() -> str:
    return T.tile(Icon(), T.note_film)


def b() -> str:
    ic = Icon()
    ic.contact(150, 232, 90, 7, 0.45)
    # the beam: from the lens (lower right) down to a pool of light on the floor
    ic.path("M171 119L250 196Q240 234 196 234Q150 234 137 173Z", fill=ic.lin([(0, "#ffd890", 0.75), (1, "#ffd890", 0)], 154, 146, 210, 226))
    ic.path(ellipse(200, 226, 46, 9), fill=ic.rad([(0, "#ffe0a0", 0.9), (1, "#ffe0a0", 0)], 200, 226, 46, sy=0.2))
    # the pipe it hangs from, and the clamp
    ic.solid(rrect(14, 22, 228, 16, 8), ic.lin([(0, "#d8dce2"), (0.45, "#8a9098"), (1, "#3a3e44")], 0, 22, 0, 38), "#1a1c20")
    ic.solid(rrect(84, 16, 30, 30, 6), ic.lin([(0, "#4a4e56"), (1, "#14161a")], 0, 16, 0, 46), "#000")
    ic.solid(rrect(93, 44, 12, 18, 3), "#2a2c32", "#000")
    for x in (90, 108):
        ic.path(circle(x, 31, 3), fill="#9aa0a8")
    # the yoke: a U strap round the body
    ic.solid("M58 70Q58 58 70 58H128Q140 58 140 70V112H130V70Q130 68 128 68H70Q68 68 68 70V112H58Z", ic.lin([(0, "#3a3e46"), (1, "#101216")], 0, 58, 0, 112), "#000")
    # the lantern body, tilted down to the right
    with ic.group(transform="rotate(32 100 110)"):
        ic.solid(rrect(44, 82, 104, 60, 10), ic.lin([(0, "#4a4e56"), (0.4, "#24262c"), (1, "#0a0b0e")], 0, 82, 0, 142), "#000", 1.4)
        for k in range(6):
            ic.path(rrect(54 + k * 12, 86, 6, 14, 2), fill="#0a0b0e")
            ic.path(f"M{55 + k * 12} 87V99", stroke="#5a5e66", sw=1)
        ic.solid(rrect(30, 96, 18, 32, 4), ic.lin([(0, "#3a3e46"), (1, "#101216")], 0, 96, 0, 128), "#000")
        # front barrel, gel frame with amber gel, the lens
        ic.solid(rrect(146, 76, 16, 72, 4), ic.lin([(0, "#5a5e66"), (1, "#14161a")], 0, 76, 0, 148), "#000")
        ic.solid(rrect(160, 72, 10, 80, 3), ic.lin([(0, "#c8ccd2"), (1, "#5a5e66")], 0, 72, 0, 152), "#1a1c20")
        ic.solid(rrect(162, 80, 6, 64, 2), ic.lin([(0, "#ffd070"), (0.5, "#f0a030"), (1, "#c8701a")], 0, 80, 0, 144), "#7a3a08", 0.8)
        ic.path(rrect(162.6, 84, 2, 30, 1), fill="#fff", op=0.6)
        ic.solid(rrect(96, 140, 10, 14, 3), "#2a2c32", "#000")
        ic.path("M56 84H140", stroke="#7a7e86", sw=1.2)
        ic.solid(circle(99, 112, 7), ic.lin([(0, "#c8ccd2"), (1, "#4a4e56")], 92, 105, 106, 119), "#000")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 206, 112, 9, 0.5)
    # the arms, folded back behind the front, seen from slightly above
    for sgn in (-1, 1):
        x0 = 128 + sgn * 108
        ic.solid(poly([(x0, 98), (128 + sgn * 70, 150), (128 + sgn * 64, 160), (x0 - sgn * 8, 104)]),
                 ic.lin([(0, "#e8e4da"), (1, "#b8b2a4")], 0, 98, 0, 160), "#3a3630", 1.2)
    # the card front: a wide mask with two lens holes and a nose cut
    frame = ("M16 90Q16 78 30 78H226Q240 78 240 90V140Q240 170 214 172H170Q156 172 150 160L138 140Q128 130 118 140L106 160"
             "Q100 172 86 172H42Q16 170 16 140Z")
    holes = rrect(36, 96, 76, 58, 14) + " " + rrect(144, 96, 76, 58, 14)
    ic.path(frame, fill="#2a2620", stroke="#2a2620", sw=2.6, extra=' stroke-linejoin="round"')
    ic.path(frame + " " + holes, fill=ic.lin([(0, "#ffffff"), (0.6, "#f2eee4"), (1, "#d8d2c4")], 0, 78, 0, 172), extra=' fill-rule="evenodd"')
    ic.path("M30 80.5H226", stroke="#fff", sw=1.4)
    # lenses: red left, cyan right, a gleam on each
    for x, cols in ((36, ("#ff6a5a", "#d8201a", "#8a0a08")), (144, ("#7ae8f0", "#18b0c8", "#086a80"))):
        ic.solid(rrect(x, 96, 76, 58, 14), ic.lin([(0, cols[0]), (0.5, cols[1]), (1, cols[2])], x, 96, x + 76, 154), "#2a2620", 1)
        ic.path(f"M{x + 10} {124}Q{x + 12} 104 {x + 34} 102L{x + 44} 102Q{x + 20} 108 {x + 18} 126Z", fill="#fff", op=0.5)
    # printed dashes along the top edge of the card
    for k in range(9):
        ic.path(rrect(46 + k * 19, 84, 10, 4, 2), fill="#3a6ad0" if k % 2 else "#e04a3a")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
