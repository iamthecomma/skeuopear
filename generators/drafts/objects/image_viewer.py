"""Image viewer (Gwenview): three different objects.
a  Framed photo — a photograph in a walnut frame with a bevelled moulding and a cream mat.
b  Lightbox and loupe — slides laid out on a glowing lightbox, a black loupe standing on one of them.
c  Photo album — an album lying open, prints held by little black corner mounts on dark pages.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, f, shade, mix
from .shapes import ellipse

TITLES = {"a": "Framed photo", "b": "Lightbox and loupe", "c": "Photo album"}


def scene(ic, x, y, w, h, kind=0):
    """A small photograph drawn to the rectangle: 0 = mountains and lake, 1 = beach at sunset, 2 = meadow and tree."""
    if kind == 0:
        ic.path(rrect(x, y, w, h, 0.6), fill=ic.lin([(0, "#4f93d8"), (1, "#c6e4fb")], 0, y, 0, y + h * 0.6))
        ic.path(poly([(x, y + h * 0.62), (x + w * 0.28, y + h * 0.22), (x + w * 0.46, y + h * 0.48), (x + w * 0.64, y + h * 0.16),
                      (x + w, y + h * 0.6), (x + w, y + h * 0.66), (x, y + h * 0.66)]), fill=ic.lin([(0, "#8a96a8"), (1, "#4a5566")], 0, y + h * 0.16, 0, y + h * 0.66))
        ic.path(poly([(x + w * 0.22, y + h * 0.3), (x + w * 0.28, y + h * 0.22), (x + w * 0.34, y + h * 0.3), (x + w * 0.3, y + h * 0.33),
                      (x + w * 0.26, y + h * 0.31)]), fill="#ffffff")
        ic.path(poly([(x + w * 0.58, y + h * 0.24), (x + w * 0.64, y + h * 0.16), (x + w * 0.71, y + h * 0.25), (x + w * 0.66, y + h * 0.27)]), fill="#ffffff")
        ic.path(rrect(x, y + h * 0.64, w, h * 0.36, 0.6), fill=ic.lin([(0, "#3a7ab8"), (1, "#1c4a7a")], 0, y + h * 0.64, 0, y + h))
        ic.path(f"M{f(x + w * 0.1)} {f(y + h * 0.76)}H{f(x + w * 0.5)}M{f(x + w * 0.56)} {f(y + h * 0.86)}H{f(x + w * 0.9)}", stroke="#9fd0f6",
                sw=max(0.8, h * 0.02), op=0.8)
    elif kind == 1:
        ic.path(rrect(x, y, w, h, 0.6), fill=ic.lin([(0, "#3a2a6a"), (0.45, "#e0705a"), (0.7, "#ffcf7a")], 0, y, 0, y + h * 0.62))
        ic.path(circle(x + w * 0.5, y + h * 0.6, h * 0.16), fill="#fff0b0")
        ic.path(rrect(x, y + h * 0.6, w, h * 0.2, 0), fill=ic.lin([(0, "#2a5a8a"), (1, "#1a3a5a")], 0, y + h * 0.6, 0, y + h * 0.8))
        ic.path(rrect(x + w * 0.4, y + h * 0.62, w * 0.2, h * 0.03, 0), fill="#ffd98a", op=0.9)
        ic.path(rrect(x, y + h * 0.8, w, h * 0.2, 0.6), fill=ic.lin([(0, "#e8c890"), (1, "#b8945c")], 0, y + h * 0.8, 0, y + h))
    else:
        ic.path(rrect(x, y, w, h, 0.6), fill=ic.lin([(0, "#7ab8ee"), (1, "#d8eefc")], 0, y, 0, y + h * 0.6))
        ic.path(f"M{f(x)} {f(y + h * 0.62)}C{f(x + w * 0.3)} {f(y + h * 0.5)} {f(x + w * 0.7)} {f(y + h * 0.56)} {f(x + w)} {f(y + h * 0.6)}"
                f"V{f(y + h)}H{f(x)}Z", fill=ic.lin([(0, "#8acb5c"), (1, "#3a7a2c")], 0, y + h * 0.5, 0, y + h))
        ic.path(rrect(x + w * 0.66, y + h * 0.36, w * 0.04, h * 0.24, 0.5), fill="#5a3a1e")
        ic.path(circle(x + w * 0.68, y + h * 0.32, h * 0.15), fill=ic.rad([(0, "#7ac05a"), (1, "#2c6a1e")], x + w * 0.64, y + h * 0.26, h * 0.2))


def a() -> str:
    ic = Icon()
    ic.contact(128, 222, 100, 8, 0.55)
    X, Y, W, H = 28, 40, 196, 176
    ic.path(rrect(X + 3, Y + 4, W, H, 3), fill="#000", op=0.3)
    wal = ic.lin([(0, "#c08450"), (0.45, "#8a5228"), (1, "#4a2410")], X, Y, X + W, Y + H)
    ic.solid(rrect(X, Y, W, H, 3), wal, "#1f0e04", 1.5)
    ic.path(f"M{X + 3} {Y + 2}H{X + W - 3}", stroke="#ffd2a0", sw=1.4, op=0.6)
    # the bevel: four mitred faces of the moulding, the top-left ones lit
    t = 16
    ic.path(poly([(X + 4, Y + 4), (X + W - 4, Y + 4), (X + W - t, Y + t), (X + t, Y + t)]), fill="#d49a62", op=0.55)
    ic.path(poly([(X + 4, Y + 4), (X + t, Y + t), (X + t, Y + H - t), (X + 4, Y + H - 4)]), fill="#c48a52", op=0.45)
    ic.path(poly([(X + W - 4, Y + 4), (X + W - 4, Y + H - 4), (X + W - t, Y + H - t), (X + W - t, Y + t)]), fill="#2a1206", op=0.4)
    ic.path(poly([(X + 4, Y + H - 4), (X + W - 4, Y + H - 4), (X + W - t, Y + H - t), (X + t, Y + H - t)]), fill="#2a1206", op=0.5)
    # mat and photograph
    ic.solid(rrect(X + t, Y + t, W - 2 * t, H - 2 * t, 0.5), ic.lin([(0, "#f6f0e0"), (1, "#e2d8c0")], 0, Y + t, 0, Y + H - t), "#3a2410", 0.8)
    m = 14
    ic.path(rrect(X + t + m - 1.2, Y + t + m - 1.2, W - 2 * t - 2 * m + 2.4, H - 2 * t - 2 * m + 2.4, 0.5), fill="#a89a7a")
    scene(ic, X + t + m, Y + t + m, W - 2 * t - 2 * m, H - 2 * t - 2 * m, 0)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 222, 118, 8, 0.5)
    # the lightbox: a grey metal case, slightly from above, the opal glass glowing
    ic.solid(poly([(24, 70), (232, 70), (250, 206), (6, 206)]), ic.lin([(0, "#8e949b"), (1, "#4a4f55")], 0, 70, 0, 206), "#16181b", 1.5)
    ic.path(poly([(6, 206), (250, 206), (250, 216), (6, 216)]), fill=ic.lin([(0, "#5a5f66"), (1, "#26292d")], 0, 206, 0, 216),
            stroke="#16181b", sw=1.2)
    glass = poly([(34, 78), (222, 78), (238, 198), (18, 198)])
    ic.path(glass, fill=ic.rad([(0, "#ffffff"), (0.7, "#f2f6fa"), (1, "#c9d6e2")], 128, 130, 150, sy=0.6))
    ic.path("M26 71.6H230", stroke="#d6dade", sw=1.2, op=0.8)

    def slide(cx, cy, w, h, kind, rot):
        """A slide in a white card mount, laid on the glass (lit from below: the picture glows)."""
        with ic.group(transform=f"rotate({rot} {cx} {cy})"):
            ic.path(rrect(cx - w / 2 + 1.5, cy - h / 2 + 2, w, h, 2.5), fill="#5a6470", op=0.35)
            ic.solid(rrect(cx - w / 2, cy - h / 2, w, h, 2.5), ic.lin([(0, "#ffffff"), (1, "#e6e8ea")], 0, cy - h / 2, 0, cy + h / 2), "#5a5f66", 0.7)
            scene(ic, cx - w / 2 + w * 0.18, cy - h / 2 + h * 0.2, w * 0.64, h * 0.6, kind)
    slide(66, 108, 50, 40, 0, -4)
    slide(126, 104, 50, 40, 2, 3)
    slide(186, 110, 50, 40, 1, -2)
    slide(80, 164, 54, 44, 1, 3)
    slide(200, 166, 54, 44, 0, -3)
    # the loupe standing on the middle slide of the lower row: black barrel, chrome rim, lens on top
    cx, top, bot, rt, rb = 140, 142, 178, 17, 27
    ic.path(ellipse(cx + 6, bot + 2, 32, 7), fill="#000", op=0.35)
    ic.solid(f"M{cx - rt} {top}L{cx - rb} {bot}A{rb} 7 0 0 0 {cx + rb} {bot}L{cx + rt} {top}Z",
             ic.lin([(0, "#1a1b1e"), (0.3, "#6a6d73"), (0.5, "#2a2c30"), (1, "#0c0d0e")], cx - rb, 0, cx + rb, 0), "#000", 1.3)
    ic.path(f"M{cx - rb + 3} {bot - 6}A{rb - 3} 6 0 0 0 {cx + rb - 3} {bot - 6}", stroke="#4a4d52", sw=1.4)
    ic.solid(ellipse(cx, top, rt + 3, 6), ic.lin([(0, "#f2f4f6"), (1, "#7a8088")], 0, top - 6, 0, top + 6), "#000", 1.2)
    ic.path(ellipse(cx, top, rt - 1, 4.2), fill=ic.lin([(0, "#9fd0ff"), (0.5, "#2a5a90"), (1, "#bfe0ff")], cx - rt, 0, cx + rt, 0))
    ic.path(f"M{cx - 11} {top - 1.6}A13 2.8 0 0 1 {cx + 3} {top - 3.4}", stroke="#fff", sw=1.5, op=0.85, extra=' stroke-linecap="round"')
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 220, 116, 8, 0.55)
    # cover, slightly larger than the pages, in green bookcloth
    ic.solid("M12 64Q12 56 20 56H236Q244 56 244 64V204Q244 212 236 212H20Q12 212 12 204Z",
             ic.lin([(0, "#3f7a52"), (1, "#1f4a2c")], 0, 56, 0, 212), "#0c2414", 1.5)
    # two dark pages curving from the spine
    pg = lambda x0, x1: ic.lin([(0, "#3a3a3e"), (1, "#26262a")], x0, 0, x1, 0)
    ic.solid("M22 66C60 60 100 62 126 70V204C100 196 60 196 22 200Z", pg(22, 126), "#0a0a0c", 1)
    ic.solid("M130 70C156 62 196 60 234 66V200C196 196 156 196 130 204Z", pg(234, 130), "#0a0a0c", 1)
    ic.path("M128 70V204", stroke="#000", sw=3)
    ic.path("M24 67.6C60 61.6 100 63.6 124 71.4", stroke="#6a6a70", sw=1, op=0.8)

    def mounted(x, y, w, h, rot, kind):
        with ic.group(transform=f"rotate({rot} {x + w / 2} {y + h / 2})"):
            ic.path(rrect(x + 2, y + 3, w, h, 1), fill="#000", op=0.35)
            ic.solid(rrect(x, y, w, h, 1), "#fbf8f0", "#55524a", 0.7)
            scene(ic, x + 5, y + 5, w - 10, h - 10, kind)
            for cx, cy, sx, sy in ((x, y, 1, 1), (x + w, y, -1, 1), (x + w, y + h, -1, -1), (x, y + h, 1, -1)):
                ic.path(poly([(cx - sx * 2, cy - sy * 2), (cx + sx * 13, cy - sy * 2), (cx - sx * 2, cy + sy * 13)]), fill="#111114",
                        stroke="#55555c", sw=0.6)
    mounted(32, 78, 82, 56, -3, 0)
    mounted(36, 140, 78, 52, 2, 2)
    mounted(140, 84, 84, 98, 2.5, 1)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
