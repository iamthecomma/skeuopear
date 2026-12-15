"""Encrypted drive: three different objects.
a  Padlocked drive — the bare drive with a steel hasp riveted across it and a brass padlock hanging shut.
   (round 2, SKEUOPEAR SR2, 2026-12-01: platter edge as crescents, hinged hasp with knuckles + domed rivets, staple, padlock with lit band, escutcheon, engraving)
b  Keypad drive — a sturdy graphite pocket drive with a numeric keypad on its face, a lock lamp lit green.
c  Deposit box — a long steel safe-deposit drawer, its lid lifted a little to show the drive inside, two keyholes in front.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from .kit2 import level_line
from .devkit import lamp
from .drive_harddisk import bare_drive
from . import letters as L

TITLES = {"a": "Padlocked drive", "b": "Keypad drive", "c": "Deposit box"}
BRASS = "#d8a83a"


def padlock(ic: Icon, cx, cy, w, h):
    """A brass padlock: steel shackle, a body with a keyhole."""
    r = w * 0.32
    ic.path(f"M{f(cx - r)} {f(cy)}V{f(cy - h * 0.35)}A{f(r)} {f(r)} 0 0 1 {f(cx + r)} {f(cy - h * 0.35)}V{f(cy)}", stroke="#1d1f22", sw=w * 0.16 + 2.6)
    ic.path(f"M{f(cx - r)} {f(cy)}V{f(cy - h * 0.35)}A{f(r)} {f(r)} 0 0 1 {f(cx + r)} {f(cy - h * 0.35)}V{f(cy)}",
            stroke=ic.lin([(0, "#6a6f76"), (0.4, "#f4f5f7"), (1, "#7b8087")], cx - r, 0, cx + r, 0), sw=w * 0.16)
    ic.solid(rrect(cx - w / 2, cy - 2, w, h * 0.62, w * 0.14), ic.lin([(0, shade(BRASS, 0.45)), (0.5, BRASS), (1, shade(BRASS, -0.45))], cx - w / 2, 0, cx + w / 2, 0), "#3a2604", 1.3)
    ky = cy + h * 0.24
    ic.path(circle(cx, ky - 2, w * 0.09), fill="#2a1a04")
    ic.path(poly([(cx - w * 0.05, ky), (cx + w * 0.05, ky), (cx + w * 0.07, ky + h * 0.14), (cx - w * 0.07, ky + h * 0.14)]), fill="#2a1a04")


def padlock_a(ic: Icon, cx, cy, w, h):
    """Design a's padlock (SR2): rod-shaded steel shackle, brass body with a lit top band, a crescent sheen, a round
    escutcheon round the keyhole and two level engraved lines."""
    r = w * 0.32
    sh = f"M{f(cx - r)} {f(cy)}V{f(cy - h * 0.35)}A{f(r)} {f(r)} 0 0 1 {f(cx + r)} {f(cy - h * 0.35)}V{f(cy)}"
    ic.path(sh, stroke="#1d1f22", sw=w * 0.16 + 2.8)
    ic.path(sh, stroke=ic.lin([(0, "#5a5f66"), (0.35, "#f4f5f7"), (0.6, "#aab0b7"), (1, "#5d636a")], cx - r - 6, 0, cx + r + 6, 0), sw=w * 0.16)
    BY, BH = cy - 2, h * 0.62
    ic.solid(rrect(cx - w / 2, BY, w, BH, w * 0.14), ic.lin([(0, shade(BRASS, 0.45)), (0.5, BRASS), (1, shade(BRASS, -0.45))], cx - w / 2, 0, cx + w / 2, 0), "#3a2604", 1.2)
    ic.path(rrect(cx - w / 2 + 2, BY + 2, w - 4, 10, w * 0.12), fill=ic.lin([(0, "#fff2c0"), (1, shade(BRASS, 0.15))], 0, BY + 2, 0, BY + 12))
    for k in (0, 1):
        level_line(ic, cx - w / 2 + 6, BY + BH - 10 - k * 5, cx + w / 2 - 6, BY + BH - 10 - k * 5, shade(BRASS, -0.35), 1.0)
    ky = BY + BH * 0.46
    ic.path(circle(cx, ky + 3, w * 0.2 + 1.2), fill="#3a2604")
    ic.path(circle(cx, ky + 3, w * 0.2), fill=ic.lin([(0, "#f4f5f7"), (1, "#7b8087")], cx - 10, ky - 8, cx + 10, ky + 14))
    ic.path(circle(cx, ky, w * 0.07), fill="#1a1004")
    ic.path(poly([(cx - w * 0.04, ky + 1), (cx + w * 0.04, ky + 1), (cx + w * 0.06, ky + w * 0.17), (cx - w * 0.06, ky + w * 0.17)]), fill="#1a1004")


def a() -> str:
    ic = Icon()
    ic.contact(128, 230, 82, 7, 0.6)
    bare_drive(ic, 58, 16, 140, 196, clean=True)
    # hasp: a steel strap hinged on the left (three knuckles round a pin), riveted, a slotted end over the staple
    HY, HH = 104, 22
    ic.solid(rrect(62, HY, 154, HH, 4), ic.lin([(0, "#eef0f2"), (0.5, "#9aa0a7"), (1, "#5a5f66")], 0, HY, 0, HY + HH), "#1d1f22", 1.2)
    level_line(ic, 90, HY + 3, 210, HY + 3, "#ffffff", 1.2)
    ic.solid(rrect(54, HY - 4, 34, HH + 8, 3), ic.lin([(0, "#c3c7cc"), (1, "#6a6f76")], 0, HY - 4, 0, HY + HH + 4), "#1d1f22", 1.2)
    for (sx_, sy_) in ((59, HY + 1), (59, HY + HH - 1)):
        ic.path(circle(sx_, sy_, 2.6), fill="#3a3d42")
    for k in range(3):
        kx = 64 + k * 8
        ic.path(rrect(kx, HY - 2, 7, HH + 4, 2.5), fill=ic.lin([(0, "#6a6f76"), (0.35, "#f4f5f7"), (1, "#5a5f66")], kx, 0, kx + 7, 0))
    for x in (102, 178, 202):
        ic.path(circle(x, HY + HH / 2, 4.6), fill="#2a2c30")
        ic.path(circle(x, HY + HH / 2, 3.8), fill=ic.rad([(0, "#ffffff"), (0.6, "#b6bcc3"), (1, "#5a5f66")], x - 1.4, HY + HH / 2 - 1.4, 4.6))
    # the staple through the slot: a raised steel loop the shackle passes through
    ic.solid(rrect(116, HY - 8, 24, HH + 16, 5), ic.lin([(0, "#eef0f2"), (1, "#7b8087")], 116, 0, 140, 0), "#1d1f22", 1.2)
    ic.path(rrect(122, HY - 2, 12, HH + 4, 4), fill="#16171a")
    padlock_a(ic, 128, 152, 66, 86)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 70, 7, 0.6)
    X, Y, W, H = 66, 16, 124, 212
    ic.solid(rrect(X, Y, W, H, 14), ic.lin([(0, "#5a5f66"), (0.4, "#3a3d42"), (1, "#121315")], X, 0, X + W, 0), "#000", 1.4)
    ic.path(rrect(X + 6, Y + 6, W - 12, H - 12, 10), stroke="#6a6f76", sw=1.2)
    for k in range(6):
        ic.path(rrect(X - 3, Y + 30 + k * 28, 6, 16, 2), fill="#0b0c0e")
        ic.path(rrect(X + W - 3, Y + 30 + k * 28, 6, 16, 2), fill="#0b0c0e")
    # keypad: twelve keys with digits drawn as paths
    digits = "123456789U0K"
    for r in range(4):
        for c in range(3):
            kx, ky = X + 18 + c * 30, Y + 54 + r * 32
            ic.path(rrect(kx, ky + 1.6, 26, 26, 5), fill="#050506")
            ic.path(rrect(kx, ky, 26, 25, 5), fill=ic.lin([(0, "#6a6f76"), (1, "#2a2c30")], 0, ky, 0, ky + 25))
            ch = digits[r * 3 + c]
            if ch.isdigit():
                ic.add(L.paths(ch, kx + 13, ky + 12.5, 11, "#e3e6e9"))
            else:
                ic.path(rrect(kx + 8, ky + 10, 10, 5, 2.5), fill="#5fe07a" if ch == "U" else "#e2483c")
    lamp(ic, X + 30, Y + 30, 3.4, "#5fe07a")
    lamp(ic, X + 50, Y + 30, 3.4, "#3a2020")
    ic.path(rrect(X + 70, Y + 26, 34, 8, 4), fill="#0b0c0e")
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 220, 118, 8, 0.6)
    # lid lifted at the back, showing the drive inside
    ic.solid(poly([(26, 60), (230, 60), (238, 24), (18, 24)]), ic.lin([(0, "#e3e6e9"), (1, "#8f949b")], 0, 24, 0, 60), "#1d1f22", 1.3)
    ic.solid(poly([(18, 64), (238, 64), (250, 100), (6, 100)]), "#121315", "#000", 1.2)
    ic.solid(poly([(70, 70), (186, 70), (196, 98), (60, 98)]), ic.lin([(0, "#e3e6e9"), (1, "#9aa0a7")], 0, 70, 0, 98), "#1d1f22", 1)
    ic.path(poly([(92, 74), (164, 74), (170, 94), (86, 94)]), fill="#3b6fd8")
    ic.path(rrect(100, 80, 40, 4, 2), fill="#e8f0ff")
    # the drawer front
    X, Y, W, H = 6, 100, 244, 110
    ic.solid(rrect(X, Y, W, H, 6), ic.lin([(0, "#e3e6e9"), (0.4, "#b3b8be"), (1, "#5a5f66")], 0, Y, 0, Y + H), "#1d1f22", 1.4)
    ic.path(f"M{X + 6} {Y + 1.6}H{X + W - 6}", stroke="#fff", sw=1.2)
    ic.path(rrect(X + 12, Y + 12, W - 24, H - 24, 4), stroke="#7b8087", sw=1.4)
    for kx in (78, 178):
        ic.solid(circle(kx, Y + 50, 16), ic.rad([(0, shade(BRASS, 0.5)), (1, shade(BRASS, -0.4))], kx - 5, Y + 44, 20), "#3a2604", 1.2)
        ic.path(circle(kx, Y + 46, 4), fill="#1a1004")
        ic.path(poly([(kx - 2.6, Y + 48), (kx + 2.6, Y + 48), (kx + 3.4, Y + 60), (kx - 3.4, Y + 60)]), fill="#1a1004")
    ic.solid(rrect(104, Y + 70, 48, 16, 8), ic.lin([(0, "#f4f5f7"), (1, "#7b8087")], 0, Y + 70, 0, Y + 86), "#1d1f22", 1.1)
    ic.path(rrect(108, Y + 28, 40, 22, 2), fill="#f2f2ee")
    ic.add(L.paths("07", 128, Y + 39, 12, "#2a2c30"))
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
