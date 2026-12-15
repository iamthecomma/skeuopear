"""Software packages (RPM, DEB, Flatpak, AppImage, MSI …): three different objects.
a  Packing slip — a page with a barcode, a ticked packing list and a parcel drawn on it; the type on a brown band.
b  Shipping box — a corrugated cardboard box sealed with brown tape, "this side up" arrows and a shipping label with the type.
c  Tin can — "canned software": a steel can with rolled rims and a wrapped paper label carrying the type.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse
from . import doc as D
from . import letters as L

TITLES = {"a": "Packing slip", "b": "Shipping box", "c": "Tin can"}
BROWN = "#9a6426"
LABEL = "RPM"


def barcode(ic: Icon, x, y, w, h, ink="#1e1e22"):
    widths = (2, 1, 1, 3, 1, 2, 1, 1, 2, 3, 1, 1, 2, 1, 3, 1, 2, 1, 1, 2, 1, 3, 2, 1, 1, 2)
    scale = w / (sum(widths) * 1.6)
    xx = x
    for k, bw in enumerate(widths):
        if k % 2 == 0:
            ic.path(f"M{f(xx)} {f(y)}h{f(bw * scale)}v{f(h)}h{f(-bw * scale)}Z", fill=ink)
        xx += bw * scale * 1.6


def a() -> str:
    ic = Icon()
    box = D.sheet(ic)
    ic.path(rrect(60, 30, 64, 8, 2), fill="#2a2a33")
    barcode(ic, 60, 46, 92, 22)
    # packing list with ticks
    for i in range(6):
        y = 82 + i * 13
        ic.path(rrect(60, y, 9, 9, 1.5), fill="#ffffff", stroke="#6a6a72", sw=1)
        if i < 4:
            ic.path(f"M61.6 {y + 4.6}L64 {y + 7.4}L68.6 {y + 1.4}", stroke="#2f8a4c", sw=1.8, extra=' stroke-linecap="round" stroke-linejoin="round"')
        ic.path(rrect(76, y + 3, 56 - (i % 3) * 10, 3, 1.5), fill="#4a4a55")
    # a parcel drawn at the side
    ic.solid("M150 104L176 92L200 104V138L176 150L150 138Z", "#d8b07a", "#5a3a10", 1)
    ic.path("M150 104L176 116L200 104M176 116V150", stroke="#5a3a10", sw=1.2)
    ic.path("M163 98L188 110V122", stroke="#a87a3a", sw=3)
    D.foot_label(ic, LABEL, BROWN, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 222, 104, 10, 0.55)
    # three faces: front, right side, top
    ic.solid("M26 96H172V214H26Z", ic.lin([(0, "#d8a86a"), (1, "#b07c40")], 0, 96, 0, 214), "#4a2a08", 1.3)
    ic.solid("M172 96L232 68V180L172 214Z", ic.lin([(0, "#a8723a"), (1, "#7e5022")], 172, 0, 232, 0), "#4a2a08", 1.3)
    ic.solid("M26 96L86 68H232L172 96Z", ic.lin([(0, "#f0c88e"), (1, "#d6a464")], 0, 68, 0, 96), "#4a2a08", 1.3)
    # corrugation shows faintly on the cut edges; flap seam and tape on top, tape down the front
    ic.path("M56 82H202", stroke="#8a5a22", sw=1.2)
    ic.path("M48 86L108 68H130L70 96H48Z", fill="#b07a32", op=0.85)
    ic.path(poly([(84, 96), (106, 96), (106, 130), (84, 130)]), fill="#b07a32", op=0.85)
    ic.path("M84 96V130M106 96V130", stroke="#8a5a1a", sw=0.8, op=0.8)
    # tape edges catch the light (level/plumb only), a hand-hole punched in the side face (its lower lip lit)
    ic.path("M84 97H106", stroke="#f0c88e", sw=1.2, op=0.7)
    ic.path(poly([(190, 118), (214, 106), (217, 108), (217, 114), (193, 126), (190, 124)]), fill="#2a1604")
    ic.path(poly([(190, 124), (214, 112), (217, 114), (193, 126)]), fill="#c08a4a", op=0.8)
    # this-side-up arrows printed on the side face
    for k, x0 in enumerate((186, 204)):
        ic.path(f"M{x0} {166 - k * 8}l6 -10l6 10h-4v12h-4v-12Z", fill="#3a2008", op=0.75)
    # shipping label with barcode and the type (IC2: cap 24, was 16)
    ic.solid(rrect(34, 132, 116, 72, 3), ic.lin([(0, "#ffffff"), (1, "#eeeae0")], 0, 132, 0, 204), "#6a6050", 1.0)
    ic.path("M35 146H149", stroke="#c2402e", sw=3)
    ic.add(L.label(LABEL, 72, 168, 24, "#22222a", 66))
    barcode(ic, 112, 154, 30, 38)
    ic.path(rrect(44, 186, 56, 3, 1.5), fill="#6a6a72")
    ic.path(rrect(44, 193, 38, 3, 1.5), fill="#9a9aa2")
    return ic.svg()


def c() -> str:
    ic = Icon()
    cx, rx, ry, top, bot = 128, 78, 22, 44, 212
    ic.contact(cx, bot + 10, 96, 10, 0.55)
    tin = ic.lin([(0, "#6a7078"), (0.15, "#c8ced6"), (0.35, "#f6f8fa"), (0.6, "#aab1b8"), (0.85, "#7a8088"), (1, "#4a4f56")], cx - rx, 0, cx + rx, 0)
    ic.solid(f"M{cx - rx} {top}V{bot}A{rx} {ry} 0 0 0 {cx + rx} {bot}V{top}Z", tin, "#1e2024", 1.3)
    # ridges near top and bottom
    for y in (top + 14, top + 20, bot - 16, bot - 10):
        ic.path(f"M{cx - rx} {y}A{rx} {ry} 0 0 0 {cx + rx} {y}", stroke="#5a6068", sw=1.4, op=0.7)
        ic.path(f"M{cx - rx} {y + 1.6}A{rx} {ry} 0 0 0 {cx + rx} {y + 1.6}", stroke="#ffffff", sw=2.4, op=0.4)   # XI2: ≥ 2.4 (Q4)
    # paper label wrapped round the middle
    l0, l1 = top + 32, bot - 30
    lab = f"M{cx - rx} {l0}V{l1}A{rx} {ry} 0 0 0 {cx + rx} {l1}V{l0}A{rx} {ry} 0 0 1 {cx - rx} {l0}Z"
    ic.path(lab, fill=ic.lin([(0, "#7a1a12"), (0.3, "#e0503c"), (0.6, "#c8382a"), (1, "#5a0e08")], cx - rx, 0, cx + rx, 0))
    band = f"M{cx - rx} {l0 + 34}V{l1 - 26}A{rx} {ry} 0 0 0 {cx + rx} {l1 - 26}V{l0 + 34}A{rx} {ry} 0 0 1 {cx - rx} {l0 + 34}Z"
    ic.path(band, fill=ic.lin([(0, "#b8ae96"), (0.3, "#fffaf0"), (0.6, "#f0e8d6"), (1, "#a89e86")], cx - rx, 0, cx + rx, 0))
    ic.add(L.label(LABEL, cx - 4, (l0 + 34 + l1 - 26) / 2 + ry, 26, "#7a1a12", 110))
    ic.path(f"M{cx - rx + 2} {l0 + 2}A{rx} {ry} 0 0 0 {cx + rx - 2} {l0 + 2}", stroke="#ffb8a8", sw=2.4, op=0.4)
    for k in range(9):
        x = cx - 60 + k * 15
        ic.path(circle(x, l1 - 12 + ry * (1 - ((x - cx) / rx) ** 2) ** 0.5, 2.2), fill="#f6d27a")
    # the lid: rolled rim and the inner disc with rings
    ic.path(f"M{cx - rx} {top}A{rx} {ry} 0 0 1 {cx + rx} {top}A{rx} {ry} 0 0 1 {cx - rx} {top}Z",
            fill=ic.lin([(0, "#f6f8fa"), (1, "#8a9098")], 0, top - ry, 0, top + ry), stroke="#1e2024", sw=2.4)
    ic.path(ellipse(cx, top + 1, rx - 7, ry - 5), fill=ic.lin([(0, "#9aa1a9"), (1, "#e8ebee")], 0, top - ry, 0, top + ry), stroke="#5a6068", sw=1)
    for k in (18, 30):
        ic.path(ellipse(cx, top + 1, rx - 7 - k, ry - 5 - k * 0.28), fill="none", stroke="#7a8088", sw=1)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
