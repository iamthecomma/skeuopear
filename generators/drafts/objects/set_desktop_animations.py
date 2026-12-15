"""Settings › Animations (preferences-desktop-animations): three different objects.
a  Tile — the cloisonné enamel tile (setkit.py) with a bouncing ball and its path.
b  Flip book — a small bound pad being thumbed: its pages fan open, each showing the next step of a running stick figure.
c  Zoetrope — a slotted drum on a wooden spindle, the horse strip inside showing through the slots as it spins.
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from . import setkit as T

TITLES = {"a": "Tile", "b": "Flip book", "c": "Zoetrope"}


def a() -> str:
    return T.tile(Icon(), T.bounce)


def _figure(ic, x, y, h, phase, col="#2a2c34"):
    """A tiny running figure (filled shapes): head, body, two legs and arms whose swing depends on phase."""
    ic.path(circle(x, y - h * 0.82, h * 0.12), fill=col)
    ic.path(f"M{f(x)} {f(y - h * 0.7)}L{f(x + h * 0.05)} {f(y - h * 0.32)}", stroke=col, sw=h * 0.1, extra=' stroke-linecap="round"')
    sw = math.sin(phase)
    for sgn in (1, -1):
        ic.path(f"M{f(x + h * 0.05)} {f(y - h * 0.32)}L{f(x + sgn * sw * h * 0.28)} {f(y)}", stroke=col, sw=h * 0.09, extra=' stroke-linecap="round"')
        ic.path(f"M{f(x + h * 0.01)} {f(y - h * 0.62)}L{f(x - sgn * sw * h * 0.26)} {f(y - h * 0.4)}", stroke=col, sw=h * 0.08, extra=' stroke-linecap="round"')


def b() -> str:
    ic = Icon()
    ic.contact(128, 228, 104, 8, 0.55)
    # bound spine at the left, pages fanning up from it to the right
    bx, by = 36, 206
    n = 9
    for k in reversed(range(n)):
        ang = -6 - k * 7.5
        with ic.group(transform=f"rotate({f(ang)} {bx} {by})"):
            ic.solid(rrect(bx, by - 96, 186, 96, 3), ic.lin([(0, "#ffffff"), (1, "#e8e2d4")], 0, by - 96, 0, by), "#6a6258", 1.0)
            if k == 0:
                _figure(ic, bx + 120, by - 14, 70, 1.0)
            else:
                ic.path(circle(bx + 176, by - 70, 3), fill="#2a2c34")
            ic.path(f"M{bx + 186 - 3} {by - 92}V{by - 6}", stroke="#c8c2b4", sw=1)
    # cover and the binding clip
    ic.solid(rrect(bx - 6, by - 4, 196, 18, 3), ic.lin([(0, "#e86a4a"), (1, "#8a1a08")], 0, by - 4, 0, by + 14), "#2a0402", 1.3)
    ic.solid(rrect(bx - 14, by - 22, 22, 40, 4), ic.lin([(0, "#f4f6f8"), (0.5, "#a8adb4"), (1, "#4a4d54")], bx - 14, 0, bx + 8, 0), "#14161a", 1.2)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 238, 80, 8, 0.55)
    cx, top, bot, rx, ry = 128, 70, 170, 98, 26
    # spindle and stand
    ic.solid(rrect(122, 170, 12, 54, 3), ic.lin([(0, "#e0b070"), (1, "#6a4020")], 122, 0, 134, 0), "#2a1606", 1.2)
    ic.solid(ellipse(128, 226, 56, 12), ic.lin([(0, "#c88a52"), (1, "#5a3014")], 0, 214, 0, 238), "#2a1606", 1.3)
    ic.path(ellipse(128, 222, 50, 8), fill="#d8a068", op=0.6)
    # the drum: inside back wall (with the strip), then the front wall with slots
    ic.solid(f"M{cx - rx} {top}A{rx} {ry} 0 0 1 {cx + rx} {top}V{bot}A{rx} {ry} 0 0 1 {cx - rx} {bot}Z", "#1e1a24", "#000", 1.4)
    ic.path(f"M{cx - rx + 4} {top}A{rx - 4} {ry - 4} 0 0 1 {cx + rx - 4} {top}V{top + 54}A{rx - 4} {ry - 4} 0 0 0 {cx - rx + 4} {top + 54}Z",
            fill=ic.lin([(0, "#f4ead0"), (1, "#c8b890")], 0, top - ry, 0, top + 54))
    for k in range(5):  # galloping figures on the back strip
        x = cx - 70 + k * 35
        ic.path(ellipse(x, top + 26 - 18 * (1 - ((k - 2) / 3) ** 2) * 0.3, 10, 6), fill="#3a2a1a")
        ic.path(f"M{x - 8} {top + 30}L{x - 12 + (k % 2) * 6} {top + 44}M{x + 8} {top + 30}L{x + 12 - (k % 2) * 6} {top + 44}", stroke="#3a2a1a", sw=2.4)
        ic.path(circle(x + 12, top + 18, 4), fill="#3a2a1a")
    # front wall: painted band below the slots, slots as dark gaps between red posts
    slot_top, slot_bot = top + 8, top + 58
    ic.path(f"M{cx - rx} {slot_bot}A{rx} {ry} 0 0 0 {cx + rx} {slot_bot}V{bot}A{rx} {ry} 0 0 1 {cx - rx} {bot}Z",
            fill=ic.lin([(0, "#e86a4a"), (0.4, "#c0281e"), (1, "#5a0804")], cx - rx, 0, cx + rx, 0))
    for k in range(13):
        a0 = math.radians(180 - k * 15)
        x = cx + rx * math.cos(a0)
        if k % 2:
            continue
        w = max(2.0, 10 * math.sin(a0))
        yoff = ry * math.sin(a0)
        ic.path(f"M{f(x - w / 2)} {f(slot_top + yoff)}H{f(x + w / 2)}V{f(slot_bot + yoff)}H{f(x - w / 2)}Z",
                fill=ic.lin([(0, "#e86a4a"), (1, "#7a1008")], 0, slot_top, 0, slot_bot))
    ic.path(f"M{cx - rx} {slot_bot}A{rx} {ry} 0 0 0 {cx + rx} {slot_bot}", stroke="#2a0402", sw=1.6)
    for k in range(4):
        y = slot_bot + 14 + k * 12
        ic.path(f"M{cx - rx + 2} {y}A{rx - 2} {ry} 0 0 0 {cx + rx - 2} {y}", stroke="#f2c14a", sw=2, op=0.8)
    # rim on top and the outer outline
    ic.path(ellipse(cx, top, rx, ry), stroke="#2a0402", sw=3)
    ic.path(ellipse(cx, top, rx - 1.5, ry - 1.5), stroke="#ff9a80", sw=1.4, op=0.8)
    ic.path(f"M{cx - rx} {top}V{bot}A{rx} {ry} 0 0 0 {cx + rx} {bot}V{top}", stroke="#2a0402", sw=2.4)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
