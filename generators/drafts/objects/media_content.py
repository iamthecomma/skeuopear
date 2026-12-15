"""Content found on inserted media (audio CD, DVD video, blank discs, camera cards, software discs): three different objects.
a  Keep case — a tall dark-blue disc case, its cover sheet under the clear sleeve: a disc picture and the type as the title.
b  Disc spindle — a stack of discs on a spindle under a clear dome (a "cake box"), the type on the base.
c  Disc caddy — a flat cartridge with a sliding metal shutter and a window onto the disc, the type on its sticker.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, ring, f, shade, mix
from .shapes import ellipse
from . import doc as D
from . import letters as L

TITLES = {"a": "Keep case", "b": "Disc spindle", "c": "Disc caddy"}
LABEL = "DVD"


def disc(ic: Icon, cx, cy, r, rim="#3a3e44"):
    ic.path(circle(cx, cy, r), fill=ic.lin([(0, "#e8f0f8"), (0.25, "#c0a8e0"), (0.45, "#f8f8f8"), (0.6, "#a8d8e8"),
                                             (0.8, "#f0e0b0"), (1, "#c8ccd4")], cx - r, cy - r, cx + r, cy + r),
            stroke=rim, sw=1.2)
    ic.path(ring(cx, cy, r * 0.34, r * 0.3), fill="#9aa0a8", extra=' fill-rule="evenodd"')
    ic.path(circle(cx, cy, r * 0.3), fill="#e8eaee")
    ic.path(circle(cx, cy, r * 0.11), fill="#2a2c30")
    ic.path(f"M{f(cx - r * 0.7)} {f(cy - r * 0.45)}A{f(r * 0.84)} {f(r * 0.84)} 0 0 1 {f(cx + r * 0.1)} {f(cy - r * 0.83)}",
            stroke="#fff", sw=2, op=0.7)


def a() -> str:
    ic = Icon()
    ic.contact(128, 240, 82, 7, 0.55)
    ic.solid(rrect(50, 10, 158, 226, 8), ic.lin([(0, "#1a3a78"), (0.06, "#3a6ac8"), (0.14, "#1e4a98"), (1, "#0e2050")], 50, 0, 208, 0),
             "#06102a", 1.3)
    # cover sheet: deep night sky, a big disc rising, the title band with the type
    ic.path(rrect(62, 16, 140, 214, 3), fill=ic.lin([(0, "#0e1830"), (0.6, "#2a3a78"), (1, "#5a3a78")], 0, 16, 0, 230))
    for (x, y) in ((80, 40), (170, 56), (120, 30), (186, 110), (74, 120)):
        ic.path(circle(x, y, 1.4), fill="#ffffff", op=0.8)
    disc(ic, 132, 140, 50, rim="#0a0e1e")
    ic.path("M62 186H202V230H62Z", fill="#000", op=0.45)
    ic.add(L.label(LABEL, 132, 204, 22, "#ffffff", 120))
    ic.path(rrect(108, 220, 48, 3, 1.5), fill="#c8c8d8")
    # clear sleeve glare and the spine ridge
    ic.path("M62 16H110L62 120Z", fill="#ffffff", op=0.18)
    ic.path("M56 12V234", stroke="#8ab0f0", sw=1.2, op=0.5)
    return ic.svg()


def b() -> str:
    ic = Icon()
    cx = 128
    ic.contact(cx, 230, 100, 9, 0.55)
    # base
    ic.solid(f"M{cx - 96} 200V214A96 20 0 0 0 {cx + 96} 214V200Z", ic.lin([(0, "#0e0f11"), (0.4, "#4a4f56"), (1, "#0a0b0c")], cx - 96, 0, cx + 96, 0),
             "#000", 1.2)
    ic.path(ellipse(cx, 200, 96, 20), fill=ic.lin([(0, "#3a3e44"), (1, "#16181b")], 0, 180, 0, 220), stroke="#000", sw=1.4)
    # the stack of discs (their edges), then the top disc in perspective, the spindle
    for k in range(18):
        y = 194 - k * 5
        ic.path(f"M{cx - 78} {y}A78 16 0 0 0 {cx + 78} {y}", stroke=("#c8ccd4" if k % 2 else "#9aa0a8"), sw=3.2)
    top = 194 - 17 * 5
    ic.path(ellipse(cx, top, 78, 16), fill=ic.lin([(0, "#e8f0f8"), (0.3, "#c0a8e0"), (0.5, "#f8f8f8"), (0.7, "#a8d8e8"), (1, "#f0e0b0")],
                                                   cx - 78, 0, cx + 78, 0), stroke="#3a3e44", sw=1.2)
    ic.path(ellipse(cx, top, 26, 5.4), fill="#e8eaee", stroke="#9aa0a8", sw=1)
    ic.solid(f"M{cx - 7} {top}V{top - 40}A7 2 0 0 1 {cx + 7} {top - 40}V{top}Z",
             ic.lin([(0, "#16181b"), (0.4, "#5a6068"), (1, "#0e0f11")], cx - 7, 0, cx + 7, 0), "#000", 1)
    # clear dome over everything
    dome = f"M{cx - 88} 200V64A88 22 0 0 1 {cx + 88} 64V200"
    ic.path(dome + "Z", fill="#dfeaf6", op=0.16)
    ic.path(dome, stroke="#a8c0d8", sw=1.6, op=0.8)
    ic.path(ellipse(cx, 64, 88, 22), fill="#ffffff", op=0.12, stroke="#a8c0d8", sw=1.4)
    ic.path(f"M{cx - 76} 76V188", stroke="#ffffff", sw=5, op=0.35, extra=' stroke-linecap="round"')
    D.plate(ic, cx, 214, 76, 18, LABEL, screws=False)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 236, 104, 8, 0.55)
    ic.solid(rrect(18, 18, 220, 214, 10), ic.lin([(0, "#4a4f56"), (0.5, "#2a2d31"), (1, "#16181b")], 0, 18, 0, 232), "#000", 1.4)
    ic.path("M26 19.4H230", stroke="#9aa0a8", sw=1.2, op=0.7)
    # window onto the disc (a round opening covered by clear plastic)
    ic.path(circle(128, 108, 84), fill="#0e0f11")
    disc(ic, 128, 108, 80, rim="#000")
    ic.path(circle(128, 108, 84), fill="#cfe2ff", op=0.15)
    ic.path("M60 60A84 84 0 0 1 128 24L70 120Z", fill="#ffffff", op=0.14)
    # metal shutter slid half open across the lower part
    ic.solid("M30 168H226V222H30Z", ic.lin([(0, "#f4f6f8"), (0.5, "#b8bec6"), (1, "#7a8088")], 0, 168, 0, 222), "#2a2e34", 1.1)
    for k in range(10):
        ic.path(f"M{40 + k * 18} 172V218", stroke="#9aa0a8", sw=1, op=0.6)
    # sticker on the shutter
    ic.solid(rrect(74, 176, 108, 38, 3), ic.lin([(0, "#ffffff"), (1, "#eceae4")], 0, 176, 0, 214), "#6a6a72", 0.8)
    ic.path("M74 184H182", stroke="#3a78c8", sw=2)
    ic.add(L.label(LABEL, 128, 199, 16, "#22222a", 96))
    # write-protect tab and grip notches
    ic.solid(rrect(206, 30, 16, 10, 2), "#d0402e", "#3a0604", 0.8)
    for y in (64, 76, 88):
        ic.path(f"M18 {y}h6v6h-6Z", fill="#0a0b0c")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
