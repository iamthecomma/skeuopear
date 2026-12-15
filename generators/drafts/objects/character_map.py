"""Character map: three different objects.
a  Type case — a printer's wooden type tray seen from above, compartments of lead sorts, one big sort standing in front.
b  ABC blocks — three painted wooden toy blocks stacked in a pyramid, each with a raised letter.
c  Sampler hoop — linen in a beech embroidery hoop, the letters A B C cross-stitched in coloured thread, a needle parked.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, ring, ring_sector, poly, f, shade, mix

TITLES = {"a": "Type case", "b": "ABC blocks", "c": "Sampler hoop"}


# letters as designed outlines in a unit box (0..1 wide, 0..1 tall), even-odd for counters
def letter(ch, x, y, w, h) -> str:
    P = lambda pts: "M" + " L".join(f"{f(x + px * w)} {f(y + py * h)}" for px, py in pts) + "Z"
    if ch == "A":
        return (P([(0, 1), (0.37, 0), (0.63, 0), (1, 1), (0.75, 1), (0.67, 0.77), (0.33, 0.77), (0.25, 1)]) + " " +
                P([(0.4, 0.57), (0.6, 0.57), (0.5, 0.26)]))
    if ch == "B":
        X = lambda v: f(x + v * w)
        Y = lambda v: f(y + v * h)
        return (f"M{X(0)} {Y(0)}H{X(0.56)}C{X(0.9)} {Y(0)} {X(0.92)} {Y(0.42)} {X(0.68)} {Y(0.47)}"
                f"C{X(1)} {Y(0.52)} {X(0.96)} {Y(1)} {X(0.6)} {Y(1)}H{X(0)}Z "
                f"M{X(0.25)} {Y(0.17)}H{X(0.52)}C{X(0.67)} {Y(0.17)} {X(0.67)} {Y(0.39)} {X(0.52)} {Y(0.39)}H{X(0.25)}Z "
                f"M{X(0.25)} {Y(0.56)}H{X(0.56)}C{X(0.73)} {Y(0.56)} {X(0.73)} {Y(0.83)} {X(0.56)} {Y(0.83)}H{X(0.25)}Z")
    if ch == "C":
        return ring_sector(x + w / 2, y + h / 2, w / 2, w / 2 - 0.25 * w, 42, 318).replace("A" + f(w / 2), "A" + f(w / 2))
    raise ValueError(ch)


def a() -> str:
    ic = Icon()
    ic.contact(128, 222, 116, 9, 0.6)
    # tray top face in perspective (narrower at the back), then the front edge
    back_y, front_y = 40, 168
    bl, br, fl, fr = 44, 212, 14, 242
    wood = ic.lin([(0, "#e8b67c"), (0.5, "#b07a42"), (1, "#6a3e16")], 0, back_y, 0, front_y)
    ic.solid(poly([(bl, back_y), (br, back_y), (fr, front_y), (fl, front_y)]), wood, "#1f0e04", 1.4)
    ic.solid(poly([(fl, front_y), (fr, front_y), (fr, front_y + 26), (fl, front_y + 26)]),
             ic.lin([(0, "#c48a50"), (1, "#6a3c14")], 0, front_y, 0, front_y + 26), "#1f0e04", 1.4)
    ic.path(f"M{fl + 2} {front_y + 1.6}H{fr - 2}", stroke="#ffe8c8", sw=1.3, op=0.7)
    # compartments: rows get deeper towards the front; each cell = dark well + a few lead sorts
    rows = [(0.06, 0.28, (1, 1, 2, 1, 1)), (0.32, 0.58, (1, 2, 1, 1, 1, 2)), (0.62, 0.94, (2, 1, 1, 2, 1))]
    for t0, t1, cols in rows:
        y0, y1 = back_y + (front_y - back_y) * t0, back_y + (front_y - back_y) * t1
        xl0, xr0 = bl + (fl - bl) * t0 + 6, br + (fr - br) * t0 - 6
        xl1, xr1 = bl + (fl - bl) * t1 + 6, br + (fr - br) * t1 - 6
        tot = sum(cols); acc = 0
        for c_ in cols:
            u0, u1 = acc / tot, (acc + c_) / tot; acc += c_
            g = 2.2
            q = [(xl0 + (xr0 - xl0) * u0 + g, y0), (xl0 + (xr0 - xl0) * u1 - g, y0),
                 (xl1 + (xr1 - xl1) * u1 - g, y1), (xl1 + (xr1 - xl1) * u0 + g, y1)]
            ic.path(poly(q), fill=ic.lin([(0, "#2a1606"), (1, "#5a3414")], 0, y0, 0, y1))
            # sorts: small grey blocks along the bottom of the well
            n = int(3 * c_ * (1 + t0))
            for k in range(n):
                u = (k + 0.6) / (n + 0.2)
                sx = q[3][0] + (q[2][0] - q[3][0]) * u
                sh = (y1 - y0) * 0.32
                ic.path(rrect(sx - 2.6, y1 - sh - 2, 5.2, sh, 0.8), fill=ic.lin([(0, "#c4cad0"), (1, "#5a6067")], 0, y1 - sh, 0, y1))
    # brass card holder + pull on the front edge
    ic.solid(rrect(100, front_y + 6, 56, 14, 2), ic.lin([(0, "#fff0a8"), (0.5, "#d8b040"), (1, "#6a4a0a")], 0, front_y + 6, 0, front_y + 20),
             "#2a1c02", 1)
    ic.path(rrect(106, front_y + 9, 44, 8, 1), fill="#f6f0dc")
    # a big sort standing in front, right: a lead body with the raised letter on top (A reads the same mirrored)
    ic.solid(poly([(176, 150), (226, 150), (234, 210), (184, 210)]), ic.lin([(0, "#e6e9ec"), (0.5, "#9aa0a8"), (1, "#4a5056")], 176, 0, 234, 0),
             "#141517", 1.4)
    ic.solid(poly([(176, 150), (226, 150), (222, 136), (180, 136)]), ic.lin([(0, "#5a6067"), (1, "#c4cad0")], 0, 136, 0, 150), "#141517", 1.1)
    ic.path(rrect(196, 182, 22, 4, 2), fill="#4a5056")    # the nick
    ic.solid(letter("A", 186, 116, 30, 30), ic.lin([(0, "#f6f8fa"), (1, "#7a8088")], 0, 116, 0, 146), "#141517", 1.1,
             extra=' fill-rule="evenodd"')
    return ic.svg()


def block(ic, x, y, s, d, face_col, ch, ink, side_ch, side_ink):
    """A wooden toy block: front face (x, y, s), top and right faces receding by d; raised frame and letter on the front."""
    ic.solid(poly([(x, y), (x + d, y - d * 0.7), (x + s + d, y - d * 0.7), (x + s, y)]),
             ic.lin([(0, "#fbe2b8"), (1, "#e0b078")], 0, y - d * 0.7, 0, y), "#2a1406", 1.3)
    ic.solid(poly([(x + s, y), (x + s + d, y - d * 0.7), (x + s + d, y + s - d * 0.7), (x + s, y + s)]),
             ic.lin([(0, "#b07a42"), (1, "#7a4a1e")], x + s, 0, x + s + d, 0), "#2a1406", 1.3)
    ic.solid(rrect(x, y, s, s, 2), ic.lin([(0, "#f2cc94"), (1, "#c8925a")], x, y, x + s, y + s), "#2a1406", 1.4)
    ic.path(rrect(x + 6, y + 6, s - 12, s - 12, 3), fill="none", stroke=face_col, sw=4)
    m = s * 0.22
    ic.solid(letter(ch, x + m, y + m, s - 2 * m, s - 2 * m), ic.lin([(0, shade(ink, 0.35)), (1, shade(ink, -0.3))], 0, y, 0, y + s),
             shade(ink, -0.7), 1, extra=' fill-rule="evenodd"')
    # side face letter, skewed onto the receding plane
    with ic.group(transform=f"translate({f(x + s)} {f(y)}) skewY(-35) scale({f(d / s)} 1)"):
        ic.path(letter(side_ch, s * 0.2, s * 0.2, s * 0.6, s * 0.6), fill=shade(side_ink, -0.3), extra=' fill-rule="evenodd"')
    ic.path(f"M{f(x + 2)} {f(y + 1.6)}H{f(x + s - 2)}", stroke="#fff6e0", sw=1.2, op=0.8)


def b() -> str:
    ic = Icon()
    ic.contact(124, 224, 112, 9, 0.6)
    s, d = 86, 22
    block(ic, 18, 132, s, d, "#2a62c8", "B", "#2a62c8", "C", "#e0382a")
    block(ic, 18 + s + 6, 132, s, d, "#2e9a48", "C", "#2e9a48", "A", "#2a62c8")
    block(ic, 18 + s // 2 + 8, 132 - s - 2, s, d, "#e0382a", "A", "#e0382a", "B", "#2e9a48")
    return ic.svg()


PIX = {"A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
       "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
       "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."]}


def stitch(ic, x, y, c, col, dark):
    """One cross stitch in a c-unit cell: two short thread bars, the top one lighter."""
    a, b = c * 0.18, c * 0.82
    ic.path(f"M{f(x + a)} {f(y + b)}L{f(x + b)} {f(y + a)}", stroke=dark, sw=c * 0.32, extra=' stroke-linecap="round"')
    ic.path(f"M{f(x + a)} {f(y + a)}L{f(x + b)} {f(y + b)}", stroke=col, sw=c * 0.32, extra=' stroke-linecap="round"')


def c() -> str:
    ic = Icon()
    ic.contact(128, 230, 96, 7, 0.55)
    cx, cy = 128, 130
    # linen square behind the hoop, its corners hanging outside
    linen = ic.lin([(0, "#f6efe0"), (1, "#d8ccb4")], 0, 30, 0, 230)
    ic.solid("M28 44Q90 34 216 30Q228 96 232 214Q160 224 34 226Q22 150 28 44Z", linen, "#6a5e48", 1.2)
    ic.path("M28 44Q90 34 216 30", stroke="#fffaf0", sw=1.2, op=0.8)
    # outer hoop ring, then the taut linen inside it
    hoop = ic.lin([(0, "#f6d8a8"), (0.5, "#c8945a"), (1, "#7a4a1e")], 30, 30, 226, 230)
    ic.solid(ring(cx, cy, 98, 84), hoop, "#2a1406", 1.4, extra=' fill-rule="evenodd"')
    ic.path(circle(cx, cy, 83), fill=ic.rad([(0, "#fffaf0"), (1, "#e6dcc8")], cx - 20, cy - 24, 100))
    # weave: a faint grid (opaque, very light)
    for k in range(-5, 6):
        ic.path(f"M{cx + k * 14} {cy - 80 + abs(k) * abs(k) * 0.35}V{cy + 80 - abs(k) * abs(k) * 0.35}", stroke="#ece2cc", sw=0.8)
    # cross-stitched letters
    c_ = 6.4
    ox, oy = cx - (17 * c_) / 2, cy - 7 * c_ / 2 - 6
    for i, (ch, col) in enumerate((("A", "#c8282a"), ("B", "#2a62c8"), ("C", "#2e8a48"))):
        for r, row in enumerate(PIX[ch]):
            for k, px in enumerate(row):
                if px == "#":
                    stitch(ic, ox + (i * 6 + k) * c_, oy + r * c_, c_, shade(col, 0.15), shade(col, -0.35))
    # a border row of little stitches under the letters
    for k in range(15):
        stitch(ic, ox + (k + 1) * c_, oy + 9 * c_, c_ * 0.8, "#e0a82a", "#9a6a0a")
    # inner hoop rim light, then the brass screw clamp at the top
    ic.path(f"M{cx - 76} {cy - 30}A82 82 0 0 1 {cx - 10} {cy - 82}", stroke="#fff", sw=1.4, op=0.6)
    ic.path(f"M{cx - 90} {cy - 36}A96 96 0 0 1 {cx - 30} {cy - 92}", stroke="#ffeed0", sw=1.6, op=0.8, extra=' stroke-linecap="round"')
    ic.solid(rrect(cx - 14, cy - 108, 28, 16, 3), hoop, "#2a1406", 1.2)
    ic.solid(rrect(cx - 22, cy - 104, 44, 8, 3), ic.lin([(0, "#fff0a8"), (0.5, "#d8b040"), (1, "#6a4a0a")], 0, cy - 104, 0, cy - 96), "#2a1c02", 1)
    # needle parked through the linen, with a tail of red thread
    ic.path(f"M{cx + 40} {cy + 50}C{cx + 60} {cy + 70} {cx + 70} {cy + 90} {cx + 96} {cy + 92}", stroke="#8a1010", sw=2.4,
            extra=' stroke-linecap="round"')
    ic.path(f"M{cx + 18} {cy + 64}L{cx + 64} {cy + 34}", stroke="#2a2d31", sw=3.4, extra=' stroke-linecap="round"')
    ic.path(f"M{cx + 18} {cy + 64}L{cx + 64} {cy + 34}", stroke="#e6e9ec", sw=1.8, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
