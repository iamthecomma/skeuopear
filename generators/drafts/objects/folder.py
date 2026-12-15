"""Folder: three different folders (folder_open.py draws the same three objects opened).
a  Manila file folder — warm card stock, a typed label on the tab, papers standing inside, scored fold lines.
b  Hanging file — green pressboard hung on two chrome rods with hooks, a clear index tab, slots punched along the hem.
c  Bookcloth portfolio — Mountain Lion blue cloth boards with brass corners and gilt rules, closed by a red ribbon bow.
"""
from __future__ import annotations
import math

from .kit import Icon, rrect, shade, f

TITLES = {"a": "Manila file folder", "b": "Hanging file", "c": "Bookcloth portfolio"}


# -- geometry for the fronts (a closed front is a rectangle, an open one a trapezoid leaning towards the viewer) ----
def rquad(pts, r) -> str:
    """A polygon with rounded corners (r per vertex, or one r for all)."""
    n = len(pts)
    rs = list(r) if isinstance(r, (list, tuple)) else [r] * n
    d = ""
    for i, (px, py) in enumerate(pts):
        out = []
        for qx, qy in (pts[i - 1], pts[(i + 1) % n]):
            dx, dy = qx - px, qy - py
            ln = math.hypot(dx, dy)
            out.append((px + dx / ln * rs[i], py + dy / ln * rs[i]))
        (ax, ay), (bx, by) = out
        d += f"{'M' if not d else 'L'}{f(ax)} {f(ay)}Q{f(px)} {f(py)} {f(bx)} {f(by)}"
    return d + "Z"


def inset_poly(pts, d):
    """The polygon moved inwards by d on every side (convex polygons)."""
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    s = 1 if area > 0 else -1
    lines = []
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy)
        lines.append(((x0 - dy / ln * s * d, y0 + dx / ln * s * d), (dx, dy)))
    out = []
    for i in range(n):
        (p, u), (q, v) = lines[i - 1], lines[i]
        den = u[0] * v[1] - u[1] * v[0]
        t = ((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / den
        out.append((p[0] + t * u[0], p[1] + t * u[1]))
    return out


def xs_at(quad, y):
    """Left and right x of a quad (TL, TR, BR, BL) at height y."""
    (tlx, tly), (trx, try_), (brx, bry), (blx, bly) = quad
    k = (y - tly) / (bly - tly)
    return tlx + (blx - tlx) * k, trx + (brx - trx) * k


def front_quad(open_, fy_closed, fy_open, x0, x1, bx0, bx1, spread=10, bottom=216):
    """Closed: the front stands straight. Open: it leans forward, so its top is lower and wider than its bottom."""
    if open_:
        return [(x0 - spread, fy_open), (x1 + spread, fy_open), (bx1, bottom), (bx0, bottom)]
    return [(x0, fy_closed), (x1, fy_closed), (bx1, bottom), (bx0, bottom)]


# -- shared parts ------------------------------------------------------------------------------------------------
def paper(ic, x, y, w, h, tone, rot, lines=6, rim="#776d58"):
    """A sheet standing in the folder: its own shadow on whatever is behind, a crisp rim and typed lines."""
    cx, cy = x + w / 2, y + h / 2
    ink = shade(tone, -0.5)
    with ic.group(transform=f"rotate({f(rot)} {f(cx)} {f(cy)})"):
        ic.path(rrect(x + 2, y + 2.5, w, h, 2), fill="#000", op=0.16)
        ic.solid(rrect(x, y, w, h, 2), ic.lin([(0, shade(tone, 0.55)), (0.3, tone), (1, shade(tone, -0.1))], 0, y, 0, y + h),
                 rim, 0.65)
        for i in range(lines):
            ww = (w - 24) * (0.5 if i % 4 == 3 else 0.86 if i % 2 else 1)
            ic.path(rrect(x + 12, y + 11 + i * 7.5, ww, 2.4, 1.2), fill=ink)


def fold_shade(ic, x0, x1, fy, depth=20, col="#000", op=0.26):
    """Deep inside the folder, just above the front's top edge, the papers are in shade."""
    ic.path(rrect(x0, fy - depth, x1 - x0, depth + 2, 0), fill=ic.lin([(0, col, 0), (1, col, op)], 0, fy - depth, 0, fy))


def top_light(ic, pts, colour, r=6, sw=1.4, op=0.85):
    """The thin light rim just inside the top edge of a front."""
    (ax, ay), (bx, by) = inset_poly(pts, 1.6)[:2]
    ic.path(f"M{f(ax + r)} {f(ay)}H{f(bx - r)}", stroke=colour, sw=sw, op=op, extra=' stroke-linecap="round"')


def scores(ic, pts, ys, dark, light):
    """Scored crease lines near the bottom (repeated, crisp)."""
    for y in ys:
        l, r = xs_at(pts, y)
        ic.path(f"M{f(l + 5)} {f(y)}H{f(r - 5)}", stroke=dark, sw=1.1)
        ic.path(f"M{f(l + 5)} {f(y + 1.3)}H{f(r - 5)}", stroke=light, sw=0.9)


# -- a: manila file folder ---------------------------------------------------------------------------------------
def manila(open_=False) -> str:
    ic = Icon()
    manila_into(ic, open_)
    return ic.svg()


def manila_into(ic, open_=False, sheets=None, front_extra=None, level=False):
    """The approved folder a, drawn into an Icon: KDE special folders (kde_folders.py) reuse it with their own contents
    (`sheets` replaces the papers: a callable drawing what stands inside) and `front_extra` (drawn on top of the front).
    level=True (round AC, 2026-11-25): the papers stand straight, staggered in height instead of tilted a few degrees (guide
    Q5); the default keeps the approved drawing byte for byte."""
    rim = "#5b3d14"
    ic.contact(128, 219, 112, 9, 0.55)
    back = ("M22 72Q22 62 32 62H36L42 47Q44 41 51 41H99Q106 41 108 47L114 62H224Q234 62 234 72V204"
            "Q234 214 224 214H32Q22 214 22 204Z")
    ic.solid(back, ic.lin([(0, "#e0bf79"), (1, "#a37d3c")], 0, 41, 0, 214), rim, 1.3)
    ic.path("M45 47.6Q47 43.6 52 43.6H98Q103 43.6 105 47.6", stroke="#fff2cf", sw=1.3, op=0.75, extra=' stroke-linecap="round"')
    ic.path("M116 63.8H224Q231.6 63.8 232.2 70", stroke="#fff2cf", sw=1.3, op=0.6, extra=' stroke-linecap="round"')
    # typed label on the tab
    ic.solid(rrect(50, 47.5, 49, 11, 1.5), "#fbf8ee", "#8a7a55", 0.6)
    ic.path(rrect(54.5, 50.6, 28, 2.2, 1.1), fill="#45454f")
    ic.path(rrect(54.5, 54.2, 18, 2.2, 1.1), fill="#45454f")
    # papers standing inside
    if callable(sheets):
        sheets(ic)
    else:
        if level:
            sheets = ((32, 72, 150, 128, "#f7f4ec", 0), (72, 80, 150, 120, "#e2edf7", 0), (164, 62, 38, 46, "#f6e39a", 0))
            if open_:
                sheets = tuple((x, y - 8, w, h + 8, t, 0) for x, y, w, h, t, _ in sheets)
        elif open_:
            sheets = ((30, 64, 154, 140, "#f7f4ec", -4.5), (72, 70, 152, 134, "#e2edf7", 3.2), (162, 54, 40, 46, "#f6e39a", 10))
        else:
            sheets = ((36, 72, 154, 130, "#f7f4ec", -2.2), (68, 78, 154, 124, "#e2edf7", 1.6), (160, 64, 40, 46, "#f6e39a", 6))
        for x, y, w, h, tone, rot in sheets:
            paper(ic, x, y, w, h, tone, rot, lines=3 if w < 60 else 6)
    pts = front_quad(open_, 94, 116, 18, 238, 20 if open_ else 18, 236 if open_ else 238, spread=10)
    fold_shade(ic, 22, 234, pts[0][1], col="#3a2408", op=0.3)
    # the front: lighter card, catching the light (more so when it leans towards the viewer)
    top = "#fbe6b1" if open_ else "#f2d797"
    ic.solid(rquad(pts, [3, 3, 11, 11]), ic.lin([(0, top), (0.55, "#e0bd76"), (1, "#c49b52")], 0, pts[0][1], 0, 216), rim, 1.3)
    ic.path(rquad(pts, [3, 3, 11, 11]), fill=ic.rad([(0, "#fff", 0.2), (1, "#fff", 0)], 104, pts[0][1] + 40, 150, sy=0.55))
    top_light(ic, pts, "#fff8e2")
    scores(ic, pts, (199, 205), "#9a7637", "#f6e0ab")
    if front_extra:
        front_extra(ic, pts)
    return pts


# -- b: hanging file ---------------------------------------------------------------------------------------------
G1, G2, G3, GRIM = "#5aa870", "#30804a", "#1d5832", "#0e2c19"


def hooks(ic, y, xl, xr, reach, drop, sw):
    """A chrome rod's two ends sticking out of the hem, bent down into hooks."""
    for side in (-1, 1):
        x0 = xl if side < 0 else xr
        xe = x0 + side * reach
        d = (f"M{f(x0 - side * 18)} {f(y)}H{f(xe)}Q{f(xe + side * sw * 1.6)} {f(y)} {f(xe + side * sw * 1.6)} "
             f"{f(y + sw * 1.6)}V{f(y + drop)}")
        ic.path(d, stroke="#17191c", sw=sw + 2.6, extra=' stroke-linecap="round" stroke-linejoin="round"')
        ic.path(d, stroke=ic.lin([(0, "#fdfdfe"), (0.45, "#b9bec5"), (1, "#5d636b")], 0, y - sw / 2, 0, y + sw / 2), sw=sw,
                extra=' stroke-linecap="round" stroke-linejoin="round"')
        ic.path(f"M{f(x0)} {f(y - sw * 0.22)}H{f(xe)}", stroke="#fff", sw=sw * 0.22, op=0.9, extra=' stroke-linecap="round"')


def hem(ic, pts, h, light):
    """The pressboard folded over its rod: a band along the top with a crisp fold line under it."""
    y0 = pts[0][1]
    l1, r1 = xs_at(pts, y0 + h)
    band = rquad([pts[0], pts[1], (r1, y0 + h), (l1, y0 + h)], [3, 3, 0, 0])
    ic.path(band, fill=ic.lin([(0, light), (1, G2)], 0, y0, 0, y0 + h))
    ic.path(f"M{f(l1 + 1)} {f(y0 + h)}H{f(r1 - 1)}", stroke=GRIM, sw=1.3, op=0.55)
    ic.path(f"M{f(l1 + 1)} {f(y0 + h + 1.4)}H{f(r1 - 1)}", stroke="#8fd0a2", sw=0.9, op=0.5)


def hanging(open_=False) -> str:
    ic = Icon()
    ic.contact(128, 219, 100, 8, 0.5)
    back = [(30, 54), (226, 54), (222, 212), (34, 212)]
    hooks(ic, 60, xs_at(back, 60)[0], xs_at(back, 60)[1], 14, 10, 5)
    ic.solid(rquad(back, [3, 3, 9, 9]), ic.lin([(0, G2), (1, shade(G3, -0.15))], 0, 54, 0, 212), GRIM, 1.3)
    hem(ic, back, 12, shade(G1, 0.05))
    top_light(ic, back, "#b6e6c3", r=4, op=0.6)
    # clear plastic index tab clipped into the back's hem, with a printed label slipped in
    tab = rquad([(150, 24), (206, 24), (206, 62), (150, 62)], [6, 6, 0, 0])
    ic.path(tab, fill="#e9f3f7", op=0.42, stroke="#3d5058", sw=1.2)
    ic.solid(rquad([(155, 30), (201, 30), (201, 46), (155, 46)], 1.5), "#fdfcf6", "#7a8a90", 0.5)
    ic.path(rquad([(155, 30), (162, 30), (162, 46), (155, 46)], [1.5, 0, 0, 1.5]), fill="#e8743a")
    ic.path(rrect(166, 34.2, 28, 2.3, 1.1), fill="#45454f")
    ic.path(rrect(166, 39, 19, 2.3, 1.1), fill="#45454f")
    ic.path("M153.5 33V58", stroke="#fff", sw=1.6, op=0.75, extra=' stroke-linecap="round"')
    ic.path("M156 26.5H200", stroke="#fff", sw=1.1, op=0.7, extra=' stroke-linecap="round"')
    # papers inside: white, manila, pink
    if open_:
        sheets = ((44, 68, 140, 132, "#f7f4ec", -4), (86, 62, 128, 138, "#f1dca2", 3.5), (60, 78, 122, 120, "#f4d3d9", -1))
    else:
        sheets = ((52, 70, 140, 130, "#f7f4ec", -1.6), (82, 64, 126, 136, "#f1dca2", 2), (66, 74, 118, 120, "#f4d3d9", -3))
    for x, y, w, h, tone, rot in sheets:
        paper(ic, x, y, w, h, tone, rot)
    fy = 104 if open_ else 86
    pts = [(10, fy), (246, fy), (226, 214), (30, 214)] if open_ else [(22, fy), (234, fy), (230, 214), (26, 214)]
    fold_shade(ic, 30, 226, fy, col="#06180c", op=0.34)
    hooks(ic, fy + 6, pts[0][0] + 2, pts[1][0] - 2, 16 if open_ else 13, 12, 6)
    ic.solid(rquad(pts, [3, 3, 10, 10]), ic.lin([(0, shade(G1, 0.1 if open_ else 0)), (0.5, G2), (1, G3)], 0, fy, 0, 214), GRIM, 1.3)
    ic.path(rquad(pts, [3, 3, 10, 10]), fill=ic.rad([(0, "#fff", 0.16), (1, "#fff", 0)], 100, fy + 46, 140, sy=0.55))
    hem(ic, pts, 14, shade(G1, 0.18))
    top_light(ic, pts, "#c8f0d3", r=4)
    # slots punched along the hem, for the index tab
    l, r = xs_at(pts, fy + 6)
    n = int((r - l - 30) // 13)
    x = (l + r) / 2 - n * 13 / 2
    for i in range(n + 1):
        ic.path(rrect(x + i * 13 - 3.2, fy + 5, 6.4, 3.2, 1.6), fill="#0b2213")
        ic.path(f"M{f(x + i * 13 - 2.4)} {f(fy + 9.1)}H{f(x + i * 13 + 2.4)}", stroke="#9fd8b0", sw=0.8, extra=' stroke-linecap="round"')
    scores(ic, pts, (195, 200.5, 206), "#164227", "#5c9f70")
    return ic.svg()


# -- c: bookcloth portfolio --------------------------------------------------------------------------------------
C1, C2, C3, CRIM = "#7fb7ea", "#3d7ec4", "#24508a", "#0d2340"
RIB = "#3c0a10"


def ribbon_fill(ic, y0, y1):
    return ic.lin([(0, "#dc5560"), (0.5, "#b02f3b"), (1, "#7a1823")], 0, y0, 0, y1)


def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return tuple(u ** 3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3))


def ribbon_band(p0, p1, p2, p3, w, n=48) -> str:
    """A flat ribbon of width w following a cubic curve, ending in a swallowtail cut."""
    left, right = [], []
    for i in range(n + 1):
        t = i / n
        x, y = bez(p0, p1, p2, p3, t)
        x2, y2 = bez(p0, p1, p2, p3, min(1, t + 1e-3)) if t < 1 else (x, y)
        if t == 1:
            xa, ya = bez(p0, p1, p2, p3, 1 - 1e-3); dx, dy = x - xa, y - ya
        else:
            dx, dy = x2 - x, y2 - y
        ln = math.hypot(dx, dy)
        nx, ny = -dy / ln * w / 2, dx / ln * w / 2
        left.append((x + nx, y + ny)); right.append((x - nx, y - ny))
    ex, ey = p3
    xa, ya = bez(p0, p1, p2, p3, 1 - 1e-3)
    ln = math.hypot(ex - xa, ey - ya)
    notch = (ex - (ex - xa) / ln * w * 1.1, ey - (ey - ya) / ln * w * 1.1)
    pts = left + [notch] + right[::-1]
    return "M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts) + "Z"


def corner(ic, p, q1, q2, ln=26):
    """A brass corner protector folded round the board's corner p (q1, q2 = the neighbouring corners)."""
    def toward(q, k):
        dx, dy = q[0] - p[0], q[1] - p[1]
        L = math.hypot(dx, dy)
        return p[0] + dx / L * k, p[1] + dy / L * k
    a, b = toward(q1, ln), toward(q2, ln)
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    ic.solid(rquad([p, a, b], [5, 1.2, 1.2]), ic.lin([(0, "#fff0c2"), (0.45, "#d6a845"), (1, "#8a5f17")], p[0], p[1] - 6, mx, my + 6),
             "#4a3208", 1.1)
    a2, b2 = toward(q1, ln - 4.5), toward(q2, ln - 4.5)
    ic.path(f"M{f(a2[0])} {f(a2[1])}L{f(b2[0])} {f(b2[1])}", stroke="#fff6d6", sw=1, op=0.8, extra=' stroke-linecap="round"')


def portfolio(open_=False) -> str:
    ic = Icon()
    ic.contact(128, 220, 110, 9, 0.55)
    back = ("M24 62Q24 54 32 54H140L146 44Q149 38 156 38H204Q211 38 214 44L220 54H224Q232 54 232 62V206"
            "Q232 214 224 214H32Q24 214 24 206Z")
    ic.solid(back, ic.lin([(0, C2), (1, shade(C3, -0.25))], 0, 38, 0, 214), CRIM, 1.3)
    # the inside of the back board: cream lining paper, cloth turned over its edges
    lining = ("M30 67Q30 61 36 61H144L150 50Q152 45 157 45H203Q208 45 210 50L216 61H220Q226 61 226 67V214H30Z")
    ic.path(lining, fill=ic.lin([(0, "#f5eedb"), (1, "#cfc09a")], 0, 45, 0, 214))
    ic.path("M146.5 41.6Q149.5 40.4 156 40.4H204Q209 40.4 211.5 42", stroke="#bfe0ff", sw=1.2, op=0.7, extra=' stroke-linecap="round"')
    if open_:
        sheets = ((38, 66, 150, 140, "#f7f4ec", -3.5), (74, 62, 150, 142, "#eef3e4", 3))
    else:
        sheets = ((40, 70, 150, 130, "#f7f4ec", -2), (74, 66, 150, 132, "#eef3e4", 2.4))
    for x, y, w, h, tone, rot in sheets:
        paper(ic, x, y, w, h, tone, rot)
    pts = front_quad(open_, 78, 120, 18, 238, 18, 238, spread=12)
    fold_shade(ic, 30, 226, pts[0][1], col="#2a1e08", op=0.3)
    # the front board: dyed bookcloth, gentle bulge, gilt double rule tooled into it
    ic.solid(rquad(pts, 6), ic.lin([(0, shade(C1, 0.12) if open_ else C1), (0.5, C2), (1, C3)], 0, pts[0][1], 0, 216), CRIM, 1.3)
    ic.path(rquad(pts, 6), fill=ic.rad([(0, "#fff", 0.2), (1, "#fff", 0)], 100, pts[0][1] + 40, 150, sy=0.55))
    for d, sw in ((11, 1.4), (15, 0.8)):
        q = inset_poly(pts, d)
        ic.path(rquad(q, 2), stroke=C3, sw=sw + 0.9, extra=' transform="translate(0 0.8)"')
        ic.path(rquad(q, 2), stroke="#e9c86c", sw=sw)
    top_light(ic, pts, "#d8edff")
    for i in range(4):
        corner(ic, pts[i], pts[i - 1], pts[(i + 1) % 4])
    # ribbon: comes through a slit near the fore-edge
    my = (pts[0][1] + 216) / 2 + 4
    sx = xs_at(pts, my)[1] - 30
    ic.path(rrect(sx - 1.5, my - 4.5, 3, 9, 1.5), fill=CRIM)
    if open_:   # untied: the loose end lies across the board in an S, casting a small shadow
        band = ribbon_band((sx, my), (sx - 22, my + 16), (sx - 44, my + 2), (sx - 82, my + 24), 8)
        ic.path(band, fill="#000", op=0.28, extra=' transform="translate(1.6 2.4)"')
        ic.solid(band, ribbon_fill(ic, my - 6, my + 40), RIB, 1)
        ic.solid(rrect(sx - 3, my - 5, 6, 10, 2), ribbon_fill(ic, my - 5, my + 5), RIB, 0.8)
    else:       # tied in a bow at the fore-edge
        kx, ky = sx + 18, my
        ic.solid(rrect(sx, ky - 4, kx - sx, 8, 1), ribbon_fill(ic, ky - 4, ky + 4), RIB, 1)
        tails = (f"M{f(kx - 4)} {f(ky + 2)}L{f(kx - 20)} {f(ky + 42)}L{f(kx - 14)} {f(ky + 38)}L{f(kx - 10)} {f(ky + 46)}L{f(kx + 4)} {f(ky + 4)}Z",
                 f"M{f(kx - 1)} {f(ky + 4)}L{f(kx + 14)} {f(ky + 42)}L{f(kx + 16)} {f(ky + 34)}L{f(kx + 24)} {f(ky + 36)}L{f(kx + 6)} {f(ky + 1)}Z")
        for t in tails:
            ic.solid(t, ribbon_fill(ic, ky, ky + 46), RIB, 1)
        loops = ((f"M{f(kx)} {f(ky)}C{f(kx - 14)} {f(ky - 22)} {f(kx - 38)} {f(ky - 22)} {f(kx - 38)} {f(ky - 8)}"
                  f"C{f(kx - 38)} {f(ky + 4)} {f(kx - 18)} {f(ky + 6)} {f(kx)} {f(ky)}Z",
                  f"M{f(kx - 5)} {f(ky - 2)}C{f(kx - 16)} {f(ky - 14)} {f(kx - 30)} {f(ky - 14)} {f(kx - 30)} {f(ky - 7)}"
                  f"C{f(kx - 30)} {f(ky - 1)} {f(kx - 18)} {f(ky + 1)} {f(kx - 5)} {f(ky - 2)}Z"),
                 (f"M{f(kx)} {f(ky)}C{f(kx + 14)} {f(ky - 20)} {f(kx + 30)} {f(ky - 18)} {f(kx + 28)} {f(ky - 4)}"
                  f"C{f(kx + 26)} {f(ky + 8)} {f(kx + 12)} {f(ky + 8)} {f(kx)} {f(ky)}Z",
                  f"M{f(kx + 5)} {f(ky - 2)}C{f(kx + 15)} {f(ky - 12)} {f(kx + 23)} {f(ky - 11)} {f(kx + 22)} {f(ky - 4)}"
                  f"C{f(kx + 21)} {f(ky + 2)} {f(kx + 14)} {f(ky + 2)} {f(kx + 5)} {f(ky - 2)}Z"))
        for outer, inner in loops:
            ic.solid(outer, ribbon_fill(ic, ky - 22, ky + 8), RIB, 1)
            ic.path(inner, fill="#64121c")
        ic.path(f"M{f(kx - 8)} {f(ky - 9)}C{f(kx - 16)} {f(ky - 17)} {f(kx - 30)} {f(ky - 18)} {f(kx - 34)} {f(ky - 11)}",
                stroke="#f6aeb2", sw=1, extra=' stroke-linecap="round"')
        ic.solid(rrect(kx - 7, ky - 7, 14, 14, 4), ribbon_fill(ic, ky - 7, ky + 7), RIB, 1)
        ic.path(f"M{f(kx - 4)} {f(ky - 4.6)}H{f(kx + 3)}", stroke="#f6aeb2", sw=1, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": manila, "b": hanging, "c": portfolio}
