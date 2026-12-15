"""Several disks (RAID / multi-disk): three different objects.
a  Drive stack — three bare drives stacked and squared up, seen a little from above, their labels in three colours.
b  Storage server — the front of a rack server: twelve drive trays in three rows, every tray with its own lamp.
   (round 2, SKEUOPEAR SR2, 2026-12-01: lid seen from above with vents, screwed rack ears, power key + lamps, pull handle, trays with label slips, orange release tabs, two lamps, one amber)
c  Disk pack — a removable stack of platters under a clear dome, a carrying handle on top (how big computers swapped disks).
"""
from __future__ import annotations
import math
from .kit import Icon, rrect, circle, ring, poly, shade, f
from .shapes import ellipse
from .devkit import lamp, label_lines, screw
from .kit2 import level_line

TITLES = {"a": "Drive stack", "b": "Storage server", "c": "Disk pack"}
ALU = [(0, "#8f949b"), (0.3, "#eef0f2"), (0.6, "#c3c7cc"), (1, "#7b8087")]


def slab(ic: Icon, y, label):
    """One drive lying flat: the lid in perspective and its front edge with a connector."""
    ic.solid(poly([(44, y), (212, y), (236, y + 42), (20, y + 42)]), ic.lin(ALU, 20, 0, 236, 0), "#1d1f22", 1.3)
    ic.path(poly([(84, y + 8), (172, y + 8), (184, y + 34), (72, y + 34)]), fill=label)
    ic.path(poly([(92, y + 14), (150, y + 14), (152, y + 18), (90, y + 18)]), fill="#ffffff", op=0.85)
    ic.path(ellipse(128, y + 22, 30, 7), stroke=shade(label, -0.3), sw=1.2)
    ic.solid(rrect(20, y + 42, 216, 18, 2), ic.lin([(0, "#7b8087"), (1, "#3a3d42")], 0, y + 42, 0, y + 60), "#1d1f22", 1.2)
    for k in range(14):
        ic.path(rrect(90 + k * 5.4, y + 47, 3, 8, 0.6), fill="#e0b44a")


def a() -> str:
    ic = Icon()
    ic.contact(128, 226, 116, 7, 0.6)
    for k, col in enumerate(("#3b6fd8", "#3fbf5a", "#e8743a")):
        slab(ic, 150 - k * 58, col)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 226, 124, 6, 0.55)
    X, Y, W, H = 4, 70, 248, 150
    # the lid seen a little from above: raked ends (> 15°), a seam and a row of vent slots
    ic.solid(poly([(X + 16, Y - 30), (X + W - 16, Y - 30), (X + W, Y + 2), (X, Y + 2)]),
             ic.lin([(0, "#8e939a"), (1, "#5a5f66")], 0, Y - 30, 0, Y), "#000000", 1.2)
    level_line(ic, X + 22, Y - 28, X + W - 22, Y - 28, "#c9ccd1", 1.0)
    for k in range(14):
        ic.path(rrect(X + 40 + k * 12.4, Y - 18, 6, 10, 2), fill="#3a3d42")
    level_line(ic, X + 8, Y - 4, X + W - 8, Y - 4, "#4a4e54", 1.0)
    # front panel and the two rack ears: screws, the power key and lamps on the left, a pull handle on the right
    ic.solid(rrect(X, Y, W, H, 6), ic.lin([(0, "#4a4d52"), (1, "#16171a")], 0, Y, 0, Y + H), "#000000", 1.2)
    for x in (X + 2, X + W - 18):
        ic.solid(rrect(x, Y + 4, 16, H - 8, 3), ic.lin(ALU, x, 0, x + 16, 0), "#1d1f22", 1)
        for sy in (Y + 14, Y + H - 14):
            screw(ic, x + 8, sy, 3.6)
    ic.solid(circle(X + 10, Y + 40, 5.4), ic.lin([(0, "#f4f5f7"), (1, "#8f949b")], 0, Y + 34, 0, Y + 46), "#1d1f22", 0.8)
    ic.path(circle(X + 10, Y + 40, 2.6), fill="#58a8f2")
    for k, col in enumerate(("#5fe07a", "#5fe07a", "#f2c14a")):
        lamp(ic, X + 10, Y + 60 + k * 12, 2.6, col)
    ic.path(rrect(X + W - 13, Y + 44, 6, 62, 3), fill="#2a2c30")
    # twelve trays: graphite face, vent slots, a white label slip, a lever with an orange release tab, two lamps each
    for r in range(3):
        for c in range(4):
            tx, ty = X + 22 + c * 51.5, Y + 6 + r * 48
            ic.solid(rrect(tx, ty, 48, 44, 3), ic.lin([(0, "#6a6f76"), (1, "#2a2c30")], 0, ty, 0, ty + 44), "#000000", 0.9)
            ic.path(rrect(tx + 5, ty + 5, 24, 6, 1.5), fill="#e8e6df")
            for k in range(5):
                ic.path(rrect(tx + 5 + k * 5.6, ty + 15, 3.2, 18, 1.6), fill="#16171a")
            ic.solid(rrect(tx + 36, ty + 4, 8, 36, 2.5), ic.lin(ALU, tx + 36, 0, tx + 44, 0), "#1d1f22", 0.7)
            ic.path(rrect(tx + 37, ty + 32, 6, 7, 2), fill="#e8743a")
            fault = (r, c) == (1, 2)
            for (lx, col) in ((tx + 9, "#f2a83a" if fault else "#5fe07a"), (tx + 20, "#58c8f2")):
                ic.path(circle(lx, ty + 38, 3.6), fill="#0b0c0e")           # opaque lamps (12 × lamp() = too many layers)
                ic.path(circle(lx, ty + 38, 2.6), fill=ic.rad([(0, "#ffffff"), (0.45, col), (1, shade(col, -0.4))], lx - 0.8, ty + 37.2, 3))
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 230, 104, 8, 0.6)
    cx = 128
    # base tray
    ic.solid(ellipse(cx, 206, 104, 22), ic.lin([(0, "#3a3d42"), (1, "#0b0c0e")], 0, 184, 0, 228), "#000", 1.3)
    # platters: thin mirror discs on one spindle, bottom to top
    for k in range(6):
        y = 196 - k * 22
        ic.path(ellipse(cx, y + 2.6, 92, 19), fill="#3a3d42")
        ic.path(ellipse(cx, y, 92, 19), fill=ic.lin([(0, "#6a6f76"), (0.3, "#f4f5f7"), (0.5, "#b8c4d8"), (0.7, "#eef0f2"), (1, "#5a5f66")], cx - 92, 0, cx + 92, 0))
        ic.path(ellipse(cx, y, 22, 4.6), fill="#5a5f66")
    # clear dome over the stack
    dome = f"M{cx - 100} 200V88Q{cx - 100} 40 {cx} 40Q{cx + 100} 40 {cx + 100} 88V200"
    ic.path(dome + "Z", fill=ic.lin([(0, "#cfe6ff", 0.32), (0.5, "#cfe6ff", 0.1), (1, "#cfe6ff", 0.25)], cx - 100, 0, cx + 100, 0))
    ic.path(dome, stroke="#5a7a9a", sw=1.6)
    ic.path(f"M{cx - 84} 180V92Q{cx - 84} 60 {cx - 50} 54", stroke="#fff", sw=4, op=0.55, extra=' stroke-linecap="round"')
    # handle
    ic.solid(rrect(cx - 34, 22, 68, 22, 10), ic.lin([(0, "#3a3d42"), (1, "#0b0c0e")], 0, 22, 0, 44), "#000", 1.2)
    ic.path(rrect(cx - 22, 28, 44, 8, 4), fill="#0b0c0e")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
