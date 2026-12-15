"""Settings › Proxy (preferences-system-network-proxy): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with two globes and a relay box on the line between them.
b  Semaphore flags — a pair of red-and-yellow signal flags on wooden staffs, held crossed: a message passed on by hand.
c  Carrier pigeon — a grey pigeon in flight with a little brass message tube on its leg.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Semaphore flags", "c": "Carrier pigeon"}


def a() -> str:
    return T.tile(Icon(), T.globes_relay)


def flag(ic, x0, y0, x1, y1, wave):
    """A staff from (x0, y0) to (x1, y1); the flag hangs from its top end."""
    ic.path(f"M{x0} {y0}L{x1} {y1}", stroke="#2a1406", sw=8, extra=' stroke-linecap="round"')
    ic.path(f"M{x0} {y0}L{x1} {y1}", stroke="#b07a40", sw=5.4, extra=' stroke-linecap="round"')
    ic.path(f"M{x0 - 1} {y0 - 1}L{x1 - 1} {y1 - 1}", stroke="#e8b880", sw=1.4, op=0.7)
    # flag square: top-left at the staff tip; split on the diagonal, red over yellow
    s = 62
    p0 = (x1, y1)
    p1 = (x1 + wave * s, y1 + 10)
    p2 = (x1 + wave * s - 4, y1 + s + 8)
    p3 = (x1 + 2, y1 + s - 4)
    if wave < 0:
        p0, p1, p2, p3 = p0, p1, p2, p3
    outline = f"M{f(p0[0])} {f(p0[1])}Q{f((p0[0] + p1[0]) / 2)} {f(p0[1] - 8)} {f(p1[0])} {f(p1[1])}Q{f(p1[0] + wave * 6)} {f((p1[1] + p2[1]) / 2)} {f(p2[0])} {f(p2[1])}Q{f((p2[0] + p3[0]) / 2)} {f(p2[1] - 8)} {f(p3[0])} {f(p3[1])}Z"
    ic.solid(outline, "#f0c020", "#2a1a04", 1.3)
    tri = f"M{f(p0[0])} {f(p0[1])}Q{f((p0[0] + p1[0]) / 2)} {f(p0[1] - 8)} {f(p1[0])} {f(p1[1])}Q{f(p1[0] + wave * 6)} {f((p1[1] + p2[1]) / 2)} {f(p2[0])} {f(p2[1])}Z"
    ic.path(tri, fill=ic.lin([(0, "#ff5a4a"), (1, "#b81a12")], p0[0], p0[1], p2[0], p2[1]))
    ic.path(f"M{f((p0[0] + p1[0]) / 2)} {f(p0[1] - 2)}Q{f((p0[0] + p1[0]) / 2 + wave * 6)} {f((p0[1] + p2[1]) / 2)} {f((p3[0] + p2[0]) / 2)} {f(p2[1] - 6)}",
            stroke="#000", sw=6, op=0.12)


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 70, 7, 0.45)
    flag(ic, 150, 232, 84, 44, -1)
    flag(ic, 106, 232, 172, 44, 1)
    for x in (110, 146):
        ic.solid(circle(x, 222, 6), "#5a3014", "#1a0804", 1)
    return ic.svg()


def c() -> str:
    ic = Icon()
    # no floor shadow: it flies. Wings up, body slanting up to the right.
    grey = lambda x0, y0, x1, y1: ic.lin([(0, "#d8dce4"), (0.5, "#9aa2b0"), (1, "#5a6270")], x0, y0, x1, y1)
    # far wing
    ic.solid("M120 116C130 70 160 34 210 22C200 40 196 52 200 62C186 70 176 84 170 104Z", grey(120, 22, 210, 116), "#1a1e26", 1.3)
    # tail fan
    ic.solid("M70 148L18 176L22 188L30 184L34 196L46 186L54 192L84 160Z", grey(18, 148, 84, 196), "#1a1e26", 1.3)
    for k in range(4):
        ic.path(f"M{74 - k * 3} {154 + k * 2}L{26 + k * 6} {184 + k * 2}", stroke="#5a6270", sw=1, op=0.7)
    ic.path("M24 182L34 194L46 186", stroke="#2a2e36", sw=3)
    # body
    body = "M60 150C70 124 110 104 160 100C180 98 196 88 204 76C214 70 226 74 228 84C230 96 220 102 214 110C200 140 160 166 110 168C86 170 66 164 60 150Z"
    ic.solid(body, ic.lin([(0, "#e8ecf2"), (0.6, "#a8b0bc"), (1, "#6a7280")], 0, 70, 0, 170), "#1a1e26", 1.4)
    # iridescent neck
    ic.path("M196 84C206 98 206 114 190 126C184 112 186 96 196 84Z", fill=ic.lin([(0, "#4ab890"), (0.5, "#7a5ab8"), (1, "#3a8a8a")], 186, 84, 206, 126), op=0.9)
    # head, eye, beak with its white cere
    ic.solid(circle(218, 84, 14), grey(204, 70, 232, 98), "#1a1e26", 1.2)
    ic.solid(circle(222, 80, 4), "#f09030", "#000", 0.8)
    ic.path(circle(222, 80, 1.8), fill="#000")
    ic.solid(poly([(230, 86), (248, 92), (230, 94)]), "#3a3030", "#000", 0.8)
    ic.path(ellipse(232, 86, 3, 2), fill="#f4f0e8")
    # near wing raised, with two dark bars
    ic.solid("M118 124C110 76 120 36 150 12C158 30 170 40 184 44C170 60 160 84 158 112Z", grey(110, 12, 184, 124), "#1a1e26", 1.3)
    for k in range(5):
        ic.path(f"M{150 + k * 6} {18 + k * 6}L{132 + k * 4} {60 + k * 8}", stroke="#5a6270", sw=1.2, op=0.8)
    ic.path("M126 96C134 82 150 74 162 74", stroke="#2a2e36", sw=4, op=0.8)
    ic.path("M122 110C130 98 146 90 160 90", stroke="#2a2e36", sw=4, op=0.8)
    # legs tucked, with the brass tube
    ic.path("M126 166L118 186M138 164L134 184", stroke="#c84a4a", sw=3.4, extra=' stroke-linecap="round"')
    ic.solid(rrect(112, 176, 24, 10, 4), ic.lin([(0, "#fff0b0"), (0.5, "#c8a040"), (1, "#6a4a08")], 0, 176, 0, 186), "#2a1a04", 1)
    ic.path("M116 181H132", stroke="#6a4a08", sw=1)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
