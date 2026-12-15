"""Archiver: three different objects.
a  Leather zip pouch — a soft tan leather pouch, stitched, closed by a metal zip with its pull hanging down.
b  Step file — a black wire desk sorter holding four coloured folders, each one a step higher than the one in front.
   (Swapped with the file manager's b on 2026-11-25 at the user's request: this was file-manager b.)
c  Aluminium case — a brushed-metal carry case with two latches and a handle: files packed away for travel.
"""
from __future__ import annotations
from .kit import Icon, rrect, rrect_top, inset, circle, poly, f, shade, mix

TITLES = {"a": "Leather zip pouch", "b": "Step file", "c": "Aluminium case"}


def a() -> str:
    ic = Icon()
    ic.contact(128, 222, 100, 9, 0.55)
    pouch = ("M40 92C38 76 50 66 66 66H190C206 66 218 76 216 92L226 192C228 210 216 220 198 220H58"
             "C40 220 28 210 30 192Z")
    ic.path(pouch, fill="#2e1a0c", extra=' transform="translate(0 0)" stroke="#2e1a0c" stroke-width="3"')
    ic.path(pouch, fill=ic.lin([(0, "#c98a4f"), (0.5, "#a96a35"), (1, "#7a4720")], 0, 66, 0, 220))
    # soft bulge: light on the upper middle, darker towards the sides
    ic.path(pouch, fill=ic.rad([(0, "#fff", 0.22), (0.55, "#fff", 0.04), (1, "#000", 0.25)], 118, 120, 130, sx=1.0, sy=0.8))
    # stitching inside the edge
    stitch = ("M50 106C49 92 56 84 70 84H186C200 84 207 92 206 106L214 190C215 202 208 208 196 208H60"
              "C48 208 41 202 42 190Z")
    ic.path(stitch, stroke="#3d220e", sw=2.4, op=0.45, extra=' stroke-dasharray="6 4" transform="translate(0 1.2)"')
    ic.path(stitch, stroke="#f4dcb5", sw=2.4, extra=' stroke-dasharray="6 4"')
    # zip: dark tape, interlocking teeth, slider and pull
    ic.path(rrect(46, 70, 164, 18, 9), fill=ic.lin([(0, "#2a1a10"), (1, "#3f2a1a")], 0, 70, 0, 88), stroke="#150c06", sw=1.2)
    teeth = ic.lin([(0, "#fafafa"), (0.5, "#c9ccd1"), (1, "#7d828a")], 0, 72, 0, 86)
    x, i = 54.0, 0
    while x < 202:                     # two rows of teeth meshing across the centre line, half a pitch apart
        if not 144 <= x <= 176:
            y = 72.5 if i % 2 == 0 else 78.5
            ic.path(rrect(x, y, 4.2, 7, 1.4), fill=teeth, stroke="#3c3f44", sw=0.55)
        x += 2.6; i += 1
    ic.path("M54 79H144M176 79H202", stroke="#000", sw=0.7, op=0.35)
    ic.path(rrect(146, 68, 30, 22, 6), fill=ic.lin([(0, "#fbfbfc"), (0.45, "#cfd2d6"), (1, "#7f848b")], 0, 68, 0, 90), stroke="#2b2d31", sw=1.3)
    ic.path("M151 71.5H171", stroke="#fff", sw=1.4, op=0.8, extra=' stroke-linecap="round"')
    # the pull: a tab with a slot, hanging from the slider
    pull = rrect(152, 86, 18, 50, 9) + " " + rrect(157, 112, 8, 16, 4)
    ic.path(rrect(150.5, 84.5, 21, 53, 10.5), fill="#24262a")
    ic.path(pull, fill=ic.lin([(0, "#e9ebee"), (0.5, "#fdfdfe"), (1, "#a0a5ac")], 152, 0, 170, 0), extra=' fill-rule="evenodd"')
    ic.path(circle(161, 93, 3.4), fill="#3a3d42")
    ic.path(rrect(154, 88, 4, 44, 2), fill="#fff", op=0.6)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 222, 106, 9, 0.55)
    # four folders, back (tallest) to front, each slot a step lower
    folders = [("#3f7fc4", 34, 0.62), ("#d24a3a", 70, 0.15), ("#e2ac3c", 106, 0.45), ("#5aa25f", 142, 0.08)]
    x0, x1 = 40, 216
    for i, (col, top, at) in enumerate(folders):
        bottom = 214
        # papers peeking out of the folder
        ic.solid(rrect(x0 + 18 + i * 3, top - 8, 92, 30, 2), ic.lin([(0, "#fffdf6"), (1, "#e4ddca")], 0, top - 8, 0, top + 22), "#6a6250", 0.9)
        ic.path(rrect(x0 + 26 + i * 3, top - 2, 50, 2.6, 1), fill=mix("#3b4048", "#f8f5ec", 0.45))
        # tab, then the front cover
        tx = x0 + 10 + (x1 - x0 - 60) * at
        ic.solid(rrect_top(tx, top - 12, 50, 16, 5), ic.lin([(0, shade(col, 0.3)), (1, col)], 0, top - 12, 0, top + 4), shade(col, -0.62), 1.1)
        ic.solid(rrect(tx + 9, top - 8, 32, 7, 1.5), "#fbf8ee", shade(col, -0.4), 0.6)
        cover = rrect(x0, top, x1 - x0, bottom - top, 4)
        ic.solid(cover, ic.lin([(0, shade(col, 0.22)), (0.4, col), (1, shade(col, -0.35))], 0, top, 0, top + 70), shade(col, -0.62), 1.3)
        ic.path(f"M{x0 + 5} {top + 2.4}H{x1 - 5}", stroke="#fff", sw=1.4, op=0.55, extra=' stroke-linecap="round"')
        # the shadow the next folder casts on this one
        if i < len(folders) - 1:
            ny = folders[i + 1][1]
            ic.path(rrect(x0 + 1, ny - 14, x1 - x0 - 2, 14, 0), fill=ic.lin([(0, "#000", 0), (1, "#000", 0.3)], 0, ny - 14, 0, ny))
    # the wire rack in front: two side profiles stepping down, rails across each step
    for sx in (32, 224):
        pts = []
        for i, (_, top, _) in enumerate(folders):
            pts += [(sx, top + 16), (sx, folders[i + 1][1] + 16 if i < 3 else 214)]
        d = "M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts)
        ic.path(d, stroke="#0c0d0f", sw=6, extra=' stroke-linecap="round" stroke-linejoin="round"')
        ic.path(d, stroke=ic.lin([(0, "#6c7178"), (1, "#24272b")], sx - 3, 0, sx + 3, 0), sw=3.6, extra=' stroke-linecap="round" stroke-linejoin="round"')
    for _, top, _ in folders[1:] + [("", 214 - 16 + 16, 0)]:
        y = top + 16 if top < 214 else 206
        ic.path(f"M32 {y}H224", stroke="#0c0d0f", sw=5.4, extra=' stroke-linecap="round"')
        ic.path(f"M32 {y}H224", stroke=ic.lin([(0, "#8d9299"), (1, "#2a2d31")], 0, y - 2.5, 0, y + 2.5), sw=3.2, extra=' stroke-linecap="round"')
        ic.path(f"M36 {y - 0.9}H220", stroke="#b4b8bd", sw=0.8)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 222, 108, 9, 0.6)
    X, Y, W, H, R = 22, 80, 212, 136, 16
    # handle (behind the lid's top edge): black grip on two metal mounts
    ic.path("M96 84V66C96 56 104 50 114 50H142C152 50 160 56 160 66V84", stroke="#0d0e10", sw=13, extra=' stroke-linecap="round"')
    ic.path("M96 84V66C96 56 104 50 114 50H142C152 50 160 56 160 66V84", stroke=ic.lin([(0, "#4a4d54"), (1, "#141518")], 0, 46, 0, 84), sw=10)
    ic.path("M101 64C102 58 107 55 114 55H142", stroke="#fff", sw=1.6, op=0.35, extra=' stroke-linecap="round"')
    for mx in (88, 152):
        ic.path(rrect(mx, 74, 16, 12, 3), fill=ic.lin([(0, "#f4f5f7"), (1, "#8e939a")], 0, 74, 0, 86), stroke="#2a2c30", sw=1.1)
    # shell: brushed aluminium (fine horizontal grain drawn as hairlines)
    ic.path(rrect(X - 1.5, Y - 1.5, W + 3, H + 3, R + 1.5), fill="#1b1c1f")
    shell = rrect(X, Y, W, H, R)
    ic.path(shell, fill=ic.lin([(0, "#f4f5f7"), (0.5, "#d3d6da"), (1, "#a9adb3")], 0, Y, 0, Y + H))
    for i, y in enumerate(range(Y + 4, Y + H - 3, 3)):
        span = 6 if y < Y + R or y > Y + H - R else 2
        ic.path(f"M{X + span + 6} {y}H{X + W - span - 6}", stroke="#fff" if i % 2 else "#8d9298", sw=0.6, op=0.22)
    ic.path(inset(X, Y, W, H, R, 1.2), stroke=ic.lin([(0, "#fff", 0.95), (0.4, "#fff", 0.2), (1, "#fff", 0.4)], 0, Y, 0, Y + H), sw=1.5)
    # seam between lid and base: a groove (dark line, light line under it)
    sy = Y + 40
    ic.path(f"M{X + 1} {sy}H{X + W - 1}", stroke="#3d4045", sw=2)
    ic.path(f"M{X + 1} {sy + 2}H{X + W - 1}", stroke="#fff", sw=1.2, op=0.75)
    # ribs pressed into the base, for strength
    for ry in (sy + 34, sy + 58):
        ic.path(rrect(X + 22, ry, W - 44, 8, 4), fill=ic.lin([(0, "#8a8f96"), (1, "#f6f7f9")], 0, ry, 0, ry + 8), stroke="#5f646b", sw=0.8)
    # two latches across the seam
    for lx in (56, 176):
        ic.path(rrect(lx - 13, sy - 14, 26, 30, 4), fill="#1e2023")
        ic.path(rrect(lx - 12, sy - 13, 24, 28, 3.5), fill=ic.lin([(0, "#fdfdfe"), (0.45, "#c6cace"), (0.55, "#9aa0a7"), (1, "#d8dbdf")], 0, sy - 13, 0, sy + 15))
        ic.path(rrect(lx - 7, sy - 6, 14, 6, 2), fill="#40444a")
        ic.path(f"M{lx - 9} {sy - 10.5}H{lx + 9}", stroke="#fff", sw=1.2, op=0.9, extra=' stroke-linecap="round"')
    # gloss across the lid
    ic.path(rrect_top(X + 3, Y + 3, W - 6, 22, R - 3), fill=ic.lin([(0, "#fff", 0.55), (1, "#fff", 0)], 0, Y + 3, 0, Y + 25))
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
