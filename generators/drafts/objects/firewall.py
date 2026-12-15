"""Firewall: three different objects.
a  Brick wall — a stretch of red brick in running bond with a stone coping, broken off in steps at one end, fire licking up behind it.
b  Portcullis gate — a stone gatehouse between two crenellated towers, the iron portcullis half lowered in the arch.
c  Knight's shield — a heater shield in blue with a gold chevron and roundels, a riveted steel rim.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, f, shade, mix
from .shapes import ellipse

TITLES = {"a": "Brick wall", "b": "Portcullis gate", "c": "Knight's shield"}

BRICK = ("#b8442a", "#a83a22", "#c4522e", "#9a3420", "#b04026")


def flame(ic, x, y, w, h, k):
    d = (f"M{f(x)} {f(y)}C{f(x - w * 0.6)} {f(y - h * 0.3)} {f(x - w * 0.3)} {f(y - h * 0.7)} {f(x + w * 0.05)} {f(y - h)}"
         f"C{f(x)} {f(y - h * 0.65)} {f(x + w * 0.5)} {f(y - h * 0.55)} {f(x + w * 0.45)} {f(y - h * 0.25)}"
         f"C{f(x + w * 0.62)} {f(y - h * 0.35)} {f(x + w * 0.6)} {f(y - h * 0.1)} {f(x + w * 0.55)} {f(y)}Z")
    ic.path(d, fill=ic.lin([(0, "#fff2a0"), (0.35, "#f8b81a"), (0.75, "#e8581a"), (1, "#a81a0a")], 0, y, 0, y - h))


def a() -> str:
    ic = Icon()
    ic.contact(128, 228, 116, 8, 0.6)
    # fire behind the wall
    ic.path(ellipse(128, 120, 104, 40), fill=ic.rad([(0, "#ffb040", 0.55), (1, "#ff6010", 0)], 128, 120, 104, sy=0.4))
    for k, (x, w, h) in enumerate(((40, 34, 64), (78, 44, 96), (124, 40, 78), (162, 46, 104), (204, 34, 60))):
        flame(ic, x, 120, w, h, k)
    # wall outline: stepped down at the right end, broken
    top, bot = 106, 218
    outline = [(14, top), (226, top), (226, 128), (240, 128), (240, bot), (14, bot)]
    ic.solid(poly(outline), "#e8dcc4", "#2a1206", 1.5)          # the mortar colour fills the wall
    rows = 7
    bh = (bot - top - 14) / rows
    for r in range(rows):
        y = top + 14 + r * bh
        off = 0 if r % 2 else -17
        x = 14 + off
        k = 0
        while x < 240:
            x0, x1 = max(x + 1.6, 15.5), min(x + 34 - 1.6, 238.5 if y > 128 else 224.5)
            if x1 - x0 > 4:
                col = BRICK[(r * 3 + k) % len(BRICK)]
                ic.path(rrect(x0, y + 1.6, x1 - x0, bh - 3.2, 1.2), fill=ic.lin([(0, shade(col, 0.2)), (1, shade(col, -0.25))], 0, y, 0, y + bh))
                ic.path(f"M{f(x0 + 1)} {f(y + 2.6)}H{f(x1 - 1)}", stroke=shade(col, 0.45), sw=1, op=0.8)
            x += 34; k += 1
    # stone coping along the top (also stepped)
    stone = ic.lin([(0, "#f2ece0"), (1, "#a89e88")], 0, top - 6, 0, top + 14)
    ic.solid(rrect(8, top - 6, 222, 20, 2), stone, "#2a2418", 1.3)
    ic.path(f"M12 {top - 4}H226", stroke="#fff", sw=1.2, op=0.8)
    for x in (64, 120, 176):
        ic.path(f"M{x} {top - 5}V{top + 13}", stroke="#8a806a", sw=1)
    return ic.svg()


def tower(ic, x, w, top, bot):
    stone = ic.lin([(0, "#f0e6d0"), (0.5, "#c8b896"), (1, "#7a6c52")], x, 0, x + w, 0)
    m = w / 5
    pts = [(x, bot), (x, top)]
    for k in range(5):
        y = top if k % 2 == 0 else top + 12
        pts += [(x + k * m, y), (x + (k + 1) * m, y)]
    pts += [(x + w, top), (x + w, bot)]
    ic.solid(poly(pts), stone, "#2a2418", 1.4)
    # coursed stone lines
    for k in range(1, 9):
        y = top + 12 + k * 16
        if y < bot - 4:
            ic.path(f"M{x + 1} {y}H{x + w - 1}", stroke="#8a7c62", sw=1)
            off = (k % 2) * w / 2
            ic.path(f"M{x + w / 4 + off / 2} {y - 16}V{y}", stroke="#8a7c62", sw=1)
    # arrow slit
    ic.path(rrect(x + w / 2 - 3, top + 34, 6, 26, 3), fill="#1a1610")


def b() -> str:
    ic = Icon()
    ic.contact(128, 228, 118, 8, 0.6)
    # central wall with the arch
    stone = ic.lin([(0, "#e8dcc2"), (1, "#9a8c70")], 0, 70, 0, 222)
    ic.solid(rrect(50, 74, 156, 148, 1), stone, "#2a2418", 1.4)
    for k in range(1, 9):
        y = 74 + k * 16
        ic.path(f"M51 {y}H205", stroke="#8a7c62", sw=1)
    # crenellations on the wall
    for k in range(6):
        ic.solid(rrect(54 + k * 26, 60, 16, 16, 1), stone, "#2a2418", 1.2)
    # the dark gateway, then the portcullis half lowered in it
    arch = "M84 222V150A44 44 0 0 1 172 150V222Z"
    ic.path(arch, fill=ic.lin([(0, "#0e0c0a"), (1, "#2a241c")], 0, 106, 0, 222))
    iron = lambda x0, x1: ic.lin([(0, "#2a2d31"), (0.4, "#8a9098"), (1, "#1a1c1f")], x0, 0, x1, 0)
    gy = 176
    for k in range(6):
        x = 90 + k * 15
        ic.solid(f"M{x - 3} 112V{gy}L{x} {gy + 9}L{x + 3} {gy}V112Z", iron(x - 3, x + 3), "#000", 0.9)
    for y in (126, 146, 166):
        ic.solid(rrect(86, y, 84, 6, 1), ic.lin([(0, "#8a9098"), (1, "#2a2d31")], 0, y, 0, y + 6), "#000", 0.9)
        for k in range(6):
            ic.path(circle(90 + k * 15, y + 3, 1.4), fill="#c4cad0")
    # voussoirs round the arch over the bars
    for k in range(9):
        import math
        a0 = math.radians(180 + k * 20); a1 = math.radians(180 + (k + 1) * 20)
        p = [(128 + 44 * math.cos(a0), 150 + 44 * math.sin(a0)), (128 + 56 * math.cos(a0), 150 + 56 * math.sin(a0)),
             (128 + 56 * math.cos(a1), 150 + 56 * math.sin(a1)), (128 + 44 * math.cos(a1), 150 + 44 * math.sin(a1))]
        ic.solid(poly(p), ic.lin([(0, "#f6eeda"), (1, "#b8a888")], 0, 94, 0, 150), "#2a2418", 1)
    tower(ic, 10, 54, 36, 222)
    tower(ic, 192, 54, 36, 222)
    # banners on the towers
    for x, col in ((37, "#2a52b8"), (219, "#c8282a")):
        ic.path(f"M{x} 36V8", stroke="#3a3d42", sw=2.4, extra=' stroke-linecap="round"')
        ic.solid(f"M{x + 1} 10H{x + 22}L{x + 16} 16L{x + 22} 22H{x + 1}Z", col, shade(col, -0.7), 0.9)
    return ic.svg()


SHIELD = "M36 36Q128 24 220 36V108C220 168 178 206 128 232C78 206 36 168 36 108Z"
FIELD = "M46 45Q128 34 210 45V108C210 162 172 196 128 220C84 196 46 162 46 108Z"


def chevron(apex=104, th=26, slope=0.805) -> str:
    """The chevron cut exactly along the field's curved edge: the arm ends follow FIELD's lower-left/right curve."""
    def bez(t):
        p0, p1, p2, p3 = (46, 108), (46, 162), (84, 196), (128, 220)
        u = 1 - t
        return tuple(u ** 3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3))
    pts = [bez(i / 400) for i in range(401)]
    above = lambda p, off: p[1] < apex + off + (128 - p[0]) * slope       # point above the line y = apex+off+...
    edge = [p for p in pts if not above(p, 0) and above(p, th)]
    def hit(off):                                                           # first sample on/below the line
        return next(p for p in pts if not above(p, off))
    left = [hit(0)] + edge + [hit(th)]
    right = [(256 - x, y) for x, y in left]
    out = [(128, apex)] + right + [(128, apex + th)] + left[::-1]
    return poly(out)


def c() -> str:
    ic = Icon()
    ic.contact(128, 236, 72, 6, 0.55)
    steel = ic.lin([(0, "#f6f8fa"), (0.4, "#b4bac1"), (1, "#4a5056")], 36, 24, 220, 232)
    ic.solid(SHIELD, steel, "#141517", 1.6)
    ic.path(FIELD, fill=ic.lin([(0, "#4a7ae0"), (0.5, "#1e48a8"), (1, "#0e2460")], 46, 40, 210, 220))
    # gold chevron (designed outline, flat cut ends at the field edge)
    gold = ic.lin([(0, "#fff0a8"), (0.45, "#e8b81a"), (1, "#8a5a0a")], 0, 90, 0, 190)
    ic.solid(chevron(), gold, "#4a3002", 1.1)
    # three roundels
    for x, y in ((90, 82), (166, 82), (128, 184)):
        ic.solid(circle(x, y, 13), ic.rad([(0, "#fff6c8"), (0.6, "#e8b81a"), (1, "#8a5a0a")], x - 4, y - 5, 16), "#4a3002", 1.1)
    # rivets round the rim
    import math
    pts = [(48, 40), (88, 34), (128, 32), (168, 34), (208, 40), (214, 80), (214, 120), (204, 160), (184, 190), (156, 214),
           (100, 214), (72, 190), (52, 160), (42, 120), (42, 80)]
    for x, y in pts:
        ic.solid(circle(x, y + 2, 2.8), ic.rad([(0, "#fff"), (1, "#5a6067")], x - 1, y + 1, 3.4), "#1d1f22", 0.7)
    # broad sheen across the top-left of the shield
    ic.path("M46 45Q128 34 210 45V60C150 52 90 70 46 120Z", fill="#fff", op=0.14)
    ic.path("M40 37.8Q128 26 216 37.8", stroke="#fff", sw=1.4, op=0.85, extra=' stroke-linecap="round"')
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
