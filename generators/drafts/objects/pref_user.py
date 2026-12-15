"""Users & Groups (preferences-desktop-user) — redone in round AC (IC3, 2026-11-25): the user said "Improve and be
creative, all three look the same". No nesting dolls or lockers (the KDE Users pane has those):
a  Cameo — a carved shell cameo in a gold frame: a person's profile in cream on a coral ground.
b  Photo-booth strip — a strip of four photo-booth pictures of one person, a different pose in each.
c  Paper-doll chain — a chain of four paper people cut from one folded sheet, holding hands: a group.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse, bolt
from . import kit2
from . import placekit as PK

TITLES = {"a": "Cameo", "b": "Photo-booth strip", "c": "Paper-doll chain"}
RIM = "#15181b"


def _profile():
    """A head and shoulders in profile, facing left, in a 100 box: one outline (Qt union)."""
    head = PK.disc(54, 36, 20, 22)
    nose = PK.polygon([(37, 28), (26, 44), (38, 47)], 2)
    chin = PK.disc(44, 50, 10)
    neck = PK.rect(46, 50, 16, 20, 4)
    hair = PK.disc(62, 30, 18, 20)
    bun = PK.disc(76, 30, 9)
    shoulders = PK.D(PK.disc(56, 96, 32, 26), PK.rect(0, 92, 100, 40))
    return PK.U(head, nose, chin, neck, hair, bun, shoulders)


def a() -> str:
    ic = Icon()
    ic.contact(128, 230, 74, 7, 0.5)
    cx, cy = 128, 124
    # the gold frame: an oval, one rim, a lit band (ellipse version of round_rim), a rope of beads (repetition)
    ic.path(ellipse(cx, cy, 86, 106), fill=RIM)
    ic.path(ellipse(cx, cy, 84.6, 104.6), fill=ic.lin([(0, "#fff1b8"), (0.45, "#e2b456"), (1, "#7a5214")], cx - 80, cy - 100, cx + 80, cy + 100))
    for k in range(36):
        a0 = math.radians(k * 10)
        x, y = cx + 76 * math.cos(a0), cy + 96 * math.sin(a0)
        ic.path(circle(x, y, 3.4), fill="#8a5e14")
        ic.path(circle(x - 0.8, y - 0.8, 2.4), fill="#fbe7a6")
    # the coral ground
    ic.path(ellipse(cx, cy, 68, 88), fill="#4a1a10")
    ic.path(ellipse(cx, cy, 66.6, 86.6), fill=ic.rad([(0, "#f08a6a"), (0.7, "#d0583a"), (1, "#9a3420")], cx - 14, cy - 20, 90, sy=1.25))
    # the carved profile: a shadow under it, then the cream relief
    pr = _profile()
    ic.path(PK.to_d(pr, cx, cy - 6, 118, 2, 3), fill="#5a1a0c", op=0.6, extra=PK.EO)
    ic.path(PK.to_d(pr, cx, cy - 6, 118), fill=ic.lin([(0, "#fffaf0"), (1, "#e8d8c0")], cx - 50, cy - 60, cx + 50, cy + 70), extra=PK.EO)
    return ic.svg()


def _person(ic, cx, top, s, shirt, hair, pose):
    """A head and shoulders in one booth picture; pose shifts the head (0 straight, ±1 tilted look, 2 laughing)."""
    hx = cx + (pose if pose in (-1, 1) else 0) * 6 * s
    ic.path(f"M{f(cx - 26 * s)} {f(top + 52 * s)}C{f(cx - 26 * s)} {f(top + 34 * s)} {f(cx + 26 * s)} {f(top + 34 * s)} {f(cx + 26 * s)} {f(top + 52 * s)}Z",
            fill=shirt)
    ic.path(circle(hx, top + 20 * s, 13 * s), fill="#e8b890")
    ic.path(f"M{f(hx - 14 * s)} {f(top + 20 * s)}C{f(hx - 14 * s)} {f(top + 2 * s)} {f(hx + 14 * s)} {f(top + 2 * s)} {f(hx + 14 * s)} {f(top + 18 * s)}"
            f"C{f(hx + 6 * s)} {f(top + 10 * s)} {f(hx - 6 * s)} {f(top + 10 * s)} {f(hx - 14 * s)} {f(top + 20 * s)}Z", fill=hair)
    if pose == 2:
        ic.path(ellipse(hx, top + 26 * s, 4 * s, 3 * s), fill="#7a2a1a")


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 56, 6, 0.5)
    # the strip: glossy white paper, straight (no tilt), four pictures
    X, Y, W, H = 82, 10, 92, 220
    ic.solid(rrect(X, Y, W, H, 3), ic.lin([(0, "#ffffff"), (1, "#e8e6df")], X, 0, X + W, 0), RIM, 1.3)
    poses = (0, -1, 2, 1)
    bgs = ("#9ab8d0", "#c8a8c8", "#a8c8a0", "#e0c090")
    for i, (p, bg) in enumerate(zip(poses, bgs)):
        py = Y + 8 + i * 52
        ic.path(rrect(X + 8, py, W - 16, 46, 2), fill=ic.lin([(0, shade(bg, 0.25)), (1, shade(bg, -0.2))], 0, py, 0, py + 46))
        _person(ic, X + W / 2, py + 2, 0.86, "#2a4a7a", "#4a2a14", p)
    # a gloss over the strip (filled, soft)
    ic.path(f"M{X + 4} {Y + 4}H{X + 40}L{X + 12} {Y + H - 4}H{X + 4}Z", fill=ic.lin([(0, "#ffffff", 0.3), (1, "#ffffff", 0)], X, 0, X + 40, 0))
    return ic.svg()


def _doll():
    """One paper doll in a 100 box, hands reaching the box's sides so neighbours join: one outline."""
    head = PK.disc(50, 20, 13)
    body = PK.polygon([(38, 34), (62, 34), (70, 72), (30, 72)], 6)
    arms = PK.line([(0, 44), (50, 40), (100, 44)], 9)
    legs = PK.U(PK.rect(36, 70, 11, 28, 4), PK.rect(53, 70, 11, 28, 4))
    return PK.U(head, body, arms, legs)


def c() -> str:
    ic = Icon()
    ic.contact(128, 184, 116, 9, 0.5)
    doll = _doll()
    cols = ("#f6d36a", "#f08a6a", "#7ac0e8")
    s = 84
    for i, col in enumerate(cols):
        cx = 44 + i * 84
        ic.path(PK.to_d(doll, cx + 2, 132 + 3, s * 1.0), fill="#000", op=0.3, extra=PK.EO)
    for i, col in enumerate(cols):
        cx = 44 + i * 84
        d = PK.to_d(doll, cx, 132, s * 1.0)
        ic.path(d, fill=shade(col, -0.45), stroke=shade(col, -0.45), sw=2.4, extra=PK.EO + ' stroke-linejoin="round"')
        ic.path(d, fill=ic.lin([(0, shade(col, 0.3)), (1, col)], 0, 90, 0, 174), extra=PK.EO)
        # the fold where this doll meets the next: a plumb crease band
        if i < 2:
            ic.path(rrect(cx + s / 2 - 1.2, 132 - s * 0.08, 2.4, s * 0.1, 1), fill=shade(col, -0.25))
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
