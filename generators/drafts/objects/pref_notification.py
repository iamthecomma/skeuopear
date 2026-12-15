"""Notifications (preferences-desktop-notification) — redone in round AC (IC3, 2026-11-25): the user said "Be creative, all
three look the same". Three things that tell you something happened (no counter bell, bell board, telegram or mailbox:
used elsewhere):
a  Alarm gong — a red wall gong on its round mounting plate, the striker hammer under it, rings of sound off both sides.
b  Pager — a black belt pager with its green screen showing a number, a red lamp lit, the thumb button, the belt clip.
c  Ticker tape — a brass ticker under a glass dome on a walnut base, the paper tape running out and curling down.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, poly, circle, ring, f, shade, mix
from .shapes import ellipse, bolt
from . import kit2
from . import letters as L

TITLES = {"a": "Alarm gong", "b": "Pager", "c": "Ticker tape"}
RIM = "#15181b"


def a() -> str:
    ic = Icon()
    cx, cy = 128, 112
    # sound: two filled arcs each side (crescents, not thin strokes)
    for side in (-1, 1):
        for k, rr in enumerate((96, 112)):
            a0, a1 = (150, 210) if side < 0 else (-30, 30)
            kit2.crescent(ic, cx, cy, rr, 7 - k, a0, a1, "#f0c040", 0.95 - k * 0.25)
    # the mounting plate behind the gong
    ic.solid(circle(cx, cy + 4, 30), ic.lin([(0, "#5a6066"), (1, "#24282c")], 0, cy - 26, 0, cy + 34), RIM, 1.1)
    # the gong: a red dome with one rim, a lit band and a deep face
    r = 80
    face = kit2.round_rim(ic, cx, cy, r, band=12, lit="#ff9a8a", mid="#d2352a", shade_="#6a0e0a", dark=RIM)
    ic.path(circle(cx, cy, face), fill=ic.rad([(0, "#ff8a76"), (0.5, "#d8382c"), (1, "#8a1410")], cx - 18, cy - 22, face * 1.1))
    kit2.crescent(ic, cx, cy, face - 2, 10, 195, 255, "#ffffff", 0.55)
    # the centre bolt
    ic.path(circle(cx, cy, 10), fill=RIM)
    ic.path(circle(cx, cy, 8.6), fill=ic.rad([(0, "#ffffff"), (0.4, "#c9cdd2"), (1, "#5d636a")], cx - 3, cy - 3, 12))
    # the striker: a box under the gong and the hammer arm reaching up to its edge
    ic.solid(rrect(104, 196, 48, 30, 5), ic.lin([(0, "#e0e4e8"), (1, "#7a8188")], 0, 196, 0, 226), RIM, 1.2)
    kit2.rod(ic, "M128 196L150 176", core=6, rim=1.6, body="#5a6066", light="#c8ced4")
    ic.path(circle(152, 174, 9), fill=RIM)
    ic.path(circle(152, 174, 7.6), fill=ic.rad([(0, "#9aa0a8"), (1, "#2a2e33")], 149, 171, 10))
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 220, 92, 8, 0.5)
    # the belt clip behind (peeks out above and on the right, ≥ 4 units, parallel)
    ic.solid(rrect(160, 38, 48, 150, 10), ic.lin([(0, "#2a2d31"), (1, "#0e0f11")], 160, 0, 208, 0), RIM, 1.1)
    # the body: soft black plastic, rounded, thick
    X, Y, W, H = 40, 54, 172, 156
    ic.solid(rrect(X, Y, W, H, 26), ic.lin([(0, "#4a4e54"), (0.3, "#2c2f33"), (1, "#121315")], 0, Y, 0, Y + H), RIM, 1.4)
    ic.path(rrect(X + 10, Y + 5, W - 20, 10, 5), fill="#6a7078", op=0.7)
    # the screen: a recessed window with a green backlit LCD and a number
    ic.path(rrect(X + 16, Y + 26, W - 32, 62, 8), fill="#08090a")
    ic.path(rrect(X + 21, Y + 31, W - 42, 52, 5), fill=ic.lin([(0, "#c4e8a0"), (1, "#86b85a")], 0, Y + 31, 0, Y + 83))
    ic.add(L.paths("555-0142", 126, Y + 50, 18, "#1e3a12", maxw=W - 60))
    for k in range(3):                                   # a second line of the message as level bars
        ic.path(rrect(X + 30 + k * 34, Y + 66, 28, 6, 2), fill="#2e5a1c")
    # buttons: the big thumb button and two small ones, a red lamp
    ic.solid(rrect(X + 22, Y + 104, 66, 30, 12), ic.lin([(0, "#6a7078"), (1, "#2a2d31")], 0, Y + 104, 0, Y + 134), RIM, 1.1)
    for bx in (X + 104, X + 132):
        ic.solid(circle(bx, Y + 119, 10), ic.lin([(0, "#6a7078"), (1, "#2a2d31")], 0, Y + 109, 0, Y + 129), RIM, 1.0)
    ic.path(circle(X + W - 22, Y + 18, 6), fill=RIM)
    ic.path(circle(X + W - 22, Y + 18, 4.8), fill=ic.rad([(0, "#ffd0c0"), (0.4, "#ff4a3a"), (1, "#8a0a0a")], X + W - 24, Y + 16, 6))
    ic.path(circle(X + W - 22, Y + 18, 13), fill=ic.rad([(0, "#ff4a3a", 0.5), (1, "#ff4a3a", 0)], X + W - 22, Y + 18, 13))
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(118, 230, 96, 8, 0.5)
    # the walnut base
    ic.solid(rrect(26, 196, 180, 30, 8), ic.lin([(0, "#b07a46"), (0.5, "#8a5428"), (1, "#4a2a12")], 0, 196, 0, 226), RIM, 1.3)
    ic.path(rrect(32, 199, 168, 5, 2.5), fill="#d8a470", op=0.75)
    # the ticker inside: a brass printing wheel on a frame, the type wheel and the tape spool
    brass = ic.lin([(0, "#fbe7a6"), (0.45, "#c8962e"), (1, "#6e4a10")], 60, 0, 170, 0)
    ic.solid(rrect(72, 150, 86, 48, 4), brass, RIM, 1.1)
    ic.solid(circle(92, 128, 24), ic.lin([(0, "#fbe7a6"), (1, "#7a5214")], 68, 104, 116, 152), RIM, 1.1)
    ic.path(circle(92, 128, 12), fill="#6e4a10")
    ic.solid(circle(140, 132, 16), "#2a2c30", RIM, 1.0)
    for k in range(10):
        a0 = math.radians(k * 36)
        ic.path(circle(140 + 12 * math.cos(a0), 132 + 12 * math.sin(a0), 2.2), fill="#c8962e")
    # the tape: out of the wheel, through the dome's side, curling down past the base
    ic.solid("M150 150H226C238 150 242 160 240 172L232 230H220L228 172C229 166 226 162 220 162H150Z", "#f6f2e4", RIM, 1.1)
    for k in range(5):
        ic.path(rrect(160 + k * 13, 154, 8, 4, 1), fill="#3a3c44")
    # the glass dome over the ticker: a faint tint, one bright filled highlight, its rim on the base
    dome = "M36 198V96C36 40 76 18 116 18C156 18 196 40 196 96V198Z"
    ic.path(dome, fill="none", stroke="#d8e8f0", sw=2.6, op=0.55)
    ic.path(dome, fill=ic.lin([(0, "#ffffff", 0.18), (0.5, "#bfe0f0", 0.06), (1, "#ffffff", 0.14)], 36, 0, 196, 0))
    ic.path("M52 170V98C52 60 76 38 104 32C82 46 66 70 66 100V170Z", fill="#ffffff", op=0.55)
    ic.path(rrect(30, 190, 172, 10, 4), fill=ic.lin([(0, "#6a3e1c"), (1, "#3a1c08")], 0, 190, 0, 200))
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
