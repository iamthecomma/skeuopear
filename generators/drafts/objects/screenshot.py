"""Screenshot: three different objects.
a  Instant camera — a cream boxy camera with a big lens, the fresh print sliding out of its slot: a picture, right now
   (improved in round AC IC3: the lens is one rim + a knurled band, filled highlights).
Designs b and c were deleted on the user's request (review pack IC0, 2026-11-25: "get rid of them").
"""
from __future__ import annotations
from .kit import Icon, rrect, rrect_top, inset, circle, ring, ring_sector, polar, poly, f, shade, mix
from . import kit2

TITLES = {"a": "Instant camera"}


def _picture(ic, x, y, w, h):
    """A small scene for prints: sky, sun, two hills (drawn to the rectangle given)."""
    ic.path(rrect(x, y, w, h, 1), fill=ic.lin([(0, "#5aa7e8"), (1, "#bfe3ff")], 0, y, 0, y + h * 0.7))
    ic.path(circle(x + w * 0.74, y + h * 0.28, h * 0.12), fill="#ffd95a")
    ic.path(f"M{f(x)} {f(y + h * 0.7)}C{f(x + w * 0.25)} {f(y + h * 0.42)} {f(x + w * 0.45)} {f(y + h * 0.5)} {f(x + w * 0.62)} {f(y + h * 0.66)}"
            f"C{f(x + w * 0.78)} {f(y + h * 0.54)} {f(x + w * 0.92)} {f(y + h * 0.56)} {f(x + w)} {f(y + h * 0.62)}V{f(y + h)}H{f(x)}Z",
            fill=ic.lin([(0, "#7cc46a"), (1, "#2f7a3a")], 0, y + h * 0.45, 0, y + h))


def a() -> str:
    ic = Icon()
    ic.contact(128, 224, 100, 8, 0.55)
    # the print coming out of the slot below the body
    px, pw = 66, 124
    ic.solid(f"M{px} 170H{px + pw}V214H{px}Z", ic.lin([(0, "#f4f2ec"), (1, "#ffffff")], 0, 170, 0, 214), "#5a5648", 1)
    _picture(ic, px + 9, 176, pw - 18, 32)
    ic.path(f"M{px} 172H{px + pw}V182H{px}Z", fill=ic.lin([(0, "#000", 0.4), (1, "#000", 0)], 0, 172, 0, 182))
    # body: cream top half, black lower half (the film door)
    X, Y, W, H = 28, 46, 200, 132
    ic.solid(rrect(X, Y, W, H, 18), ic.lin([(0, "#f6efdc"), (0.5, "#e6dcc2"), (1, "#c9bc9c")], 0, Y, 0, Y + H), "#3a3424", 1.5)
    ic.path(rrect(X + 12, Y + 3, W - 24, 6, 3), fill="#fffaf0", op=0.85)
    ic.path(f"M{X + 1.4} {Y + 88}H{X + W - 1.4}V{Y + H - 18}A16.6 16.6 0 0 1 {X + W - 18} {Y + H - 1.4}H{X + 18}A16.6 16.6 0 0 1 {X + 1.4} {Y + H - 18}Z",
            fill=ic.lin([(0, "#3a3d42"), (1, "#111214")], 0, Y + 88, 0, Y + H))
    ic.path(rrect(X + 30, Y + H - 12, W - 60, 5, 2.5), fill="#000")
    # a single coloured band across the front
    ic.path(f"M{X + 1.4} {Y + 72}H{X + W - 1.4}V{Y + 84}H{X + 1.4}Z", fill=ic.lin([(0, "#3fb8b0"), (1, "#1f7a74")], 0, Y + 72, 0, Y + 84))
    # flash window and viewfinder on top
    ic.solid(rrect(X + 16, Y + 12, 54, 26, 5), ic.lin([(0, "#ffffff"), (0.5, "#e8eef4"), (1, "#a9b6c4")], 0, Y + 12, 0, Y + 38), "#3a3d42", 1.1)
    for k in range(5):
        ic.path(f"M{X + 22 + k * 10} {Y + 15}V{Y + 35}", stroke=mix("#9aa6b4", "#e8eef4", 0.6), sw=1)
    ic.solid(rrect(X + W - 50, Y + 14, 32, 20, 5), ic.lin([(0, "#2a2d31"), (1, "#0a0b0c")], 0, Y + 14, 0, Y + 34), "#000", 1)
    ic.path(rrect(X + W - 44, Y + 18, 14, 9, 3), fill=ic.lin([(0, "#9fd0ff"), (1, "#1f4f8a")], 0, Y + 18, 0, Y + 27))
    # shutter button on the front, red
    ic.solid(circle(X + W - 30, Y + 56, 9), ic.rad([(0, "#ff9a86"), (0.4, "#d8382a"), (1, "#7a120b")], X + W - 33, Y + 52, 11), "#3b0806", 1.1)
    # lens (improved in round AC IC3): one dark rim, one knurled barrel band lit by a gradient, then the glass;
    # highlights are filled crescents (no stacked thin rings, no stroked arcs)
    cx, cy = 128, Y + 62
    ic.path(circle(cx + 2, cy + 4, 47), fill="#000", op=0.3)
    face = kit2.round_rim(ic, cx, cy, 44, band=10, dark="#050506", lit="#8a8e94", mid="#3a3d42", shade_="#0e0f11")
    for k in range(1, 30, 2):
        ic.path(ring_sector(cx, cy, 44, face + 2.5, k * 12, k * 12 + 6), fill="#26282c")
    ic.path(circle(cx, cy, face), fill=ic.rad([(0, "#3a6aa8"), (0.45, "#14294a"), (0.8, "#08101e"), (1, "#000")], cx + 6, cy + 8, face + 2))
    ic.path(circle(cx, cy, 15), fill=ic.rad([(0, "#7a4aa8", 0.6), (1, "#14294a", 0)], cx + 4, cy + 4, 15))
    kit2.crescent(ic, cx, cy, face - 3, 6, 190, 260, "#ffffff", 0.7)
    ic.path(circle(cx + 11, cy + 11, 3.2), fill="#fff", op=0.45)
    return ic.svg()


def _blade(ic, upper: bool):
    """One scissor half, built with the pivot at the origin and the blade along +x (mirrored for the lower half)."""
    s = -1 if upper else 1
    blade = f"M-6 {-5 * s}L104 {-1.5 * s}Q110 {0 * s} 104 {1.5 * s}L-4 {7 * s}Z"
    steel = ic.lin([(0, "#fbfcfd"), (0.5, "#c3c8ce"), (1, "#6c737b")], 0, -7 * s, 0, 7 * s)
    ic.solid(blade, steel, "#1d1f22", 1.1)
    ic.path(f"M0 {-3.2 * s}L98 {-1.2 * s}", stroke="#fdfdfe", sw=1)
    # handle: an orange loop behind the pivot
    hcx, hcy = -52, 22 * s
    ring_d = f"M{hcx - 22} {hcy}A22 17 0 1 0 {hcx + 22} {hcy}A22 17 0 1 0 {hcx - 22} {hcy}Z M{hcx - 13} {hcy}A13 9 0 1 0 {hcx + 13} {hcy}A13 9 0 1 0 {hcx - 13} {hcy}Z"
    neck = f"M-4 {-4 * s}L{hcx + 14} {hcy - 14 * s}L{hcx + 20} {hcy - 4 * s}L-2 {8 * s}Z"
    orange = ic.lin([(0, "#ffb562"), (0.45, "#ec7a1c"), (1, "#8a3a06")], 0, hcy - 17, 0, hcy + 17)
    ic.solid(neck, orange, "#3a1404", 1.1)
    ic.solid(ring_d, orange, "#3a1404", 1.1, extra=' fill-rule="evenodd"')
    ic.path(f"M{hcx - 16} {hcy - 9 * s}A18 13 0 0 1 {hcx + 8} {hcy - 15 * s}", stroke="#fff", sw=1.6, op=0.5, extra=' stroke-linecap="round"')


DESIGNS = {"a": a}
