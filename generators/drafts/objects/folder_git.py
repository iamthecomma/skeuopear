"""Git folder (folder-git, a repository): three different objects.
a  Versioned folder — the approved manila folder filled with index dividers whose coloured tabs step along, one per version.
b  Railway points — a track splitting into two on a ballast bed, the switch stand with its red-and-white target beside it.
c  Bonsai — a little juniper in a glazed pot, its trunk forking into branches, each ending in a pad of foliage.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, f, shade
from .shapes import ellipse
from . import folder, kit2

TITLES = {"a": "Versioned folder", "b": "Railway points", "c": "Bonsai"}


def a() -> str:
    ic = Icon()
    tabs = ("#2a62c8", "#2e9a48", "#e0a82a", "#c8402a")
    def sheets(ic):
        for k, col in enumerate(tabs):
            x0 = 32 + k * 2
            y0 = 60 + k * 6
            tx = 108 + k * 30
            ic.solid(f"M{x0} {y0 + 18}H{tx}V{y0 + 4}Q{tx} {y0} {tx + 4} {y0}H{tx + 24}Q{tx + 28} {y0} {tx + 28} {y0 + 4}V{y0 + 18}H{x0 + 188}V{y0 + 120}H{x0}Z",
                     ic.lin([(0, "#fbf6e6"), (1, "#e0d6bc")], 0, y0, 0, y0 + 100), "#7a6a48", 1)
            ic.path(rrect(tx + 2, y0 + 2, 24, 15, 2), fill=ic.lin([(0, shade(col, 0.3)), (1, shade(col, -0.25))], 0, y0 + 2, 0, y0 + 17))
            ic.path(rrect(tx + 7, y0 + 7.5, 14, 3.4, 1.7), fill="#ffffff", op=0.85)
    folder.manila_into(ic, False, sheets=sheets)
    return ic.svg()


def rail_pair(ic, pts_l, pts_r, sw=5):
    for d in (pts_l, pts_r):                  # a steel rail is a rod: kit2.rod (core >= 4, rims >= 1.5, light stripe up-left)
        kit2.rod(ic, d, core=sw, rim=1.5, dark="#1a1c1f", body="#8a9098", light="#f2f4f6")


def b() -> str:
    ic = Icon()
    ic.contact(128, 232, 116, 6, 0.5)
    # ballast bed: grey gravel wedge in perspective
    ic.solid("M70 236L106 70H150L232 104Q248 112 246 130L240 160Q236 176 226 188L196 236Z", ic.lin([(0, "#9a948a"), (1, "#5a564e")], 0, 70, 0, 236), "#2a2824", 1.3)
    bed = [(70, 236), (106, 70), (150, 70), (232, 104), (246, 130), (240, 160), (226, 188), (196, 236)]
    def inside(x, y):
        c = False
        for (x0, y0), (x1, y1) in zip(bed, bed[1:] + bed[:1]):
            if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
                c = not c
        return c
    for k in range(40):
        x = 90 + (k * 37) % 150; y = 100 + (k * 53) % 130
        if not inside(x - 4, y) or not inside(x + 4, y):
            continue
        ic.path(circle(x, y, 1.6 + (k % 3) * 0.5), fill=("#b8b2a6", "#6a665e", "#8a847a")[k % 3])
    # sleepers (ties), wider at the front, under both tracks
    for k in range(9):
        t = k / 8
        y = 222 - t * 146
        half = 52 - t * 30
        cx = 132 - t * 2
        ic.solid(rrect(cx - half, y - 5 + t * 2, half * 2, 10 - t * 5, 2), ic.lin([(0, "#8a5a2a"), (1, "#4a2a0e")], 0, y - 5, 0, y + 5),
                 "#1f0e04", 1)
    for k in range(5):
        t = k / 4
        x = 168 + t * 52; y = 166 - t * 46
        with ic.group(transform=f"rotate(-26 {f(x)} {f(y)})"):
            ic.solid(rrect(x - 24 + t * 6, y - 4, 48 - t * 12, 8 - t * 2, 2), ic.lin([(0, "#8a5a2a"), (1, "#4a2a0e")], 0, y - 4, 0, y + 4), "#1f0e04", 1)
    # straight track and the diverging track
    rail_pair(ic, "M96 230L118 74", "M168 230L146 74")
    rail_pair(ic, "M96 230C110 190 150 150 226 112", "M168 230C180 200 200 176 236 152", sw=4.6)
    # switch stand with its target disc
    ic.solid(rrect(28, 152, 12, 62, 2), ic.lin([(0, "#3a3d42"), (0.5, "#9aa0a8"), (1, "#1a1c1f")], 28, 0, 40, 0), "#000", 1)
    ic.solid(rrect(18, 208, 32, 12, 2), ic.lin([(0, "#5a5f66"), (1, "#1a1c1f")], 0, 208, 0, 220), "#000", 1.1)
    ic.solid(circle(34, 132, 24), "#f6f4ee", "#141517", 1.4)
    ic.path(circle(34, 132, 16), fill="#d81e14")
    ic.path(circle(34, 132, 8), fill="#f6f4ee")
    kit2.rod(ic, "M60 196L96 206", core=4, rim=1.5, dark="#1a1c1f", body="#9aa0a8", light="#f2f4f6")
    return ic.svg()


def pad(ic, cx, cy, w, h):
    """A foliage pad: a flat cloud of overlapping tufts, rims first then fills, light on top."""
    tufts = [(cx - w * 0.36, cy + h * 0.1, h * 0.5), (cx - w * 0.1, cy - h * 0.12, h * 0.6), (cx + w * 0.2, cy - h * 0.05, h * 0.55),
             (cx + w * 0.4, cy + h * 0.15, h * 0.45), (cx, cy + h * 0.2, h * 0.5)]
    g = ic.lin([(0, "#8ad05a"), (0.5, "#3a8a2a"), (1, "#1a4a12")], 0, cy - h, 0, cy + h)
    for x, y, r in tufts:
        ic.path(ellipse(x, y, r * 1.3, r), fill="#0e2a06", stroke="#0e2a06", sw=2.4)
    for x, y, r in tufts:
        ic.path(ellipse(x, y, r * 1.3, r), fill=g)
    for x, y, r in tufts[:4]:
        ic.path(f"M{f(x - r)} {f(y - r * 0.2)}Q{f(x)} {f(y - r * 1.05)} {f(x + r * 0.9)} {f(y - r * 0.4)}", stroke="#c0f090", sw=1.4, op=0.7,
                extra=' stroke-linecap="round"')


def c() -> str:
    ic = Icon()
    ic.contact(128, 230, 96, 7, 0.6)
    # trunk: a designed tapering shape forking into three branches
    bark = ic.lin([(0, "#a8784a"), (0.5, "#6a4220"), (1, "#3a200a")], 100, 0, 160, 0)
    trunk = ("M112 184C108 160 120 146 118 126C116 110 96 104 74 96L78 88C100 94 116 98 124 108C126 96 120 80 130 64L138 68"
             "C132 84 134 98 132 112C142 104 160 100 184 92L188 100C164 108 144 116 136 132C134 150 146 164 144 184Z")
    ic.solid(trunk, bark, "#1f0e04", 1.4)
    ic.path("M120 180C116 160 126 146 124 128", stroke="#d8a878", sw=1.4, op=0.6)
    # foliage pads at the branch ends
    pad(ic, 70, 90, 70, 24)
    pad(ic, 136, 58, 76, 28)
    pad(ic, 190, 94, 66, 22)
    # soil and moss in the pot
    ic.path(ellipse(128, 186, 80, 8), fill="#3a2a14")
    ic.path(ellipse(128, 185, 70, 5), fill="#4a7a2a")
    # glazed pot: a shallow rectangle with a lip and two feet
    glaze = ic.lin([(0, "#5a8ac8"), (0.45, "#1e4a8a"), (1, "#0e2448")], 0, 184, 0, 220)
    ic.solid("M36 184H220L210 216H46Z", glaze, "#061020", 1.4)
    ic.solid(rrect(30, 178, 196, 10, 3), ic.lin([(0, "#8ab0e0"), (1, "#1e4a8a")], 0, 178, 0, 188), "#061020", 1.2)
    ic.path("M36 179.6H220", stroke="#d8e8ff", sw=1.2, op=0.8)
    for x in (58, 186):
        ic.solid(rrect(x, 214, 14, 10, 2), glaze, "#061020", 1)
    ic.path("M50 192L56 210", stroke="#a8c8f0", sw=2, op=0.5, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
