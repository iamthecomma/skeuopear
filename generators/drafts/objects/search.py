"""Search (system-search) — round AC (IC3, 2026-11-25): first drawing of its own (the user: "you didn't do any yet. Improve
and be creative"). Three objects; no magnifier, binoculars, searchlight, telescope or metal detector (all used elsewhere):
a  Radar scope — an olive console with a round green scope: range rings, the sweep fading behind its beam, two blips
   found, two knobs and a lit lamp below.
b  Periscope — a navy-and-brass periscope rising out of a band of sea, its head window turned to the left, the
   eyepiece box and two fold-down handles at its foot.
c  Needle in a haystack — a loose golden haystack, straws poking out of its edges, a steel needle with a red thread
   found glinting in its side.
"""
from __future__ import annotations
import math
import random

from .kit import Icon, rrect, poly, circle, ring, f, shade, mix
from .shapes import ellipse, bolt
from . import kit2

TITLES = {"a": "Radar scope", "b": "Periscope", "c": "Needle in a haystack"}
RIM = "#15181a"


def a() -> str:
    ic = Icon()
    ic.contact(128, 232, 100, 8, 0.5)
    # the console: an olive steel box, slightly wider at the foot (a sloped front), feet
    for fx in (48, 196):
        ic.solid(rrect(fx, 214, 14, 12, 2), "#2a2d24", RIM, 1.0)
    body = poly([(34, 26), (222, 26), (230, 218), (26, 218)])
    ic.solid(body, ic.lin([(0, "#8a9468"), (0.5, "#6b7450"), (1, "#4a5136")], 0, 26, 0, 218), RIM, 1.2)
    ic.path(poly([(36, 28), (220, 28), (221, 34), (35, 34)]), fill="#b4bd92")      # lit top edge (level band)
    for bx, by in ((46, 40), (210, 40), (48, 204), (208, 204)):
        bolt(ic, bx, by, 3.4)
    # the scope: one dark rim, a steel band lit by a gradient, then the phosphor face
    cx, cy, r = 128, 108, 72
    face = kit2.round_rim(ic, cx, cy, r, band=9, mid="#5d6258", shade_="#23261f", lit="#c9ceb8")
    ic.path(circle(cx, cy, face), fill=ic.rad([(0, "#1f6b3a"), (0.7, "#0b3a1e"), (1, "#05200f")], cx, cy, face))
    # range rings + cross hair: low-contrast green, far apart (no stacked rings)
    for rr in (face * 0.36, face * 0.7):
        ic.path(circle(cx, cy, rr), stroke="#2f8a4e", sw=2.4, op=0.9)
    kit2.level_line(ic, cx - face + 2, cy, cx + face - 2, cy, "#2f8a4e", 2.0)
    kit2.level_line(ic, cx, cy - face + 2, cx, cy + face - 2, "#2f8a4e", 2.0)
    # the sweep: a fading wedge behind the beam (light, so translucent), the beam a filled thin wedge
    a1 = -50
    for k in range(6):
        a0 = a1 - 14 * (k + 1)
        x0, y0 = cx + face * math.cos(math.radians(a0)), cy + face * math.sin(math.radians(a0))
        x1, y1 = cx + face * math.cos(math.radians(a1)), cy + face * math.sin(math.radians(a1))
        ic.path(f"M{f(cx)} {f(cy)}L{f(x0)} {f(y0)}A{f(face)} {f(face)} 0 0 1 {f(x1)} {f(y1)}Z", fill="#5cff8a", op=0.09)
    bx, by = cx + face * math.cos(math.radians(a1)), cy + face * math.sin(math.radians(a1))
    nx, ny = -math.sin(math.radians(a1)) * 1.8, math.cos(math.radians(a1)) * 1.8
    ic.path(poly([(cx, cy), (bx - nx, by - ny), (bx + nx, by + ny)]), fill="#b8ffcc")
    # blips: what was found, with a soft halo
    for px, py, pr in ((158, 76, 5.0), (96, 130, 4.2)):
        ic.path(circle(px, py, pr * 2.2), fill=ic.rad([(0, "#9dffb8", 0.6), (1, "#5cff8a", 0)], px, py, pr * 2.2))
        ic.path(circle(px, py, pr), fill="#d8ffe2")
    ic.path(circle(cx, cy, 3.4), fill="#9dffb8")
    kit2.crescent(ic, cx, cy, face - 1, 6, 200, 260, "#ffffff", 0.22)
    # the control strip below: two knobs and a lamp
    ic.solid(rrect(52, 188, 152, 22, 4), ic.lin([(0, "#3d4230"), (1, "#2a2e21")], 0, 188, 0, 210), RIM, 1.0)
    for kx in (76, 180):
        ic.path(circle(kx, 199, 10), fill=RIM)
        ic.path(circle(kx, 199, 8.6), fill=ic.rad([(0, "#5b5f63"), (1, "#141517")], kx - 3, 196, 12))
        ic.path(rrect(kx - 1.2, 191, 2.4, 7, 1), fill="#e8e8e0")
    ic.path(circle(128, 199, 6.4), fill=RIM)
    ic.path(circle(128, 199, 5.2), fill=ic.rad([(0, "#fff2b0"), (0.5, "#ffb020"), (1, "#a04a00")], 126.5, 197.5, 6))
    return ic.svg()


def b() -> str:
    ic = Icon()
    # a patch of sea seen a little from above (secondary): an oval, deeper blue at its far edge, lit ripples
    cx, sy = 128, 196
    ic.path(ellipse(cx, sy, 112, 34), fill=RIM)
    ic.path(ellipse(cx, sy, 110.6, 32.6), fill=ic.rad([(0, "#4aa0e0"), (0.6, "#246aa8"), (1, "#123d6e")], cx - 20, sy - 10, 120, sy=0.32))
    for rx, ry, op in ((70, 20, 0.35), (44, 12.5, 0.55)):          # ripples spreading from the tube: filled bands
        ic.path(ellipse(cx + 6, sy + 2, rx, ry) + " " + ellipse(cx + 6, sy + 2, rx - 4, ry - 2.4), fill="#d8f0ff", op=op,
                extra=' fill-rule="evenodd"')
    # the wake: a white foam wedge trailing to the right
    ic.path(f"M{cx + 12} {sy - 4}C{cx + 40} {sy - 10} {cx + 80} {sy - 6} {cx + 104} {sy + 2}C{cx + 80} {sy + 4} {cx + 40} {sy + 6} {cx + 12} {sy + 6}Z",
            fill="#f4fbff", op=0.9)
    # the tube: navy paint, cylinder shading, rising out of the water, then one smooth elbow turning to the left
    tw = 28
    x0, x1 = cx - tw / 2, cx + tw / 2
    top = 56                     # top of the elbow's outer curve
    R = 30                       # outer radius of the elbow
    lens_x = 54
    tube = (f"M{f(x0)} {sy}V{f(top + R)}A{f(R - tw)} {f(R - tw)} 0 0 0 {f(x0 - (R - tw))} {f(top + tw)}"
            f"H{lens_x}V{top}H{f(x1 - R)}A{R} {R} 0 0 1 {f(x1)} {f(top + R)}V{sy}Z")
    ic.solid(tube, ic.lin([(0, "#1a2a44"), (0.3, "#6a8ab8"), (0.5, "#3a5888"), (1, "#0f1a2c")], x0, 0, x1, 0), RIM, 1.3)
    # the horizontal arm's own shading (light on top): a level band, not a second outline
    ic.path(f"M{lens_x} {top + 2}H{f(x1 - R)}V{top + 9}H{lens_x}Z", fill="#9db6da", op=0.55)
    # brass collars on the upright tube (level, ≥ 8 units)
    for yy in (120, 154):
        ic.solid(rrect(x0 - 4, yy, tw + 8, 10, 2), ic.lin([(0, "#f6dc8a"), (0.5, "#c8962e"), (1, "#6e4a10")], 0, yy, 0, yy + 10), RIM, 1.0)
    # the lens housing at the end of the arm: a brass ring and the blue glass
    ic.solid(rrect(lens_x - 12, top - 4, 16, tw + 8, 4), ic.lin([(0, "#f8e3a0"), (0.5, "#cf9d36"), (1, "#7a5214")], 0, top - 4, 0, top + tw + 4), RIM, 1.2)
    ic.path(rrect(lens_x - 9, top + 2, 8, tw - 4, 3), fill=ic.lin([(0, "#cdeeff"), (0.5, "#3f8fd0"), (1, "#123a66")], 0, top + 2, 0, top + tw - 2))
    ic.path(rrect(lens_x - 8, top + 4, 3, 8, 1.5), fill="#ffffff", op=0.85)
    # rivets along the arm (repetition)
    for rx in range(lens_x + 12, int(x1 - R) + 6, 11):
        bolt(ic, rx, top + tw - 6, 2.2)
    # where the tube meets the water: a dark wet ring band and a lit foam collar
    ic.path(ellipse(cx, sy, tw / 2 + 6, 5), fill="#f4fbff", op=0.9)
    ic.path(f"M{f(x0)} {sy - 6}H{f(x1)}V{sy}H{f(x0)}Z", fill="#0b1424", op=0.45)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 226, 108, 9, 0.55)
    rnd = random.Random(7)
    # the stack: a loose mound (one silhouette with straws poking out of its edge), golden, darker at its foot
    pts = []
    for i in range(41):
        t = i / 40
        ang = math.pi * (1 - t)
        rx, ry = 104, 150
        x = 128 + rx * math.cos(ang)
        y = 220 - ry * math.sin(ang) ** 0.85
        pts.append((x, y))
    mound = "M24 220" + "".join(f"L{f(x)} {f(y)}" for x, y in pts) + "L232 220Z"
    # straws poking out of the outline, behind the mound's fill so they read as part of the silhouette
    for i in range(2, 39):
        if rnd.random() < 0.45:
            continue
        x, y = pts[i]
        dx, dy = x - 128, y - 150
        n = math.hypot(dx, dy)
        L = rnd.uniform(8, 22)
        tw_ = rnd.uniform(-0.5, 0.5)
        ex, ey = x + (dx / n + tw_ * dy / n) * L, y + (dy / n - tw_ * dx / n) * L * 0.8
        w = 2.4
        nx, ny = -dy / n * w, dx / n * w
        ic.path(poly([(x - nx, y - ny), (ex, ey), (x + nx, y + ny)]), fill="#a87a28", stroke="#a87a28", sw=1.2, extra=' stroke-linejoin="round"')
        ic.path(poly([(x - nx, y - ny), (ex, ey), (x + nx, y + ny)]), fill=rnd.choice(("#e8c25a", "#d4a83e", "#f2d77a")))
    ic.solid(mound, ic.lin([(0, "#f6d777"), (0.55, "#d9a840"), (1, "#8c6320")], 0, 70, 0, 220), RIM, 1.2)
    # round form: light from the upper left, shade on the right
    ic.path(mound, fill=ic.rad([(0, "#fff6c8", 0.45), (0.5, "#fff6c8", 0), (1, "#3a2408", 0.35)], 96, 100, 160))
    # straw strands on the face: tapered filled slivers following the mound, in three golds (repetition)
    golds = ("#f8e08a", "#c99632", "#e8c25a", "#b07e24", "#fbe9a6")
    for i in range(70):
        u = rnd.uniform(0.08, 0.92)
        ang = math.pi * (1 - u)
        x0 = 128 + 96 * math.cos(ang) * rnd.uniform(0.3, 0.95)
        top = 220 - 140 * math.sin(math.acos(max(-1, min(1, (x0 - 128) / 104)))) ** 0.85
        y0 = rnd.uniform(top + 14, 212)
        lean = (x0 - 128) / 104 * 0.5 + rnd.uniform(-0.2, 0.2)
        L = rnd.uniform(16, 30)
        x1, y1 = x0 + lean * L, y0 - L
        w = rnd.uniform(1.4, 2.2)
        ic.path(poly([(x0 - w, y0), (x1, y1), (x0 + w, y0)]), fill=rnd.choice(golds))
    # the needle: found, sticking out of the stack's side at a clear angle, with its eye and a red thread
    nx0, ny0, nx1, ny1 = 120, 150, 214, 76          # point inside the hay, eye outside
    d = math.hypot(nx1 - nx0, ny1 - ny0)
    ux, uy = (nx1 - nx0) / d, (ny1 - ny0) / d
    px, py = -uy, ux
    w = 4.2
    shaft = poly([(nx0, ny0), (nx1 - ux * 8 + px * w, ny1 - uy * 8 + py * w), (nx1 + px * w * 0.8, ny1 + py * w * 0.8),
                  (nx1 - px * w * 0.8, ny1 - py * w * 0.8), (nx1 - ux * 8 - px * w, ny1 - uy * 8 - py * w)])
    ic.solid(shaft, ic.lin([(0, "#5d646b"), (0.4, "#f4f6f8"), (1, "#7d848b")], nx1 + px * w, ny1 + py * w, nx1 - px * w, ny1 - py * w), RIM, 1.1)
    ex, ey = nx1 - ux * 9, ny1 - uy * 9
    ic.path(f"M{f(ex - ux * 5)} {f(ey - uy * 5)}L{f(ex + ux * 5)} {f(ey + uy * 5)}", stroke=RIM, sw=3.2,
            extra=' stroke-linecap="round"')
    # the red thread through the eye, curling away (a rod: thick enough to stay smooth)
    kit2.rod(ic, f"M{f(ex)} {f(ey)}C{f(ex + 24)} {f(ey - 22)} {f(ex + 30)} {f(ey + 18)} {f(ex + 18)} {f(ey + 40)}",
             core=4, rim=1.5, body="#d23a30", light="#ff9a8a", dark="#4a0c08")
    # the glint where it catches the light: a four-pointed star
    gx, gy, g = 196, 70, 14
    ic.path(poly([(gx, gy - g), (gx + 3, gy - 3), (gx + g, gy), (gx + 3, gy + 3), (gx, gy + g), (gx - 3, gy + 3),
                  (gx - g, gy), (gx - 3, gy - 3)]), fill="#ffffff", op=0.95)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
