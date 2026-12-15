"""Optical drive: three different objects, each with its disc.
a  Tray drive — a putty-coloured desktop drive with its black tray slid out towards you, a violet disc lying in the tray.
b  Slot-loader — a slim gloss-black writer seen from above, a disc half swallowed by the slot in its front edge.
c  Top-loader — a white player-style drive with its lid swung up, the disc sitting on the spindle in its round well.
"""
from __future__ import annotations
from .kit import Icon, rrect, inset, circle, ring, poly, shade, f
from .devkit import disc_surface, disc_label, label_lines, lamp

TITLES = {"a": "Tray drive", "b": "Slot-loader", "c": "Top-loader"}
VIOLET = "#8a5ad8"
PUTTY = "#e2d8c1"


def a() -> str:
    ic = Icon()
    ic.contact(128, 220, 106, 9, 0.55)
    # top of the case, seen just above the front: a narrow band
    ic.solid(poly([(36, 34), (220, 34), (232, 52), (24, 52)]), ic.lin([(0, "#f4eedf"), (1, "#d6ccb2")], 0, 34, 0, 52), "#4f4736", 1.3)
    # the front bezel
    X, Y, W, H = 24, 52, 208, 70
    ic.solid(rrect(X, Y, W, H, 4), ic.lin([(0, PUTTY), (1, shade(PUTTY, -0.2))], 0, Y, 0, Y + H), "#4f4736", 1.3)
    ic.path(f"M{X + 3} {Y + 1.6}H{X + W - 3}", stroke="#fff", sw=1.3, op=0.9)
    # tray: black, slid out of the slot, widening towards the viewer, with the disc recess
    ty0, ty1 = Y + 40, 208
    tray = poly([(46, ty0), (210, ty0), (226, ty1), (30, ty1)])
    ic.solid(tray, ic.lin([(0, "#2b2d31"), (1, "#3d4046")], 0, ty0, 0, ty1), "#060607", 1.3)
    ic.path("M31.5 206H224.5", stroke="#6a6f76", sw=1.2)
    cx, cy = 128, 152
    with ic.group(transform=f"translate({cx} {cy}) scale(1 0.46) translate({-cx} {-cy})"):
        ic.path(circle(cx, cy, 84), fill="#141517")
        disc_label(ic, cx, cy - 4, 80, VIOLET, hole=9)
    # the slot the tray came out of: a dark gap across the bezel, the tray's shadow just under it
    ic.path(rrect(40, ty0 - 4, 176, 6, 2), fill="#141517")
    ic.path(poly([(46, ty0), (210, ty0), (212, ty0 + 8), (44, ty0 + 8)]), fill="#000", op=0.35)
    # bezel details: vent slots, the lamp and the eject button
    for k in range(7):
        ic.path(rrect(X + 14 + k * 8, Y + 12, 4, 16, 2), fill=shade(PUTTY, -0.35))
        ic.path(f"M{X + 14.5 + k * 8} {Y + 29}H{X + 17.5 + k * 8}", stroke="#fff", sw=1, op=0.7)
    lamp(ic, X + W - 64, Y + 20, 3.2, "#5fe07a")
    ic.solid(rrect(X + W - 46, Y + 12, 30, 16, 4), ic.lin([(0, "#f7f2e6"), (1, shade(PUTTY, -0.25))], 0, Y + 12, 0, Y + 28), "#4f4736", 1)
    ic.path(poly([(X + W - 37, Y + 22), (X + W - 31, Y + 16), (X + W - 25, Y + 22)]), fill=shade(PUTTY, -0.5))
    # the tray's front lip
    ic.path(rrect(30, ty1 - 10, 196, 10, 2), fill=ic.lin([(0, "#4a4e54"), (1, "#1a1b1e")], 0, ty1 - 10, 0, ty1))
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 222, 96, 8, 0.5)
    # the disc, half out of the slot (drawn first, the case covers its upper half)
    disc_surface(ic, 128, 136, 82, hole=9)
    X, Y, W, H, R = 18, 40, 220, 92, 14
    ic.solid(rrect(X, Y, W, H, R), ic.lin([(0, "#4a4e55"), (0.12, "#25282c"), (1, "#0d0e10")], 0, Y, 0, Y + H), "#000", 1.4)
    ic.path(inset(X, Y, W, H, R, 1.2), stroke=ic.lin([(0, "#9aa0a8"), (1, "#2a2d31")], 0, Y, 0, Y + H), sw=1.2)
    # the slot along the front edge: a dark lip with a lit edge under it
    ic.path(f"M{X + 22} {Y + H - 5}H{X + W - 22}", stroke="#000", sw=4, extra=' stroke-linecap="round"')
    ic.path(f"M{X + 22} {Y + H - 2.2}H{X + W - 22}", stroke="#5c6168", sw=1, extra=' stroke-linecap="round"')
    # a fine machined line inset around the lid, the lamp and a printed logo bar
    ic.path(inset(X, Y, W, H, R, 10), stroke="#3a3d42", sw=1)
    lamp(ic, X + W - 28, Y + 22, 3, "#7cc8ff")
    label_lines(ic, X + 22, Y + 20, [46], 0, 3, "#6a6f76")
    # gloss on the black lid: one soft diagonal sheet
    ic.path(poly([(X + 12, Y + 4), (X + 140, Y + 4), (X + 84, Y + 56), (X + 6, Y + 56)]), fill=ic.lin([(0, "#fff", 0.2), (1, "#fff", 0)], 0, Y, 0, Y + 56))
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 222, 104, 9, 0.55)
    # the lid, swung up behind the base: its inside face (grey, with a felt pad that presses the disc)
    lid = poly([(50, 28), (206, 28), (220, 108), (36, 108)])
    ic.solid(lid, ic.lin([(0, "#f6f7f8"), (0.15, "#d4d7db"), (1, "#a9aeb5")], 0, 28, 0, 108), "#3a3d42", 1.3)
    ic.path(poly([(60, 38), (196, 38), (206, 98), (50, 98)]), fill=ic.lin([(0, "#8d939a"), (1, "#c3c7cc")], 0, 38, 0, 98))
    ic.path(circle(108, 66, 9), fill=ic.rad([(0, "#d9dce0"), (1, "#8d939a")], 106, 64, 10))
    ic.path(circle(108, 66, 9), stroke="#5a5f66", sw=1)
    # base: white glossy plastic
    X, Y, W, H, R = 26, 96, 204, 124, 26
    ic.solid(rrect(X, Y, W, H, R), ic.lin([(0, "#ffffff"), (0.6, "#eef0f2"), (1, "#c9cdd2")], 0, Y, 0, Y + H), "#3a3d42", 1.4)
    ic.path(inset(X, Y, W, H, R, 1.2), stroke="#fff", sw=1.3)
    # the round well: shaded inside wall, the disc on its spindle
    wcx, wcy, wr = 108, 156, 52
    ic.path(circle(wcx, wcy, wr + 2), fill=ic.lin([(0, "#7d838b"), (1, "#ffffff")], 0, wcy - wr, 0, wcy + wr))
    ic.path(circle(wcx, wcy, wr), fill=ic.lin([(0, "#2b2d31"), (1, "#55595f")], 0, wcy - wr, 0, wcy + wr))
    disc_surface(ic, wcx, wcy, wr - 4, hole=5.5)
    ic.path(circle(wcx, wcy, 5.5), fill=ic.rad([(0, "#fdfdfe"), (1, "#7d828a")], wcx - 1.5, wcy - 1.5, 6))
    # buttons in a column at the right: small rounded keys (repetition), and a lamp
    for k in range(4):
        by = Y + 26 + k * 20
        ic.solid(rrect(186, by, 26, 12, 6), ic.lin([(0, "#fdfdfe"), (1, "#b9bec5")], 0, by, 0, by + 12), "#5a5f66", 0.9)
    lamp(ic, 199, Y + 108, 3.2, VIOLET)
    # hinge across the back of the base
    for hx in (60, 180):
        ic.solid(rrect(hx - 12, Y - 6, 24, 10, 3), ic.lin([(0, "#e9ebee"), (1, "#8d939a")], 0, Y - 6, 0, Y + 4), "#3a3d42", 1)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
