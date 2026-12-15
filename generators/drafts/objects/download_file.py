"""Download files (torrent, NZB, Metalink, partial downloads): three different objects.
a  Arriving page — the top of the page already printed, the rest still a dotted outline, a progress bar across; the type on a blue band.
b  Parachute drop — a striped parachute lowering a wooden crate on its cords, the type stencilled on the crate.
c  Crane hook — a steel hook on its cable lowering a canvas sack tied at the neck, the type printed on the sack.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, f, shade, mix, polar
from .shapes import ellipse
from . import doc as D
from . import letters as L

TITLES = {"a": "Arriving page", "b": "Parachute drop", "c": "Crane hook"}
BLUE = "#2f78c8"
LABEL = "TORR"


def a() -> str:
    """IC2 (2026-11-25, "improve detail and edges"): the printed top half, the progress bar, and the part that has not
    arrived yet as faint ghost lines behind a big printed down-arrow (one filled shape, one rim) so it reads at 32 px."""
    ic = Icon()
    box = D.sheet(ic)
    ic.path(rrect(60, 30, 80, 8, 2), fill="#2a2a33")
    D.lines(ic, 60, 46, 136, 5, 8, short=5)
    # progress bar: a groove, the filled part, its gloss
    ic.path(rrect(60, 88, 136, 12, 6), fill="#d8dce2", stroke="#8a9098", sw=1.2)
    ic.path(rrect(61.5, 89.5, 84, 9, 4.5), fill=ic.lin([(0, "#8ac0f8"), (0.5, BLUE), (1, "#1a4a92")], 0, 89, 0, 99))
    # ghost lines of the rest of the page
    for y in range(112, 192, 10):
        for k in range(9):
            ic.path(rrect(60 + k * 15, y, 10, 3, 1.5), fill="#e0e3e8")
    # the arrow, printed in the page's blue
    arrow = "M110 108H146V144H166L128 186L90 144H110Z"
    ic.solid(arrow, ic.lin([(0, "#8ac0f8"), (0.55, BLUE), (1, "#1a4a92")], 0, 108, 0, 186), "#123a78", 1.2)
    ic.path("M112.5 110.5H143.5", stroke="#ffffff", sw=1.4, op=0.6)
    D.foot_label(ic, LABEL, BLUE, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 238, 54, 6, 0.4)
    # canopy: a dome of alternating panels with a scalloped hem
    cx, cy, r = 128, 86, 92
    n = 8
    for k in range(n):
        a0, a1 = 180 + k * 180 / n, 180 + (k + 1) * 180 / n
        x0, y0 = polar(cx, cy, r, a0); x1, y1 = polar(cx, cy, r, a1)
        col = "#e04a3a" if k % 2 == 0 else "#f6f2ea"
        hem = f"Q{f((x0 + x1) / 2)} {f(cy + 14)} {f(x0)} {f(cy)}"
        ic.solid(f"M{f(cx)} {f(cy - r * 0.15)}L{f(x0)} {f(y0 * 0.55 + cy * 0.45)}"
                 f"A{r} {r * 0.6} 0 0 1 {f(x1)} {f(y1 * 0.55 + cy * 0.45)}Z",
                 ic.lin([(0, shade(col, 0.15)), (1, shade(col, -0.18))], 0, cy - r * 0.6, 0, cy), "#3a1410", 0.9)
    ic.solid(f"M{cx - r} {cy}Q{cx} {cy - 30} {cx + r} {cy}Q{cx} {cy + 6} {cx - r} {cy}Z", "#c8c2b4", "#3a1410", 0.9)
    ic.path(f"M{cx - r + 14} {cy - 30}A{r} {r * 0.6} 0 0 1 {cx - 20} {cy - r * 0.55}", stroke="#fff", sw=2, op=0.6)
    # cords from the hem to the crate's corners
    for x0, x1 in ((cx - r + 4, 100), (cx - 46, 104), (cx + 46, 152), (cx + r - 4, 156)):
        ic.path(f"M{x0} {cy + 2}L{x1} 168", stroke="#3a3a3a", sw=1.2)
    # crate
    ic.solid("M96 166H160V224H96Z", ic.lin([(0, "#d8a868"), (1, "#a8763a")], 96, 0, 160, 0), "#3a2008", 1.2)
    for y in (178, 192, 206):
        ic.path(f"M97 {y}H159", stroke="#7a4a1a", sw=1)
    ic.solid("M96 166H104V224H96ZM152 166H160V224H152Z", ic.lin([(0, "#c89a5a"), (1, "#8a5a2a")], 96, 0, 160, 0), "#3a2008", 0.8)
    ic.add(L.label(LABEL, 128, 196, 12, "#2a1404", 44))
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 240, 72, 7, 0.5)
    steel = lambda x0, x1: ic.lin([(0, "#4a4f56"), (0.4, "#e8ebee"), (1, "#3a3e44")], x0, 0, x1, 0)
    # cable down from the top, the hook block
    ic.path("M128 0V44", stroke="#1e2024", sw=6)
    ic.path("M128 0V44", stroke="#8a9098", sw=3.6)
    for k in range(9):
        ic.path(f"M126 {k * 5}l4 3", stroke="#3a3e44", sw=0.9)
    ic.solid(rrect(108, 40, 40, 34, 6), ic.lin([(0, "#f2b81e"), (0.5, "#e0961a"), (1, "#8a5a0a")], 108, 0, 148, 0), "#3a2404", 1.2)
    ic.path(rrect(114, 50, 28, 6, 3), fill="#1e1f22")
    ic.solid("M124 72H132V84H124Z", steel(124, 132), "#1e2024", 0.9)
    # the hook: a thick J of steel
    hook = "M122 84H134V96C134 112 160 112 160 96V92H170V96C170 124 124 128 122 98Z"
    ic.solid(hook, steel(120, 170), "#1e2024", 1.2)
    # the sack hanging from the hook by its tied neck
    ic.solid("M134 100C128 104 120 108 118 118L138 118C136 110 136 106 134 100Z", "#c8a878", "#4a3418", 0.9)
    ic.solid(rrect(114, 114, 30, 10, 4), "#8a5a2a", "#3a2008", 0.9)
    sack = "M118 122C78 130 52 170 58 208C62 232 98 238 130 238C162 238 196 232 200 208C206 170 180 130 140 122Z"
    ic.solid(sack, ic.rad([(0, "#f2e2c0"), (0.6, "#d6bc8a"), (1, "#9a7a48")], 108, 160, 110), "#4a3418", 1.3)
    for k in range(6):
        ic.path(f"M{96 + k * 14} {140 + abs(k - 2.5) * 6}Q{100 + k * 12} 190 {92 + k * 15} 232", stroke="#a88a5a", sw=1, op=0.6)
    # stencilled down arrow and the type
    ic.path("M114 156h28v18h12l-26 22l-26 -22h12Z", fill="#2a5aa8", op=0.85)
    ic.add(L.label(LABEL, 128, 214, 15, "#2a5aa8", 84))
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
