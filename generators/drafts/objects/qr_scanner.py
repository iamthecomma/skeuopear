"""QR / barcode scanner (Qrca): three different objects.
a  Scanner gun — a yellow-and-black pistol-grip barcode scanner throwing a red laser line across a parcel label.
b  Luggage tag — a stitched tan leather luggage tag with a window holding a printed QR card, its strap and brass buckle.
c  Camera screen — the back of a silver compact camera, the screen framing a QR code inside green focus brackets.
"""
from __future__ import annotations
from .kit import Icon, rrect, circle, poly, f, shade
from .shapes import ellipse

TITLES = {"a": "Scanner gun", "b": "Luggage tag", "c": "Camera screen"}


def qr_modules(n=21, seed=7):
    """A fixed, QR-looking module pattern: three finder squares, timing lines, and a deterministic scatter elsewhere."""
    cells = set()
    def finder(ox, oy):
        for y in range(7):
            for x in range(7):
                if x in (0, 6) or y in (0, 6) or (2 <= x <= 4 and 2 <= y <= 4):
                    cells.add((ox + x, oy + y))
    finder(0, 0); finder(n - 7, 0); finder(0, n - 7)
    reserved = lambda x, y: (x < 8 and y < 8) or (x >= n - 8 and y < 8) or (x < 8 and y >= n - 8)
    for k in range(8, n - 8):
        if k % 2 == 0:
            cells.add((k, 6)); cells.add((6, k))
    s = seed
    for y in range(n):
        for x in range(n):
            if reserved(x, y) or x == 6 or y == 6:
                continue
            s = (s * 1103515245 + 12345) & 0x7FFFFFFF
            if (s >> 16) % 100 < 47:
                cells.add((x, y))
    return cells


def qr(ic, x, y, size, ink="#111", n=21):
    m = size / n
    for cx, cy in qr_modules(n):
        ic.path(f"M{f(x + cx * m)} {f(y + cy * m)}h{f(m + 0.05)}v{f(m + 0.05)}h{f(-m - 0.05)}Z", fill=ink)


def a() -> str:
    ic = Icon()
    ic.contact(128, 230, 112, 8, 0.6)
    # parcel corner with a white label and barcode
    ic.solid(poly([(96, 150), (248, 150), (248, 226), (96, 226)]), ic.lin([(0, "#d8a868"), (1, "#a8763a")], 0, 150, 0, 226), "#3a2008", 1.4)
    ic.path("M100 152H244", stroke="#f6dcae", sw=1.2, op=0.8)
    ic.path("M96 186H248", stroke="#b08048", sw=6, op=0.7)          # packing tape band
    ic.solid(rrect(124, 160, 104, 56, 3), ic.lin([(0, "#ffffff"), (1, "#e6e6e0")], 0, 160, 0, 216), "#5a5a54", 1)
    x = 132
    for k, w in enumerate((2, 1, 3, 1, 1, 2, 4, 1, 2, 1, 3, 1, 1, 2, 1, 3, 2, 1, 1, 2, 3, 1, 2, 1)):
        if k % 2 == 0:
            ic.path(rrect(x, 166, w * 1.6, 36, 0), fill="#111")
        x += w * 1.6 + 0.8
        if x > 220:
            break
    for k in range(6):
        ic.path(rrect(134 + k * 14, 205, 9, 4, 1), fill="#444")
    # laser fan from the scanner nose to the label, and the red line on it
    ic.path("M172 126L128 184H224Z", fill=ic.lin([(0, "#ff2a1a", 0.6), (1, "#ff2a1a", 0.12)], 0, 126, 0, 184))
    ic.path("M128 184H224", stroke="#ff1a0a", sw=2.4, extra=' stroke-linecap="round"')
    ic.path("M128 184H224", stroke="#ffd0c8", sw=0.9, extra=' stroke-linecap="round"')
    # the scanner: head pointing down-right, pistol grip, trigger
    with ic.group(transform="translate(22 0) rotate(28 70 110)"):
        ic.solid("M36 150L52 106H76L82 120L64 196Q62 204 54 204H40Q32 204 33 196Z",
                 ic.lin([(0, "#3a3d42"), (0.5, "#16171a"), (1, "#050506")], 32, 0, 82, 0), "#000", 1.4)        # grip
        ic.solid(rrect(62, 120, 10, 22, 4), ic.lin([(0, "#5a5f66"), (1, "#1a1c1f")], 62, 0, 72, 0), "#000", 1)  # trigger
        ic.solid("M20 70Q20 58 32 58H118Q132 58 136 72L140 96Q142 112 128 112H32Q20 112 20 100Z",
                 ic.lin([(0, "#ffe06a"), (0.45, "#f2b81a"), (1, "#8a5a0a")], 0, 58, 0, 112), "#2a1a02", 1.5)  # head
        ic.path("M30 60.6H118", stroke="#fff6c8", sw=1.4, op=0.85)
        ic.solid("M128 66H142Q148 66 148 74V96Q148 104 142 104H128Z", ic.lin([(0, "#2a2d31"), (1, "#0a0b0c")], 128, 0, 148, 0), "#000", 1.1)
        ic.path(rrect(140, 72, 6, 26, 2), fill=ic.lin([(0, "#ff8a7a"), (1, "#a8140a")], 0, 72, 0, 98))
        ic.path(rrect(36, 70, 30, 8, 4), fill="#2a1a02", op=0.8)
    return ic.svg()


def b() -> str:
    ic = Icon()
    ic.contact(122, 230, 92, 7, 0.55)
    # strap: a loop rising from the tag's hole, with a brass buckle
    ic.solid("M110 54C104 22 150 14 158 40L150 44C146 28 120 30 122 54Z", ic.lin([(0, "#c88a50"), (1, "#7a4a1e")], 0, 14, 0, 54), "#2a1406", 1.2)
    ic.solid(rrect(140, 30, 24, 16, 3), ic.lin([(0, "#fff0a8"), (0.5, "#d8b040"), (1, "#6a4a0a")], 0, 30, 0, 46), "#2a1c02", 1.1)
    ic.path(rrect(146, 35, 12, 6, 2), fill="#5a3a02")
    # tag body: a tall rounded tab with a clipped top, tan leather
    body = "M64 82L100 46H160L196 82V214Q196 226 184 226H76Q64 226 64 214Z"
    ic.solid(body, ic.lin([(0, "#e8b47a"), (0.5, "#b8763a"), (1, "#7a4214")], 64, 46, 196, 226), "#2a1406", 1.5)
    # stitching just inside the edge (small dashes, opaque)
    import math
    pts = [(72, 86), (103, 55), (157, 55), (188, 86), (188, 212), (182, 218), (78, 218), (72, 212)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        ln = math.hypot(x1 - x0, y1 - y0); n = int(ln // 7)
        for k in range(n):
            t0, t1 = k / n, (k + 0.55) / n
            ic.path(f"M{f(x0 + (x1 - x0) * t0)} {f(y0 + (y1 - y0) * t0)}L{f(x0 + (x1 - x0) * t1)} {f(y0 + (y1 - y0) * t1)}",
                    stroke="#fff0d8", sw=1.4, extra=' stroke-linecap="round"')
    # hole with a brass eyelet
    ic.solid(circle(130, 66, 9), ic.lin([(0, "#fff0a8"), (1, "#8a6a14")], 0, 57, 0, 75), "#2a1c02", 1)
    ic.path(circle(130, 66, 5), fill="#2a1406")
    # window with the QR card
    ic.solid(rrect(82, 98, 96, 110, 6), "#5a3010", "#2a1406", 1.2)
    ic.path(rrect(86, 102, 88, 102, 4), fill="#fffdf6")
    qr(ic, 94, 110, 72)
    ic.path(rrect(94, 188, 50, 5, 2.5), fill="#8a8a84")
    # clear plastic sheen over the window
    ic.path("M86 150L132 102H156L86 176Z", fill="#fff", op=0.22)
    ic.path("M68 84L101 50", stroke="#ffe8c8", sw=1.4, op=0.8, extra=' stroke-linecap="round"')
    return ic.svg()


def c() -> str:
    ic = Icon()
    ic.contact(128, 220, 116, 8, 0.6)
    # top plate details: mode dial and shutter button (behind the body's top edge)
    ic.solid(rrect(160, 40, 44, 16, 4), ic.lin([(0, "#e6e9ec"), (1, "#6a7077")], 0, 40, 0, 56), "#141517", 1.1)
    for k in range(9):
        ic.path(f"M{164 + k * 4.4} 42V54", stroke="#5a6067", sw=1)
    ic.solid(rrect(118, 44, 26, 12, 5), ic.lin([(0, "#fff"), (1, "#8a9098")], 0, 44, 0, 56), "#141517", 1)
    # silver body
    ic.solid(rrect(12, 52, 232, 160, 18), ic.lin([(0, "#f4f6f8"), (0.3, "#d4d8dc"), (0.75, "#9aa0a8"), (1, "#5a6067")], 0, 52, 0, 212),
             "#141517", 1.6)
    ic.path("M30 54.6H226", stroke="#fff", sw=1.4, op=0.9)
    # brushed lines on the right-hand grip area (opaque, a few)
    for k in range(6):
        ic.path(f"M200 {80 + k * 18}H234", stroke="#c4cad0", sw=0.8)
    # screen bezel + screen
    ic.solid(rrect(26, 66, 164, 132, 8), ic.lin([(0, "#2a2d31"), (1, "#0a0b0c")], 0, 66, 0, 198), "#000", 1.2)
    ic.path(rrect(34, 74, 148, 116, 3), fill=ic.lin([(0, "#3a4a5a"), (1, "#1a242e")], 0, 74, 0, 190))
    # the scene: a white card with the QR on it, slightly tilted
    with ic.group(transform="rotate(-6 108 132)"):
        ic.solid(rrect(64, 86, 88, 92, 4), "#f6f6f0", "#2a2d31", 0.8)
        qr(ic, 72, 94, 72)
    # green focus brackets and a small status row
    g = "#4ae070"
    for (x, y, sx, sy) in ((56, 80, 1, 1), (160, 80, -1, 1), (56, 184, 1, -1), (160, 184, -1, -1)):
        ic.path(f"M{x} {y + sy * 18}V{y}H{x + sx * 18}", stroke="#0a3a14", sw=5.4, extra=' stroke-linecap="square"')
        ic.path(f"M{x} {y + sy * 18}V{y}H{x + sx * 18}", stroke=g, sw=3, extra=' stroke-linecap="square"')
    ic.path(rrect(38, 78, 16, 6, 2), fill="#e8eef4", op=0.8)
    # glass reflection over the screen
    ic.path("M34 120L80 74H120L34 160Z", fill="#fff", op=0.08)
    # buttons on the right
    ic.solid(circle(216, 150, 18), ic.lin([(0, "#e6e9ec"), (1, "#6a7077")], 0, 132, 0, 168), "#141517", 1.2)
    ic.solid(circle(216, 150, 7), ic.lin([(0, "#fff"), (1, "#9aa0a8")], 0, 143, 0, 157), "#141517", 1)
    for y in (96, 186):
        ic.solid(rrect(206, y - 6, 20, 10, 5), ic.lin([(0, "#e6e9ec"), (1, "#6a7077")], 0, y - 6, 0, y + 4), "#141517", 1)
    return ic.svg()


DESIGNS = {"a": a, "b": b, "c": c}
