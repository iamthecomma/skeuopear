"""Settings › Apps & Windows (applications-all): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a 3×3 grid of coloured squares.
b  Apothecary cabinet — a walnut chest of many small drawers, each with a brass pull and a little label frame.
c  Multi-tool — a red pocket multi-tool with its blades and tools fanned open (no cross or brand mark).
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Apothecary cabinet", "c": "Multi-tool"}


def a() -> str:
    return T.tile(Icon(), T.grid3)


def b() -> str:
    ic = Icon()
    ic.contact(128, 236, 108, 8, 0.6)
    wal = lambda x0, x1: ic.lin([(0, "#a8683a"), (0.5, "#7a4422"), (1, "#4a260e")], x0, 0, x1, 0)
    ic.solid(rrect(14, 12, 228, 16, 4), ic.lin([(0, "#b87a48"), (1, "#5a2e12")], 0, 12, 0, 28), "#1e0e04", 1.3)
    ic.solid(rrect(22, 26, 212, 196, 3), wal(22, 234), "#1e0e04", 1.4)
    ic.solid(rrect(18, 220, 220, 12, 3), ic.lin([(0, "#8a5028"), (1, "#3a1c08")], 0, 220, 0, 232), "#1e0e04", 1.2)
    for x in (26, 220):
        ic.solid(rrect(x, 230, 10, 8, 2), "#3a1c08", "#0e0602", 0.8)
    cols, rows = 4, 5
    w, h = 46, 34
    for r in range(rows):
        for c in range(cols):
            x, y = 32 + c * (w + 3.4), 34 + r * (h + 3.4)
            ic.solid(rrect(x, y, w, h, 2), ic.lin([(0, "#c88a52"), (0.5, "#a86a38"), (1, "#7a4a22")], 0, y, 0, y + h), "#2a1406", 1)
            ic.path(f"M{x + 2} {y + 1.4}H{x + w - 2}", stroke="#f0c088", sw=1, op=0.7)
            # label frame with a card
            ic.solid(rrect(x + 12, y + 6, 22, 10, 1.5), ic.lin([(0, "#fff0b0"), (1, "#8a6a10")], 0, y + 6, 0, y + 16), "#3a2a04", 0.8)
            ic.path(rrect(x + 14, y + 8, 18, 6, 1), fill="#f8f0da")
            ic.path(f"M{x + 16} {y + 11}H{x + 16 + 4 + (r * 3 + c * 5) % 10}", stroke="#5a5048", sw=1)
            # knob
            ic.solid(circle(x + w / 2, y + 24, 4.4), ic.rad([(0, "#fff4c0"), (0.5, "#d8a838"), (1, "#6a4a0a")], x + w / 2 - 1.5, y + 22.5, 5.5), "#3a2a04", 0.9)
    # one drawer pulled out a little
    x, y = 32 + 2 * (w + 3.4), 34 + 2 * (h + 3.4)
    ic.path(rrect(x - 1, y + h - 2, w + 2, 6, 1), fill="#1e0e04", op=0.6)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 214, 104, 8, 0.6)
    steel = lambda x0, y0, x1, y1: ic.lin([(0, "#ffffff"), (0.4, "#c9ccd1"), (1, "#5a5f66")], x0, y0, x1, y1)
    px, py = 76, 164   # pivot of the tools (left end of the handle)
    # tools fanned out above the handle, back ones first
    tools = [(-62, "blade", 112), (-38, "saw", 100), (-16, "bottle", 82), (-88, "awl", 90), (8, "small", 74)]
    for ang, kind, L in sorted(tools, key=lambda t: t[0]):
        with ic.group(transform=f"rotate({ang} {px} {py})"):
            if kind == "blade":
                d = f"M{px} {py - 8}H{px + L - 30}C{px + L - 8} {py - 8} {px + L} {py - 2} {px + L + 4} {py + 2}C{px + L - 20} {py + 8} {px + 20} {py + 8} {px} {py + 7}Z"
                ic.solid(d, steel(0, py - 8, 0, py + 8), "#1e2024", 1.2)
                ic.path(f"M{px + 10} {py + 1}H{px + L - 20}", stroke="#8a9098", sw=1)
            elif kind == "saw":
                pts = [(px, py - 6), (px + L, py - 6), (px + L + 4, py)]
                for k in range(int(L / 7)):
                    x = px + L - k * 7
                    pts += [(x - 3.5, py + 9), (x - 7, py + 5)]
                pts += [(px, py + 5)]
                ic.solid(poly(pts), steel(0, py - 6, 0, py + 9), "#1e2024", 1.1)
            elif kind == "bottle":
                d = f"M{px} {py - 6}H{px + L - 14}C{px + L} {py - 6} {px + L + 4} {py + 6} {px + L - 6} {py + 8}L{px + L - 12} {py + 2}H{px + L - 22}V{py + 6}H{px}Z"
                ic.solid(d, steel(0, py - 6, 0, py + 8), "#1e2024", 1.1)
            elif kind == "awl":
                ic.solid(poly([(px, py - 5), (px + L - 20, py - 4), (px + L, py), (px + L - 20, py + 4), (px, py + 5)]), steel(0, py - 5, 0, py + 5), "#1e2024", 1)
            else:
                ic.solid(f"M{px} {py - 5}H{px + L - 8}A5 5 0 0 1 {px + L - 8} {py + 5}H{px}Z", steel(0, py - 5, 0, py + 5), "#1e2024", 1)
                ic.path(f"M{px + L - 14} {py - 2}H{px + L - 4}", stroke="#5a5f66", sw=1.6)
    # corkscrew peeking from the back end
    ic.path(f"M206 160C214 150 222 160 214 168C206 176 214 186 222 178", stroke="#1e2024", sw=5.4, extra=' stroke-linecap="round"')
    ic.path(f"M206 160C214 150 222 160 214 168C206 176 214 186 222 178", stroke="#d8dbe0", sw=3, extra=' stroke-linecap="round"')
    # the handle: red scales over a steel liner, with rivets
    ic.solid(rrect(52, 168, 166, 22, 11), steel(0, 168, 0, 190), "#1e2024", 1.2)
    ic.solid(rrect(48, 152, 170, 30, 15), ic.lin([(0, "#f07060"), (0.3, "#d0281e"), (0.8, "#8a1008"), (1, "#5a0804")], 0, 152, 0, 182), "#2a0402", 1.4)
    ic.path("M60 155H206", stroke="#ffc0b0", sw=1.8, op=0.8, extra=' stroke-linecap="round"')
    for x in (px, 196):
        ic.solid(circle(x, 167, 5), ic.rad([(0, "#fff"), (0.5, "#c9ccd1"), (1, "#5a5f66")], x - 1.5, 165.5, 6), "#1e2024", 1)
    # key ring
    ic.path(ring(36, 168, 14, 10), fill="#c9ccd1", stroke="#1e2024", sw=1.2, extra=' fill-rule="evenodd"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
