"""Energy saving (preferences-system-power-management) — redone in round AC (IC3, 2026-11-25): "improve and be creative,
all three look the same". Not a battery, power strip or UPS (devices); three things about using power over time:
a  Edison bulb — a clear pear-shaped bulb on its brass screw cap, the carbon filament's hairpin loop and its coil glowing amber inside.
b  Electricity meter — a black bakelite house meter under its glass cover: the register's digit wheels, the aluminium
   disc turning in its slot, the kWh plate.
c  Plug-in timer — a white segment timer: a dial ringed with 32 little pins, the evening ones pushed down in orange,
   the arrow at now, its two plug pins below.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, poly, circle, f, shade, mix
from .shapes import ellipse
from . import kit2
from . import letters

TITLES = {"a": "Edison bulb", "b": "Electricity meter", "c": "Plug-in timer"}
RIM = "#15181b"


def a() -> str:
    ic = Icon()
    ic.contact(128, 236, 40, 6, 0.5)
    cx = 128
    # the glow around the bulb
    ic.path(circle(cx, 96, 112), fill=ic.rad([(0, "#ffb040", 0.55), (0.45, "#ff9020", 0.18), (1, "#ff9020", 0)], cx, 96, 112))
    # the glass: a pear outline, warm and see-through
    glass = (f"M{cx} 8C{cx + 62} 8 {cx + 80} 54 {cx + 80} 92C{cx + 80} 130 {cx + 40} 148 {cx + 30} 172H{cx - 30}"
             f"C{cx - 40} 148 {cx - 80} 130 {cx - 80} 92C{cx - 80} 54 {cx - 62} 8 {cx} 8Z")
    ic.solid(glass, ic.rad([(0, "#fff0c8"), (0.5, "#f0c070"), (1, "#a8642a")], cx - 10, 80, 96), "#5a3410", 1.1)
    # the stem glass and the filament supports: plumb rods, then the looped filament as a glowing rod
    ic.path(rrect(cx - 10, 116, 20, 58, 6), fill=ic.lin([(0, "#e8b070"), (0.4, "#f8dca8"), (1, "#c88a48")], cx - 10, 0, cx + 10, 0))
    for x in (cx - 22, cx + 22):
        kit2.rod(ic, f"M{x} 160V100", core=4, rim=1.5, dark="#6a4418", body="#c8a878", light="#fff0d0")
    d = f"M{cx - 22} 100C{cx - 22} 44 {cx + 22} 44 {cx + 22} 100"
    ic.path(d, stroke="#ffcf6a", sw=16, op=0.35, extra=' stroke-linecap="round" stroke-linejoin="round"')
    kit2.rod(ic, d, core=4.4, rim=1.5, dark="#a84a10", body="#ffd070", light="#ffffff")
    # the coil wound on the top of the loop: short bright beads along it
    for k in range(7):
        t = 0.2 + k * 0.1
        bx = (1 - t) ** 3 * (cx - 22) + 3 * (1 - t) ** 2 * t * (cx - 22) + 3 * (1 - t) * t * t * (cx + 22) + t ** 3 * (cx + 22)
        by = (1 - t) ** 3 * 100 + 3 * (1 - t) ** 2 * t * 44 + 3 * (1 - t) * t * t * 44 + t ** 3 * 100
        ic.path(circle(bx, by, 4.2), fill="#c86a18")
        ic.path(circle(bx - 0.8, by - 0.8, 2.8), fill="#fff4c8")
    # the highlight on the glass: a broad crescent upper left
    kit2.crescent(ic, cx, 92, 74, 12, 190, 260, "#ffffff", 0.55)
    # brass screw cap: neck, threads (level bands), black glass insulator, contact
    ic.solid(rrect(cx - 32, 170, 64, 12, 4), ic.lin([(0, "#7a5214"), (0.3, "#fbe7a6"), (1, "#5e3e0c")], cx - 32, 0, cx + 32, 0), RIM, 1.1)
    for k in range(4):
        y = 184 + k * 10
        ic.solid(rrect(cx - 30, y, 60, 9, 4.5), ic.lin([(0, "#6a4410"), (0.28, "#fff0b8"), (0.55, "#d4a640"), (1, "#4e3008")],
                                                       cx - 30, 0, cx + 30, 0), RIM, 0.9)
    ic.solid(rrect(cx - 20, 224, 40, 8, 4), "#1a1c1e", RIM, 0.9)
    ic.path(rrect(cx - 8, 230, 16, 6, 3), fill="#b08a3a")
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 96, 8, 0.5)
    # bakelite base and the terminal cover below
    ic.solid(rrect(34, 18, 188, 212, 22), ic.lin([(0, "#3a3532"), (0.5, "#221e1c"), (1, "#0e0c0b")], 34, 0, 222, 0), RIM, 1.3)
    ic.solid(rrect(54, 190, 148, 34, 6), ic.lin([(0, "#2e2a28"), (1, "#141210")], 0, 190, 0, 224), RIM, 1.0)
    for x in (70, 102, 134, 166):
        ic.path(rrect(x, 202, 20, 12, 3), fill="#0a0908")
        ic.path(circle(x + 10, 208, 3.4), fill="#b08a3a")
    # the glass cover: a rounded window over the cream face
    ic.solid(rrect(48, 30, 160, 152, 18), ic.lin([(0, "#8a8f94"), (1, "#3a3f44")], 0, 30, 0, 182), RIM, 1.0)
    ic.path(rrect(56, 38, 144, 136, 12), fill=ic.lin([(0, "#f8f2e0"), (1, "#e0d6bc")], 0, 38, 0, 174))
    # the register: five digit wheels in a black window, the last one red
    ic.solid(rrect(74, 56, 108, 30, 4), "#101010", RIM, 0.8)
    for k, ch in enumerate("04271"):
        x = 86 + k * 21
        last = k == 4
        ic.path(rrect(x - 9, 59, 18, 24, 2), fill=ic.lin([(0, "#6a6a6a"), (0.5, "#ffffff" if not last else "#ff7a6a"),
                                                         (1, "#6a6a6a" if not last else "#8a1a10")], 0, 59, 0, 83))
        ic.add(letters.paths(ch, x, 71, 15, "#141414" if not last else "#ffffff"))
    ic.add(letters.paths("KWH", 128, 100, 11, "#3a3530"))
    # the disc slot: the aluminium disc seen edge-on, its black mark passing
    ic.solid(rrect(64, 116, 128, 22, 6), "#2a2624", RIM, 0.8)
    ic.path(rrect(70, 122, 116, 10, 5), fill=ic.lin([(0, "#6a7076"), (0.3, "#f4f6f8"), (0.7, "#c8ced4"), (1, "#6a7076")], 70, 0, 186, 0))
    ic.path(rrect(146, 122, 10, 10, 2), fill="#141414")
    # name plate: three printed rules
    for k, w in enumerate((92, 70, 80)):
        kit2.level_line(ic, 128 - w / 2, 150 + k * 7, 128 + w / 2, 150 + k * 7, "#9a8e74", 2)
    # the glass's gloss: a broad band at the top left
    ic.path(rrect(60, 42, 30, 128, 10), fill="#ffffff", op=0.18)
    # seal wire screw at the top
    ic.path(circle(128, 24, 6), fill=RIM)
    ic.path(circle(128, 24, 4.6), fill=ic.rad([(0, "#ffffff"), (1, "#6a7178")], 126, 22, 6))
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 236, 84, 7, 0.5)
    # the two plug pins below the body
    for x in (98, 158):
        kit2.rod(ic, f"M{x} 200V238", core=10, rim=1.5, body="#b8bec4", light="#ffffff", cap="round")
    # body: white gloss, rounded, a lit top edge and a socket face at the bottom
    ic.solid(rrect(32, 14, 192, 196, 34), ic.lin([(0, "#ffffff"), (0.6, "#e4e8ec"), (1, "#a8b0b8")], 0, 14, 0, 210), RIM, 1.3)
    ic.path(rrect(44, 20, 168, 10, 5), fill="#ffffff", op=0.9)
    cx, cy = 128, 108
    # the dial: ring of 48 pins, the evening ones (18:00–23:00) pushed down in orange
    face = kit2.round_rim(ic, cx, cy, 82, band=8, lit="#ffffff", mid="#d8dde2", shade_="#8a9198")
    ic.path(circle(cx, cy, face), fill=ic.lin([(0, "#f0f2f4"), (1, "#c8ced4")], 0, cy - face, 0, cy + face))
    for k in range(32):
        a0 = math.radians(-90 + k * 11.25)
        on = 24 <= k < 31
        x0, y0 = cx + (face - 22) * math.cos(a0), cy + (face - 22) * math.sin(a0)
        x1, y1 = cx + (face - 3) * math.cos(a0), cy + (face - 3) * math.sin(a0)
        col = "#f07a20" if on else "#ffffff"
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke=RIM, sw=6.8, extra=' stroke-linecap="butt"')
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke=col, sw=4.4, extra=' stroke-linecap="butt" data-qa="rod"')
    # the hub: a grey knob with the arrow pointing at now
    ic.solid(circle(cx, cy, 34), ic.lin([(0, "#8a9198"), (1, "#3a3f44")], cx - 30, cy - 30, cx + 30, cy + 30), RIM, 1.1)
    hour = math.radians(-90 + 23.5 * 11.25)
    tip = (cx + 30 * math.cos(hour), cy + 30 * math.sin(hour))
    side = (math.cos(hour + math.pi / 2) * 8, math.sin(hour + math.pi / 2) * 8)
    ic.path(poly([tip, (cx + side[0], cy + side[1]), (cx - side[0], cy - side[1])]), fill="#e0483a")
    ic.path(circle(cx, cy, 7), fill="#e8ecef")
    # the little override switch on the body below the dial
    ic.solid(rrect(108, 192, 40, 12, 6), "#3a3f44", RIM, 0.9)
    ic.path(rrect(130, 194, 16, 8, 4), fill="#f07a20")
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
