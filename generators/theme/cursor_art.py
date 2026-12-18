"""Skeuopear's pointers, drawn in code: the approved SK2 'a' (Alumínio: black arrow with a white rim, white hand, soft
shadow, glass-bead badges, busy = a glass disc with a blue light circling). Moved here from the sketch generator
(~/Claude/Memories/Sketches/pearluminium/_src/sk2.py, round ATELIER-UI session SK2) so the theme builds from its own repo;
the board pictures stayed there. The three directions' code is kept as drawn (render(v, ...)); the theme uses v='a'.
Owner: round SKEUOPEAR (parts/cursors.py is the only reader). Holds: the cursor drawings and their colours (they are the
approved design; tokens.json has no cursor keys). Never: Apple pointer art (the busy cursor is NOT the rainbow wheel)."""
import math
from PIL import Image, ImageFilter
from PySide6.QtCore import Qt, QRectF, QPointF
from PySide6.QtGui import (QImage, QPainter, QFont, QColor, QPainterPath, QPen, QBrush, QTransform, QGuiApplication,
                           QLinearGradient, QRadialGradient, QConicalGradient, QPainterPathStroker)

APP = QGuiApplication.instance() or QGuiApplication(["skeuopear-cursors"])


def C(h, a=1.0):
    c = QColor(h); c.setAlphaF(a); return c


def mix(h1, h2, t):
    a, b = QColor(h1), QColor(h2)
    return QColor(round(a.red() + (b.red() - a.red()) * t), round(a.green() + (b.green() - a.green()) * t),
                  round(a.blue() + (b.blue() - a.blue()) * t))


def shade(h, k):
    c = QColor(h)
    if k < 0:
        return QColor(round(c.red() * (1 + k)), round(c.green() * (1 + k)), round(c.blue() * (1 + k)))
    return mix(h, "#ffffff", k)


CANVAS = 32                     # units
FRAMES = {"a": 12, "b": 16, "c": 12}      # B: 8 pearls -> 2 frames per pearl
FRAME_MS = {"a": 50, "b": 55, "c": 45}


# ------------------------------------------------------------------ paths
def rrect(x, y, w, h, r):
    p = QPainterPath(); p.addRoundedRect(QRectF(x, y, w, h), r, r); return p


def poly(pts):
    p = QPainterPath(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.closeSubpath(); return p


def union(*ps):
    out = QPainterPath(); out.setFillRule(Qt.WindingFill)
    for q in ps:
        out = out.united(q)
    return out.simplified()


def moved(path, dx, dy, rot=0.0, about=(0, 0)):
    t = QTransform(); t.translate(dx, dy)
    if rot:
        t.translate(*about); t.rotate(rot); t.translate(-about[0], -about[1])
    return t.map(path)


def stroked(center, width, cap=Qt.RoundCap, join=Qt.RoundJoin):
    s = QPainterPathStroker(); s.setWidth(width); s.setCapStyle(cap); s.setJoinStyle(join)
    return s.createStroke(center).simplified()


def line(*pts):
    p = QPainterPath(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    return p


def circle(cx, cy, r):
    p = QPainterPath(); p.addEllipse(QPointF(cx, cy), r, r); return p


# ------------------------------------------------------------------ one direction's materials
class Style:
    def __init__(self, v):
        self.v = v
        self.rim = {"a": 1.5, "b": 1.35, "c": 1.2}[v]
        self.join = Qt.MiterJoin if v == "c" else Qt.RoundJoin
        self.accent = {"a": "#3f8cf0", "b": "#bfb6cf", "c": "#0a74e8"}[v]

    # body = the main glyph material; "light" = the inverse (A's white hand and lens)
    def fill(self, kind, rect):
        v = self.v
        if v == "b" or kind == "light":
            if v == "b":
                g = QLinearGradient(rect.topLeft(), rect.bottomRight())
                g.setColorAt(0, QColor("#ffffff")); g.setColorAt(.45, QColor("#f1edf4")); g.setColorAt(1, QColor("#d6d0dd"))
                return QBrush(g)
            if v == "a":
                g = QLinearGradient(rect.topLeft(), rect.bottomLeft())
                g.setColorAt(0, QColor("#ffffff")); g.setColorAt(1, QColor("#e6e6e6"))
                return QBrush(g)
            return QBrush(QColor("#f2f2f2"))
        if v == "a":
            g = QLinearGradient(rect.topLeft(), rect.bottomLeft())
            g.setColorAt(0, QColor("#2c2c2c")); g.setColorAt(1, QColor("#000000"))
            return QBrush(g)
        return QBrush(QColor("#1c1c1e"))

    def rim_colour(self, kind):
        if self.v == "b":
            return QColor("#2a2a30")
        if kind == "light":
            return QColor("#000000") if self.v == "a" else QColor("#1c1c1e")
        return QColor("#ffffff") if self.v == "a" else QColor("#f2f2f2")

    def ink(self, kind):
        """colour for detail lines and signs drawn ON a glyph of this kind"""
        if self.v == "b" or kind == "light":
            return QColor("#2a2a30") if self.v == "b" else QColor("#000000" if self.v == "a" else "#1c1c1e")
        return QColor("#ffffff" if self.v == "a" else "#f2f2f2")

    def shape(self, p, path, kind="body", rim=None):
        rim = self.rim if rim is None else rim
        p.save()
        p.setPen(QPen(self.rim_colour(kind), 2 * rim, Qt.SolidLine, Qt.RoundCap, self.join))
        p.setBrush(Qt.NoBrush); p.drawPath(path)
        p.setPen(Qt.NoPen); p.setBrush(self.fill(kind, path.boundingRect())); p.drawPath(path)
        if self.v == "b":                       # nacre: faint orient tints across the body, no second edge
            r = path.boundingRect()
            g = QLinearGradient(r.topLeft(), r.bottomRight())
            g.setColorAt(0, C("#ffd9ec", 0)); g.setColorAt(.35, C("#ffd6ea", .22)); g.setColorAt(.6, C("#cfeef0", .22))
            g.setColorAt(1, C("#d9dcff", .12))
            p.setBrush(QBrush(g)); p.drawPath(path)
        p.restore()

    def detail(self, p, center, kind="body", w=0.9):
        p.save(); p.setBrush(Qt.NoBrush)
        p.setPen(QPen(self.ink(kind), w, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)); p.drawPath(center); p.restore()

    def shadow(self):
        return {"a": (1.3, 0.9, .55), "b": (1.6, 1.0, .6), "c": (0.0, 0.6, .35)}[self.v]   # blur, dy, alpha (units)


# ------------------------------------------------------------------ glyphs (units; canvas 32)
def arrow_path(v, tx=3, ty=3):
    if v == "c":   # dart: no stem, concave base
        pts = [(0, 0), (0, 16.6), (4.2, 12.6), (11.8, 11.9)]
    else:          # classic arrow with a tail
        pts = [(0, 0), (0, 17.2), (4.1, 13.4), (6.9, 19.6), (9.5, 18.5), (6.8, 12.4), (12.2, 12.4)]
    return poly([(x + tx, y + ty) for x, y in pts])


HAND_K = 0.86


def hand_path(ox=7, oy=3):
    idx = rrect(4.6, 0, 3.6, 13.0, 1.8)
    mid = rrect(8.1, 6.3, 3.4, 8.0, 1.7)
    ring = rrect(11.4, 7.1, 3.2, 7.6, 1.6)
    pink = rrect(14.5, 8.7, 2.8, 6.8, 1.4)
    palm = rrect(4.6, 10.2, 12.7, 10.3, 4.0)
    thumb = stroked(line((6.4, 15.4), (1.9, 10.9)), 3.3)
    return hand_place(union(idx, mid, ring, pink, palm, thumb), ox, oy)


def hand_place(path, ox, oy):
    t = QTransform(); t.translate(ox, oy); t.scale(HAND_K, HAND_K)
    return t.map(path)


def hand_details(ox=7, oy=3):
    p = QPainterPath()
    for x, y0, y1 in ((8.1, 9.0, 12.4), (11.4, 9.6, 12.8), (14.5, 10.9, 13.2)):
        p.moveTo(x, y0); p.lineTo(x, y1)
    return hand_place(p, ox, oy)


def ibeam_path(v, cx=16, cy=16):
    if v == "a":
        c = QPainterPath()
        c.moveTo(cx - 3.2, cy - 8.0); c.quadTo(cx - 0.4, cy - 8.0, cx, cy - 6.4)
        c.quadTo(cx + 0.4, cy - 8.0, cx + 3.2, cy - 8.0)
        c.moveTo(cx, cy - 6.4); c.lineTo(cx, cy + 6.4)
        c.moveTo(cx - 3.2, cy + 8.0); c.quadTo(cx - 0.4, cy + 8.0, cx, cy + 6.4)
        c.quadTo(cx + 0.4, cy + 8.0, cx + 3.2, cy + 8.0)
        c.moveTo(cx - 1.6, cy + 1.6); c.lineTo(cx + 1.6, cy + 1.6)          # baseline tick
        return stroked(c, 1.5)
    if v == "b":
        c = line((cx, cy - 7.4), (cx, cy + 7.4))
        c.moveTo(cx - 2.8, cy - 7.4); c.lineTo(cx + 2.8, cy - 7.4)
        c.moveTo(cx - 2.8, cy + 7.4); c.lineTo(cx + 2.8, cy + 7.4)
        return union(stroked(c, 1.6), circle(cx - 3.0, cy - 7.4, 1.15), circle(cx + 3.0, cy - 7.4, 1.15),
                     circle(cx - 3.0, cy + 7.4, 1.15), circle(cx + 3.0, cy + 7.4, 1.15))
    c = line((cx, cy - 7.6), (cx, cy + 7.6))
    c.moveTo(cx - 2.9, cy - 7.6); c.lineTo(cx + 2.9, cy - 7.6)
    c.moveTo(cx - 2.9, cy + 7.6); c.lineTo(cx + 2.9, cy + 7.6)
    return stroked(c, 1.15, Qt.FlatCap, Qt.MiterJoin)


def double_arrow(v, length=17.0, head_w=None):
    """horizontal double arrow centred on 0,0"""
    if v == "c":
        sw, hw, hl = 1.4, 7.0, 4.6
    else:
        sw, hw, hl = 2.6, 8.4, 4.8
    hw = head_w or hw
    L = length / 2
    pts = [(-L, 0), (-L + hl, -hw / 2), (-L + hl, -sw / 2), (L - hl, -sw / 2), (L - hl, -hw / 2), (L, 0),
           (L - hl, hw / 2), (L - hl, sw / 2), (-L + hl, sw / 2), (-L + hl, hw / 2)]
    return poly(pts)


def resize_path(v, kind, cx=16, cy=16):
    if kind in ("ew", "ns", "nesw", "nwse"):
        rot = {"ew": 0, "ns": 90, "nesw": -45, "nwse": 45}[kind]
        return moved(moved(double_arrow(v, 16.5 if kind in ("ew", "ns") else 17.5, head_w=7.4 if v != "c" else 6.4), 0, 0, rot), cx, cy)
    # col / row: arrows split by a bar
    sw, hw, hl = (1.4, 7.0, 4.4) if v == "c" else (2.4, 8.0, 4.6)
    gap, L = 1.6, 8.6
    left = poly([(-L, 0), (-L + hl, -hw / 2), (-L + hl, -sw / 2), (-gap - .4, -sw / 2), (-gap - .4, sw / 2),
                 (-L + hl, sw / 2), (-L + hl, hw / 2)])
    right = moved(left, 0, 0, 180)
    bar = rrect(-gap + .2, -7, 2 * gap - .4, 14, 0.4 if v == "c" else 0.8)
    path = union(left, right, bar)
    return moved(moved(path, 0, 0, 0 if kind == "col" else 90), cx, cy)


def move_path(v, cx=16, cy=16):
    a = double_arrow(v, 21.0, head_w=6.6 if v != "c" else 6.0)
    return moved(union(a, moved(a, 0, 0, 90)), cx, cy)


def cross_path(v, cx=16, cy=16):
    w = 1.1 if v == "c" else 1.8
    gap, L = 3.6, 8.6
    c = QPainterPath()
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        c.moveTo(cx + sx * gap, cy + sy * gap); c.lineTo(cx + sx * L, cy + sy * L)
    return stroked(c, w, Qt.FlatCap if v == "c" else Qt.RoundCap)


def lens(v, sign, cx=13, cy=13):
    R, ring = 5.3, (1.2 if v == "c" else 1.8)
    outer = circle(cx, cy, R + ring / 2)
    handle = moved(rrect(0, -1.5 if v != "c" else -1.1, 6.0, 3.0 if v != "c" else 2.2, 1.4 if v != "c" else 0.3),
                   cx + R * .62, cy + R * .62, 45)
    frame = union(outer, handle)
    glass = circle(cx, cy, R - ring / 2)
    s = QPainterPath(); s.moveTo(cx - 2.5, cy); s.lineTo(cx + 2.5, cy)
    if sign == "+":
        s.moveTo(cx, cy - 2.5); s.lineTo(cx, cy + 2.5)
    return frame, glass, s


# ------------------------------------------------------------------ badges (centred on bx, by; radius r)
def badge_disc(p, st, bx, by, r, tone):
    v = st.v
    p.save(); p.setPen(Qt.NoPen)
    if v == "a":                                    # glass bead in a white ring
        col = {"blue": "#3f8cf0", "red": "#e0443b", "grey": "#6c6f75"}[tone]
        p.setBrush(QColor("#ffffff")); p.drawEllipse(QPointF(bx, by), r + 1.1, r + 1.1)
        p.setBrush(QColor("#101010")); p.drawEllipse(QPointF(bx, by), r + .35, r + .35)
        g = QRadialGradient(QPointF(bx, by + r * .55), r * 1.25)
        g.setColorAt(0, shade(col, .35)); g.setColorAt(.7, QColor(col)); g.setColorAt(1, shade(col, -.35))
        p.setBrush(QBrush(g)); p.drawEllipse(QPointF(bx, by), r, r)
        h = QLinearGradient(bx, by - r, bx, by)
        h.setColorAt(0, C("#ffffff", .75)); h.setColorAt(1, C("#ffffff", .05))
        p.setBrush(QBrush(h)); p.drawEllipse(QRectF(bx - r * .62, by - r * .9, r * 1.24, r * .78))
    elif v == "b":                                  # pearl in a machined cup
        cup = QLinearGradient(bx, by - r, bx, by + r)
        cup.setColorAt(0, QColor("#d9dadf")); cup.setColorAt(1, QColor("#55565c"))
        p.setBrush(QColor("#2a2a30")); p.drawEllipse(QPointF(bx, by), r + 1.2, r + 1.2)
        p.setBrush(QBrush(cup)); p.drawEllipse(QPointF(bx, by), r + .55, r + .55)
        tint = {"blue": "#e9e2f7", "red": "#f7e0e3", "grey": "#ece9f0"}[tone]
        g = QRadialGradient(QPointF(bx - r * .35, by - r * .4), r * 1.4)
        g.setColorAt(0, QColor("#ffffff")); g.setColorAt(.55, QColor(tint)); g.setColorAt(1, QColor("#a9a3b3"))
        p.setBrush(QBrush(g)); p.drawEllipse(QPointF(bx, by), r - .2, r - .2)
    else:                                           # flat disc with a white rim
        col = {"blue": "#0a74e8", "red": "#e5372e", "grey": "#1c1c1e"}[tone]
        p.setBrush(QColor("#f2f2f2")); p.drawEllipse(QPointF(bx, by), r + 1.0, r + 1.0)
        p.setBrush(QColor(col)); p.drawEllipse(QPointF(bx, by), r, r)
    p.restore()


def badge_ink(st):
    return QColor("#2a2a30") if st.v == "b" else QColor("#ffffff")


def sign_plus(p, st, bx, by, r):
    s = QPainterPath(); k = r * .5
    s.moveTo(bx - k, by); s.lineTo(bx + k, by); s.moveTo(bx, by - k); s.lineTo(bx, by + k)
    p.save(); p.setPen(QPen(badge_ink(st), 1.35 if st.v != "c" else 1.2, Qt.SolidLine,
                            Qt.FlatCap if st.v == "c" else Qt.RoundCap)); p.drawPath(s); p.restore()


def sign_no(p, st, bx, by, r):
    p.save()
    if st.v == "a":       # no-entry bar on a red bead
        p.setPen(QPen(badge_ink(st), 1.6, Qt.SolidLine, Qt.RoundCap)); p.drawLine(QPointF(bx - r * .55, by), QPointF(bx + r * .55, by))
    else:                 # circle with a slash
        col = QColor("#b3261e") if st.v == "b" else QColor("#ffffff")
        k = r * .52
        p.setPen(QPen(col, 1.15)); p.setBrush(Qt.NoBrush); p.drawEllipse(QPointF(bx, by), k, k)
        p.drawLine(QPointF(bx - k * .7, by + k * .7), QPointF(bx + k * .7, by - k * .7))
    p.restore()


def sign_alias(p, st, bx, by, r):
    k = r * .55
    c = QPainterPath(); c.moveTo(bx - k, by + k)
    c.quadTo(bx - k, by - k * .5, bx + k * .55, by - k * .5)
    p.save(); p.setPen(QPen(badge_ink(st), 1.5, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)); p.setBrush(Qt.NoBrush); p.drawPath(c)
    head = poly([(bx + k * 1.25, by - k * .5), (bx + k * .25, by - k * 1.3), (bx + k * .25, by + k * .3)])
    p.setPen(Qt.NoPen); p.setBrush(badge_ink(st)); p.drawPath(head); p.restore()


# ------------------------------------------------------------------ busy (centred on cx, cy; radius R; phase 0..1)
def busy(p, st, cx, cy, R, phase):
    v = st.v
    p.save(); p.setPen(Qt.NoPen)
    if v == "a":
        p.setBrush(QColor("#ffffff")); p.drawEllipse(QPointF(cx, cy), R + 1.3, R + 1.3)
        g = QRadialGradient(QPointF(cx, cy - R * .3), R * 1.3)
        g.setColorAt(0, QColor("#3d434d")); g.setColorAt(1, QColor("#0b0c0e"))
        p.setBrush(QColor("#000000")); p.drawEllipse(QPointF(cx, cy), R + .4, R + .4)
        p.setBrush(QBrush(g)); p.drawEllipse(QPointF(cx, cy), R, R)
        # the circling light: a comet tail on a ring
        rr_ = R * .66; w = R * .36
        cg = QConicalGradient(QPointF(cx, cy), -phase * 360)
        cg.setColorAt(0, QColor("#9fd0ff")); cg.setColorAt(.04, QColor("#5aa8ff")); cg.setColorAt(.55, C("#2d6fd6", .25))
        cg.setColorAt(.75, C("#2d6fd6", 0)); cg.setColorAt(1, C("#2d6fd6", 0))
        ring = circle(cx, cy, rr_ + w / 2).subtracted(circle(cx, cy, rr_ - w / 2))
        p.setBrush(QBrush(cg)); p.drawPath(ring)
        h = QLinearGradient(cx, cy - R, cx, cy)
        h.setColorAt(0, C("#ffffff", .45)); h.setColorAt(1, C("#ffffff", 0))
        p.setBrush(QBrush(h)); p.drawEllipse(QRectF(cx - R * .7, cy - R * .95, R * 1.4, R * .9))
    elif v == "b":
        p.setBrush(QColor("#2a2a30")); p.drawEllipse(QPointF(cx, cy), R + 1.0, R + 1.0)
        g = QRadialGradient(QPointF(cx, cy - R * .4), R * 1.4)
        g.setColorAt(0, QColor("#55565c")); g.setColorAt(1, QColor("#26272b"))
        p.setBrush(QBrush(g)); p.drawEllipse(QPointF(cx, cy), R + .2, R + .2)
        n, ro, pr = 8, R * .64, R * .25
        for i in range(n):
            a = i / n
            d = (phase - a) % 1.0                     # 0 = the lit pearl, then fading behind it
            glow = max(0.0, 1 - d * 2.2) ** 1.4
            ang = a * 2 * math.pi - math.pi / 2
            px, py = cx + ro * math.cos(ang), cy + ro * math.sin(ang)
            base = mix("#8e8a97", "#ffffff", glow)
            pg = QRadialGradient(QPointF(px - pr * .35, py - pr * .45), pr * 1.6)
            pg.setColorAt(0, mix("#c9c5d1", "#ffffff", glow)); pg.setColorAt(.6, base)
            pg.setColorAt(1, mix("#4d4a55", "#c8bfd8", glow))
            p.setBrush(QBrush(pg)); p.drawEllipse(QPointF(px, py), pr, pr)
    else:
        p.setBrush(QColor("#f2f2f2")); p.drawEllipse(QPointF(cx, cy), R + 1.0, R + 1.0)
        p.setBrush(QColor("#1c1c1e")); p.drawEllipse(QPointF(cx, cy), R, R)
        rr_, w = R * .6, R * .3
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor("#48484c"), w, Qt.SolidLine, Qt.FlatCap)); p.drawEllipse(QPointF(cx, cy), rr_, rr_)
        p.setPen(QPen(QColor("#0a84ff"), w, Qt.SolidLine, Qt.RoundCap))
        start = 90 - phase * 360
        p.drawArc(QRectF(cx - rr_, cy - rr_, 2 * rr_, 2 * rr_), int(start * 16), int(-110 * 16))
    p.restore()


# ------------------------------------------------------------------ the set
CURSORS = [  # id, Portuguese label, hotspot (units in the 32-unit canvas)
    ("arrow", "seta", (3, 3)), ("link", "mão (link)", None), ("text", "texto", (16, 16)),
    ("wait", "ocupado", (16, 16)), ("progress", "seta + ocupado", (3, 3)),
    ("ns", "borda ↕", (16, 16)), ("ew", "borda ↔", (16, 16)),
    ("nwse", "canto ↘", (16, 16)), ("nesw", "canto ↙", (16, 16)),
    ("col", "coluna", (16, 16)), ("row", "linha", (16, 16)), ("move", "mover", (16, 16)),
    ("crosshair", "mira", (16, 16)), ("not-allowed", "proibido", (3, 3)), ("copy", "copiar", (3, 3)),
    ("alias", "atalho", (3, 3)), ("zoom-in", "ampliar", (13, 13)), ("zoom-out", "reduzir", (13, 13)),
    # ART1 2026-12-18 (SK2 sozinho.4 "missing pointers follow path a", OK): until now cut from the Theme Drafts strip (flat
    # black, no shadow); drawn here in the a set's language: arrow + glass bead badge, the link hand's fingers, fat plus.
    ("help", "ajuda", (3, 3)), ("context-menu", "menu", (3, 3)), ("cell", "célula", (16, 16)),
    ("grab", "mão aberta", (16, 15)), ("grabbing", "mão fechada", (16, 16)), ("vertical-text", "texto vertical", (16, 16)),
]
HAND_TIP = (7 + 6.4 * HAND_K, 3 + 0.2)
HOT = {c[0]: (c[2] or HAND_TIP) for c in CURSORS}
LABEL = {c[0]: c[1] for c in CURSORS}


def sign_question(p, st, bx, by, r):
    f = QFont("Noto Sans"); f.setBold(True); f.setPixelSize(max(1, round(r * 1.55)))
    p.save(); p.setFont(f); p.setPen(badge_ink(st))
    p.drawText(QRectF(bx - r, by - r, 2 * r, 2 * r + .3), Qt.AlignCenter, "?"); p.restore()


def sign_menu(p, st, bx, by, r):
    p.save(); p.setPen(QPen(badge_ink(st), 1.1, Qt.SolidLine, Qt.RoundCap))
    for dy in (-.42, 0, .42):
        p.drawLine(QPointF(bx - r * .5, by + r * dy), QPointF(bx + r * .5, by + r * dy))
    p.restore()


def open_hand_path(ox=8.5, oy=4):
    """the link hand's fingers, all up and spread a little (grab)"""
    fingers = union(rrect(2.6, 2.2, 3.4, 11.6, 1.7), rrect(6.2, 0.4, 3.4, 12.6, 1.7), rrect(9.8, 1.2, 3.3, 12.0, 1.65),
                    rrect(13.3, 3.4, 3.0, 10.4, 1.5))
    palm = rrect(2.6, 10.2, 13.7, 10.3, 4.0)
    thumb = stroked(line((4.4, 15.6), (0.6, 11.6)), 3.3)
    return hand_place(union(fingers, palm, thumb), ox, oy)


def fist_path(ox=8.5, oy=6):
    """the same hand closed: knuckles in a row over the palm (grabbing)"""
    knuckles = union(*(rrect(2.6 + i * 3.5, 6.0 + (0.6 if i in (0, 3) else 0), 3.4, 6.0, 1.7) for i in range(4)))
    palm = rrect(2.6, 8.4, 13.7, 10.3, 4.0)
    thumb = stroked(line((4.0, 13.0), (1.4, 10.0)), 3.3)
    return hand_place(union(knuckles, palm, thumb), ox, oy)


def hand_lines(xs, y0, y1, ox, oy):
    p = QPainterPath()
    for x in xs:
        p.moveTo(x, y0); p.lineTo(x, y1)
    return hand_place(p, ox, oy)


def draw_glyph(p, st, name, phase=0.0):
    v = st.v
    if name in ("help", "context-menu"):
        st.shape(p, arrow_path(v))
        bx, by, r = (12.6, 19.8, 4.6) if v != "c" else (12.2, 19.0, 4.4)
        badge_disc(p, st, bx, by, r, "blue" if name == "help" else "grey")
        (sign_question if name == "help" else sign_menu)(p, st, bx, by, r)
        return
    if name == "cell":
        st.shape(p, union(rrect(14.2, 8.5, 3.6, 15.0, .8), rrect(8.5, 14.2, 15.0, 3.6, .8)))
        return
    if name in ("grab", "grabbing"):
        kind = "light" if v == "a" else "body"
        if name == "grab":
            st.shape(p, open_hand_path(), kind, rim=1.2 if v == "a" else None)
            st.detail(p, hand_lines((6.1, 9.7, 13.2), 9.4, 12.6, 8.5, 4), kind, .75)
        else:
            st.shape(p, fist_path(), kind, rim=1.2 if v == "a" else None)
            st.detail(p, hand_lines((6.0, 9.5, 13.0), 7.4, 10.6, 8.5, 6), kind, .75)
        return
    if name == "vertical-text":
        t = QTransform(); t.translate(16, 16); t.rotate(90); t.translate(-16, -16)
        st.shape(p, t.map(ibeam_path(v)), rim=st.rim * (.85 if v == "c" else 1))
        return
    if name in ("arrow", "progress", "not-allowed", "copy", "alias"):
        st.shape(p, arrow_path(v))
        bx, by, r = (12.6, 19.8, 4.6) if v != "c" else (12.2, 19.0, 4.4)
        if name == "progress":
            busy(p, st, bx + .6, by + .6, 5.0, phase)
        elif name == "copy":
            badge_disc(p, st, bx, by, r, "blue"); sign_plus(p, st, bx, by, r)
        elif name == "not-allowed":
            badge_disc(p, st, bx, by, r, "red"); sign_no(p, st, bx, by, r)
        elif name == "alias":
            badge_disc(p, st, bx, by, r, "grey"); sign_alias(p, st, bx, by, r)
    elif name == "link":
        kind = "light" if v == "a" else "body"
        st.shape(p, hand_path(), kind, rim=1.2 if v == "a" else None)
        st.detail(p, hand_details(), kind, .75)
    elif name == "text":
        st.shape(p, ibeam_path(v), rim=st.rim * (.85 if v == "c" else 1))
    elif name == "wait":
        busy(p, st, 16, 16, 8.4, phase)
    elif name in ("ns", "ew", "nwse", "nesw", "col", "row"):
        st.shape(p, resize_path(v, name))
    elif name == "move":
        st.shape(p, move_path(v))
    elif name == "crosshair":
        st.shape(p, cross_path(v), rim=st.rim * (.9 if v == "c" else 1))
    elif name in ("zoom-in", "zoom-out"):
        frame, glass, sign = lens(v, "+" if name == "zoom-in" else "-")
        kind_frame = "body"
        st.shape(p, frame, kind_frame)
        p.save(); p.setPen(Qt.NoPen)
        if v == "a":
            p.setBrush(QColor("#ffffff"))
        elif v == "b":
            g = QRadialGradient(QPointF(11, 11), 7); g.setColorAt(0, QColor("#ffffff")); g.setColorAt(1, QColor("#ddd6e4"))
            p.setBrush(QBrush(g))
        else:
            p.setBrush(QColor("#f2f2f2"))
        p.drawPath(glass); p.restore()
        if v == "b":     # pearl frame: keep the rim between pearl frame and pearl glass
            p.save(); p.setPen(QPen(QColor("#2a2a30"), 1.0)); p.setBrush(Qt.NoBrush); p.drawPath(glass); p.restore()
        ink = QColor("#000000") if v == "a" else (QColor("#2a2a30") if v == "b" else QColor("#1c1c1e"))
        p.save(); p.setPen(QPen(ink, 1.5 if v != "c" else 1.2, Qt.SolidLine, Qt.FlatCap if v == "c" else Qt.RoundCap))
        p.drawPath(sign); p.restore()


def qimg(w, h):
    img = QImage(w, h, QImage.Format_RGBA8888_Premultiplied); img.fill(Qt.transparent); return img


def to_pil(q):
    q = q.convertToFormat(QImage.Format_RGBA8888)
    return Image.frombuffer("RGBA", (q.width(), q.height()), bytes(q.constBits()), "raw", "RGBA", q.bytesPerLine(), 1).copy()


def to_q(im):
    data = im.tobytes("raw", "RGBA")
    return QImage(data, im.width, im.height, im.width * 4, QImage.Format_RGBA8888).copy()


def render(v, name, N, phase=0.0):
    """One cursor at nominal size N px -> (PIL RGBA image, hotspot px)."""
    s = N / 24.0
    side = math.ceil(CANVAS * s)
    st = Style(v)
    q = qimg(side, side)
    p = QPainter(q); p.setRenderHints(QPainter.Antialiasing)
    p.scale(s, s); draw_glyph(p, st, name, phase); p.end()
    glyph = to_pil(q)
    blur, dy, alpha = st.shadow()
    a = glyph.split()[3]
    sh = Image.new("RGBA", glyph.size, (0, 0, 0, 0))
    mask = a.point(lambda x: int(x * alpha))
    if blur:
        mask = mask.filter(ImageFilter.GaussianBlur(blur * s))
    sh.putalpha(mask)
    out = Image.new("RGBA", glyph.size, (0, 0, 0, 0))
    out.alpha_composite(sh, (0, max(1, round(dy * s))))
    out.alpha_composite(glyph)
    hx, hy = HOT[name]
    return out, (int(hx * s), int(hy * s))
