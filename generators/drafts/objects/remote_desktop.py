"""Remote desktop: three different objects.
a  Portable TV — a tomato-red 1970s set with rabbit-ear antennas, showing a desktop received from somewhere else.
b  Telescope — a navy-and-brass refractor on a wooden tripod: looking at something far away, close up.
c  Satellite dish — a white dish on a pole aimed at the sky, its feed arm and receiver at the focus.
Round AC IC3 (2026-11-25): a's antennas are kit2 rods in two telescoping sections (the right one was "glitchy");
b and c lost the thin highlight lines along their slanted tubes and arms ("rough edges", Q1/Q3).
"""
from __future__ import annotations
from .kit import Icon, rrect, rrect_top, inset, circle, polar, poly, f, shade, mix
from . import kit2

TITLES = {"a": "Portable TV", "b": "Telescope", "c": "Satellite dish"}


def a() -> str:
    ic = Icon()
    ic.contact(128, 222, 100, 9, 0.55)
    # rabbit ears: two telescopic rods from a little base, ball tips
    for tip in ((64, 22), (196, 14)):
        mx, my = 128 + (tip[0] - 128) * 0.55, 66 + (tip[1] - 66) * 0.55
        kit2.rod(ic, f"M{f(mx)} {f(my)}L{tip[0]} {tip[1]}", core=4, rim=1.5, body="#b4bac1", light="#ffffff")
        kit2.rod(ic, f"M128 66L{f(mx)} {f(my)}", core=5.6, rim=1.6, body="#9aa1a8", light="#f4f6f8", cap="butt")
        ic.solid(circle(tip[0], tip[1], 5.6), ic.rad([(0, "#ffffff"), (1, "#5f666e")], tip[0] - 1.6, tip[1] - 1.6, 6.6), "#1d1f22", 1.1)
    ic.solid("M108 70C108 58 116 52 128 52C140 52 148 58 148 70Z", ic.lin([(0, "#55595f"), (1, "#151618")], 0, 52, 0, 70), "#000", 1.1)
    # cabinet: rounded plastic box, feet
    X, Y, W, H = 26, 66, 204, 148
    for fx in (X + 20, X + W - 40):
        ic.solid(rrect(fx, Y + H - 6, 20, 14, 3), "#1d1f22", "#000", 1)
    ic.solid(rrect(X, Y, W, H, 24), ic.lin([(0, "#f07a5e"), (0.45, "#d3462c"), (1, "#8a2414")], 0, Y, 0, Y + H), "#360d06", 1.5)
    ic.path(rrect_top(X + 6, Y + 4, W - 12, 26, 20), fill=ic.lin([(0, "#fff", 0.4), (1, "#fff", 0)], 0, Y + 4, 0, Y + 30))
    # control strip: speaker slots and two knobs
    for i in range(7):
        ic.path(rrect(186, Y + 22 + i * 7, 26, 3.2, 1.6), fill=mix("#4a1208", "#d3462c", 0.8))
    for ky in (Y + 86, Y + 116):
        ic.solid(circle(199, ky, 10), ic.lin([(0, "#fbfcfd"), (1, "#6c737b")], 0, ky - 10, 0, ky + 10), "#1d1f22", 1.1)
        ic.path(f"M199 {ky - 8}V{ky - 3}", stroke="#2a2d31", sw=1.6, extra=' stroke-linecap="round"')
    # screen: deep bezel, rounded tube, a desktop on it
    sx, sy, sw_, sh, sr = 42, 84, 132, 112, 18
    ic.path(rrect(sx - 8, sy - 8, sw_ + 16, sh + 16, sr + 8), fill=ic.lin([(0, "#2a2d31"), (1, "#5a5f66")], 0, sy - 6, 0, sy + sh + 6))
    scr = rrect(sx, sy, sw_, sh, sr)
    ic.path(scr, fill=ic.rad([(0, "#7fb6ec"), (0.6, "#3a78c2"), (1, "#173a6a")], sx + 50, sy + 40, 100, sy=0.85))
    ic.path(rrect(sx + 10, sy + 8, sw_ - 20, 6, 2), fill="#fff", op=0.75)                      # menu bar
    ic.solid(rrect(sx + 26, sy + 26, 68, 50, 3), "#f4f5f7", "#0d1f38", 0.8)                     # a window
    ic.path(rrect(sx + 26, sy + 26, 68, 9, 3), fill=ic.lin([(0, "#e8eaed"), (1, "#b9bec5")], 0, sy + 26, 0, sy + 35))
    for k, col in enumerate(("#ef5b4c", "#f2b33d", "#5cc05a")):
        ic.path(circle(sx + 32 + k * 6.4, sy + 30.5, 2.1), fill=col)
    for i, w_ in enumerate((46, 36, 52)):
        ic.path(rrect(sx + 32, sy + 42 + i * 8, w_, 3, 1), fill=mix("#6b7380", "#f4f5f7", 0.8))
    for k in range(5):                                                                          # dock
        ic.path(rrect(sx + 30 + k * 15, sy + 90, 11, 11, 2.5), fill=("#f2b33d", "#5cc05a", "#ef5b4c", "#e8eaed", "#8f6ad8")[k])
    ic.path(f"M{sx} {sy + 52}V{sy + sr}A{sr} {sr} 0 0 1 {sx + sr} {sy}H{sx + sw_ - sr}A{sr} {sr} 0 0 1 {sx + sw_} {sy + sr}V{sy + 34}"
            f"C{sx + 90} {sy + 24} {sx + 40} {sy + 30} {sx} {sy + 52}Z", fill=ic.lin([(0, "#fff", 0.32), (1, "#fff", 0.04)], 0, sy, 0, sy + 50))
    ic.path(scr, stroke="#000", sw=1.3, op=0.7)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 220, 92, 9, 0.55)
    # wooden tripod: three tapered legs splayed from the head, a brass spreader between them
    hx, hy = 128, 150
    for fx, fy, w0, w1 in ((52, 216, 5, 4), (204, 216, 5, 4), (134, 222, 5.5, 4.5)):
        ux, uy = fx - hx, fy - hy
        L = (ux * ux + uy * uy) ** 0.5
        nx, ny = -uy / L, ux / L
        leg = poly([(hx + nx * w0, hy + ny * w0), (fx + nx * w1, fy + ny * w1), (fx - nx * w1, fy - ny * w1), (hx - nx * w0, hy - ny * w0)])
        ic.solid(leg, ic.lin([(0, "#c58a52"), (0.5, "#8a5228"), (1, "#4a2810")], hx + nx * w0, hy + ny * w0, hx - nx * w0, hy - ny * w0), "#1f1006", 1.1)
        ic.solid(rrect(fx - 4, fy - 6, 8, 8, 2), ic.lin([(0, "#fff0bd"), (1, "#7a5313")], 0, fy - 6, 0, fy + 2), "#3b2606", 0.8)
    kit2.rod(ic, "M84 192L172 192", core=4, rim=1.5, dark="#3b2606", body="#d6a54a", light="#fff0bd")
    ic.solid(rrect(114, 136, 28, 20, 5), ic.lin([(0, "#fff0bd"), (0.5, "#d6a54a"), (1, "#6e4a10")], 0, 136, 0, 156), "#3b2606", 1.1)
    ic.solid(rrect(122, 122, 12, 18, 3), ic.lin([(0, "#fff0bd"), (0.5, "#d6a54a"), (1, "#6e4a10")], 122, 0, 134, 0), "#3b2606", 1)
    # the telescope, built along x and tilted up to the right
    brass = ic.lin([(0, "#fff3c4"), (0.4, "#dcae52"), (1, "#6e4a10")], 0, -20, 0, 20)
    with ic.group(transform="translate(126 116) rotate(-27)"):
        # eyepiece and focuser at the low end
        ic.solid(rrect(-118, -7, 22, 14, 3), ic.lin([(0, "#5a5d63"), (0.35, "#1c1d20"), (1, "#050506")], 0, -7, 0, 7), "#000", 1)
        ic.solid(rrect(-98, -10, 26, 20, 2.5), brass, "#3b2606", 1)
        ic.solid(circle(-85, 15, 5.4), ic.rad([(0, "#fff3c4"), (1, "#6e4a10")], -86.5, 13.5, 6.4), "#3b2606", 0.9)
        # main tube: navy enamel
        ic.solid(rrect(-74, -15, 134, 30, 3), ic.lin([(0, "#6f95cf"), (0.3, "#2c5394"), (0.75, "#1a3462"), (1, "#0b1a36")], 0, -15, 0, 15), "#050c1c", 1.2)
        # finder scope riding on top
        for bx in (-36, 2):
            ic.solid(rrect(bx, -26, 6, 12, 1.5), brass, "#3b2606", 0.7)
        ic.solid(rrect(-48, -32, 64, 11, 5.5), ic.lin([(0, "#6f95cf"), (0.4, "#2c5394"), (1, "#0b1a36")], 0, -32, 0, -21), "#050c1c", 0.9)
        ic.solid(rrect(14, -33, 7, 13, 2), brass, "#3b2606", 0.7)
        # dew shield at the far end, wider, and the objective glass looking out
        ic.solid(rrect(56, -19, 54, 38, 3.5), ic.lin([(0, "#6f95cf"), (0.3, "#2c5394"), (0.75, "#1a3462"), (1, "#0b1a36")], 0, -19, 0, 19), "#050c1c", 1.2)
        for rx_, w_ in ((-76, 6), (-6, 20), (52, 7), (106, 7)):
            hh = 19.6 if rx_ > 50 else 15.6
            ic.solid(rrect(rx_, -hh, w_, hh * 2, 1.6), brass, "#3b2606", 0.9)
        ic.solid("M113 -18A6 18 0 0 1 113 18A6 18 0 0 1 113 -18Z", ic.lin([(0, "#bfe6ff"), (0.5, "#3f8fd8"), (1, "#123a6a")], 0, -18, 0, 18), "#050c1c", 1)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(118, 222, 76, 8, 0.6)
    # pole and its base
    ic.solid(rrect(80, 206, 76, 14, 4), ic.lin([(0, "#8d949c"), (1, "#3f444a")], 0, 206, 0, 220), "#1d1f22", 1.1)
    ic.solid(rrect(110, 128, 16, 82, 3), ic.lin([(0, "#e9ecef"), (0.4, "#b9bfc6"), (1, "#5f666e")], 110, 0, 126, 0), "#1d1f22", 1.1)
    ic.solid(rrect(102, 120, 32, 18, 4), ic.lin([(0, "#cfd4da"), (1, "#5f666e")], 0, 120, 0, 138), "#1d1f22", 1)
    # the dish: an ellipse turned to face up-right; the back rim shows as a crescent
    with ic.group(transform="rotate(-34 112 104)"):
        ic.solid("M30 104A82 40 0 1 0 194 104A82 40 0 1 0 30 104Z", ic.lin([(0, "#d5dade"), (1, "#7d848c")], 0, 64, 0, 144), "#1d1f22", 1.4)
        # the bowl's inside: a concave face (light low, shade high)
        ic.path("M34 102A78 36 0 1 0 190 102A78 36 0 1 0 34 102Z",
                fill=ic.rad([(0, "#ffffff"), (0.5, "#f1f3f5"), (0.85, "#cdd3d9"), (1, "#9aa2ab")], 116, 112, 82, sy=0.48))
        # feed arms and the receiver at the focus
        for sx in (56, 168):
            kit2.rod(ic, f"M{sx} 104L112 40", core=4, rim=1.5, body="#c3c8ce", light="#ffffff")
        kit2.rod(ic, "M112 136L112 34", core=5, rim=1.6, body="#c3c8ce", light="#ffffff", cap="butt")
        ic.solid(rrect(102, 22, 20, 22, 4), ic.lin([(0, "#ff9a5c"), (0.5, "#e8602a"), (1, "#8a2e0a")], 102, 0, 122, 0), "#3a1404", 1.1)
        ic.path(rrect(100, 40, 24, 6, 2), fill="#2a2d31")
        ic.path(rrect(105, 25, 4, 14, 2), fill="#ffc8a0", op=0.8)
    # a green light on the receiver: it's on and locked to the signal
    lx, ly = 75, 40
    ic.path(circle(lx, ly, 3.4), fill="#0d2a10")
    ic.path(circle(lx, ly, 2.6), fill=ic.rad([(0, "#eaffd8"), (0.5, "#5fd35a"), (1, "#1f7a24")], lx - 0.8, ly - 0.8, 3.2))
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
