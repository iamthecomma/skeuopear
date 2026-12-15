"""Recent files (KDE Places › Recent Files, document-open-recent): three different objects.
a  Folder and pocket watch — the approved manila folder, a gold pocket watch lying against its front: papers, and when.
b  Paper spike — a desk spike on a walnut foot, the latest slips pushed down onto it, the newest one on top.
c  Date stamper — a rubber date stamp with its turning bands, standing on a sheet it has just stamped in red.
"""
from __future__ import annotations
from . import kit2
from .kit import Icon, rrect, circle, ring, polar, poly, f, shade, mix
from .shapes import ellipse
from . import folder

TITLES = {"a": "Folder and pocket watch", "b": "Paper spike", "c": "Date stamper"}

GOLD = [(0, "#fff3c4"), (0.35, "#e2b54e"), (0.7, "#a87418"), (1, "#5e3c06")]


def watch(ic, cx, cy, r, hands=(-60, 30)):
    """A gold pocket watch seen from the front: bow and crown on top, white enamel dial, twelve ticks, two hands."""
    # bow (the ring) and crown
    ic.solid(ring(cx, cy - r - 13, 9, 5.2), ic.lin(GOLD, cx - 9, cy - r - 22, cx + 9, cy - r - 4), "#3b2604", 1,
             extra=' fill-rule="evenodd"')
    ic.solid(rrect(cx - 6.5, cy - r - 7, 13, 10, 2.5), ic.lin(GOLD, cx - 6.5, 0, cx + 6.5, 0), "#3b2604", 1)
    for k in range(4):
        ic.path(f"M{f(cx - 4.5 + k * 3)} {f(cy - r - 5.5)}V{f(cy - r + 1.5)}", stroke="#7a5310", sw=0.8)
    # case
    ic.path(circle(cx + 2.5, cy + 4, r + 1), fill="#000", op=0.3)
    ic.solid(circle(cx, cy, r), ic.lin(GOLD, cx - r, cy - r, cx + r, cy + r), "#3b2604", 1.4)
    kit2.crescent(ic, cx, cy, r - 1.2, 3.4, 150, 300, "#fff6d2", 0.65)     # the bezel's light: filled, not a 1.1 ring (Q2)
    # dial
    rd = r * 0.8
    ic.solid(circle(cx, cy, rd), ic.rad([(0, "#ffffff"), (0.75, "#f4efe2"), (1, "#d9d0bb")], cx - rd * 0.3, cy - rd * 0.35, rd * 1.3),
             "#6d5a2e", 0.8)
    for k in range(12):
        a0 = k * 30 - 90
        x0, y0 = polar(cx, cy, rd - 2.5, a0)
        x1, y1 = polar(cx, cy, rd - (8 if k % 3 == 0 else 5.5), a0)
        ic.path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#2a2620", sw=2.2 if k % 3 == 0 else 1.2, extra=' stroke-linecap="round"')
    # hands: filled, tapered (designed shapes, not strokes)
    for ang, ln, w in ((hands[0], rd * 0.52, 3.2), (hands[1], rd * 0.78, 2.4)):
        tx, ty = polar(cx, cy, ln, ang)
        lx, ly = polar(cx, cy, w, ang + 90)
        rx, ry = polar(cx, cy, w, ang - 90)
        bx, by = polar(cx, cy, -w * 1.6, ang)
        ic.path(poly([(tx, ty), (lx, ly), (bx, by), (rx, ry)]), fill="#1d2a44")
    ic.path(circle(cx, cy, 3), fill=ic.lin(GOLD, cx - 3, cy - 3, cx + 3, cy + 3), stroke="#3b2604", sw=0.7)
    # crystal reflection
    ic.path(f"M{f(cx - rd * 0.78)} {f(cy - rd * 0.12)}A{f(rd * 0.8)} {f(rd * 0.8)} 0 0 1 {f(cx - rd * 0.1)} {f(cy - rd * 0.79)}"
            f"A{f(rd * 0.95)} {f(rd * 0.95)} 0 0 0 {f(cx - rd * 0.78)} {f(cy - rd * 0.12)}Z", fill="#fff", op=0.5)


def a() -> str:
    ic = Icon()
    folder.manila_into(ic, False, front_extra=lambda ic, pts: watch(ic, 176, 162, 34))
    return ic.svg()


def slip(ic, cx, cy, w, h, tone, rot, lines=4, hole=True, rim="#6f6650", dx=0):
    """A small paper slip lying flat, rotated about its centre; the spike's hole in the middle."""
    px = cx + dx          # the paper may sit a little off the spike (the hole stays on it)
    with ic.group(transform=f"rotate({f(rot)} {f(cx)} {f(cy)})"):
        ic.path(rrect(px - w / 2 + 1.5, cy - h / 2 + 2, w, h, 1.5), fill="#000", op=0.18)
        ic.solid(rrect(px - w / 2, cy - h / 2, w, h, 1.5), ic.lin([(0, shade(tone, 0.5)), (1, shade(tone, -0.08))], 0, cy - h / 2, 0, cy + h / 2),
                 rim, 0.6)
        ink = shade(tone, -0.55)
        for i in range(lines):
            ww = (w - 20) * (0.55 if i % 3 == 2 else 0.9)
            ic.path(rrect(px - w / 2 + 10, cy - h / 2 + 8 + i * 6.5, ww, 2.2, 1.1), fill=ink)
        if hole:
            ic.path(ellipse(cx, cy, 3.4, 1.6), fill="#2a2620")


def b() -> str:
    ic = Icon()
    ic.contact(128, 222, 96, 9, 0.55)
    # walnut foot: a turned disc seen slightly from above
    ic.path(ellipse(128, 206, 88, 15), fill="#1f1006")
    ic.path(f"M41 196V206A87 14 0 0 0 215 206V196Z", fill=ic.lin([(0, "#3e2310"), (0.3, "#8a5a32"), (0.6, "#6a4022"), (1, "#2c170a")], 41, 0, 215, 0))
    ic.path(ellipse(128, 196, 87, 14), fill=ic.lin([(0, "#b47a48"), (1, "#7a4a26")], 0, 182, 0, 210), stroke="#1f1006", sw=1.4)
    for k, rr in enumerate((76, 62, 48)):
        ic.path(ellipse(128, 196, rr, rr * 14 / 87), fill="none", stroke=mix("#4a2a12", "#9a6538", 0.35), sw=0.9)
    ic.path("M60 189.5A78 11 0 0 1 196 189.5", stroke="#ffd9ae", sw=2.4, op=0.4)
    # the spike behind the slips (whole length), then the slips, then the part above the top slip
    steel = ic.lin([(0, "#5d636a"), (0.35, "#f4f6f8"), (0.6, "#b4bac1"), (1, "#3f444a")], 124, 0, 132, 0)
    spike = "M124.2 196V60L128 34L131.8 60V196Z"
    ic.path(ellipse(128, 196, 9, 3.2), fill="#2c2f33")
    slips = ((128, 178, 150, 70, "#f7f4ec", 0), (130, 164, 138, 66, "#e2edf7", 0), (126, 150, 146, 62, "#fbe7a8", 0),
             (128, 136, 132, 60, "#ffffff", 0))     # straight (Q5); the newest one below is clearly turned
    top_y = 136
    ic.path(spike, fill=steel, stroke="#1b1d20", sw=1)
    for (cx, cy, w, h, tone, rot), dx in zip(slips, (6, -8, 8, -6)):
        slip(ic, cx, cy, w, h, tone, rot, lines=5 if h > 64 else 4, dx=dx)
    # the newest slip: a red-ruled receipt on top, tilted
    with ic.group(transform="rotate(-17 128 118)"):
        ic.path(rrect(84 + 1.5, 86 + 2, 88, 64, 1.5), fill="#000", op=0.2)
        ic.solid(rrect(84, 86, 88, 64, 1.5), ic.lin([(0, "#ffffff"), (1, "#f1eee6")], 0, 86, 0, 150), "#6f6650", 0.6)
        ic.path("M84 96.5H172", stroke="#d8443a", sw=1.6)
        for i in range(5):
            ic.path(rrect(92, 103 + i * 7.5, 58 if i % 2 else 70, 2.2, 1.1), fill="#3a3a44")
        ic.path(ellipse(128, 118, 3.4, 1.6), fill="#2a2620")
    top = "M124.9 118V60L128 34L131.1 60V118Z"
    ic.path(top, fill=steel, stroke="#1b1d20", sw=1)
    kit2.level_line(ic, 126, 52, 126, 112, "#fff", 1.0, op=0.7)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 222, 108, 8, 0.5)
    # the sheet lying on the desk (seen in perspective), stamped in red
    sheet = poly([(30, 150), (226, 150), (244, 214), (12, 214)])
    ic.path(poly([(32, 153), (228, 153), (246, 217), (14, 217)]), fill="#000", op=0.25)
    ic.solid(sheet, ic.lin([(0, "#f3f0e8"), (1, "#ffffff")], 0, 150, 0, 214), "#6f6650", 0.9)
    for i in range(4):
        y = 160 + i * 13
        k = (y - 150) / 64
        ic.path(f"M{f(30 - 18 * k + 14)} {f(y)}H{f(118 - 10 * k)}", stroke="#8a8a94", sw=1.8)
    # the red impression: a rectangle frame with date bands
    red = "#c8352b"
    ic.path(poly([(140, 176), (214, 176), (219, 204), (136, 204)]), fill="none", stroke=red, sw=2.4)
    for k, (x0, w) in enumerate(((146, 14), (166, 22), (194, 16))):
        ic.path(poly([(x0, 184), (x0 + w, 184), (x0 + w + 0.6, 195), (x0 - 0.6, 195)]), fill=mix(red, "#ffffff", 0.85))
    # the stamp standing on the left half of the sheet: rubber foot, steel frame with bands, wooden knob
    X = 58
    ic.path(ellipse(X + 34, 186, 46, 7), fill="#000", op=0.35)
    ic.solid(rrect(X - 6, 170, 80, 16, 3), ic.lin([(0, "#4a4d52"), (1, "#16171a")], 0, 170, 0, 186), "#0a0b0c", 1.2)
    ic.path(rrect(X - 4, 182, 76, 5, 2), fill="#7a1810")
    # steel side frame (two uprights) and the band drum between them
    for sx in (X - 2, X + 62):
        ic.solid(poly([(sx, 170), (sx + 8, 170), (sx + 8, 104), (sx + 4, 98), (sx, 104)]),
                 ic.lin([(0, "#e8ebee"), (0.5, "#a3a9b0"), (1, "#5a6067")], sx, 0, sx + 8, 0), "#1d1f22", 1)
    ic.solid(rrect(X + 6, 118, 56, 46, 4), ic.lin([(0, "#2a2c30"), (0.5, "#4a4d53"), (1, "#151619")], 0, 118, 0, 164), "#0a0b0c", 1.2)
    # turning bands: rows of small raised blocks (repetition), a thumbwheel rim on each band
    for i in range(6):
        bx = X + 9 + i * 9
        ic.path(rrect(bx, 120, 7, 42, 2), fill=ic.lin([(0, "#30333a"), (0.5, "#6b707a"), (1, "#22242a")], 0, 120, 0, 162))
        for j in range(5):
            ic.path(rrect(bx + 1.4, 124 + j * 7.6, 4.2, 4.6, 1), fill=mix("#d7dbe0", "#4a4d53", 0.55 + 0.1 * (j == 2)))
        ic.path(f"M{f(bx + 1)} 121.5H{f(bx + 6)}", stroke="#9aa0a8", sw=0.8)
    # neck and the wooden knob
    ic.solid(rrect(X + 22, 82, 24, 22, 3), ic.lin([(0, "#d9dde2"), (0.5, "#9aa1a9"), (1, "#4e545b")], X + 22, 0, X + 46, 0), "#1d1f22", 1)
    ic.solid(rrect(X + 10, 98, 48, 8, 3), ic.lin([(0, "#c7ccd2"), (1, "#5a6067")], 0, 98, 0, 106), "#1d1f22", 1)
    knob = f"M{X + 34} 30C{X + 58} 30 {X + 62} 48 {X + 54} 64C{X + 50} 72 {X + 46} 78 {X + 46} 86H{X + 22}C{X + 22} 78 {X + 18} 72 {X + 14} 64C{X + 6} 48 {X + 10} 30 {X + 34} 30Z"
    ic.solid(knob, ic.lin([(0, "#e2a464"), (0.4, "#a8622c"), (1, "#4e2408")], X + 8, 0, X + 60, 0), "#2a1204", 1.4)
    ic.path(f"M{X + 20} 44C{X + 24} 36 {X + 32} 34 {X + 40} 36", stroke="#ffe2bd", sw=2.4, op=0.7, extra=' stroke-linecap="round"')
    for k in range(3):
        ic.path(f"M{X + 24 + k * 6} 52C{X + 26 + k * 6} 62 {X + 26 + k * 6} 72 {X + 28 + k * 5} 82", stroke=mix("#5a2a0a", "#a8622c", 0.45), sw=0.9)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
