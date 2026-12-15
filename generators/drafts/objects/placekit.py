"""Places kit (round AC, session IC1, 2026-11-25): the Mountain Lion special folders drawn on the approved manila folder.

The user (Theme Drafts, 2026-11-25): folder a + folder-open a — "Use these two for the whole folder section, all folders that
have symbols in them should follow this style"; every special folder — "Follow folder and folder-open. Be careful with the
central logo/icon, it needs to be perfectly smooth on the edges, sometimes edges are looking rough".

So every design of every special folder is `folder.manila_into` (papers level: guide Q5) and the three designs differ in how
the meaning is shown:
  a  Pressed      — the symbol blind-debossed into the centre of the card front (the Mountain Lion way, in manila).
  b  Object       — the meaning as a real object standing in front of the folder (the formula of the approved KDE places:
                    hourglass, pocket watch, star sticker, wax seal); the object lives in the part's own module.
  c  Enamel badge — a round brass-rimmed enamel badge pressed onto the front, the symbol in white on the folder's colour,
                    so the colour alone tells the folders apart at 16 px.

Symbols are never strokes: each is built from shapes in a 100-unit box with Qt's path booleans (QPainterPath united /
subtracted, round-capped outlines from QPainterPathStroker) and written out as one filled outline (even-odd), so every
edge is a true, evenly thick curve. No QGuiApplication is needed for QPainterPath.
"""
from __future__ import annotations
import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QPainterPath, QPainterPathStroker, QTransform

from .kit import Icon, circle, f, mix, shade
from . import folder, kit2

# ------------------------------------------------------------------------------------------------ path construction
def P() -> QPainterPath:
    p = QPainterPath()
    p.setFillRule(Qt.WindingFill)
    return p


def rect(x, y, w, h, r=0.0) -> QPainterPath:
    p = P()
    if r:
        p.addRoundedRect(QRectF(x, y, w, h), r, r)
    else:
        p.addRect(QRectF(x, y, w, h))
    return p


def disc(cx, cy, r, ry=None) -> QPainterPath:
    p = P()
    p.addEllipse(QPointF(cx, cy), r, ry if ry is not None else r)
    return p


def polygon(pts, r=0.0) -> QPainterPath:
    """A polygon; r > 0 rounds every corner (quadratic corners)."""
    p = P()
    n = len(pts)
    if not r:
        p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        p.closeSubpath()
        return p
    def tw(a, b, k):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        k = min(k, L / 2.2)
        return a[0] + dx / L * k, a[1] + dy / L * k
    for i in range(n):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
        s, e = tw(b, a, r), tw(b, c, r)
        (p.moveTo if i == 0 else p.lineTo)(*s)
        p.quadTo(QPointF(*b), QPointF(*e))
    p.closeSubpath()
    return p


def line(pts, w, cap=Qt.RoundCap, join=Qt.RoundJoin, closed=False) -> QPainterPath:
    """The filled outline of a polyline of width w (round caps and joins): a designed shape, not a stroke."""
    src = QPainterPath()
    src.moveTo(*pts[0])
    for q in pts[1:]:
        src.lineTo(*q)
    if closed:
        src.closeSubpath()
    return outline(src, w, cap, join)


def outline(src: QPainterPath, w, cap=Qt.RoundCap, join=Qt.RoundJoin) -> QPainterPath:
    st = QPainterPathStroker()
    st.setWidth(w)
    st.setCapStyle(cap)
    st.setJoinStyle(join)
    return st.createStroke(src).simplified()


def arc(cx, cy, r, a0, a1) -> QPainterPath:
    """An open arc path (degrees, clockwise from 3 o'clock, screen coordinates) to give to outline()."""
    p = QPainterPath()
    p.arcMoveTo(QRectF(cx - r, cy - r, 2 * r, 2 * r), -a0)
    p.arcTo(QRectF(cx - r, cy - r, 2 * r, 2 * r), -a0, -(a1 - a0))
    return p


def U(*ps) -> QPainterPath:
    out = P()
    for p in ps:
        out = out.united(p)
    return out.simplified()


def D(a, *bs) -> QPainterPath:
    for b in bs:
        a = a.subtracted(b)
    return a.simplified()


def rotated(p: QPainterPath, deg, cx=50, cy=50) -> QPainterPath:
    t = QTransform()
    t.translate(cx, cy)
    t.rotate(deg)
    t.translate(-cx, -cy)
    return t.map(p)


def to_d(p: QPainterPath, cx, cy, size, dx=0.0, dy=0.0) -> str:
    """SVG path data of a 100-box symbol drawn `size` units wide centred on (cx, cy), shifted by (dx, dy)."""
    k = size / 100.0
    ox, oy = cx - 50 * k + dx, cy - 50 * k + dy
    out, i, n = [], 0, p.elementCount()
    while i < n:
        e = p.elementAt(i)
        X, Y = ox + e.x * k, oy + e.y * k
        if e.type == QPainterPath.ElementType.MoveToElement:
            if out:
                out.append("Z")
            out.append(f"M{f(X)} {f(Y)}")
            i += 1
        elif e.type == QPainterPath.ElementType.LineToElement:
            out.append(f"L{f(X)} {f(Y)}")
            i += 1
        else:                                        # CurveTo + two CurveToData
            c2, c3 = p.elementAt(i + 1), p.elementAt(i + 2)
            out.append(f"C{f(X)} {f(Y)} {f(ox + c2.x * k)} {f(oy + c2.y * k)} {f(ox + c3.x * k)} {f(oy + c3.y * k)}")
            i += 3
    return "".join(out) + "Z"


EO = ' fill-rule="evenodd"'


# ------------------------------------------------------------------------------------------------------------ symbols
def sym_applications():
    """A capital A with a flat top and round feet, its crossbar a ruler with three notches."""
    a = line([(18, 90), (50, 12), (82, 90)], 17)
    bar = rect(26, 56, 48, 13, 3)
    return D(U(a, bar), polygon([(43, 47), (57, 47), (50, 30)], 2),
             *[rect(34 + i * 12, 56, 3.4, 6, 1.2) for i in range(3)])


def sym_burn():
    """The radiation trefoil: three blades and a hub."""
    blades = []
    for c in (90, 210, 330):
        p = P()
        p.moveTo(50, 50)
        p.arcTo(QRectF(4, 4, 92, 92), -(c - 30), -60)
        p.closeSubpath()
        blades.append(p)
    return U(D(U(*blades), disc(50, 50, 17)), disc(50, 50, 10))


def sym_desktop():
    """A display on a stand: bezel with the screen cut out, a little window on the screen, neck and foot."""
    body = D(rect(6, 12, 88, 60, 7), rect(15, 21, 70, 42, 2.5))
    win = D(rect(24, 29, 34, 24, 2.5), rect(27, 36, 28, 14, 1))
    return U(body, win, rect(43, 71, 14, 11), rect(26, 81, 48, 9, 4.5))


def sym_development():
    """Code: angle brackets round a slash, </>, each a round-ended bar of one even width."""
    w = 13
    return U(line([(30, 26), (8, 50), (30, 74)], w), line([(70, 26), (92, 50), (70, 74)], w), line([(58, 16), (42, 84)], w))


def sym_documents():
    """A page with its corner turned down (a separate flap, a gap between) and three lines of type cut through it."""
    page = polygon([(18, 6), (58, 6), (82, 30), (82, 94), (18, 94)], 5)
    page = D(page, polygon([(54, 2), (86, 34), (54, 34)]), *[rect(29, 48 + i * 14, 42 - (16 if i == 2 else 0), 7, 3.5)
                                                               for i in range(3)])
    flap = polygon([(61, 9), (79, 27), (61, 27)], 2.5)
    return U(page, flap)


def sym_download():
    """An arrow coming down into an open tray."""
    shaft = rect(41, 6, 18, 40, 4)
    head = polygon([(20, 40), (80, 40), (50, 70)], 5)
    tray = line([(12, 64), (12, 88), (88, 88), (88, 64)], 13)
    return U(shaft, head, tray)


def sym_locked():
    """A padlock, shut: shackle, body, keyhole."""
    shackle = outline(_shackle(), 13)
    body = rect(14, 42, 72, 52, 9)
    return D(U(shackle, body), U(disc(50, 62, 8), polygon([(45, 64), (55, 64), (58, 82), (42, 82)], 2)))


def _shackle():
    p = QPainterPath()
    p.moveTo(31, 48)
    p.lineTo(31, 32)
    p.arcTo(QRectF(31, 12, 38, 38), 180, -180)
    p.lineTo(69, 48)
    return p


def sym_music():
    """Two beamed eighth notes."""
    h1 = rotated(disc(30, 78, 15, 10.5), -22, 30, 78)
    h2 = rotated(disc(72, 68, 15, 10.5), -22, 72, 68)
    s1, s2 = rect(37.5, 22, 8, 56, 2), rect(79.5, 12, 8, 56, 2)
    beam = polygon([(37.5, 18), (87.5, 6), (87.5, 22), (37.5, 34)], 1.5)
    return U(h1, h2, s1, s2, beam)


def sym_network():
    """A globe: meridian, equator and two parallels cut through a disc."""
    g = disc(50, 50, 45)
    cuts = U(outline(_ell(50, 50, 21, 45), 7), rect(46.5, 2, 7, 96), rect(2, 46.5, 96, 7),
             outline(_chord(25), 6.5), outline(_chord(75), 6.5))
    return D(g, cuts)


def _ell(cx, cy, rx, ry):
    p = QPainterPath()
    p.addEllipse(QPointF(cx, cy), rx, ry)
    return p


def _chord(y):
    p = QPainterPath()
    p.moveTo(2, y)
    p.cubicTo(30, y + (6 if y > 50 else -6) * -1, 70, y + (6 if y > 50 else -6) * -1, 98, y)
    return p


def sym_pictures():
    """A camera: body with the viewfinder hump, a lens ring and a flash window."""
    body = U(rect(6, 28, 88, 58, 9), rect(32, 16, 36, 18, 5))
    lens = D(disc(50, 58, 23), disc(50, 58, 15.5))
    return U(D(body, disc(50, 58, 23), rect(71, 36, 13, 8, 2.5)), D(disc(50, 58, 11), disc(46, 54, 4)), D(lens, disc(50, 58, 99)))


def sym_publicshare():
    """Two people side by side, the front one overlapping the other: shared with everyone. Each head stands clear of its
    shoulders (a neck gap), and the front person is cut out of the back one with a gap, so the two never merge."""
    def person(cx, top, s=1.0):
        head = disc(cx, top + 14 * s, 13 * s)
        body = D(U(rect(cx - 29 * s, top + 32 * s, 58 * s, 50 * s, 24 * s), rect(cx - 29 * s, top + 58 * s, 58 * s, 24 * s, 3 * s)),
                 disc(cx, top + 14 * s, 18 * s))
        gap = U(disc(cx, top + 14 * s, 19 * s), rect(cx - 34 * s, top + 27 * s, 68 * s, 60 * s, 28 * s))
        return U(head, body), gap
    back, _ = person(68, 2, 0.84)
    front, gap = person(38, 14, 0.92)
    return U(D(back, gap), front)


def sym_remote():
    """A transmitter dot sending two arcs of signal upwards: a place reached over the air."""
    dot = disc(50, 78, 10)
    a1 = outline(arc(50, 78, 30, 215, 325), 11)
    a2 = outline(arc(50, 78, 52, 222, 318), 11)
    mast = polygon([(44, 80), (56, 80), (62, 98), (38, 98)], 2)
    return U(dot, a1, a2, mast)


def sym_saved_search():
    """A magnifying glass."""
    ring_ = D(disc(40, 40, 30), disc(40, 40, 19))
    handle = line([(62, 62), (86, 86)], 16)
    return U(ring_, handle)


def sym_smart():
    """A gear wheel with eight teeth and a hub."""
    teeth = [rotated(rect(42, 2, 16, 22, 3), k * 45) for k in range(8)]
    return D(U(disc(50, 50, 35), *teeth), disc(50, 50, 13))


def sym_templates():
    """A drafting set square with its triangular window and scale notches."""
    tri = polygon([(12, 92), (12, 8), (88, 92)], 5)
    win = polygon([(26, 79), (26, 42), (59, 79)], 3)
    notches = [rect(12, 18 + i * 12, 9, 4, 1.5) for i in range(5)]
    return D(tri, win, *notches)


def sym_videos():
    """A strip of film: a frame with sprocket holes down both sides."""
    strip = rect(16, 4, 68, 92, 6)
    holes = [rect(x, 10 + i * 14, 8, 8, 2) for x in (21, 71) for i in range(6)]
    frames = [rect(35, 10, 30, 36, 3), rect(35, 54, 30, 36, 3)]
    tri = polygon([(44, 63), (44, 81), (58, 72)], 2)
    return U(D(strip, *holes, *frames), tri)


def sym_user_home():
    """A house: roof, chimney, walls and a door."""
    roof = polygon([(50, 8), (95, 48), (84, 48), (84, 92), (16, 92), (16, 48), (5, 48)], 4)
    chimney = rect(66, 14, 11, 24, 2)
    return D(U(roof, chimney), rect(41, 60, 18, 32, 4), rect(23, 56, 11, 11, 2), rect(66, 56, 11, 11, 2))


SYMBOLS = {k[4:].replace("_", "-"): v for k, v in globals().items() if k.startswith("sym_")}
_CACHE: dict[str, QPainterPath] = {}


def symbol(name: str) -> QPainterPath:
    if name not in _CACHE:
        _CACHE[name] = SYMBOLS[name]()
    return _CACHE[name]


# ---------------------------------------------------------------------------------------------------- the treatments
CX, CY = 128, 148           # centre of the closed manila front (front 18..238 × 94..216, scores at 199/205)


def manila(ic, sheets=None, front_extra=None):
    return folder.manila_into(ic, False, sheets=sheets, front_extra=front_extra, level=True)


def pressed(name: str, size: float = 80, cy: float = CY) -> str:
    """a: the symbol blind-pressed into the card: the lit lower lip, the shaded upper wall, then the pressed face."""
    ic = Icon()
    p = symbol(name)

    def deboss(ic, pts):
        ic.path(to_d(p, CX, cy, size, 1.4, 1.9), fill="#f9e5b0", extra=EO)
        ic.path(to_d(p, CX, cy, size, -1.2, -1.6), fill="#86622a", extra=EO)
        ic.path(to_d(p, CX, cy, size), fill=ic.lin([(0, "#c6a05a"), (1, "#b58d48")], 0, cy - size / 2, 0, cy + size / 2), extra=EO)
    manila(ic, front_extra=deboss)
    return ic.svg()


def badge(name: str, colour: str, r: float = 43, cy: float = CY + 2, size: float = 48) -> str:
    """c: a round enamel badge with a brass rim pressed onto the front; the symbol in white, slightly raised."""
    ic = Icon()

    def put(ic, pts):
        ic.path(circle(CX + 2.5, cy + 3.5, r + 3), fill="#5a3c10", op=0.3)
        face = kit2.round_rim(ic, CX, cy, r, band=8, dark="#3a2604", lit="#fff0c2", mid="#d6a845", shade_="#7a5210")
        ic.path(circle(CX, cy, face), fill=ic.rad([(0, shade(colour, 0.28)), (0.6, colour), (1, shade(colour, -0.35))],
                                                CX - face * 0.35, cy - face * 0.4, face * 1.5))
        p = symbol(name)
        ic.path(to_d(p, CX, cy, size, 1.0, 1.6), fill=shade(colour, -0.55), extra=EO)
        ic.path(to_d(p, CX, cy, size), fill=ic.lin([(0, "#ffffff"), (1, "#e9e4d8")], 0, cy - size / 2, 0, cy + size / 2), extra=EO)
        kit2.crescent(ic, CX, cy, face - 1.5, 4.5, 195, 255, "#ffffff", 0.45)
    manila(ic, front_extra=put)
    return ic.svg()


def with_object(draw, contact=None) -> str:
    """b: the manila folder with an object in front of it; draw(ic) paints the object (and its own floor shadow)."""
    ic = Icon()
    manila(ic, front_extra=lambda ic, pts: draw(ic))
    return ic.svg()
