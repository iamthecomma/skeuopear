"""Displays (preferences-desktop-display) — redone in round AC (IC3, 2026-11-25): the user said "too plain, no creativity,
and not much detail". Not a monitor (video-display has three of those, the randr pane a mirror and a video wall):
a  Picture tube — a bare glass picture tube: its face glowing with a test pattern (colour bars, a circle, a grid), the
   dark glass funnel behind it narrowing to the neck and its pin socket.
b  Magic lantern — a black-japanned tin lantern with a brass lens tube and a chimney on top, a painted glass slide in
   its carrier, throwing a cone of light out of the lens.
c  Test card — a camera test chart on a tripod: grey frame, checkered border, colour bars, a grey ramp and a big circle
   with a cross.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse, bolt
from . import kit2

TITLES = {"a": "Picture tube", "b": "Magic lantern", "c": "Test card"}
RIM = "#15181b"
BARS = ("#f2f2f2", "#f2e23a", "#3ad6e0", "#3ac24a", "#d23ad0", "#e0342a", "#2a46d8")


def _test_pattern(ic, x, y, w, h, r=6):
    """Colour bars on the upper two thirds, a grey ramp under them, a circle and a cross over everything."""
    bw = w / len(BARS)
    for i, c in enumerate(BARS):
        ic.path(f"M{f(x + i * bw)} {f(y)}H{f(x + (i + 1) * bw)}V{f(y + h * 0.64)}H{f(x + i * bw)}Z", fill=c)
    for i in range(6):
        g = 30 + i * 40
        ic.path(f"M{f(x + i * w / 6)} {f(y + h * 0.64)}H{f(x + (i + 1) * w / 6)}V{f(y + h)}H{f(x + i * w / 6)}Z",
                fill=f"#{g:02x}{g:02x}{g:02x}")
    cx, cy, rr = x + w / 2, y + h / 2, min(w, h) * 0.36
    ic.path(circle(cx, cy, rr) + " " + circle(cx, cy, rr - 3), fill="#ffffff", extra=' fill-rule="evenodd"')
    kit2.level_line(ic, cx - rr, cy, cx + rr, cy, "#ffffff", 2.0)
    kit2.level_line(ic, cx, cy - rr, cx, cy + rr, "#ffffff", 2.0)


def a() -> str:
    ic = Icon()
    ic.contact(128, 226, 108, 8, 0.5)
    # the funnel seen from the side: dark glass flaring from the neck (right) to the face (left), one silhouette
    funnel = "M96 28C150 30 176 80 196 108V146C176 174 150 224 96 226Z"
    ic.solid(funnel, ic.lin([(0, "#5a646e"), (0.35, "#2a3138"), (1, "#0f1317")], 0, 28, 0, 226), RIM, 1.3)
    ic.path("M110 40C146 46 168 80 186 104L180 108C164 84 144 56 108 50Z", fill="#ffffff", op=0.4)
    # the neck and its pin socket
    ic.solid(rrect(186, 110, 34, 34, 6), ic.lin([(0, "#8a949c"), (0.3, "#dfe6ea"), (1, "#3a4248")], 0, 110, 0, 144), RIM, 1.2)
    ic.solid(rrect(214, 106, 18, 42, 4), ic.lin([(0, "#3a3d41"), (0.4, "#5a5e63"), (1, "#121315")], 0, 106, 0, 148), RIM, 1.2)
    for py in (113, 122, 131, 140):
        ic.solid(rrect(232, py - 1.5, 10, 3, 1.2), "#d8b25a", RIM, 0.6)
    # the face: the screen in its metal band (front, near us), glowing with the pattern
    X, Y, W, H = 14, 30, 116, 194
    ic.solid(rrect(X, Y, W, H, 22), ic.lin([(0, "#dfe4e8"), (0.5, "#8b939a"), (1, "#4c535a")], X, Y, X + W, Y + H), RIM, 1.3)
    ix, iy, iw, ih = X + 9, Y + 9, W - 18, H - 18
    _test_pattern(ic, ix, iy, iw, ih)
    # round the picture's corners: a mask = the inner square minus the rounded screen, in the screen's black
    ic.path(f"M{ix} {iy}h{iw}v{ih}h{-iw}Z " + rrect(ix, iy, iw, ih, 14), fill="#0b0e12", extra=' fill-rule="evenodd"')
    # glass bulge: a broad soft reflection over the top-left (filled, gradient)
    ic.path(f"M{ix + 6} {iy + 4}C{ix + 40} {iy} {ix + 70} {iy} {ix + iw - 6} {iy + 6}C{ix + 70} {iy + 30} {ix + 30} {iy + 44} {ix + 6} {iy + 56}Z",
            fill=ic.lin([(0, "#ffffff", 0.5), (1, "#ffffff", 0)], 0, iy, 0, iy + 56))
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(118, 230, 96, 8, 0.5)
    tin = lambda y0, y1: ic.lin([(0, "#4a4e54"), (0.3, "#2a2d31"), (1, "#0e0f11")], 0, y0, 0, y1)
    brass = lambda y0, y1: ic.lin([(0, "#fbe7a6"), (0.45, "#c8962e"), (1, "#6e4a10")], 0, y0, 0, y1)
    # the beam out of the lens (light: translucent), widening to the right
    ic.path("M196 128L252 92V188L196 152Z", fill=ic.lin([(0, "#fff2b0", 0.8), (1, "#fff2b0", 0)], 196, 0, 252, 0))
    # chimney: a tin stack with a crown cap, a warm glow at its vents
    ic.solid(rrect(66, 34, 30, 50, 3), tin(34, 84), RIM, 1.1)
    ic.solid("M58 34H104L98 22H64Z", "#3a3d41", RIM, 1.1)
    for vy in (48, 58, 68):
        ic.path(rrect(72, vy, 18, 4, 2), fill="#ffb84a")
    # the body: a japanned tin box on four little feet
    for fx in (44, 136):
        ic.solid(rrect(fx, 206, 16, 14, 3), brass(206, 220), RIM, 1.0)
    ic.solid(rrect(30, 80, 128, 128, 10), tin(80, 208), RIM, 1.3)
    ic.path(rrect(36, 86, 116, 8, 4), fill="#6a7078", op=0.8)
    # gilt lining band painted on the box (level/plumb, ≥ 4)
    ic.path(rrect(42, 100, 104, 96, 6) + " " + rrect(46, 104, 96, 88, 4), fill="#c8962e", extra=' fill-rule="evenodd"')
    # the round sight window on the side, glowing with the lamp inside
    ic.path(circle(94, 148, 24), fill=RIM)
    ic.path(circle(94, 148, 22.6), fill=brass(126, 170))
    ic.path(circle(94, 148, 15), fill=ic.rad([(0, "#fffbe0"), (0.5, "#ffc040"), (1, "#c05a00")], 90, 144, 18))
    # the slide carrier: a wooden frame pushed through the front, the painted glass slide in it
    ic.solid(rrect(150, 96, 22, 104, 3), ic.lin([(0, "#b07a46"), (1, "#5a3418")], 150, 0, 172, 0), RIM, 1.1)
    ic.path(rrect(154, 118, 14, 60, 2), fill=ic.lin([(0, "#7ab0e0"), (0.5, "#f0d060"), (1, "#d0503a")], 0, 118, 0, 178))
    # the lens tube: brass, two draws, the lens at its end
    ic.solid(rrect(170, 118, 20, 44, 3), brass(118, 162), RIM, 1.2)
    ic.solid(rrect(188, 124, 12, 32, 3), brass(124, 156), RIM, 1.1)
    ic.path(rrect(196, 128, 4, 24, 2), fill="#cfe8ff")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 232, 98, 8, 0.5)
    # tripod: three legs from the head, clearly spread (rods), a centre column
    for d in ("M128 150L64 226", "M128 150L192 226", "M128 150L128 230"):
        kit2.rod(ic, d, core=6, rim=1.6, body="#3a3f45", light="#9aa1a8")
    ic.solid(rrect(112, 140, 32, 18, 4), ic.lin([(0, "#5a6066"), (1, "#1f2327")], 0, 140, 0, 158), RIM, 1.1)
    # the chart: a grey frame with a checkered border, the pattern inside
    X, Y, W, H = 28, 18, 200, 128
    ic.solid(rrect(X, Y, W, H, 3), "#6c7278", RIM, 1.3)
    sq = 10
    for i in range(W // sq):
        for j in (0, (H // sq) - 1):
            if (i + j) % 2 == 0:
                ic.path(f"M{X + i * sq} {Y + j * sq}h{sq}v{sq}h{-sq}Z", fill="#1b1d20")
            else:
                ic.path(f"M{X + i * sq} {Y + j * sq}h{sq}v{sq}h{-sq}Z", fill="#f2f2f2")
    for j in range(1, H // sq - 1):
        for i in (0, (W // sq) - 1):
            ic.path(f"M{X + i * sq} {Y + j * sq}h{sq}v{sq}h{-sq}Z", fill="#1b1d20" if (i + j) % 2 == 0 else "#f2f2f2")
    _test_pattern(ic, X + sq, Y + sq, W - 2 * sq, H - 2 * sq)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
