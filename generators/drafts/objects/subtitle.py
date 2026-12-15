"""Subtitles (SRT, VTT, SSA …): three different objects.
a  Printed page — a subtitle script: numbered cues, each with its timecode and one or two lines; the type on a gold band.
b  Film strip — three frames of film, each with a yellow subtitle under the picture, the type on a strip of masking tape.
c  Intertitle card — a silent-film title card: black with an ornate white double border, the type as its title.
"""
from __future__ import annotations
from .kit import Icon, rrect, poly, circle, f, shade, mix
from . import doc as D
from . import letters as L

TITLES = {"a": "Printed script", "b": "Film strip", "c": "Intertitle card"}
GOLD = "#b8881a"
LABEL = "SRT"


def timecode(ic: Icon, x, y, ink):
    # 00:01:23 --> 00:01:25 drawn as digit blocks with colon dots and an arrow
    xx = x
    for grp in range(2):
        for k in range(3):
            ic.path(rrect(xx, y, 8, 3.4, 1.2), fill=ink)
            xx += 9
            if k < 2:
                ic.path(f"M{xx} {y}h1.8v1.4h-1.8ZM{xx} {y + 2}h1.8v1.4h-1.8Z", fill=ink)
                xx += 3.6
        if grp == 0:
            ic.path(f"M{xx + 2} {y + 1.7}H{xx + 9}M{xx + 6} {y - 0.6}L{xx + 9} {y + 1.7}L{xx + 6} {y + 4}", stroke="#8a8a94", sw=1.1)
            xx += 13


def a() -> str:
    """IC2 (2026-11-25, "improve detail and edges"): the page now shows what a subtitle file is for — a film still with its
    subtitle on it — above two timed cues (cue number, timecode, text), so it reads at 32 px."""
    ic = Icon()
    box = D.sheet(ic)
    # the film still: a dusk scene in a dark frame, two lines of subtitle on it
    ic.solid(rrect(58, 30, 104, 70, 3), "#16181c", "#0a0b0d", 1.0)
    ic.path(rrect(62, 34, 96, 62, 1.5), fill=ic.lin([(0, "#2a3a6a"), (0.55, "#c8603a"), (1, "#f2b04a")], 0, 34, 0, 96))
    ic.path(circle(132, 80, 10), fill="#ffe9a8")
    ic.path("M62 84L84 70L100 80L120 66L158 88V96H62Z", fill="#2a2030")
    ic.path(rrect(78, 84, 64, 4.4, 2.2), fill="#ffffff")
    ic.path(rrect(90, 90.6, 40, 4.4, 2.2), fill="#ffffff")
    # two cues: number, timecode, text
    for c in range(2):
        y = 112 + c * 38
        ic.add(L.paths(str(c + 1), 64, y + 3, 10, GOLD))
        timecode(ic, 72, y + 1, "#6a6a74")
        ic.path(rrect(60, y + 12, 128 - c * 26, 3.2, 1.6), fill="#2a2a33")
        ic.path(rrect(60, y + 20, 86 + c * 20, 3.2, 1.6), fill="#2a2a33")
    D.foot_label(ic, LABEL, GOLD, box)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 236, 70, 7, 0.5)
    with ic.group(transform="rotate(-16 128 128)"):   # XI2: clearly tilted (Q5), was -10
        ic.solid("M66 8H190V246H66Z", ic.lin([(0, "#2a2620"), (0.5, "#4a4236"), (1, "#1e1a14")], 66, 0, 190, 0), "#000", 1.2)
        for k in range(17):
            y = 12 + k * 14
            for x in (71, 177):
                ic.path(rrect(x, y, 8, 7, 1.6), fill="#e8e2d0")
        for k in range(3):
            y = 16 + k * 76
            sky = ic.lin([(0, "#e8a86a"), (1, "#f8e0b0")], 0, y, 0, y + 66)
            ic.path(f"M86 {y}H170V{y + 66}H86Z", fill=sky)
            ic.path(f"M86 {y + 50}C104 {y + 38} 120 {y + 42} 134 {y + 48}C148 {y + 40} 160 {y + 42} 170 {y + 46}V{y + 66}H86Z", fill="#4a3a2a")
            ic.path(circle(150, y + 26, 8), fill="#fff2c8")
            ic.path(rrect(98, y + 52, 60, 4, 2), fill="#f8e04a")
            ic.path(rrect(108, y + 59, 40, 4, 2), fill="#f8e04a")
            ic.path(f"M86 {y}H170V{y + 66}H86Z", fill="none", stroke="#000", sw=2.4, op=0.55)   # XI2: ≥ 2.4 (Q4)
    # masking tape across the strip
    with ic.group(transform="rotate(17 128 128)"):   # XI2: was 14
        ic.solid("M74 112L182 108L184 140L72 144Z", ic.lin([(0, "#f4e6b8", 0.95), (1, "#dcc88a", 0.95)], 0, 108, 0, 144), "#8a7a4a", 0.6)
        ic.add(L.label(LABEL, 128, 126, 16, "#2a2a33", 90))
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 220, 112, 8, 0.6)
    ic.solid(rrect(12, 40, 232, 176, 4), ic.rad([(0, "#2e2c2a"), (1, "#0c0b0a")], 128, 110, 150), "#000", 1.2)
    w = "#f4efe2"
    ic.path(rrect(24, 52, 208, 152, 2), fill="none", stroke=w, sw=2.4)
    ic.path(rrect(31, 59, 194, 138, 1), fill="none", stroke=w, sw=1)
    # corner flourishes: a leaf on each corner
    for (x, y, sx, sy) in ((31, 59, 1, 1), (225, 59, -1, 1), (31, 197, 1, -1), (225, 197, -1, -1)):
        ic.path(f"M{x} {y}C{x + 18 * sx} {y + 2 * sy} {x + 22 * sx} {y + 14 * sy} {x + 8 * sx} {y + 18 * sy}"
                f"C{x + 12 * sx} {y + 8 * sy} {x + 6 * sx} {y + 4 * sy} {x} {y}Z", fill=w)
    ic.add(L.label(LABEL, 128, 104, 30, w, 140))
    ic.path("M92 128H164", stroke=w, sw=1.2)
    ic.path(circle(128, 128, 2.6), fill=w)
    for i, ww in enumerate((120, 96)):
        ic.path(rrect(128 - ww / 2, 146 + i * 14, ww, 4.2, 2.1), fill=w)
    # film grain: a few light specks and a scratch
    for (x, y) in ((60, 80), (196, 170), (170, 70), (80, 182), (210, 110)):
        ic.path(circle(x, y, 1), fill=w, op=0.5)
    ic.path("M152 44L146 212", stroke=w, sw=0.6, op=0.35)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
