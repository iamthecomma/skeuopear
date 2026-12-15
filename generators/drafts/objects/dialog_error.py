"""Dialog error: three different objects that mean "stop, something went wrong".
a  No-entry sign — a red enamel road sign with a white bar, rolled metal edge and bolts, on a galvanised post.
b  Emergency stop — a big red mushroom button with grip flutes on a yellow machine housing with a hazard-striped band.
c  Traffic light at red — a painted signal head with three hooded lenses, only the top one lit and glowing.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, poly, f
from .shapes import clip_poly, ellipse, post, bolt, mix

TITLES = {"a": "No-entry sign", "b": "Emergency stop", "c": "Traffic light at red"}


def a() -> str:
    ic = Icon()
    cx, cy, R = 128, 98, 80
    ic.contact(cx, 220, 40, 6, 0.55)
    post(ic, cx, 160, 216)
    # the sign's shadow on the post, just under the disc
    ic.path(rrect(cx - 7, 170, 14, 10, 1), fill=ic.lin([(0, "#000", 0.45), (1, "#000", 0)], 0, 170, 0, 180))
    # rolled steel edge, then the red enamel face
    ic.path(circle(cx, cy, R + 1.4), fill="#2a0806")
    ic.path(circle(cx, cy, R), fill=ic.lin([(0, "#f4f5f6"), (0.5, "#b9bec4"), (1, "#6e747b")], cx - R, cy - R, cx + R, cy + R))
    r = R - 5
    ic.path(circle(cx, cy, r + 0.9), fill="#4a0d09")
    ic.path(circle(cx, cy, r), fill=ic.rad([(0, "#ff6a55"), (0.55, "#dc2f22"), (1, "#9c1810")], cx - 26, cy - 30, r * 1.35))
    # the white bar, standing a little proud of the enamel: shadow below, light top edge
    bw, bh = 108, 26
    bx, by = cx - bw / 2, cy - bh / 2
    ic.path(rrect(bx, by + 2.2, bw, bh, 3), fill="#5e0f0a", op=0.75)
    ic.path(rrect(bx - 0.9, by - 0.9, bw + 1.8, bh + 1.8, 3.8), fill="#6d1610")
    ic.path(rrect(bx, by, bw, bh, 3), fill=ic.lin([(0, "#ffffff"), (1, "#e2e0dc")], 0, by, 0, by + bh))
    ic.path(f"M{f(bx + 3)} {f(by + 1.1)}H{f(bx + bw - 3)}", stroke="#fff", sw=1.2)
    ic.path(f"M{f(bx + 3)} {f(by + bh - 1)}H{f(bx + bw - 3)}", stroke="#b8b3ab", sw=1.1)
    # the bolts holding the disc to the post clamp
    for y in (cy - 52, cy + 52):
        bolt(ic, cx, y, 4.6)
    # light from the top left: a soft sheen across the enamel, and the lit inner edge of the rim
    ic.path(f"M{f(cx - r + 6)} {f(cy - 6)}A{f(r - 6)} {f(r - 6)} 0 0 1 {f(cx + 28)} {f(cy - r + 9)}"
            f"C{f(cx - 10)} {f(cy - r + 22)} {f(cx - r + 26)} {f(cy - 40)} {f(cx - r + 6)} {f(cy - 6)}Z",
            fill=ic.lin([(0, "#fff", 0.42), (1, "#fff", 0.04)], cx - r, cy - r, cx, cy))
    ic.path(f"M{f(cx - r - 2.5)} {f(cy)}A{f(r + 2.5)} {f(r + 2.5)} 0 0 1 {f(cx)} {f(cy - r - 2.5)}", stroke="#fff", sw=1.4, op=0.7)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(128, 218, 100, 9, 0.55)
    # yellow housing: front face and the top face going back
    X0, X1, Y0, Y1 = 40, 216, 138, 212
    top = [(X0, Y0), (X1, Y0), (X1 - 18, Y0 - 24), (X0 + 18, Y0 - 24)]
    ic.path(poly([(X0 - 1.5, Y0 + 2), (X0 + 17, Y0 - 25.5), (X1 - 17, Y0 - 25.5), (X1 + 1.5, Y0 + 2), (X1 + 1.5, Y1 - 6),
                  (X1 - 6, Y1 + 1.5), (X0 + 6, Y1 + 1.5), (X0 - 1.5, Y1 - 6)]), fill="#3d2a05")
    ic.path(rrect(X0, Y0 - 4, X1 - X0, Y1 - Y0 + 4, 7), fill=ic.lin([(0, "#f7c531"), (0.6, "#e5a812"), (1, "#b67f06")], 0, Y0, 0, Y1))
    ic.path(poly(top), fill=ic.lin([(0, "#fbe08a"), (1, "#f2c13a")], 0, Y0 - 24, 0, Y0))
    ic.path(f"M{X0 + 18.6} {Y0 - 23.2}H{X1 - 18.6}", stroke="#fff6cf", sw=1.3)
    ic.path(f"M{X0 + 1} {Y0 + 0.6}H{X1 - 1}", stroke="#8a5f05", sw=1.2)
    ic.path(f"M{X0 + 1.2} {Y0 + 3}H{X1 - 1.2}", stroke="#ffe79a", sw=1, op=0.8)
    # hazard band across the front: black stripes cut square to the band
    bx0, bx1, by0, by1 = X0 + 10, X1 - 10, 186, 202
    ic.path(rrect(bx0 - 1.2, by0 - 1.2, bx1 - bx0 + 2.4, by1 - by0 + 2.4, 2), fill="#3d2a05")
    ic.path(rrect(bx0, by0, bx1 - bx0, by1 - by0, 1.5), fill="#f3bd22")
    x = bx0 - 20
    while x < bx1 + 4:
        pts = clip_poly([(x, by1), (x + 9, by1), (x + 25, by0), (x + 16, by0)], x0=bx0, x1=bx1)
        if len(pts) >= 3:
            ic.path(poly(pts), fill="#1e1c18")
        x += 18
    ic.path(f"M{bx0} {by0 + 0.6}H{bx1}", stroke="#000", sw=1.2, op=0.35)
    # screws in the front corners
    for sx in (X0 + 10, X1 - 10):
        bolt(ic, sx, 160, 3.6)
    # mounting collar on the top face, then the stem
    ccx, ccy = 128, 126
    ic.path(ellipse(ccx, ccy, 50, 12.5), fill="#262628")
    ic.path(ellipse(ccx, ccy - 1.2, 47.5, 11), fill=ic.lin([(0, "#a6a9ad"), (1, "#4c4f53")], 0, ccy - 12, 0, ccy + 10))
    ic.path(ellipse(ccx, ccy - 2.2, 38, 8.2), fill="#1b1b1c")
    ic.path(f"M100 {ccy - 2}V112A28 7 0 0 0 156 112V{ccy - 2}A28 7 0 0 1 100 {ccy - 2}Z", fill="#141414")
    ic.path(f"M100 {ccy - 2}V112A28 7 0 0 0 156 112V{ccy - 2}A28 7 0 0 1 100 {ccy - 2}Z",
            fill=ic.lin([(0, "#000", 0), (0.3, "#fff", 0.18), (0.6, "#000", 0), (1, "#000", 0.4)], 100, 0, 156, 0))
    # the red mushroom: a fluted side band and a domed top
    mx, mt, mb, R, ry = 128, 74, 100, 68, 20
    side = f"M{mx - R} {mt}V{mb}A{R} {ry} 0 0 0 {mx + R} {mb}V{mt}Z"
    ic.path(f"M{mx - R - 1.5} {mt}V{mb}A{R + 1.5} {ry + 1.5} 0 0 0 {mx + R + 1.5} {mb}V{mt}Z", fill="#2a0504")
    ic.path(side, fill=ic.lin([(0, "#e8473a"), (0.25, "#ff7a68"), (0.5, "#d42a1f"), (1, "#7d0f09")], mx - R, 0, mx + R, 0))
    for k in range(-7, 8):     # grip flutes: darker grooves round the visible half, closer together towards the edges
        import math
        t = k / 8 * (math.pi / 2)
        x = mx + R * math.sin(t)
        y_bot = mb + ry * math.cos(t)
        w = 2.4 * math.cos(t) + 0.6
        ic.path(rrect(x - w / 2, mt + 4, w, y_bot - mt - 7, w / 2), fill=mix("#5a0905", "#c42318", 0.55 + 0.3 * abs(k) / 8))
    ic.path(ellipse(mx, mt, R + 1.5, ry + 1.5), fill="#3a0705")
    ic.path(ellipse(mx, mt, R, ry), fill=ic.rad([(0, "#ff8d7a"), (0.45, "#e5392b"), (1, "#a8160d")], mx - 18, mt - 8, R * 1.1, sy=0.4))
    ic.path(ellipse(mx - 14, mt - 6, 34, 7.5), fill=ic.lin([(0, "#fff", 0.6), (1, "#fff", 0)], 0, mt - 14, 0, mt + 2))
    ic.path(f"M{mx - R + 1.5} {mt + 1}A{R - 1.5} {ry - 1.5} 0 0 1 {mx - 6} {mt - ry + 1.4}", stroke="#ffd3cc", sw=1.3, op=0.8)
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 222, 56, 7, 0.55)
    X0, X1, Y0, Y1 = 96, 160, 20, 196
    lamps = [58, 110, 162]
    # pole stub and its base plate
    ic.path(rrect(119.5, Y1 - 2, 17, 26, 1.5), fill="#151a17")
    ic.path(rrect(121, Y1 - 2, 14, 24, 1), fill=ic.lin([(0, "#2c3631"), (0.3, "#5d6b63"), (1, "#141a16")], 121, 0, 135, 0))
    ic.path(rrect(100, 214, 56, 7, 2.5), fill="#141816")
    ic.path(rrect(101.2, 214, 53.6, 5.6, 2), fill=ic.lin([(0, "#56625b"), (1, "#252c28")], 0, 214, 0, 220))
    # glow of the lit lamp behind the head
    ic.path(circle(128, lamps[0], 70), fill=ic.rad([(0, "#ff4a2a", 0.55), (0.45, "#ff4a2a", 0.18), (1, "#ff4a2a", 0)], 128, lamps[0], 70))
    # the painted head: dark green, rounded, with a back plate that shows at the sides
    ic.path(rrect(X0 - 9.5, Y0 + 9.5, X1 - X0 + 19, Y1 - Y0 - 7, 7), fill="#0b0f0d")
    ic.path(rrect(X0 - 8, Y0 + 11, X1 - X0 + 16, Y1 - Y0 - 10, 6), fill=ic.lin([(0, "#3a4a42"), (1, "#18201c")], X0 - 8, 0, X1 + 8, 0))
    ic.path(rrect(X0 - 1.5, Y0 - 1.5, X1 - X0 + 3, Y1 - Y0 + 3, 15), fill="#070908")
    ic.path(rrect(X0, Y0, X1 - X0, Y1 - Y0, 14), fill=ic.lin([(0, "#4d5f55"), (0.35, "#2d3a33"), (1, "#141a17")], X0, 0, X1, 0))
    ic.path(f"M{X0 + 14} {Y0 + 1.2}H{X1 - 14}", stroke="#8fa298", sw=1.2, op=0.7)
    ic.path(f"M{X0 + 1.2} {Y0 + 14}V{Y1 - 14}", stroke="#7d9086", sw=1.1, op=0.45)
    # the three lenses: top lit red, the others dark amber and dark green; Fresnel rings on each
    lit = ("#fff3dc", "#ff6b4a", "#c8180c")
    dark = [("#7a5a1c", "#3e2a08", "#1c1203"), ("#2f6a4c", "#123b28", "#061a10")]
    for i, ly in enumerate(lamps):
        r = 19
        ic.path(circle(128, ly, r + 4), fill="#090b0a")
        ic.path(ring(128, ly, r + 3.2, r + 0.6), fill=ic.lin([(0, "#55655c"), (1, "#121614")], 0, ly - r, 0, ly + r), extra=' fill-rule="evenodd"')
        c0, c1, c2 = lit if i == 0 else dark[i - 1]
        ic.path(circle(128, ly, r), fill=ic.rad([(0, c0), (0.45 if i == 0 else 0.2, c1), (1, c2)], 124, ly - 4, r * 1.2))
        for k in (5, 9.5, 14):
            ic.path(circle(128, ly, k), stroke=mix("#ffffff", c1, 0.35 if i == 0 else 0.12), sw=0.8)
        ic.path(ellipse(122, ly - 9, 8, 4.2), fill="#fff", op=0.55 if i == 0 else 0.18)
        # visor: a hood over the top half, standing out past the head
        vo, vi = r + 9, r + 3
        hood = (f"M{128 - vo} {ly + 2}A{vo} {vo} 0 0 1 {128 + vo} {ly + 2}L{128 + vi} {ly + 2}"
                f"A{vi} {vi} 0 0 0 {128 - vi} {ly + 2}Z")
        ic.path(hood, fill="#050605", stroke="#050605", sw=2.6, extra=' stroke-linejoin="round"')
        ic.path(hood, fill=ic.lin([(0, "#56685e"), (0.5, "#25302a"), (1, "#0e1210")], 128 - vo, ly - vo, 128 + vo, ly))
        ic.path(f"M{128 - vo + 1.3} {ly}A{vo - 1.3} {vo - 1.3} 0 0 1 {128} {ly - vo + 1.3}", stroke="#a4b6ac", sw=1.1, op=0.6)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
