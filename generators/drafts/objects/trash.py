"""Trash (user-trash; trash_full.py draws the same three, full): three bins drawn in real perspective (round Answers XI1,
2026-11-25). The user on IC1's bins: "Still looks horrible. learn from the apple trash design, how is this so hard to make?
its a trashcan"; on the Dock's Wire Mesh: "Almost perfect, but not there yet. it seems too flat, something is off".
What the study of the 10.8 bin taught (ICON-DESIGN-GUIDE § Bins and other round containers) is built into `Can` below:
the camera sits close above, so every ring of the body is an ellipse that gets ROUNDER towards the floor (0.38 → 0.47 of
its width); the inside shows (back wall, floor); the rim is a thick rolled tube; the base is a band of its own.
a  Wire-mesh basket — chrome wire woven in hoops and uprights that follow the curve of the can, the back wall and the
   floor seen through the front, a rolled chrome rim and a pressed foot ring (the Dock's Wire Mesh done right: one
   drawing for the theme and the Dock); full: crumpled paper over the rim and behind the mesh.
b  Rattan basket — a bellied wastepaper basket woven of honey cane, rows of weavers over the stakes, a bound rim;
   full: crumpled paper heaped in it.
   (round 2, SKEUOPEAR SR2, 2026-12-01, full only: a heap that fills the opening and rises over the far rim — two sugar
   cane pieces, a red and a clear plastic cup, crumpled paper, a bottle cap, a sweet wrapper)
c  Walnut wastebasket — a square, tapered basket of oiled walnut slats with dark gaps, a moulded lip with brass
   corner caps and a plinth, seen from above so the inside shows; full: crumpled paper heaped in it.
"""
from __future__ import annotations
import math
import random

from .kit import Icon, f, mix, shade
from . import kit2, placekit as K

TITLES = {"a": "Wire-mesh basket", "b": "Rattan basket", "c": "Walnut wastebasket"}

EO = ' fill-rule="evenodd"'


def lerp(a, b, t):
    return a + (b - a) * t


def pts_d(pts, close=True):
    return "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts) + ("Z" if close else "")


def qd(p) -> str:
    return K.to_d(p, 50, 50, 100)


# ------------------------------------------------------------------------------------------------ the projected can
class Can:
    """A round can seen from close above. t = 0 at the rim, 1 at the floor; θ = 0 at the front, ±90 at the sides.
    rx(t) tapers (plus an optional belly); the ellipse ratio k(t) grows towards the floor (true perspective)."""

    def __init__(self, cx, y0, rx0, k0, y1, rx1, k1, belly=0.0):
        self.cx, self.y0, self.rx0, self.k0, self.y1, self.rx1, self.k1, self.belly = cx, y0, rx0, k0, y1, rx1, k1, belly

    def rx(self, t):
        return lerp(self.rx0, self.rx1, t) + self.belly * math.sin(math.pi * t)

    def yc(self, t):
        return lerp(self.y0, self.y1, t)

    def ry(self, t):
        return self.rx(t) * lerp(self.k0, self.k1, t)

    def pt(self, t, th):
        a = math.radians(th)
        return self.cx + self.rx(t) * math.sin(a), self.yc(t) + self.ry(t) * math.cos(a)

    def ring(self, t, th0, th1, n=40):
        return [self.pt(t, th0 + (th1 - th0) * i / n) for i in range(n + 1)]

    def side(self, th, t0=0.0, t1=1.0, n=16):
        return [self.pt(t0 + (t1 - t0) * i / n, th) for i in range(n + 1)]

    def front(self, t0=0.0, t1=1.0):
        """The front half of the body between two rings, as one outline."""
        return self.ring(t0, -90, 90)[::-1] + self.side(-90, t0, t1)[1:] + self.ring(t1, -90, 90)[1:] + \
            self.side(90, t0, t1)[::-1][1:]

    def back(self, t0=0.0, t1=1.0):
        return self.ring(t0, 90, 270) + self.side(270, t0, t1)[1:] + self.ring(t1, 90, 270)[::-1][1:] + \
            self.side(90, t0, t1)[::-1][1:]


def ell_pts(cx, cy, rx, ry, a0=0, a1=360, n=72):
    return [(cx + rx * math.sin(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.cos(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def ell_crescent(ic, cx, cy, rx, ry, width, a0, a1, colour="#ffffff", op=0.8):
    """A highlight hugging an ellipse between angles a0..a1 (θ as in Can: 0 = front, 90 = right), tapering at both ends:
    a filled band, never a thin stroke (guide Q2)."""
    n = 30
    outer, inner = [], []
    for i in range(n + 1):
        t = i / n
        a = math.radians(a0 + (a1 - a0) * t)
        w = width * math.sin(math.pi * t) ** 0.8
        outer.append((cx + rx * math.sin(a), cy + ry * math.cos(a)))
        inner.append((cx + (rx - w) * math.sin(a), cy + (ry - w * ry / rx * 1.4) * math.cos(a)))
    ic.path(pts_d(outer + inner[::-1]), fill=colour, op=op)


def eo(outline, holes):
    """One even-odd path: the outline, then every hole as its own subpath (no Qt booleans: their results carry
    zero-width bridge edges that render as hairlines across the hole)."""
    return pts_d(outline) + "".join(pts_d(h) for h in holes)


def half_ring(o, i, a0, a1, over=0):
    """Half of a ring between two (cx, cy, rx, ry) ellipses, θ from a0 to a1 (Can's angles), widened by `over` degrees
    at both ends so the two halves overlap instead of meeting on a seam."""
    return pts_d(ell_pts(*o, a0 - over, a1 + over, 48) + ell_pts(*i, a1 + over, a0 - over, 48))


def grow(e, d):
    cx, cy, rx, ry = e
    return cx, cy, rx + d, ry + d


def cells(can, rings, thetas, w, front=True):
    """The holes of a woven sheet: one outline per cell between hoops (t values) and uprights (θ values), inset by half
    the wire width in screen space (a round wire looks equally thick from every side), so cells near the sides close up."""
    out = []
    for i in range(len(rings) - 1):
        ta, tb = rings[i], rings[i + 1]
        for j in range(len(thetas) - 1):
            a, b = thetas[j], thetas[j + 1]
            if front and (a < -90 or b > 90):
                continue
            n = 6
            top, bot = [], []
            ok = True
            for s in range(n + 1):
                th = a + (b - a) * s / n
                x, y = can.pt(ta, th)
                top.append((x, y + w / 2 * (1 if front else -1)))
                x, y = can.pt(tb, th)
                bot.append((x, y - w / 2 * (1 if front else -1)))
            if not front:
                top, bot = bot, top
            # inset left/right
            lx0, rx0_ = top[0][0] + w / 2, top[-1][0] - w / 2
            lx1, rx1_ = bot[0][0] + w / 2, bot[-1][0] - w / 2
            if not front:
                lx0, rx0_, lx1, rx1_ = top[-1][0] + w / 2, top[0][0] - w / 2, bot[-1][0] + w / 2, bot[0][0] - w / 2
            if min(rx0_ - lx0, rx1_ - lx1) < 1.4 or bot[n // 2][1] - top[n // 2][1] < 1.4:
                continue
            lo, hi = min(lx0, lx1), max(rx0_, rx1_)
            poly_ = [(min(max(x, lo), hi), y) for x, y in top] + [(min(max(x, lo), hi), y) for x, y in bot[::-1]]
            # keep x inside the inset uprights
            fixed = []
            for k, (x, y) in enumerate(poly_):
                fr = (y - top[0][1]) / max(1e-6, bot[0][1] - top[0][1])
                L = lerp(lx0, lx1, min(1, max(0, fr)))
                R = lerp(rx0_, rx1_, min(1, max(0, fr)))
                fixed.append((min(max(x, L), R), y))
            out.append(fixed)
    return out


# --------------------------------------------------------------------------------------------------- crumpled paper
def paper_ball(ic, cx, cy, r, seed, dim=0.0, rim="#4d4b46"):
    """A crumpled sheet: an angular outline (13 corners at uneven radii), then a ring of facets between the outline and
    an inner ring, and a small fan in the middle; every facet gets its own tilt, lit by how much it faces the top-left,
    and is pulled in a little so the creases between facets show. Facets never all meet in one point (that read as an
    orange slice or an umbrella). dim darkens it (paper in shadow)."""
    rnd = random.Random(seed)
    n = 13
    pol = lambda rr, a: (cx + rr * math.cos(math.radians(a)), cy + rr * 0.88 * math.sin(math.radians(a)))
    outer = [pol(r * rnd.uniform(0.8, 1.06), k * 360 / n + rnd.uniform(-8, 8)) for k in range(n)]
    m = 6
    inner = [pol(r * rnd.uniform(0.38, 0.58), k * 360 / m + rnd.uniform(-14, 14) + 20) for k in range(m)]
    core = (cx - r * 0.12 + rnd.uniform(-3, 3), cy - r * 0.1 + rnd.uniform(-3, 3))
    D = lambda c: mix("#000000", c, dim) if dim else c
    ic.solid(qd(K.polygon(outer, r * 0.06)), D("#b5b0a5"), D(rim), 1.0)
    ang = lambda p: math.degrees(math.atan2((p[1] - cy) / 0.88, p[0] - cx)) % 360
    tris = []
    for k in range(n):
        p, q = outer[k], outer[(k + 1) % n]
        mid = (ang(p) + ((ang(q) - ang(p)) % 360) / 2) % 360
        near = min(inner, key=lambda i_: min(abs(ang(i_) - mid), 360 - abs(ang(i_) - mid)))
        tris.append((p, q, near))
    for k in range(m):
        p, q = inner[k], inner[(k + 1) % m]
        mid = (ang(p) + ((ang(q) - ang(p)) % 360) / 2) % 360
        o = min(outer, key=lambda o_: min(abs(ang(o_) - mid), 360 - abs(ang(o_) - mid)))
        tris.append((p, q, o))
        tris.append((p, q, core))
    for t in tris:
        gx, gy = sum(x for x, _ in t) / 3, sum(y for _, y in t) / 3
        nx, ny = (gx - cx) / r, (gy - cy) / r
        nx += rnd.uniform(-0.55, 0.55)
        ny += rnd.uniform(-0.55, 0.55)
        nz = math.sqrt(max(0.05, 1.2 - nx * nx - ny * ny))
        L = (-0.55 * nx - 0.65 * ny + 0.55 * nz) / math.sqrt(nx * nx + ny * ny + nz * nz)
        col = mix("#fdfcf8", "#8e8a81", max(0.0, min(1.0, 0.25 + 0.85 * L)))
        pull = [(x + (gx - x) * 0.07, y + (gy - y) * 0.07) for x, y in t]
        ic.path(pts_d(pull), fill=D(col))


# ---------------------------------------------------------------------------------------------------- a: wire mesh
CHROME = [(0, "#3d444d"), (0.1, "#8e97a2"), (0.27, "#f4f8fc"), (0.4, "#d3dae1"), (0.62, "#8b949e"), (0.84, "#4f5761"),
          (1, "#2c3238")]


def mesh(full=False) -> str:
    ic = Icon()
    cx = 128
    # the can: rim ring at t=0, floor at t=1 (measured proportions, guide § Bins)
    can = Can(cx, 54, 89, 0.38, 192, 69, 0.47)
    foot_t = 1.0
    fy, frx, fk = 208, 71.5, 0.47                       # the foot ring's lower edge
    ic.contact(cx, 236, 98, 16, 0.55)

    # interior: everything inside the silhouette, dark, lighter low down where light falls through the opening
    inside = can.ring(0, -90, 270, 80)
    sil = can.ring(0, 90, 270) + can.side(270)[1:] + can.ring(1, -90, 90)[::-1][1:]
    body_all = K.U(K.polygon(inside), K.polygon(can.front()), K.polygon(sil))
    ic.path(qd(body_all), fill=ic.rad([(0, "#4a5159"), (0.6, "#262a2f"), (1, "#15171a")], cx + 10, 168, 110, sy=0.8))

    w = 3.6
    hoops = [0.0, 0.085, 0.17, 0.255, 0.34, 0.425, 0.51, 0.595, 0.68, 0.765, 0.85, 0.935, 1.0]
    ups = [-180 + k * 360 / 28 + 360 / 56 for k in range(29)]

    # back wall: the inside of the far side, seen through the opening and through the front mesh
    back_th = [90 + k * 360 / 28 for k in range(15)]   # half a step off the front ones, or they hide behind them
    ic.path(eo(can.back(), back_cells(can, hoops, back_th, w * 0.8)),
            fill=ic.lin([(0, "#3f454d"), (0.5, "#5b636c"), (1, "#848c95")], cx - 80, 0, cx + 80, 0), extra=EO)
    # the floor: a pressed steel disc catching the light
    fl = K.polygon(ell_pts(cx, can.yc(1), can.rx(1) - 1, can.ry(1) - 1))
    ic.path(qd(fl), fill=ic.lin([(0, "#30353b"), (0.55, "#535b63"), (1, "#6f7780")], cx - 60, can.yc(1) - 30, cx + 60,
                                 can.yc(1) + 30))
    ic.path(qd(K.polygon(ell_pts(cx, can.yc(1) + 3, can.rx(1) - 14, can.ry(1) - 9))),
            fill=ic.lin([(0, "#2c3137"), (1, "#5d656e")], cx - 50, 0, cx + 50, 0))

    if full:
        # paper inside, in the mesh's shade, seen through the holes
        for (x, y, r, s, dm) in ((cx - 30, 150, 30, 21, 0.45), (cx + 26, 160, 32, 22, 0.5), (cx - 6, 120, 30, 23, 0.4),
                                 (cx + 36, 112, 26, 24, 0.4), (cx - 40, 100, 26, 25, 0.35)):
            paper_ball(ic, x, y, r, s, dim=dm)

    # rim, back half (behind the paper)
    rim_o = (cx, can.yc(0) + 1.5, can.rx0 + 7.5, can.ry(0) + 8)
    rim_i = (cx, can.yc(0) - 1.0, can.rx0 - 4.5, can.ry(0) - 4.5)
    rim_fill = ic.rad([(0, "#5a626c"), (0.86, "#7d8690"), (0.9, "#f7fafd"), (0.935, "#ced5dc"), (0.965, "#7a838d"),
                       (1, "#3b424a")], cx, can.yc(0), rim_o[2], sy=rim_o[3] / rim_o[2])
    ic.path(half_ring(grow(rim_o, 1.2), grow(rim_i, -1.0), 90, 270, 4), fill="#1b1f24")   # its dark rim
    ic.path(half_ring(rim_o, rim_i, 90, 270, 2), fill=rim_fill)

    if full:
        for (x, y, r, s) in ((cx - 34, 46, 33, 31), (cx + 30, 40, 31, 32), (cx - 2, 58, 30, 33)):
            paper_ball(ic, x, y, r, s)

    # front mesh: the near half of the can as one sheet of wire with the cells cut out (even-odd), chrome lit from the left
    ic.path(qd(K.polygon(can.front(0.06, 1.0))), stroke="#1b1f24", sw=2.4, extra=' stroke-linejoin="round" data-qa="rim"')   # outline only
    ic.path(eo(can.front(), cells(can, hoops, ups, w)), fill=ic.lin(CHROME, cx - can.rx0, 0, cx + can.rx0, 0), extra=EO)
    # light on the top of each hoop: the upper half of every hoop wire a little brighter (filled bands, no outline)
    for t in hoops[1:-1]:
        up = can.ring(t, -78, 78, 40)
        band = [(x, y - w / 2) for x, y in up] + [(x, y) for x, y in up[::-1]]
        ic.path(pts_d(band), fill=ic.lin([(0, "#ffffff"), (0.35, "#ffffff"), (1, "#ffffff")], cx - 80, 0, cx + 80, 0),
                op=0.28)

    # foot ring: a pressed band, wider than the body, lit from the left, a bright rolled bead on its top edge
    top_e = (cx, can.yc(1), can.rx(1) + 1.5, can.ry(1) + 0.7)
    bot_e = (cx, fy, frx, frx * fk)
    foot = ell_pts(*top_e, -90, 90)[::-1] + ell_pts(*bot_e, -90, 90)
    ic.solid(pts_d(foot), ic.lin(CHROME, cx - frx, 0, cx + frx, 0), "#1b1f24", 1.2)
    bead = ell_pts(*top_e, -90, 90)[::-1] + ell_pts(top_e[0], top_e[1] + 6, top_e[2] + 0.3, top_e[3], -90, 90)
    ic.path(pts_d(bead), fill=ic.lin([(0, "#6f7882"), (0.25, "#ffffff"), (0.5, "#e3e8ed"), (0.85, "#7b848e"), (1, "#4a525b")],
                                     cx - frx, 0, cx + frx, 0))
    ic.path(pts_d(ell_pts(top_e[0], top_e[1] + 6, top_e[2] + 0.3, top_e[3], -90, 90)[::-1] +
                  ell_pts(top_e[0], top_e[1] + 8.5, top_e[2] + 0.5, top_e[3], -90, 90)),
            fill="#2f363d", op=0.55)

    # rim, front half: in front of everything
    ic.path(half_ring(grow(rim_o, 1.2), grow(rim_i, -1.0), -90, 90, -1), fill="#1b1f24")
    ic.path(half_ring(rim_o, rim_i, -90, 90, 1), fill=rim_fill)
    # the light: a broad soft sheen on the front-left of the rim and a small one at the back right
    ell_crescent(ic, rim_o[0], rim_o[1], rim_o[2] - 2.2, rim_o[3] - 2.2, 5.5, -80, -10, "#ffffff", 0.85)
    ell_crescent(ic, rim_o[0], rim_o[1], rim_o[2] - 2.0, rim_o[3] - 2.0, 3.5, 120, 165, "#ffffff", 0.6)
    return ic.svg()


def back_cells(can, hoops, thetas, w):
    """Cells of the far wall (θ 90..270), seen from inside: same construction, hoops bow upwards."""
    out = []
    for i in range(len(hoops) - 1):
        ta, tb = hoops[i], hoops[i + 1]
        for j in range(len(thetas) - 1):
            a, b = thetas[j], thetas[j + 1]
            n = 6
            top = [can.pt(ta, a + (b - a) * s / n) for s in range(n + 1)]
            bot = [can.pt(tb, a + (b - a) * s / n) for s in range(n + 1)]
            # on the far side x runs right → left as θ grows; normalise left → right
            if top[0][0] > top[-1][0]:
                top, bot = top[::-1], bot[::-1]
            top = [(x, y + w / 2) for x, y in top]
            bot = [(x, y - w / 2) for x, y in bot]
            lx0, rx0 = top[0][0] + w / 2, top[-1][0] - w / 2
            lx1, rx1 = bot[0][0] + w / 2, bot[-1][0] - w / 2
            if min(rx0 - lx0, rx1 - lx1) < 1.4 or bot[n // 2][1] - top[n // 2][1] < 1.4:
                continue
            poly_ = []
            for (x, y), fr in [(p, 0.0) for p in top] + [(p, 1.0) for p in bot[::-1]]:
                L, R = lerp(lx0, lx1, fr), lerp(rx0, rx1, fr)
                poly_.append((min(max(x, L), R), y))
            out.append(poly_)
    return out


# ------------------------------------------------------------------------------------------------------- b: rattan
def rattan(full=False) -> str:
    ic = Icon()
    cx = 128
    can = Can(cx, 66, 86, 0.36, 204, 64, 0.45, belly=9)
    ic.contact(cx, 236, 92, 15, 0.55)
    gap, gap_in = "#4a2b10", "#4a2c12"
    # inside: dark, the far wall woven too (darker, seen from inside), the floor
    ic.path(pts_d(ell_pts(cx, can.yc(0), can.rx(0), can.ry(0))), fill=gap_in)
    rows = [k / 15 for k in range(16)]
    stakes = [90 + k * 360 / 30 for k in range(16)]
    for i, piece in enumerate(weave(can, rows, stakes, 1.8, back=True)):
        cell, r, j, c = piece
        ic.path(pts_d(cell), fill=mix("#a87038", "#2b180a", 0.5 + 0.35 * (1 - j / 15)))
    # the bound rim, back half (behind the paper)
    ro = (cx, can.yc(0), can.rx(0) + 6, can.ry(0) + 6)
    ri = (cx, can.yc(0) - 1, can.rx(0) - 5, can.ry(0) - 4)
    cane = ic.lin([(0, "#8a5a28"), (0.3, "#f0c27c"), (0.55, "#d29a52"), (1, "#6e4318")], cx - 92, 0, cx + 92, 0)
    ic.path(half_ring(grow(ro, 1.2), grow(ri, -1.0), 90, 270, 4), fill="#2a1606")
    ic.path(half_ring(ro, ri, 90, 270, 2), fill=cane)
    if full:
        rubbish_heap(ic, cx, can.yc(0), can.rx(0), can.ry(0))
    # front: the cane body, then every weaver as its own small piece, lit from the left, darker towards the sides
    front = can.front(0.0, 1.0)
    ic.solid(pts_d(front), gap, "#2a1606", 1.2)
    for cell, r, j, c in weave(can, rows, [-90 + k * 360 / 30 for k in range(16)], 1.8):
        over = (r + j) % 2 == 0
        base = "#e7b46a" if over else "#c48a45"
        lit = max(0.0, min(1.0, 0.5 + 0.5 * c[0]))          # c = (lighting, foreshortening)
        col = mix(base, "#5a3512", 0.42 + 0.58 * lit * (0.55 + 0.45 * c[1]))
        ic.path(pts_d(cell), fill=col)
        # a light top edge on the weavers that pass over (a filled sliver, level-ish)
        if over and c[1] > 0.45:
            top = cell[:len(cell) // 2]
            ic.path(pts_d(top + [(x, y + 2.2) for x, y in top[::-1]]), fill=mix("#fff1cf", col, 0.45 * c[1]))
    # the bound rim: a thick round band of cane, wrapped with diagonal binding
    ic.path(half_ring(grow(ro, 1.2), grow(ri, -1.0), -90, 90, -1), fill="#2a1606")
    ic.path(half_ring(ro, ri, -90, 90, 1), fill=cane)
    # binding: slanted strips around the band, front half only (the back ones are thin and would clutter)
    n = 26
    for k in range(n):
        th = -90 + (k + 0.5) * 180 / n
        cth = math.cos(math.radians(th))
        if cth < 0.2:
            continue
        a0, a1 = th - 2.2, th + 2.2
        p0 = (cx + ro[2] * math.sin(math.radians(a0)), ro[1] + ro[3] * math.cos(math.radians(a0)))
        p1 = (cx + ri[2] * math.sin(math.radians(a1 + 3)), ri[1] + ri[3] * math.cos(math.radians(a1 + 3)))
        p2 = (cx + ri[2] * math.sin(math.radians(a1 + 3 + 3.2)), ri[1] + ri[3] * math.cos(math.radians(a1 + 3 + 3.2)))
        p3 = (cx + ro[2] * math.sin(math.radians(a0 + 3.2)), ro[1] + ro[3] * math.cos(math.radians(a0 + 3.2)))
        ic.path(pts_d([p0, p1, p2, p3]), fill=mix("#7a4a1c", "#d29a52", 0.55 * cth))
    ell_crescent(ic, ro[0], ro[1], ro[2] - 1.5, ro[3] - 1.5, 4.5, -82, -20, "#fff3d6", 0.6)
    return ic.svg()


# ------------------------------------------------------------------------------- b, full: a heap of varied rubbish
def sugar_cane(ic, x, y, length, angle, seed):
    """A short piece of sugar cane lying at `angle` (> 15°): jointed green-gold stalk, darker nodes with a waxy ring, both
    ends cut showing pale fibre. Drawn level inside a rotated group (no level hairlines inside it: bands ≥ 2.4)."""
    rnd = random.Random(seed)
    w = 13
    with ic.group(transform=f"translate({f(x)} {f(y)}) rotate({f(angle)})"):
        L2 = length / 2
        ic.solid(f"M{f(-L2)} {f(-w / 2)}H{f(L2)}V{f(w / 2)}H{f(-L2)}Z",
                 ic.lin([(0, "#e8e08a"), (0.35, "#b8b84a"), (0.75, "#7f8a2a"), (1, "#4a5418")], 0, -w / 2, 0, w / 2), "#2a2a08", 1.0)
        nodes = [-L2 + length * t for t in (0.3 + rnd.uniform(-0.04, 0.04), 0.68 + rnd.uniform(-0.04, 0.04))]
        for nx in nodes:
            ic.path(f"M{f(nx - 3)} {f(-w / 2 - 1)}H{f(nx + 3)}V{f(w / 2 + 1)}H{f(nx - 3)}Z",
                    fill=ic.lin([(0, "#c8a860"), (0.5, "#8a6a2a"), (1, "#4a3a12")], 0, -w / 2, 0, w / 2))
            ic.path(f"M{f(nx + 3)} {f(-w / 2)}H{f(nx + 6)}V{f(w / 2)}H{f(nx + 3)}Z", fill="#f0eaa8")
        for ex in (-L2, L2):
            ic.path(f"M{f(ex - 2.6)} {f(-w / 2 + 0.6)}H{f(ex + 2.6)}V{f(w / 2 - 0.6)}H{f(ex - 2.6)}Z", fill="#f4ecc0")


def plastic_cup(ic, x, y, angle, body, rim_col):
    """A disposable cup lying on its side at `angle` (> 15°): tapered body, two moulded ribs, the open mouth an ellipse
    showing the paler inside."""
    with ic.group(transform=f"translate({f(x)} {f(y)}) rotate({f(angle)})"):
        L, R0, R1 = 46, 15, 10                        # length, mouth half-height, base half-height
        ic.solid(f"M0 {-R0}L{L} {-R1}V{R1}L0 {R0}Z", ic.lin([(0, shade(body, 0.45)), (0.4, body), (1, shade(body, -0.45))], 0, -R0, 0, R0),
                 shade(body, -0.7), 1.0)
        for rx_ in (7, 12):                            # ribs: filled bands across the body
            h = R0 - (R0 - R1) * rx_ / L
            ic.path(f"M{rx_} {f(-h)}H{rx_ + 2.6}V{f(h)}H{rx_}Z", fill=shade(body, -0.25))
        ic.path(f"M{L - 2} {-R1 + 1}H{L + 1.5}V{R1 - 1}H{L - 2}Z", fill=shade(body, -0.35))
        ic.path(f"M0 {-R0}A6 {R0} 0 1 0 0 {R0}A6 {R0} 0 1 0 0 {-R0}Z", fill=rim_col)
        ic.path(f"M1 {-R0 + 3}A4 {R0 - 3} 0 1 0 1 {R0 - 3}A4 {R0 - 3} 0 1 0 1 {-R0 + 3}Z", fill=shade(body, 0.55))


def rubbish_heap(ic, cx, cy, rx, ry):
    """The contents of the full rattan basket (user 2026-12-01: "the paper inside is floating … a bigger diversity of
    trash … two small sugar canes, some plastic cups, crumbled paper, and other small objects"). Guide § Bins rule 8:
    the heap fills the whole opening, rises OVER the far rim and goes down behind the near one (the body drawn after
    hides every object's lower half). Back to front so each row overlaps the one behind."""
    # the heap's shaded bed: covers the opening so no inside wall shows between the objects (gaps read as shadow)
    bed = ell_pts(cx, cy + 2, rx - 4, ry - 2, -90, 90, 30)[::-1]
    bump = [(cx - rx + 10, cy - 12), (cx - 40, cy - 26), (cx, cy - 30), (cx + 40, cy - 26), (cx + rx - 10, cy - 12)]
    ic.path(pts_d(bed + bump), fill="#3e362e")
    # back row, in the basket's shade, rising over the far rim
    for (x, y, r, sd) in ((-56, -12, 24, 61), (58, -10, 24, 62), (-6, -22, 27, 63)):
        paper_ball(ic, cx + x, cy + y, r, sd, dim=0.22)
    sugar_cane(ic, cx + 12, cy - 34, 100, -22, 1)
    plastic_cup(ic, cx + 26, cy - 14, -32, "#d8453a", "#f4d8d0")
    # middle row
    paper_ball(ic, cx - 38, cy - 2, 26, 64)
    sugar_cane(ic, cx - 8, cy - 4, 82, 38, 2)
    plastic_cup(ic, cx + 74, cy + 4, 200, "#dfe7ec", "#ffffff")
    # small things: a bottle cap and a twisted sweet wrapper
    ic.solid(kit2_circle(cx - 66, cy + 8, 8), ic.lin([(0, "#f2f4f6"), (1, "#7b8087")], cx - 74, cy, cx - 58, cy + 16), "#2a2c30", 0.9)
    ic.path(kit2_circle(cx - 66, cy + 8, 5), fill="#3a7ad8")
    ic.solid(pts_d([(cx + 2, cy + 6), (cx + 14, cy + 2), (cx + 20, cy + 12), (cx + 10, cy + 20), (cx - 2, cy + 16)]),
             ic.lin([(0, "#ffd84a"), (1, "#c88a10")], cx - 2, cy, cx + 20, cy + 20), "#5a3a04", 0.9)
    # front row (bottoms hidden behind the near rim)
    paper_ball(ic, cx - 26, cy + 24, 24, 65)
    paper_ball(ic, cx + 30, cy + 26, 23, 66)


def kit2_circle(cx, cy, r):
    return pts_d(ell_pts(cx, cy, r, r, 0, 360, 36))



def weave(can, rows, stakes, g, back=False):
    """Weaver pieces: one per row and stake gap, alternating rows offset by half a gap (over-under), inset by g.
    Yields (outline, row, column, (lighting, foreshortening))."""
    out = []
    for r in range(len(rows) - 1):
        ta, tb = rows[r], rows[r + 1]
        step = stakes[1] - stakes[0]
        off = step / 2 if r % 2 else 0
        for j in range(len(stakes) - 1):
            a, b = stakes[j] + off, stakes[j + 1] + off
            if not back and (a < -90 or b > 90):
                continue
            if back and (a < 90 or b > 270):
                continue
            n = 6
            top = [can.pt(ta, a + (b - a) * s / n) for s in range(n + 1)]
            bot = [can.pt(tb, a + (b - a) * s / n) for s in range(n + 1)]
            if top[0][0] > top[-1][0]:
                top, bot = top[::-1], bot[::-1]
            dy = 1
            # each weaver swells between two stakes and dives under them at its ends
            sw_ = lambda k: g / 2 + 1.6 * (1 - math.sin(math.pi * k / n)) ** 1.5
            top = [(x, y + sw_(k) * dy) for k, (x, y) in enumerate(top)]
            bot = [(x, y - sw_(k) * dy) for k, (x, y) in enumerate(bot)]
            width = top[-1][0] - top[0][0]
            if width < 2 * g + 1.2:
                continue
            top = [(min(max(x, top[0][0] + g / 2), top[-1][0] - g / 2), y) for x, y in top]
            bot = [(min(max(x, bot[0][0] + g / 2), bot[-1][0] - g / 2), y) for x, y in bot]
            mid = math.radians((a + b) / 2)
            out.append((top + bot[::-1], r, j, (-math.sin(mid) * 0.8 + 0.2, abs(math.cos(mid)))))
    return out


# -------------------------------------------------------------------------------------------------------- c: walnut
def walnut(full=False) -> str:
    ic = Icon()
    cx = 128
    # one-point view from above: the front face, the lip around the opening, the inside walls and the floor
    T, B = 74, 214                       # front face top and bottom
    tl, tr, bl, br = 38, 218, 56, 200    # its corners' x (tapered towards the floor)
    bk_y, bk_l, bk_r = 26, 60, 196       # the opening's far edge
    lip = 9
    ic.contact(cx, 234, 96, 13, 0.6)
    dark = "#24140a"
    # inside: far wall, the two side walls (left lit, right in shade), the floor
    fl_y, fl_l, fl_r = 66, 74, 182
    ic.path(pts_d([(bk_l, bk_y), (bk_r, bk_y), (fl_r, fl_y), (fl_l, fl_y)]),
            fill=ic.lin([(0, "#7a4b28"), (1, "#5a351b")], 0, bk_y, 0, fl_y))
    ic.path(pts_d([(tl, T), (bk_l, bk_y), (fl_l, fl_y), (fl_l + 8, T)]), fill="#8a5630")
    ic.path(pts_d([(tr, T), (bk_r, bk_y), (fl_r, fl_y), (fl_r - 8, T)]), fill="#3e2412")
    ic.path(pts_d([(fl_l, fl_y), (fl_r, fl_y), (fl_r - 8, T), (fl_l + 8, T)]), fill="#4b2b15")
    # grain on the far wall: plumb, faint
    for x in range(int(bk_l) + 10, int(bk_r) - 4, 14):
        kit2.level_line(ic, x, bk_y + 4, x, fl_y - 2, "#6a3f20", 1.0, op=0.6)
    # the lip: a moulded frame round the opening (four mitred pieces, end grain light on the top)
    out_ = [(tl - 4, T + 1), (bk_l - 6, bk_y - lip + 2), (bk_r + 6, bk_y - lip + 2), (tr + 4, T + 1)]
    ins_ = [(tl + lip, T - 3), (bk_l + 4, bk_y + 1), (bk_r - 4, bk_y + 1), (tr - lip, T - 3)]
    pieces = [(out_[0], out_[1], ins_[1], ins_[0], "#b07a45"),    # left: lit
              (out_[1], out_[2], ins_[2], ins_[1], "#9c6a3a"),    # far
              (out_[2], out_[3], ins_[3], ins_[2], "#6e4322")]    # right: in shade
    frame = pts_d(out_) + pts_d(ins_)
    ic.path(frame, fill=dark, stroke=dark, sw=2.4, extra=EO + ' stroke-linejoin="round"')
    for p0, p1, p2, p3, col in pieces:
        ic.path(pts_d([p0, p1, p2, p3]), fill=col)
    if full:                                      # heaped up over the far lip, held by the front
        for (x, y, r, sd) in ((cx - 34, 50, 32, 51), (cx + 32, 44, 31, 52), (cx - 2, 60, 31, 53)):
            paper_ball(ic, x, y, r, sd)
    # front face + front lip in one solid, a plinth below
    face = [(tl, T), (tr, T), (br, B), (bl, B)]
    ic.solid(pts_d([(tl - 4, T - 4), (tr + 4, T - 4), (br + 1, B), (bl - 1, B)]), "#5a361b", dark, 1.2)
    ic.path(pts_d(face), fill="#1c0f06")
    # front lip: the top moulding seen face on, lighter, with a bright rounded nose
    ic.path(pts_d([(tl - 4, T - 4), (tr + 4, T - 4), (tr + 3, T + 6), (tl - 3, T + 6)]),
            fill=ic.lin([(0, "#e2b07a"), (0.4, "#b98049"), (1, "#7a4a24")], 0, T - 4, 0, T + 6))
    kit2.level_line(ic, tl - 2, T + 6, tr + 2, T + 6, "#2e190b", 1.0, op=0.8)
    # slats: seven walnut boards with dark gaps (the inside shows between them), each its own shade of the wood,
    # lit across its width (no highlight line beside the slanted edges, guide Q1)
    n, gp = 7, 4.0
    woods = ["#8a5630", "#7a4a28", "#93603a", "#80502b", "#8e5a33", "#76482a", "#875532"]
    for k in range(n):
        u0, u1 = k / n, (k + 1) / n
        x0t, x1t = lerp(tl, tr, u0) + (gp / 2 if k else 0), lerp(tl, tr, u1) - (gp / 2 if k < n - 1 else 0)
        x0b, x1b = lerp(bl, br, u0) + (gp / 2 if k else 0), lerp(bl, br, u1) - (gp / 2 if k < n - 1 else 0)
        lit = 0.18 - 0.36 * u0
        base = shade(woods[k], lit)
        ic.path(pts_d([(x0t, T + 6), (x1t, T + 6), (x1b, B), (x0b, B)]),
                fill=ic.lin([(0, shade(base, 0.12)), (0.5, base), (1, shade(base, -0.25))], x0t, 0, x1t, 0))
    # brass corner caps on the four front corners
    for (x, y, sx, sy) in ((tl - 4, T - 4, 1, 1), (tr + 4, T - 4, -1, 1)):
        cap = [(x, y), (x + sx * 22, y), (x + sx * 22, y + sy * 9), (x + sx * 9, y + sy * 9), (x + sx * 9 + sx * 0.6, y + sy * 22),
               (x + sx * 0.6, y + sy * 22)]
        x0c, x1c = min(x, x + sx * 22), max(x, x + sx * 22)
        ic.solid(pts_d(cap), ic.lin([(0, "#fff0b8"), (0.45, "#d4a640"), (1, "#7a5410")], x0c, y - 4, x1c, y + 22),
                 "#3a2604", 1.0)
        ic.path(circle_d(x + sx * 4.6, y + sy * 4.6, 2.2), fill="#5a3c08")
    # plinth: a darker band, wider than the face, lit on top
    pl = [(bl - 6, B), (br + 6, B), (br + 8, B + 14), (bl - 8, B + 14)]
    ic.solid(pts_d(pl), ic.lin([(0, "#7a4a26"), (1, "#3a2210")], 0, B, 0, B + 14), dark, 1.2)
    kit2.level_line(ic, bl - 4, B + 2, br + 4, B + 2, "#c08a52", 1.0, op=0.8)
    return ic.svg()


def circle_d(cx, cy, r):
    return pts_d(ell_pts(cx, cy, r, r, 0, 360, 24))


def a() -> str:
    return mesh()


def b() -> str:
    return rattan()


def c() -> str:
    return walnut()


DESIGNS = {"a": a, "b": b, "c": c}
